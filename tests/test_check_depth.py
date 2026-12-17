"""Unit and regression tests for .agents/skills/exam-notes-generator/scripts/check_depth.py."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_DEPTH_PATH = REPO_ROOT / ".agents" / "skills" / "exam-notes-generator" / "scripts" / "check_depth.py"
BDA_PRESET_PATH = REPO_ROOT / ".agents" / "skills" / "exam-notes-generator" / "rules" / "presets" / "bda.json"

spec = importlib.util.spec_from_file_location("check_depth", CHECK_DEPTH_PATH)
assert spec and spec.loader
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


def _prose_words_text(n: int) -> str:
    return " ".join(f"word{i}" for i in range(n))


def _make_valid_section(
    words: int = 400,
    extra_body: str = "",
    heading: str = r"\subsection{Q01. Sample Topic}",
    source_header: str = "% SOURCE: sample_tb book_p=1-3 pdf_p=2-4\n",
    worked_block: str = "\\subsubsection*{Worked Example}\nTrace input to output cleanly.\n",
) -> str:
    return (
        f"{source_header}"
        f"{heading}\n"
        "\\begin{intuitionbox}{Plain-English Intuition}\n"
        "An intuitive explanation using everyday terms.\n"
        "\\end{intuitionbox}\n"
        "\\begin{enumerate}\n"
        f"  \\item \\textbf{{Step One:}} {_prose_words_text(words)}\n"
        "\\end{enumerate}\n"
        f"{worked_block}"
        "\\begin{tabular}{ll}\n"
        "A & B \\\\\n"
        "1 & 2 \\\\\n"
        "\\end{tabular}\n"
        f"{extra_body}\n"
    )


def test_strip_comments_escaped_percent_and_linebreak_comment():
    raw = (
        "Up to 100\\% faster and 80\\% reliable.\n"
        "Line one \\\\% stripped comment after linebreak\n"
        "Line two \\\\\\% kept literal percent after linebreak\n"
        "Plain text % trailing comment\n"
    )
    cleaned = cd.strip_comments(raw)
    assert "100\\% faster and 80\\% reliable." in cleaned
    assert "Line one \\\\" in cleaned
    assert "stripped comment" not in cleaned
    assert "kept literal percent" in cleaned
    assert "trailing comment" not in cleaned


def test_nested_braces_formatting_counted_as_prose():
    tex = r"\textbf{Hello \texttt{world\_1} inside} plain text"
    metrics = cd.analyze_tex(tex)
    assert metrics["prose_words"] == 5


def test_lstlisting_and_verbatim_excluded_from_prose_and_env_checks():
    extra = (
        "\\begin{lstlisting}\n"
        "% \\begin{unclosed_inside_code}\n"
        "for i in range(10):\n"
        "    print(i)\n"
        "\\end{lstlisting}\n"
        "\\begin{verbatim}\n"
        "alpha beta gamma\n"
        "\\end{verbatim}\n"
    )
    tex = _make_valid_section(words=60, extra_body=extra)
    metrics = cd.analyze_tex(tex)
    assert metrics["code_lines"] == 4
    assert cd.check_environments(metrics["no_code_no_comments"]) == []
    # Code tokens ('alpha', 'beta', 'gamma', 'print') must not inflate prose_words
    assert "alpha" not in metrics["prose_clean"]
    assert "print" not in metrics["prose_clean"]


def test_commented_begin_ignored_by_env_checker():
    tex = _make_valid_section(words=400, extra_body="% \\begin{itemize}\n")
    metrics = cd.analyze_tex(tex)
    assert cd.check_environments(metrics["no_code_no_comments"]) == []


def test_nested_brace_heading_unescaped_ampersand_caught(tmp_path: Path):
    f = tmp_path / "bad_heading.tex"
    f.write_text(
        _make_valid_section(
            words=400,
            heading=r"\subsection{Q01. \textbf{Bold} & Title}",
        ),
        encoding="utf-8",
    )
    res = cd.audit_file(f, marks=10, require_source_header=True)
    assert not res["passed"]
    assert any("UNESCAPED '&'" in e for e in res["errors"])


def test_pdf_citation_rules(tmp_path: Path):
    # Deliverable ref inside \texttt{...} is allowed
    ok_file = tmp_path / "ok_ref.tex"
    ok_file.write_text(
        _make_valid_section(words=400, extra_body=r"Pair with \texttt{M3\_PYQs.pdf}."),
        encoding="utf-8",
    )
    assert cd.audit_file(ok_file, marks=10, require_source_header=True)["passed"]

    # Raw .pdf citation outside \texttt{...} fails
    raw_pdf = tmp_path / "raw_pdf.tex"
    raw_pdf.write_text(
        _make_valid_section(words=400, extra_body="See textbook.pdf p. 12."),
        encoding="utf-8",
    )
    res = cd.audit_file(raw_pdf, marks=10, require_source_header=True)
    assert not res["passed"]
    assert any(".pdf" in e for e in res["errors"])


def test_verification_tags_fail_hard(tmp_path: Path):
    f = tmp_path / "unverified.tex"
    f.write_text(
        _make_valid_section(words=400, extra_body="% [VERIFY: textbook missing formula]\n"),
        encoding="utf-8",
    )
    res = cd.audit_file(f, marks=10, require_source_header=True)
    assert not res["passed"]
    assert any("UNRESOLVED VERIFICATION TAG" in e for e in res["errors"])


def test_source_header_warn_vs_strict(tmp_path: Path):
    f = tmp_path / "no_source.tex"
    f.write_text(_make_valid_section(words=400, source_header=""), encoding="utf-8")

    warn_res = cd.audit_file(f, marks=10, require_source_header=False)
    assert warn_res["passed"]
    assert any("MISSING SOURCE HEADER" in w for w in warn_res["warnings"])

    strict_res = cd.audit_file(f, marks=10, require_source_header=True)
    assert not strict_res["passed"]
    assert any("MISSING SOURCE HEADER" in e for e in strict_res["errors"])


@pytest.mark.parametrize(
    "marks,target_words,expected_pass",
    [
        (2, 59, False),
        (2, 60, True),
        (4, 139, False),
        (4, 140, True),
        (5, 219, False),
        (5, 220, True),
        (10, 379, False),
        (10, 380, True),
        (12, 449, False),
        (12, 450, True),
    ],
)
def test_marks_buckets(tmp_path: Path, marks: int, target_words: int, expected_pass: bool):
    base_words = cd.analyze_tex(_make_valid_section(words=0))["prose_words"]
    pad_words = target_words - base_words
    assert pad_words >= 0
    f = tmp_path / f"q_{marks}m_{target_words}w.tex"
    f.write_text(_make_valid_section(words=pad_words), encoding="utf-8")
    res = cd.audit_file(f, marks=marks, require_source_header=True)
    assert res["prose_words"] == target_words
    assert res["passed"] is expected_pass


@pytest.mark.parametrize(
    "worked_block,expected_pass",
    [
        ("This holds for example when scaling nodes.\n", False),
        ("Each node carries a label attribute in memory.\n", False),
        ("\\textbf{Key point:} In this scenario, throughput drops.\n", False),
        ("\\begin{formulabox}{Core Identity}\n$a^2 + b^2 = c^2$\n\\end{formulabox}\n", False),
        ("\\subsubsection*{Worked Example}\nTrace input to output.\n", True),
    ],
)
def test_example_or_code_strict_matching(tmp_path: Path, worked_block: str, expected_pass: bool):
    f = tmp_path / "worked_check.tex"
    f.write_text(_make_valid_section(words=400, worked_block=worked_block), encoding="utf-8")
    res = cd.audit_file(f, marks=10, require_source_header=True)
    assert res["passed"] is expected_pass
    if not expected_pass:
        assert any("MISSING WORKED EXAMPLE/CODE" in e for e in res["errors"])


def test_bda_preset_rules(tmp_path: Path):
    rules = cd.load_rules([BDA_PRESET_PATH])
    snippets = [
        ("SELECT  FROM users;", "SELECT * FROM"),
        ("db.users.ensure Index({name: 1});", "ensureIndex"),
        ("hdfs dfs -ls/user/data", "Missing space before HDFS path"),
        (".collection.find({})", "Missing 'db.' prefix"),
    ]
    for bad_code, expected_substr in snippets:
        f = tmp_path / "bda_bad.tex"
        f.write_text(
            _make_valid_section(
                words=400,
                extra_body=f"\\begin{{lstlisting}}\n{bad_code}\n\\end{{lstlisting}}\n",
            ),
            encoding="utf-8",
        )
        res = cd.audit_file(f, marks=10, rules=rules, require_source_header=True)
        assert not res["passed"]
        assert any(expected_substr in e for e in res["errors"]), f"Expected {expected_substr} in {res['errors']}"


def test_cli_json_schema_and_exit_codes(tmp_path: Path):
    good = tmp_path / "good.tex"
    good.write_text(_make_valid_section(words=400), encoding="utf-8")

    p_ok = subprocess.run(
        [sys.executable, str(CHECK_DEPTH_PATH), str(good), "--marks", "10", "--require-source-header", "--json"],
        capture_output=True,
        text=True,
    )
    assert p_ok.returncode == 0
    data = json.loads(p_ok.stdout)
    expected_keys = {
        "file",
        "marks",
        "prose_words",
        "table_words",
        "code_lines",
        "math_blocks",
        "errors",
        "warnings",
        "passed",
    }
    assert set(data.keys()) == expected_keys
    assert data["passed"] is True

    bad = tmp_path / "bad.tex"
    bad.write_text(_make_valid_section(words=50), encoding="utf-8")
    p_fail = subprocess.run(
        [sys.executable, str(CHECK_DEPTH_PATH), str(bad), "--marks", "10", "--json"],
        capture_output=True,
        text=True,
    )
    assert p_fail.returncode == 1
    assert json.loads(p_fail.stdout)["passed"] is False

    # Exit code 2 on missing file / invalid args
    p_err = subprocess.run(
        [sys.executable, str(CHECK_DEPTH_PATH), str(tmp_path / "missing.tex")],
        capture_output=True,
        text=True,
    )
    assert p_err.returncode == 2

    p_bad_marks = subprocess.run(
        [sys.executable, str(CHECK_DEPTH_PATH), str(good), "--marks", "0"],
        capture_output=True,
        text=True,
    )
    assert p_bad_marks.returncode == 2


def test_worked_example_rule_error_by_default_warn_in_bda_preset(tmp_path: Path):
    f = tmp_path / "no_example.tex"
    f.write_text(
        "% SOURCE: sample_tb book_p=1-2 pdf_p=2-3\n"
        "\\subsection{Q01. Architecture Overview}\n"
        "\\begin{intuitionbox}{Plain-English Intuition}\n"
        "An intuitive explanation using everyday terms.\n"
        "\\end{intuitionbox}\n"
        "\\begin{enumerate}\n"
        f"  \\item \\textbf{{Component One:}} {_prose_words_text(400)}\n"
        "\\end{enumerate}\n"
        "\\begin{tabular}{ll}\n"
        "A & B \\\\\n"
        "1 & 2 \\\\\n"
        "\\end{tabular}\n",
        encoding="utf-8",
    )

    default_res = cd.audit_file(f, marks=10, require_source_header=True)
    assert not default_res["passed"]
    assert any("MISSING WORKED EXAMPLE/CODE" in e for e in default_res["errors"])

    bda_rules = cd.load_rules([BDA_PRESET_PATH])
    bda_res = cd.audit_file(f, marks=10, rules=bda_rules, require_source_header=True)
    assert bda_res["passed"]
    assert bda_res["errors"] == []
    assert any("MISSING WORKED EXAMPLE/CODE" in w for w in bda_res["warnings"])


def test_regression_bda_real_sections():
    rules = cd.load_rules([BDA_PRESET_PATH])
    m1 = REPO_ROOT / "bda" / "sections" / "m1_q01.tex"
    m3 = REPO_ROOT / "bda" / "sections" / "m3_q04.tex"
    r1 = cd.audit_file(m1, marks=10, rules=rules, require_source_header=False)
    r3 = cd.audit_file(m3, marks=10, rules=rules, require_source_header=False)
    assert r1["passed"] is True
    assert 650 <= r1["prose_words"] <= 720
    assert r3["passed"] is True
    # Old strip_latex() inflated m3_q04 to 838 words; true prose is ~622
    assert 590 <= r3["prose_words"] <= 650
    assert r3["code_lines"] > 30
