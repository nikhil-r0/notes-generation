"""
Lazy per-module textbook extractor, offset verifier, and dual-source topic JSON builder.

Features:
  - Declarative subject.yaml configuration (multi-textbook, scanned or text-layer)
  - Per-chapter (book_start, book_end, pdf_start) offset resolution (never a global offset)
  - Hash + DPI keyed OCR cache storing RapidOCR confidence scores & bounding boxes
  - --verify-offsets mode to inspect chapter boundary pages before bulk extraction
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import pymupdf
import yaml
from rapidocr_onnxruntime import RapidOCR

_OCR: RapidOCR | None = None
LOW_CONF_THRESHOLD = 0.75


def get_ocr() -> RapidOCR:
    global _OCR
    if _OCR is None:
        _OCR = RapidOCR()
    return _OCR


def file_sha256_prefix(path: Path, length: int = 8) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()[:length]


def resolve_pdf_page(offsets: list[dict[str, Any]], book_page: int) -> tuple[int, str]:
    """Resolve a 1-based printed book page using chapter-specific offset ranges."""
    for entry in offsets:
        b_start = int(entry["book_start"])
        b_end = int(entry["book_end"])
        if b_start <= book_page <= b_end:
            offset = int(entry["pdf_start"]) - b_start
            return book_page + offset, str(entry.get("chapter", f"Ch {b_start}-{b_end}"))
    raise ValueError(
        f"Book page {book_page} does not match any configured chapter offset range"
    )


def resolve_book_page(offsets: list[dict[str, Any]], pdf_page: int) -> tuple[int, str] | None:
    """Inverse-resolve a 1-based PDF page back to expected book page if covered by offsets."""
    for entry in offsets:
        b_start = int(entry["book_start"])
        b_end = int(entry["book_end"])
        p_start = int(entry["pdf_start"])
        p_end = p_start + (b_end - b_start)
        if p_start <= pdf_page <= p_end:
            offset = p_start - b_start
            return pdf_page - offset, str(entry.get("chapter", f"Ch {b_start}-{b_end}"))
    return None


def cache_dir_for_pdf(scratch_dir: Path, pdf_path: Path, dpi: int) -> Path:
    digest = file_sha256_prefix(pdf_path, length=8)
    return scratch_dir / "ocr_cache" / f"{pdf_path.stem}_{digest}_{dpi}dpi"


def ocr_pdf_page(
    doc: pymupdf.Document,
    pdf_path: Path,
    pdf_page: int,
    scratch_dir: Path,
    dpi: int = 120,
    book_page: int | None = None,
    ocr_engine: Any = None,
) -> dict[str, Any]:
    """OCR a single 1-based PDF page with hash+DPI caching and confidence tracking."""
    cdir = cache_dir_for_pdf(scratch_dir, pdf_path, dpi)
    cdir.mkdir(parents=True, exist_ok=True)
    cpath = cdir / f"p_{pdf_page:03d}.json"
    if cpath.exists():
        cached = json.loads(cpath.read_text(encoding="utf-8"))
        if "page_height" in cached:
            return cached

    t0 = time.time()
    pix = doc[pdf_page - 1].get_pixmap(dpi=dpi)
    engine = ocr_engine or get_ocr()
    res, _ = engine(pix.tobytes("png"))

    lines_meta: list[dict[str, Any]] = []
    confs: list[float] = []
    for item in (res or []):
        poly, txt, conf = item
        xs = [float(p[0]) for p in poly]
        ys = [float(p[1]) for p in poly]
        conf_f = float(conf)
        confs.append(conf_f)
        lines_meta.append(
            {
                "bbox": [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)],
                "text": txt,
                "conf": round(conf_f, 4),
            }
        )

    median_conf = round(statistics.median(confs), 4) if confs else 0.0
    low_conf = median_conf < LOW_CONF_THRESHOLD
    payload = {
        "pdf_page": pdf_page,
        "book_page": book_page,
        "dpi": dpi,
        "page_height": pix.height,
        "median_conf": median_conf,
        "low_confidence": low_conf,
        "text": "\n".join(x["text"] for x in lines_meta),
        "lines": lines_meta,
    }
    cpath.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    flag = " [LOW CONF]" if low_conf else ""
    print(
        f"  OCR {pdf_path.name} p.{pdf_page} (book={book_page}): "
        f"{len(lines_meta)} lines, med_conf={median_conf:.2f}{flag} ({time.time()-t0:.1f}s)",
        flush=True,
    )
    return payload


def extract_page(
    doc: pymupdf.Document,
    tb_cfg: dict[str, Any],
    pdf_path: Path,
    pdf_page: int,
    scratch_dir: Path,
    dpi: int = 120,
    book_page: int | None = None,
    ocr_engine: Any = None,
) -> dict[str, Any]:
    if tb_cfg.get("type", "scanned") == "text":
        page = doc[pdf_page - 1]
        txt = page.get_text()
        blocks = []
        for bx0, by0, bx1, by1, btxt, *_ in page.get_text("blocks"):
            s = btxt.strip()
            if s:
                for subline in s.splitlines():
                    subline = subline.strip()
                    if subline:
                        blocks.append(
                            {
                                "bbox": [round(bx0, 1), round(by0, 1), round(bx1, 1), round(by1, 1)],
                                "text": subline,
                                "conf": 1.0,
                            }
                        )
        return {
            "pdf_page": pdf_page,
            "book_page": book_page,
            "dpi": 0,
            "page_height": float(page.rect.height),
            "median_conf": 1.0,
            "low_confidence": False,
            "text": txt,
            "lines": blocks,
        }
    return ocr_pdf_page(
        doc,
        pdf_path,
        pdf_page,
        scratch_dir,
        dpi=dpi,
        book_page=book_page,
        ocr_engine=ocr_engine,
    )


def detect_printed_page_numbers(
    lines: list[dict[str, Any]],
    raw_text: str,
    page_height: float | None = None,
) -> list[int]:
    """
    Extract candidate printed page numbers strictly from header (top 16%) and
    footer (bottom 14.5%) bands, stripping leading/trailing punctuation only
    so internal dots in section numbers (e.g. '10.2') are preserved.
    """
    edge_texts: list[str] = []
    if lines:
        if page_height and page_height > 0:
            top_cut = 0.16 * page_height
            bot_cut = 0.855 * page_height
            band_lines = [
                x for x in lines if x["bbox"][3] <= top_cut or x["bbox"][1] >= bot_cut
            ]
        else:
            sorted_lines = sorted(lines, key=lambda x: x["bbox"][1])
            band_lines = sorted_lines[:2] + sorted_lines[-2:] if len(sorted_lines) > 4 else sorted_lines
        edge_texts = [x["text"].strip() for x in band_lines if x["text"].strip()]
    else:
        non_empty = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
        edge_texts = (non_empty[:2] + non_empty[-2:]) if len(non_empty) > 4 else non_empty

    candidates: list[int] = []
    punct = "•·.-|,:;()[]*。"
    for txt in edge_texts:
        tokens = txt.split()
        if not tokens:
            continue
        for tok in (tokens[0], tokens[-1]):
            cleaned = tok.strip(punct)
            if cleaned.isdigit():
                val = int(cleaned)
                if 1 <= val <= 2000 and val not in candidates:
                    candidates.append(val)
    return candidates


def extract_cited_sections(tex_text: str, tb_id: str) -> list[str]:
    """Extract cited textbook section numbers (e.g. 'TB1 Sec.\\ 2.1--2.3') for tb_id."""
    pat = re.compile(
        rf"\b{re.escape(tb_id)}\s+Sec\.?(?:\\|~|\s)+(\d+\.\d+(?:\.\d+)*)(?:\s*--\s*(\d+\.\d+(?:\.\d+)*))?",
        re.IGNORECASE,
    )
    secs: list[str] = []
    for m in pat.finditer(tex_text):
        for grp in (m.group(1), m.group(2)):
            if grp and grp not in secs:
                secs.append(grp)
    return secs


def verify_offsets(
    subject_path: Path,
    textbook_id: str | None = None,
    dpi: int = 120,
    ocr_engine: Any = None,
) -> dict[str, list[dict[str, Any]]]:
    cfg = yaml.safe_load(subject_path.read_text(encoding="utf-8"))
    base_dir = subject_path.parent
    scratch_dir = base_dir / "scratch"
    textbooks = cfg.get("textbooks", {})
    modules = cfg.get("modules", {})

    boundary_rows: list[dict[str, Any]] = []
    endpoint_rows: list[dict[str, Any]] = []
    citation_warnings: list[dict[str, Any]] = []

    docs: dict[str, pymupdf.Document] = {}
    for tb_id, tb_cfg in textbooks.items():
        if textbook_id and tb_id != textbook_id:
            continue
        pdf_path = base_dir / tb_cfg["path"]
        doc = pymupdf.open(str(pdf_path))
        docs[tb_id] = doc
        offsets = tb_cfg.get("offsets", [])
        if not offsets:
            continue
        for entry in offsets:
            chap = str(entry.get("chapter", ""))
            b_start = int(entry["book_start"])
            b_end = int(entry["book_end"])
            p_start = int(entry["pdf_start"])
            expected_offset = p_start - b_start

            page_data = extract_page(
                doc,
                tb_cfg,
                pdf_path,
                p_start,
                scratch_dir,
                dpi=dpi,
                book_page=b_start,
                ocr_engine=ocr_engine,
            )
            detected = detect_printed_page_numbers(
                page_data.get("lines", []),
                page_data.get("text", ""),
                page_height=page_data.get("page_height"),
            )
            matched = b_start in detected
            status = "MATCH" if matched else "CHECK"
            non_empty = [ln.strip() for ln in page_data.get("text", "").splitlines() if ln.strip()]
            is_opener = (
                any("CHAPTER" in ln.upper() for ln in non_empty[:3])
                or (not detected and bool(non_empty) and non_empty[0].strip("•·.-*。 ").isdigit())
            )
            if not matched and is_opener and p_start + 1 <= len(doc):
                next_data = extract_page(
                    doc,
                    tb_cfg,
                    pdf_path,
                    p_start + 1,
                    scratch_dir,
                    dpi=dpi,
                    book_page=b_start + 1,
                    ocr_engine=ocr_engine,
                )
                next_det = detect_printed_page_numbers(
                    next_data.get("lines", []),
                    next_data.get("text", ""),
                    page_height=next_data.get("page_height"),
                )
                if (b_start + 1) in next_det:
                    matched = True
                    status = "MATCH+1"
                    detected = next_det
            boundary_rows.append(
                {
                    "textbook": tb_id,
                    "chapter": chap,
                    "book_start": b_start,
                    "book_end": b_end,
                    "pdf_start": p_start,
                    "offset": expected_offset,
                    "detected_pages": detected,
                    "matched": matched,
                    "status": status,
                    "median_conf": page_data.get("median_conf", 0.0),
                    "header_sample": non_empty[0][:70] if non_empty else "",
                    "footer_sample": non_empty[-1][:70] if non_empty else "",
                }
            )

    def _append_endpoint(
        mod_id: str,
        tid: str,
        tb_id: str,
        range_key: str,
        bp: int | None,
        pp: int,
        doc: pymupdf.Document,
        tb_cfg: dict[str, Any],
        pdf_path: Path,
        has_offsets: bool,
    ) -> None:
        if not (1 <= pp <= len(doc)):
            endpoint_rows.append(
                {
                    "module": mod_id,
                    "topic": tid,
                    "textbook": tb_id,
                    "range_key": range_key,
                    "book_page": bp,
                    "pdf_page": pp,
                    "offset": (pp - bp) if bp is not None else None,
                    "detected_pages": [],
                    "matched": False,
                    "status": "CHECK",
                    "header_sample": "OUT_OF_RANGE",
                    "footer_sample": "",
                }
            )
            return
        pdata = extract_page(
            doc,
            tb_cfg,
            pdf_path,
            pp,
            scratch_dir,
            dpi=dpi,
            book_page=bp,
            ocr_engine=ocr_engine,
        )
        detected = detect_printed_page_numbers(
            pdata.get("lines", []),
            pdata.get("text", ""),
            page_height=pdata.get("page_height"),
        )
        non_empty = [ln.strip() for ln in pdata.get("text", "").splitlines() if ln.strip()]
        if has_offsets:
            if bp is None:
                matched = False
                status = "CHECK"
                hdr = f"OUTSIDE_OFFSETS // {non_empty[0][:40] if non_empty else ''}"
            else:
                matched = bp in detected
                status = "MATCH" if matched else "CHECK"
                is_opener = (
                    any("CHAPTER" in ln.upper() for ln in non_empty[:3])
                    or (not detected and bool(non_empty) and non_empty[0].strip("•·.-*。 ").isdigit())
                )
                if not matched and range_key.endswith(":start") and is_opener and pp + 1 <= len(doc):
                    next_data = extract_page(
                        doc,
                        tb_cfg,
                        pdf_path,
                        pp + 1,
                        scratch_dir,
                        dpi=dpi,
                        book_page=bp + 1,
                        ocr_engine=ocr_engine,
                    )
                    next_det = detect_printed_page_numbers(
                        next_data.get("lines", []),
                        next_data.get("text", ""),
                        page_height=next_data.get("page_height"),
                    )
                    if (bp + 1) in next_det:
                        matched = True
                        status = "MATCH+1"
                        detected = next_det
                hdr = non_empty[0][:60] if non_empty else ""
        else:
            has_text = bool(pdata.get("text", "").strip())
            matched = has_text
            status = "TEXT_OK" if has_text else "CHECK"
            hdr = non_empty[0][:60] if non_empty else ""
        endpoint_rows.append(
            {
                "module": mod_id,
                "topic": tid,
                "textbook": tb_id,
                "range_key": range_key,
                "book_page": bp,
                "pdf_page": pp,
                "offset": (pp - bp) if bp is not None else None,
                "detected_pages": detected,
                "matched": matched,
                "status": status,
                "header_sample": hdr,
                "footer_sample": non_empty[-1][:60] if non_empty else "",
            }
        )

    # Endpoint check + cited-section check across ALL modules
    for mod_id, mod_cfg in modules.items():
        for tspec in mod_cfg.get("topics", []):
            tb_id = tspec.get("textbook")
            if textbook_id and tb_id != textbook_id:
                continue
            if tb_id not in docs:
                continue
            tb_cfg = textbooks.get(tb_id, {})
            offsets = tb_cfg.get("offsets", [])
            doc = docs[tb_id]
            pdf_path = base_dir / tb_cfg["path"]

            for key in ("book_pages", "extra_book_pages"):
                if key not in tspec or not offsets:
                    continue
                b0, b1 = int(tspec[key][0]), int(tspec[key][1])
                endpoints = [(b0, "start")] if b0 == b1 else [(b0, "start"), (b1, "end")]
                for bp, edge in endpoints:
                    pp, _ = resolve_pdf_page(offsets, bp)
                    _append_endpoint(
                        mod_id, tspec["id"], tb_id, f"{key}:{edge}", bp, pp, doc, tb_cfg, pdf_path, True
                    )

            for key in ("pdf_pages", "extra_pdf_pages"):
                if key not in tspec:
                    continue
                p0, p1 = int(tspec[key][0]), int(tspec[key][1])
                endpoints = [(p0, "start")] if p0 == p1 else [(p0, "start"), (p1, "end")]
                for pp, edge in endpoints:
                    bp: int | None = None
                    if offsets:
                        inv = resolve_book_page(offsets, pp)
                        if inv is not None:
                            bp = inv[0]
                    _append_endpoint(
                        mod_id,
                        tspec["id"],
                        tb_id,
                        f"{key}:{edge}",
                        bp,
                        pp,
                        doc,
                        tb_cfg,
                        pdf_path,
                        bool(offsets),
                    )

            # Cited-section verification warning when sections/<tid>.tex exists
            tex_path = base_dir / "sections" / f"{tspec['id']}.tex"
            if tex_path.exists():
                cited = extract_cited_sections(tex_path.read_text(encoding="utf-8"), tb_id)
                if cited:
                    topic_pages: list[int] = []
                    has_book_range = ("book_pages" in tspec) or ("extra_book_pages" in tspec)
                    for key in ("book_pages", "extra_book_pages"):
                        if key in tspec and offsets:
                            for bp in range(int(tspec[key][0]), int(tspec[key][1]) + 1):
                                pp, _ = resolve_pdf_page(offsets, bp)
                                topic_pages.append(pp)
                    for key in ("pdf_pages", "extra_pdf_pages"):
                        if key in tspec:
                            topic_pages.extend(range(int(tspec[key][0]), int(tspec[key][1]) + 1))

                    cdir = cache_dir_for_pdf(scratch_dir, pdf_path, dpi)
                    can_extract = (
                        has_book_range
                        or tb_cfg.get("type", "scanned") == "text"
                        or all((cdir / f"p_{pp:03d}.json").exists() for pp in topic_pages if 1 <= pp <= len(doc))
                    )
                    if can_extract and topic_pages:
                        tb_text = "\n".join(
                            extract_page(doc, tb_cfg, pdf_path, pp, scratch_dir, dpi=dpi, ocr_engine=ocr_engine)["text"]
                            for pp in topic_pages
                            if 1 <= pp <= len(doc)
                        )
                        for sec in cited:
                            if not re.search(rf"(?<!\d){re.escape(sec)}(?!\.\d|\d)", tb_text):
                                citation_warnings.append(
                                    {
                                        "module": mod_id,
                                        "topic": tspec["id"],
                                        "textbook": tb_id,
                                        "section": sec,
                                        "message": f"{tspec['id']}: cited {tb_id.upper()} Sec. {sec} not found in extracted text",
                                    }
                                )

    return {
        "boundaries": boundary_rows,
        "endpoints": endpoint_rows,
        "citation_warnings": citation_warnings,
    }


def parse_existing_notes(pdf_path: Path) -> dict[str, str]:
    if not pdf_path.exists():
        return {}
    doc = pymupdf.open(str(pdf_path))
    full = "\n".join(page.get_text() for page in doc)
    parts = re.split(r"(?m)^(?=(?:\*\*)?Q\d+\.)", full)
    out: dict[str, str] = {}
    for part in parts:
        part = part.strip()
        m = re.match(r"^(?:\*\*)?(Q\d+)\.", part)
        if m:
            out[m.group(1)] = part
    return out


def build_module_topics(
    subject_path: Path,
    module: str,
    dpi: int = 120,
    ocr_engine: Any = None,
    pyq_map_override: Path | None = None,
) -> Path:
    cfg = yaml.safe_load(subject_path.read_text(encoding="utf-8"))
    base_dir = subject_path.parent
    scratch_dir = base_dir / "scratch"
    pyq_map_path = pyq_map_override or (base_dir / "pyq_map.json")
    if not pyq_map_path.exists():
        raise FileNotFoundError(f"{pyq_map_path} not found; run build_index.py first")

    pyq_map = json.loads(pyq_map_path.read_text(encoding="utf-8"))
    canon = pyq_map["canonical_questions"]
    mod_cfg = cfg["modules"][module]
    textbooks_cfg = cfg["textbooks"]

    docs = {
        tb_id: pymupdf.open(str(base_dir / tb_cfg["path"]))
        for tb_id, tb_cfg in textbooks_cfg.items()
    }

    en_pdf_name = mod_cfg.get("existing_pdf")
    en_map = parse_existing_notes(base_dir / "existing-notes" / en_pdf_name) if en_pdf_name else {}

    topics: list[dict[str, Any]] = []
    for tspec in mod_cfg["topics"]:
        qid = tspec["id"]
        cinfo = canon[qid]
        tb_id = tspec["textbook"]
        tb_cfg = textbooks_cfg[tb_id]
        tb_path = base_dir / tb_cfg["path"]
        doc = docs[tb_id]
        offsets = tb_cfg.get("offsets", [])

        chunks: list[str] = []
        source_pages: list[dict[str, Any]] = []
        low_conf_pages: list[int] = []

        def _collect_book_range(b0: int, b1: int) -> None:
            for bp in range(b0, b1 + 1):
                pp, chap = resolve_pdf_page(offsets, bp)
                if 1 <= pp <= len(doc):
                    pdata = extract_page(doc, tb_cfg, tb_path, pp, scratch_dir, dpi=dpi, book_page=bp, ocr_engine=ocr_engine)
                    chunks.append(f"[{tb_id.upper()} {chap} Book p.{bp} | PDF p.{pp}]\n{pdata['text']}")
                    source_pages.append({"pdf": tb_id, "pdf_page": pp, "book_page": bp, "median_conf": pdata["median_conf"]})
                    if pdata.get("low_confidence"):
                        low_conf_pages.append(pp)

        def _collect_pdf_range(p0: int, p1: int) -> None:
            for pp in range(p0, p1 + 1):
                if 1 <= pp <= len(doc):
                    pdata = extract_page(doc, tb_cfg, tb_path, pp, scratch_dir, dpi=dpi, book_page=None, ocr_engine=ocr_engine)
                    chunks.append(f"[{tb_id.upper()} PDF p.{pp}]\n{pdata['text']}")
                    source_pages.append({"pdf": tb_id, "pdf_page": pp, "book_page": None, "median_conf": pdata["median_conf"]})
                    if pdata.get("low_confidence"):
                        low_conf_pages.append(pp)

        if "book_pages" in tspec:
            _collect_book_range(*tspec["book_pages"])
        if "pdf_pages" in tspec:
            _collect_pdf_range(*tspec["pdf_pages"])
        if "extra_book_pages" in tspec:
            _collect_book_range(*tspec["extra_book_pages"])
        if "extra_pdf_pages" in tspec:
            _collect_pdf_range(*tspec["extra_pdf_pages"])

        tb_text = "\n\n".join(chunks)
        en_chunks = [f"[{qk} from {en_pdf_name}]\n{en_map[qk]}" for qk in tspec.get("en_qs", []) if qk in en_map]
        if not tb_text.strip():
            cov = "missing_textbook"
        elif low_conf_pages:
            cov = "low_ocr_confidence"
        else:
            cov = "extracted"

        topics.append(
            {
                "id": qid,
                "title": cinfo["title"],
                "marks": cinfo["marks"],
                "pyq_tags": cinfo["pyq_tags"],
                "schemes": cinfo["schemes"],
                "syllabus_ref": cinfo["syllabus_ref"],
                "figures": tspec.get("figures", []),
                "source_pages": source_pages,
                "low_conf_pages": low_conf_pages,
                "coverage_status": cov,
                "textbook_truth": tb_text,
                "existing_notes_draft": "\n\n".join(en_chunks),
                "audit_fixes": tspec.get("audit_fixes", []),
            }
        )

    scratch_dir.mkdir(parents=True, exist_ok=True)
    out_path = scratch_dir / f"{module.lower()}_topics.json"
    out_path.write_text(json.dumps(topics, indent=2), encoding="utf-8")
    print(f"Saved {out_path} ({len(topics)} topics)")
    return out_path


def dump_context(scratch_dir: Path, qid: str) -> Path:
    mod = qid.split("_")[0].lower()
    tpath = scratch_dir / f"{mod}_topics.json"
    topics = json.loads(tpath.read_text(encoding="utf-8"))
    match = next((t for t in topics if t["id"] == qid), None)
    if not match:
        raise SystemExit(f"Question ID {qid} not found in {tpath}")

    lines = [
        f"ID: {match['id']} | MARKS: {match['marks']}M | REF: {match['syllabus_ref']}",
        f"TITLE: {match['title']}",
        f"COVERAGE: {match.get('coverage_status', 'unknown')} | LOW_CONF_PAGES: {match.get('low_conf_pages', [])}",
        f"PYQ TAGS: {', '.join(match['pyq_tags']) if match['pyq_tags'] else 'Core Syllabus'}",
        f"SCHEMES: {', '.join(match['schemes']) if match['schemes'] else 'N/A'}",
        f"FIGURES: {', '.join(match['figures']) if match['figures'] else 'None'}",
        "AUDIT FIXES:\n  - " + "\n  - ".join(match["audit_fixes"]),
        "\n==================== TEXTBOOK TRUTH (AUTHORITY) ====================\n",
        match["textbook_truth"],
        "\n==================== EXISTING NOTES DRAFT (CLARITY/MNEMONICS ONLY) ====================\n",
        match["existing_notes_draft"] or "(None in existing notes)",
    ]
    ctx_path = scratch_dir / "tmp_context.txt"
    ctx_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Dumped {qid} context to {ctx_path} ({ctx_path.stat().st_size} bytes)")
    return ctx_path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Lazy per-module textbook extractor and offset verifier.")
    p.add_argument("--subject", type=Path, required=True, help="Path to subject.yaml")
    p.add_argument("--module", type=str, help="Module ID to extract (e.g. M1)")
    p.add_argument("--dump", type=str, help="Question ID to dump context for (e.g. m1_q01)")
    p.add_argument("--verify-offsets", action="store_true", help="OCR boundary pages and report detected page numbers")
    p.add_argument("--textbook", type=str, default=None, help="Optional textbook ID filter for --verify-offsets")
    p.add_argument("--dpi", type=int, default=120, help="OCR DPI (default: 120)")
    p.add_argument("--pyq-map", type=Path, default=None, help="Optional pyq_map.json override")
    args = p.parse_args(argv)

    if args.verify_offsets:
        res = verify_offsets(args.subject, textbook_id=args.textbook, dpi=args.dpi)
        print("=== CHAPTER BOUNDARIES ===")
        print(f"{'TB':<4} | {'Chapter':<10} | {'BookStart':>9} | {'PDFStart':>8} | {'Offset':>6} | {'Detected':<14} | {'Status':<6} | Header / Footer Sample")
        print("-" * 112)
        for r in res["boundaries"]:
            status = r.get("status") or ("MATCH" if r["matched"] else "CHECK")
            det = str(r["detected_pages"])
            sample = f"{r['header_sample']} // {r['footer_sample']}"[:45]
            print(
                f"{r['textbook']:<4} | {r['chapter']:<10} | {r['book_start']:>9} | {r['pdf_start']:>8} | "
                f"{r['offset']:>+6} | {det:<14} | {status:<7} | {sample}"
            )
        if res["endpoints"]:
            print("\n=== TOPIC RANGE ENDPOINTS ===")
            print(f"{'Mod':<3} | {'Topic':<8} | {'Endpoint':<22} | {'BookP':>5} | {'PDFP':>5} | {'Offset':>6} | {'Detected':<12} | {'Status':<7} | Header / Footer Sample")
            print("-" * 122)
            for r in res["endpoints"]:
                status = r.get("status") or ("MATCH" if r["matched"] else "CHECK")
                det = str(r["detected_pages"])
                bp_s = str(r["book_page"]) if r["book_page"] is not None else "-"
                off_s = f"{r['offset']:+d}" if r["offset"] is not None else "-"
                sample = f"{r['header_sample']} // {r['footer_sample']}"[:38]
                print(
                    f"{r.get('module', ''):<3} | {r['topic']:<8} | {r['range_key']:<22} | {bp_s:>5} | {r['pdf_page']:>5} | "
                    f"{off_s:>6} | {det:<12} | {status:<7} | {sample}"
                )
        if res.get("citation_warnings"):
            print("\n=== CITATION WARNINGS ===")
            for w in res["citation_warnings"]:
                print(f"  WARN: {w['message']}")
    if args.module:
        build_module_topics(args.subject, args.module, dpi=args.dpi, pyq_map_override=args.pyq_map)
    if args.dump:
        dump_context(args.subject.parent / "scratch", args.dump)
    return 0


if __name__ == "__main__":
    sys.exit(main())
