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
    pdf = _make_pdf(
        tmp_path / "textbook" / "book.pdf",
        [
            "Frontmatter",
            "1 • Chapter 1\nIntro content",
            "42 • Chapter 3\nAnalytics content",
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
    )
    subj_yaml.write_text(yaml_content, encoding="utf-8")

    rows = et.verify_offsets(subj_yaml)
    assert len(rows) == 2
    assert rows[0]["matched"] is True and 1 in rows[0]["detected_pages"]
    assert rows[1]["matched"] is True and 42 in rows[1]["detected_pages"]
    # Never auto-mutates subject.yaml
    assert subj_yaml.read_text(encoding="utf-8") == yaml_content


def test_detect_printed_page_numbers_ocr_punct():
    lines = [
        {"bbox": [10, 10, 40, 25], "text": "42·", "conf": 0.95},
        {"bbox": [10, 40, 120, 55], "text": "116. Big Data", "conf": 0.95},
    ]
    assert et.detect_printed_page_numbers(lines, "") == [42, 116]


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
