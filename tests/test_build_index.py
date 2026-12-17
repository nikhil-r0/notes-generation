"""Tests for declarative build_index.py and bda/ YAML migration."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
BUILD_INDEX_PATH = REPO_ROOT / ".agents" / "skills" / "exam-notes-generator" / "scripts" / "build_index.py"

spec = importlib.util.spec_from_file_location("build_index", BUILD_INDEX_PATH)
assert spec and spec.loader
bi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bi)


def test_bda_index_idempotent_and_exact_counts(tmp_path: Path):
    subject_yaml = REPO_ROOT / "bda" / "subject.yaml"
    run1_dir = tmp_path / "run1"
    run2_dir = tmp_path / "run2"

    r1 = bi.build_index(
        subject_yaml,
        out_map=run1_dir / "pyq_map.json",
        sections_dir=run1_dir / "sections",
    )
    r2 = bi.build_index(
        subject_yaml,
        out_map=run2_dir / "pyq_map.json",
        sections_dir=run2_dir / "sections",
    )

    assert r1["counts"] == {"M1": 11, "M2": 12, "M3": 9, "M4": 12, "M5": 12}
    assert r2["counts"] == r1["counts"]

    # Byte-for-byte idempotency across pyq_map.json and all 5 index files
    assert (run1_dir / "pyq_map.json").read_text(encoding="utf-8") == (
        run2_dir / "pyq_map.json"
    ).read_text(encoding="utf-8")
    for m in range(1, 6):
        p1 = run1_dir / "sections" / f"m{m}_index.tex"
        p2 = run2_dir / "sections" / f"m{m}_index.tex"
        assert p1.exists()
        assert p1.read_text(encoding="utf-8") == p2.read_text(encoding="utf-8")

    data = json.loads((run1_dir / "pyq_map.json").read_text(encoding="utf-8"))
    assert len(data["canonical_questions"]) == 56
    assert sum(len(v) for v in data["questions_by_module"].values()) == 123


def test_build_index_rejects_dangling_target(tmp_path: Path):
    subj = tmp_path / "subject.yaml"
    pyqs = tmp_path / "pyqs.yaml"
    subj.write_text(
        "subject:\n  code: TEST101\nmodules:\n  M1:\n    title: Mod 1\n    chapters: Ch 1\n",
        encoding="utf-8",
    )
    pyqs.write_text(
        "papers: []\ncanonical_questions:\n  M1:\n    - {id: m1_q01, title: Topic 1, syllabus_ref: Ch 1, marks: 10}\n"
        "questions:\n  - {paper: qp.pdf, code: TEST101, tier: 1, exam: 2026, module: M1, q: '1a', marks: 10, target: m1_q99, text: Bad}\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="m1_q99"):
        bi.build_index(subj, pyqs_path=pyqs)
