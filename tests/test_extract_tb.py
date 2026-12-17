"""Unit tests for .agents/skills/exam-notes-generator/scripts/extract_tb.py."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pymupdf
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
EXTRACT_TB_PATH = REPO_ROOT / ".agents" / "skills" / "exam-notes-generator" / "scripts" / "extract_tb.py"

spec = importlib.util.spec_from_file_location("extract_tb", EXTRACT_TB_PATH)
assert spec and spec.loader
et = importlib.util.module_from_spec(spec)
spec.loader.exec_module(et)


def _make_pdf(path: Path, page_texts: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for txt in page_texts:
        page = doc.new_page()
        page.insert_text((72, 72), txt, fontsize=12)
    doc.save(str(path))
    doc.close()
    return path


def test_per_chapter_offset_resolution():
    offsets = [
        {"chapter": "Ch 1-2", "book_start": 1, "book_end": 41, "pdf_start": 20},
        {"chapter": "Ch 3-4", "book_start": 42, "book_end": 81, "pdf_start": 59},
        {"chapter": "Ch 10", "book_start": 270, "book_end": 340, "pdf_start": 285},
    ]
    assert et.resolve_pdf_page(offsets, 1) == (20, "Ch 1-2")
    assert et.resolve_pdf_page(offsets, 42) == (59, "Ch 3-4")
    assert et.resolve_pdf_page(offsets, 58) == (75, "Ch 3-4")
    assert et.resolve_pdf_page(offsets, 270) == (285, "Ch 10")
    with pytest.raises(ValueError, match="does not match"):
        et.resolve_pdf_page(offsets, 150)


def test_hash_and_dpi_keyed_ocr_cache_and_low_conf_flag(tmp_path: Path):
    pdf = _make_pdf(tmp_path / "sample.pdf", ["Page 1 body"])
    doc = pymupdf.open(str(pdf))
    scratch = tmp_path / "scratch"

    calls = []

    def fake_ocr_high(_png_bytes):
        calls.append("high")
        return [([[10, 10], [100, 10], [100, 30], [10, 30]], "1\nChapter 1", 0.92)], None

    # First call at 120 DPI misses cache and writes JSON
    r1 = et.ocr_pdf_page(doc, pdf, 1, scratch, dpi=120, book_page=1, ocr_engine=fake_ocr_high)
    assert len(calls) == 1
    assert r1["low_confidence"] is False
    assert r1["median_conf"] == 0.92

    # Second call at same DPI hits cache (engine not called)
    r2 = et.ocr_pdf_page(doc, pdf, 1, scratch, dpi=120, book_page=1, ocr_engine=fake_ocr_high)
    assert len(calls) == 1
    assert r2 == r1

    # Different DPI uses separate cache key and triggers low-confidence flag
    def fake_ocr_low(_png_bytes):
        calls.append("low")
        return [([[10, 10], [100, 10], [100, 30], [10, 30]], "blurry", 0.55)], None

    r3 = et.ocr_pdf_page(doc, pdf, 1, scratch, dpi=200, book_page=1, ocr_engine=fake_ocr_low)
    assert len(calls) == 2
    assert r3["dpi"] == 200
    assert r3["low_confidence"] is True
    assert r3["median_conf"] == 0.55
    doc.close()


def test_verify_offsets_does_not_mutate_yaml_and_detects_pages(tmp_path: Path):
    _make_pdf(
        tmp_path / "textbook" / "book.pdf",
        [
            "Frontmatter",
            "1 • Chapter 1\nIntro content",
            "42 • Chapter 3\nAnalytics content",
            "45 • Chapter 3 End\nConclusion",
        ],
    )
    subj_yaml = tmp_path / "subject.yaml"
    yaml_content = (
        "subject:\n"
        "  code: TEST\n"
        "textbooks:\n"
        "  tb1:\n"
        "    path: textbook/book.pdf\n"
        "    type: text\n"
        "    offsets:\n"
        "      - {chapter: 'Ch 1', book_start: 1, book_end: 41, pdf_start: 2}\n"
        "      - {chapter: 'Ch 3', book_start: 42, book_end: 80, pdf_start: 3}\n"
        "modules:\n"
        "  M1:\n"
        "    title: Mod 1\n"
        "    chapters: Ch 3\n"
        "    topics:\n"
        "      - id: m1_q01\n"
        "        textbook: tb1\n"
        "        book_pages: [42, 43]\n"
    )
    subj_yaml.write_text(yaml_content, encoding="utf-8")

    res = et.verify_offsets(subj_yaml)
    rows = res["boundaries"]
    assert len(rows) == 2
    assert rows[0]["matched"] is True and 1 in rows[0]["detected_pages"]
    assert rows[1]["matched"] is True and 42 in rows[1]["detected_pages"]

    endpoints = res["endpoints"]
    assert len(endpoints) == 2
    assert endpoints[0]["matched"] is True
    # Book 43 resolved to PDF 4 (which says 45), so endpoint check catches mismatch
    assert endpoints[1]["matched"] is False
    assert endpoints[1]["detected_pages"] == [45]
    # Never auto-mutates subject.yaml
    assert subj_yaml.read_text(encoding="utf-8") == yaml_content


def test_detect_printed_page_numbers_header_footer_band_ignores_midpage():
    lines = [
        {"bbox": [10, 20, 60, 40], "text": "42·", "conf": 0.95},
        {"bbox": [10, 300, 250, 320], "text": "2. Cloud computing", "conf": 0.95},
        {"bbox": [10, 400, 250, 420], "text": "3. Overview and item 4", "conf": 0.95},
        {"bbox": [10, 920, 120, 940], "text": "116. Big Data", "conf": 0.95},
    ]
    assert et.detect_printed_page_numbers(lines, "", page_height=1000.0) == [42, 116]


def test_build_module_topics_flags_low_confidence(tmp_path: Path):
    pdf = _make_pdf(tmp_path / "textbook" / "scan.pdf", ["Front", "Page 1 content"])
    subj = tmp_path / "subject.yaml"
    subj.write_text(
        "subject:\n  code: TEST\n"
        "textbooks:\n  tb1:\n    path: textbook/scan.pdf\n    type: scanned\n"
        "    offsets:\n      - {chapter: 'Ch 1', book_start: 1, book_end: 10, pdf_start: 2}\n"
        "modules:\n  M1:\n    title: Mod 1\n    chapters: Ch 1\n    topics:\n"
        "      - id: m1_q01\n        textbook: tb1\n        book_pages: [1, 1]\n        figures: []\n        audit_fixes: []\n",
        encoding="utf-8",
    )
    (tmp_path / "pyq_map.json").write_text(
        json.dumps(
            {
                "canonical_questions": {
                    "m1_q01": {
                        "module": "M1",
                        "title": "Topic 1",
                        "syllabus_ref": "Ch 1",
                        "marks": 10,
                        "pyq_tags": [],
                        "schemes": [],
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    def low_ocr(_png_bytes):
        return [([[0, 0], [50, 0], [50, 20], [0, 20]], "garbled", 0.42)], None

    out_json = et.build_module_topics(subj, "M1", dpi=120, ocr_engine=low_ocr)
    topics = json.loads(out_json.read_text(encoding="utf-8"))
    assert topics[0]["coverage_status"] == "low_ocr_confidence"
    assert topics[0]["low_conf_pages"] == [2]


def test_verify_offsets_checks_pdf_pages_and_emits_citation_warnings(tmp_path: Path):
    _make_pdf(
        tmp_path / "textbook" / "tb1.pdf",
        [
            "Frontmatter",
            "1 • Chapter 1\n1.1 Digital Data",
            "2 • Chapter 1 End\n1.2 Next",
        ],
    )
    _make_pdf(
        tmp_path / "textbook" / "tb2.pdf",
        [
            "Chapter 5 Spark Intro",
            "Spark Stack Details",
        ],
    )
    sec_dir = tmp_path / "sections"
    sec_dir.mkdir(parents=True)
    (sec_dir / "m1_q01.tex").write_text(
        r"See TB1 Sec.\ 1.1 and TB1 Sec.\ 9.9 for details.",
        encoding="utf-8",
    )
    subj = tmp_path / "subject.yaml"
    subj.write_text(
        "subject:\n  code: TEST\n"
        "textbooks:\n"
        "  tb1:\n    path: textbook/tb1.pdf\n    type: text\n"
        "    offsets:\n      - {chapter: 'Ch 1', book_start: 1, book_end: 5, pdf_start: 2}\n"
        "  tb2:\n    path: textbook/tb2.pdf\n    type: text\n"
        "modules:\n"
        "  M1:\n    title: Mod 1\n    chapters: Ch 1\n    topics:\n"
        "      - id: m1_q01\n        textbook: tb1\n        pdf_pages: [2, 3]\n"
        "  M5:\n    title: Mod 5\n    chapters: Ch 5\n    topics:\n"
        "      - id: m5_q01\n        textbook: tb2\n        pdf_pages: [1, 2]\n",
        encoding="utf-8",
    )
    res = et.verify_offsets(subj)
    assert len(res["endpoints"]) == 4
    m1_eps = [e for e in res["endpoints"] if e["module"] == "M1"]
    m5_eps = [e for e in res["endpoints"] if e["module"] == "M5"]
    assert all(e["matched"] is True and e["status"] == "MATCH" for e in m1_eps)
    assert all(e["matched"] is True and e["status"] == "TEXT_OK" for e in m5_eps)
    warns = res["citation_warnings"]
    assert len(warns) == 1
    assert warns[0]["topic"] == "m1_q01" and warns[0]["section"] == "9.9"


def test_detect_printed_page_numbers_strips_extra_edge_punct_preserves_internal_dots():
    lines = [
        {"bbox": [10, 20, 80, 40], "text": "170*", "conf": 0.95},
        {"bbox": [10, 40, 180, 60], "text": "10.2 Pig Overview", "conf": 0.95},
        {"bbox": [10, 920, 80, 940], "text": "272。", "conf": 0.95},
    ]
    assert et.detect_printed_page_numbers(lines, "", page_height=1000.0) == [170, 272]


def test_verify_offsets_unnumbered_opener_checks_next_page(tmp_path: Path):
    _make_pdf(
        tmp_path / "textbook" / "tb1.pdf",
        [
            "Frontmatter",
            "2\nCHAPTER\nIntroduction to Big Data",
            "18 • Big Data and Analytics\nBody text",
        ],
    )
    subj = tmp_path / "subject.yaml"
    subj.write_text(
        "subject:\n  code: TEST\n"
        "textbooks:\n  tb1:\n    path: textbook/tb1.pdf\n    type: text\n"
        "    offsets:\n      - {chapter: 'Ch 2', book_start: 17, book_end: 33, pdf_start: 2}\n"
        "modules:\n  M1:\n    title: Mod 1\n    chapters: Ch 2\n    topics:\n"
        "      - id: m1_q02\n        textbook: tb1\n        book_pages: [17, 18]\n",
        encoding="utf-8",
    )
    res = et.verify_offsets(subj)
    assert res["boundaries"][0]["matched"] is True
    assert res["boundaries"][0]["status"] == "MATCH+1"
    assert res["endpoints"][0]["matched"] is True
    assert res["endpoints"][0]["status"] == "MATCH+1"


def test_bda_subject_offsets_strictly_monotonic_and_gap_pages_error():
    import yaml

    subj_path = REPO_ROOT / "bda" / "subject.yaml"
    cfg = yaml.safe_load(subj_path.read_text(encoding="utf-8"))
    for tb_id, tb_cfg in cfg.get("textbooks", {}).items():
        offsets = tb_cfg.get("offsets", [])
        prev_pdf_end = None
        for entry in offsets:
            b_start = int(entry["book_start"])
            b_end = int(entry["book_end"])
            p_start = int(entry["pdf_start"])
            p_end = p_start + (b_end - b_start)
            assert b_start <= b_end, f"{tb_id} {entry['chapter']}: inverted book range"
            if prev_pdf_end is not None:
                assert prev_pdf_end < p_start, (
                    f"{tb_id} {entry['chapter']}: PDF range overlap ({prev_pdf_end} >= {p_start})"
                )
            prev_pdf_end = p_end

    tb1_offsets = cfg["textbooks"]["tb1"]["offsets"]
    for gap_page in (16, 34):
        with pytest.raises(ValueError, match=f"Book page {gap_page}"):
            et.resolve_pdf_page(tb1_offsets, gap_page)
