"""
Automated depth, structure, and syntax verification gate for granular BDA .tex files.
Exits non-zero on any failure so a question file must be fixed before advancing.
"""

import argparse
import re
import sys
from pathlib import Path


def strip_latex(text: str) -> str:
    text = re.sub(r"%.*", "", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", text)
    text = re.sub(r"[{}$\\]", " ", text)
    return text


def check_environments(raw: str) -> list[str]:
    errs = []
    begins = re.findall(r"\\begin\{([a-zA-Z0-9_*]+)\}", raw)
    ends = re.findall(r"\\end\{([a-zA-Z0-9_*]+)\}", raw)
    if len(begins) != len(ends):
        errs.append(f"LATEX ENV MISMATCH: {len(begins)} \\begin vs {len(ends)} \\end")
    else:
        stack = []
        for m in re.finditer(r"\\(begin|end)\{([a-zA-Z0-9_*]+)\}", raw):
            kind, name = m.group(1), m.group(2)
            if kind == "begin":
                stack.append(name)
            else:
                if not stack or stack[-1] != name:
                    errs.append(f"LATEX ENV ORDER ERROR near \\end{{{name}}}")
                    break
                stack.pop()
    return errs


def audit_file(path: Path, marks: int) -> list[str]:
    raw = path.read_text(encoding="utf-8")
    errors = []

    min_words = 380 if marks >= 8 else 220
    words = len(strip_latex(raw).split())
    if words < min_words:
        errors.append(f"TOO SHORT: {words} prose words (minimum {min_words} for {marks}M)")

    if r"\subsection" not in raw:
        errors.append("MISSING HEADING: expected \\subsection{QNN. ...}")

    if r"\begin{intuitionbox}" not in raw:
        errors.append("MISSING INTUITION: expected \\begin{intuitionbox}{...}")

    if marks >= 8 and not any(k in raw for k in [r"\begin{enumerate}", r"\begin{tabular}", r"\includegraphics"]):
        errors.append("MISSING STRUCTURE: 8M-10M answer needs steps (enumerate), a table (tabular), or a diagram")

    if marks >= 8 and r"\begin{tabular}" not in raw:
        errors.append("MISSING COMPARISON/SUMMARY TABLE: 8M-10M answer requires at least one tabular comparison/summary")

    errors.extend(check_environments(raw))

    bad_patterns = {
        r"\.pdf\b": "Stray .pdf citation string found",
        r"SELECT\s+FROM": "Broken SQL/HQL: missing '*' in SELECT * FROM",
        r"ensure\s+Index": "Typo: 'ensure Index' should be 'ensureIndex' (or createIndex)",
        r"(?:hadoop\s+fs|hdfs\s+dfs)\s+-(?:get|put|rm|ls|cat|mkdir|copyToLocal|copyFromLocal)/": "Missing space before HDFS path",
        r"^\s*\.(?:collection|Customers|student|students)\.": "Missing 'db.' prefix in MongoDB command",
        r"(?<!`)`(?!`)": "Raw Markdown backtick (`) found — use \\texttt{...}",
        r"[→←↔⇒≥≤≠×]": "Raw Unicode math/arrow symbol found — use LaTeX math ($\\rightarrow$, $\\ge$, etc.)",
    }
    for pat, msg in bad_patterns.items():
        if re.search(pat, raw, re.MULTILINE):
            errors.append(f"SYNTAX/CLEANUP: {msg}")

    # Check headings/captions for unescaped &
    for hm in re.finditer(r"\\(?:sub)*section\*?\{([^}]*)\}|\\caption\{([^}]*)\}", raw):
        inner = hm.group(1) or hm.group(2) or ""
        if re.search(r"(?<!\\)&", inner):
            errors.append(f"UNESCAPED '&' in heading/caption: {inner[:60]}")

    return errors


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--marks", type=int, default=10)
    args = p.parse_args()
    errs = audit_file(args.file, args.marks)
    if errs:
        print(f"FAIL ({args.file.name}):\n - " + "\n - ".join(errs))
        sys.exit(1)
    words = len(strip_latex(args.file.read_text(encoding="utf-8")).split())
    print(f"PASS: {args.file.name} ({words} prose words, marks={args.marks})")
