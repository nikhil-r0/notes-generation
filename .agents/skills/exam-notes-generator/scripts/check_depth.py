"""
Portable, brace-aware depth, structure, traceability, and LaTeX syntax gate
for modular exam note .tex files.

Exit codes:
  0 - All checks passed
  1 - Audit check failed
  2 - CLI usage, missing file, or invalid rules configuration error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "common.json"

UNWRAP_MACROS = {
    "textbf",
    "textit",
    "emph",
    "texttt",
    "underline",
    "text",
    "textrm",
    "textsf",
    "textsc",
    "mbox",
    "section",
    "subsection",
    "subsubsection",
    "caption",
    "title",
    "author",
    "date",
}

DROP_ARG_MACROS = {
    "documentclass",
    "usepackage",
    "graphicspath",
    "includegraphics",
    "label",
    "ref",
    "eqref",
    "cite",
    "setlength",
    "renewcommand",
    "setlist",
    "definecolor",
    "lstset",
    "newtcolorbox",
    "newcommand",
    "vspace",
    "hspace",
    "addcontentsline",
    "input",
    "pyq",
    "color",
}

BOX_TITLE_ENVS = {
    "intuitionbox",
    "algobox",
    "formulabox",
    "crambox",
    "warnbox",
}


class ConfigError(Exception):
    """Raised on invalid CLI arguments, missing files, or malformed rules JSON."""


def _count_preceding_backslashes(text: str, idx: int) -> int:
    count = 0
    pos = idx - 1
    while pos >= 0 and text[pos] == "\\":
        count += 1
        pos -= 1
    return count


def _is_escaped(text: str, idx: int) -> bool:
    return (_count_preceding_backslashes(text, idx) % 2) == 1


def read_braced_group(text: str, start_idx: int) -> tuple[str, int] | None:
    """Read a balanced {...} group starting at start_idx. Returns (inner, end_idx_exclusive)."""
    if start_idx >= len(text) or text[start_idx] != "{":
        return None
    depth = 0
    i = start_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "{" and not _is_escaped(text, i):
            depth += 1
        elif ch == "}" and not _is_escaped(text, i):
            depth -= 1
            if depth == 0:
                return text[start_idx + 1 : i], i + 1
        i += 1
    return None


def read_optional_bracket(text: str, start_idx: int) -> tuple[str, int] | None:
    """Read an optional [...] argument starting at start_idx."""
    if start_idx >= len(text) or text[start_idx] != "[":
        return None
    depth = 0
    i = start_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "[" and not _is_escaped(text, i):
            depth += 1
        elif ch == "]" and not _is_escaped(text, i):
            depth -= 1
            if depth == 0:
                return text[start_idx + 1 : i], i + 1
        i += 1
    return None


def _skip_ws(text: str, idx: int) -> int:
    n = len(text)
    while idx < n and text[idx].isspace():
        idx += 1
    return idx


def extract_code_blocks(raw: str) -> tuple[str, str, list[str]]:
    """
    Extract closed lstlisting and verbatim blocks before comment stripping so
    '%' or '\\begin{...}' inside code listings never corrupt comment or env checks.
    Returns (stripped_for_prose_and_env, stripped_with_code_markers, code_blocks).
    """
    code_blocks: list[str] = []
    pattern = re.compile(
        r"\\begin\{(lstlisting|verbatim)\}(?:\[[^\]]*\])?(.*?)\\end\{\1\}",
        re.DOTALL,
    )

    def _repl_empty(m: re.Match[str]) -> str:
        code_blocks.append(m.group(2))
        return "\n"

    def _repl_marker(m: re.Match[str]) -> str:
        return f"\n\\begin{{{m.group(1)}}}\\end{{{m.group(1)}}}\n"

    stripped = pattern.sub(_repl_empty, raw)
    with_markers = pattern.sub(_repl_marker, raw)
    return stripped, with_markers, code_blocks


def strip_comments(text: str) -> str:
    """
    Strip unescaped LaTeX comments while preserving escaped '\\%' and stripping
    comments after line breaks ('\\\\% comment' -> '\\\\').
    """
    return re.sub(r"(?<!\\)((?:\\\\)*)%.*", r"\1", text)


def _strip_tabular_blocks(text: str) -> tuple[str, list[str]]:
    """Extract \\begin{tabular...}{cols}...\\end{tabular...} blocks using balanced braces."""
    tables: list[str] = []
    out: list[str] = []
    pos = 0
    begin_re = re.compile(r"\\begin\{(tabular\*?)\}")
    while True:
        m = begin_re.search(text, pos)
        if not m:
            out.append(text[pos:])
            break
        env_name = m.group(1)
        out.append(text[pos : m.start()])
        cur = _skip_ws(text, m.end())
        opt = read_optional_bracket(text, cur)
        if opt:
            cur = _skip_ws(text, opt[1])
        # tabular* takes width brace before cols brace
        if env_name == "tabular*":
            wgrp = read_braced_group(text, cur)
            if wgrp:
                cur = _skip_ws(text, wgrp[1])
        cols_grp = read_braced_group(text, cur)
        body_start = cols_grp[1] if cols_grp else m.end()
        end_tag = f"\\end{{{env_name}}}"
        end_idx = text.find(end_tag, body_start)
        if end_idx == -1:
            # Unclosed tabular: keep remainder so environment checker catches it
            out.append(text[m.start() :])
            break
        tables.append(text[body_start:end_idx])
        out.append(" ")
        pos = end_idx + len(end_tag)
    return "".join(out), tables


def _strip_math(text: str) -> tuple[str, int]:
    """Remove display and inline math blocks and return (cleaned_text, math_block_count)."""
    count = 0

    def _cnt_repl(_m: re.Match[str]) -> str:
        nonlocal count
        count += 1
        return " "

    # Display environments
    text = re.sub(
        r"\\begin\{(align|equation|gather|multline)\*?\}.*?\\end\{\1\*?\}",
        _cnt_repl,
        text,
        flags=re.DOTALL,
    )
    # \[ ... \]
    text = re.sub(r"\\\[.*?\\\]", _cnt_repl, text, flags=re.DOTALL)
    # $$ ... $$
    text = re.sub(r"\$\$.*?\$\$", _cnt_repl, text, flags=re.DOTALL)

    # Inline $ ... $ (respecting escaped \$ and not spanning blank lines)
    def _inline_repl(m: re.Match[str]) -> str:
        nonlocal count
        count += 1
        return m.group(1) + " "

    text = re.sub(
        r"(?<!\\)((?:\\\\)*)\$(?!\$)(?:[^$\n]|\\\$)+?(?<!\\)(?:\\\\)*\$",
        _inline_repl,
        text,
    )
    return text, count


def _process_macros_and_envs(text: str) -> str:
    """
    Iteratively unwrap inline formatting/heading macros and strip non-prose
    commands/environments using balanced braces.
    """
    # Strip \begin{env} / \end{env}
    begin_re = re.compile(r"\\begin\{([a-zA-Z0-9_*]+)\}")
    out: list[str] = []
    pos = 0
    while True:
        m = begin_re.search(text, pos)
        if not m:
            out.append(text[pos:])
            break
        out.append(text[pos : m.start()])
        env = m.group(1)
        cur = _skip_ws(text, m.end())
        opt = read_optional_bracket(text, cur)
        if opt:
            cur = _skip_ws(text, opt[1])
        if env in BOX_TITLE_ENVS:
            tgrp = read_braced_group(text, cur)
            if tgrp:
                out.append(" " + tgrp[0] + " ")
                cur = tgrp[1]
        else:
            # Drop optional braces like {2} on multicols or positionals
            while cur < len(text) and text[cur] == "{":
                grp = read_braced_group(text, cur)
                if not grp:
                    break
                cur = grp[1]
        pos = cur
    text = "".join(out)
    text = re.sub(r"\\end\{[a-zA-Z0-9_*]+\}", " ", text)

    # Iteratively unwrap/drop macros with balanced-brace arguments
    macro_re = re.compile(r"\\([a-zA-Z]+)\*?")
    for _ in range(8):
        changed = False
        buf: list[str] = []
        pos = 0
        while pos < len(text):
            m = macro_re.search(text, pos)
            if not m:
                buf.append(text[pos:])
                break
            name = m.group(1)
            if name not in UNWRAP_MACROS and name not in DROP_ARG_MACROS and name != "textcolor":
                buf.append(text[pos : m.end()])
                pos = m.end()
                continue
            buf.append(text[pos : m.start()])
            cur = _skip_ws(text, m.end())
            opt = read_optional_bracket(text, cur)
            if opt:
                cur = _skip_ws(text, opt[1])
            if name == "textcolor":
                cgrp = read_braced_group(text, cur)
                if cgrp:
                    cur = _skip_ws(text, cgrp[1])
                    tgrp = read_braced_group(text, cur)
                    if tgrp:
                        buf.append(" " + tgrp[0] + " ")
                        pos = tgrp[1]
                        changed = True
                        continue
            elif name in UNWRAP_MACROS:
                grp = read_braced_group(text, cur)
                if grp:
                    buf.append(" " + grp[0] + " ")
                    pos = grp[1]
                    changed = True
                    continue
            elif name in DROP_ARG_MACROS:
                consumed = False
                while cur < len(text) and text[cur] == "{":
                    grp = read_braced_group(text, cur)
                    if not grp:
                        break
                    cur = _skip_ws(text, grp[1])
                    consumed = True
                if consumed:
                    buf.append(" ")
                    pos = cur
                    changed = True
                    continue
            buf.append(text[m.start() : m.end()])
            pos = m.end()
        text = "".join(buf)
        if not changed:
            break

    # Remove remaining bare TeX commands and punctuation symbols
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", text)
    text = text.replace(r"\%", " ").replace(r"\&", " ").replace(r"\$", " ").replace(r"\_", "_").replace(r"\#", " ")
    text = re.sub(r"\\\\|---|--", " ", text)
    text = re.sub(r"[{}$\\~&\[\]|]", " ", text)
    return text


def analyze_tex(raw: str) -> dict[str, Any]:
    """Analyze a modular .tex file and return segmented metrics and cleaned streams."""
    no_code_raw, with_code_markers_raw, code_blocks = extract_code_blocks(raw)
    code_lines = sum(len(blk.strip("\r\n").splitlines()) for blk in code_blocks if blk.strip("\r\n"))

    no_code_no_comments = strip_comments(no_code_raw)
    no_comments_with_code_markers = strip_comments(with_code_markers_raw)
    no_tables, table_bodies = _strip_tabular_blocks(no_code_no_comments)

    table_words = 0
    for tb in table_bodies:
        tb_no_math, _ = _strip_math(tb)
        tb_clean = _process_macros_and_envs(tb_no_math)
        table_words += len(tb_clean.split())

    no_math, math_blocks = _strip_math(no_tables)
    prose_clean = _process_macros_and_envs(no_math)
    prose_words = len(prose_clean.split())

    return {
        "no_comments": no_comments_with_code_markers,
        "no_code_no_comments": no_code_no_comments,
        "prose_clean": prose_clean,
        "prose_words": prose_words,
        "table_words": table_words,
        "code_lines": code_lines,
        "math_blocks": math_blocks,
    }


def check_environments(no_code_no_comments: str) -> list[str]:
    errs: list[str] = []
    begins = re.findall(r"\\begin\{([a-zA-Z0-9_*]+)\}", no_code_no_comments)
    ends = re.findall(r"\\end\{([a-zA-Z0-9_*]+)\}", no_code_no_comments)
    if len(begins) != len(ends):
        errs.append(f"LATEX ENV MISMATCH: {len(begins)} \\begin vs {len(ends)} \\end")
        return errs

    stack: list[str] = []
    for m in re.finditer(r"\\(begin|end)\{([a-zA-Z0-9_*]+)\}", no_code_no_comments):
        kind, name = m.group(1), m.group(2)
        if kind == "begin":
            stack.append(name)
        else:
            if not stack or stack[-1] != name:
                errs.append(f"LATEX ENV ORDER ERROR near \\end{{{name}}}")
                break
            stack.pop()
    return errs


def check_headings_and_captions(no_code_no_comments: str) -> list[str]:
    """Use balanced braces to inspect headings & captions for unescaped '&'."""
    errs: list[str] = []
    heading_re = re.compile(r"\\((?:sub)*section|caption)\*?")
    pos = 0
    while True:
        m = heading_re.search(no_code_no_comments, pos)
        if not m:
            break
        cur = _skip_ws(no_code_no_comments, m.end())
        opt = read_optional_bracket(no_code_no_comments, cur)
        if opt:
            if re.search(r"(?<!\\)(?:\\\\)*&", opt[0]):
                errs.append(f"UNESCAPED '&' in heading/caption: {opt[0][:60]}")
            cur = _skip_ws(no_code_no_comments, opt[1])
        grp = read_braced_group(no_code_no_comments, cur)
        if grp:
            inner, end_idx = grp
            if re.search(r"(?<!\\)(?:\\\\)*&", inner):
                errs.append(f"UNESCAPED '&' in heading/caption: {inner[:60]}")
            pos = end_idx
        else:
            pos = m.end()
    return errs


def check_stray_pdf(no_code_no_comments: str) -> list[str]:
    """
    Flag raw .pdf citations while allowing explicit deliverable references
    inside \\texttt{...} (except obvious source-input filenames).
    """
    errs: list[str] = []
    source_pdf_re = re.compile(r"(?i)(?:tb\d*|textbook|syllabus|existing[-_]?notes|qp|pyq)\.pdf\b")

    # Mask \texttt{...} groups using balanced braces
    masked: list[str] = []
    pos = 0
    tt_re = re.compile(r"\\texttt\b")
    while True:
        m = tt_re.search(no_code_no_comments, pos)
        if not m:
            masked.append(no_code_no_comments[pos:])
            break
        masked.append(no_code_no_comments[pos : m.start()])
        cur = _skip_ws(no_code_no_comments, m.end())
        grp = read_braced_group(no_code_no_comments, cur)
        if not grp:
            masked.append(no_code_no_comments[m.start() : m.end()])
            pos = m.end()
            continue
        inner, end_idx = grp
        unescaped_inner = inner.replace(r"\_", "_")
        if source_pdf_re.search(unescaped_inner):
            errs.append(f"SYNTAX/CLEANUP: Stray source .pdf citation in \\texttt{{}}: {inner[:60]}")
        masked.append(" ")
        pos = end_idx

    outside_tt = "".join(masked)
    if re.search(r"\.pdf\b", outside_tt, re.IGNORECASE):
        errs.append("SYNTAX/CLEANUP: Stray .pdf citation string found")
    return errs


def load_rules(rule_paths: list[Path] | None) -> dict[str, Any]:
    if not DEFAULT_RULES_PATH.exists():
        raise ConfigError(f"Default rules file not found: {DEFAULT_RULES_PATH}")
    merged: dict[str, Any] = json.loads(DEFAULT_RULES_PATH.read_text(encoding="utf-8"))

    for rp in rule_paths or []:
        if not rp.exists():
            raise ConfigError(f"Rules file not found: {rp}")
        try:
            extra = json.loads(rp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ConfigError(f"Invalid JSON in rules file {rp}: {exc}") from exc

        for list_key in ("required_headings", "required_envs", "syntax_rules", "verification_tags"):
            if list_key in extra:
                merged.setdefault(list_key, []).extend(extra[list_key])
        if "structure_checks" in extra:
            existing_by_name = {
                chk["name"]: chk
                for chk in merged.setdefault("structure_checks", [])
                if "name" in chk
            }
            for chk in extra["structure_checks"]:
                name = chk.get("name")
                if name and name in existing_by_name:
                    existing_by_name[name].update(chk)
                else:
                    merged["structure_checks"].append(chk)
                    if name:
                        existing_by_name[name] = chk
        for override_key in ("marks_buckets", "check_stray_pdf", "strict_structure"):
            if override_key in extra:
                merged[override_key] = extra[override_key]
    return merged


def min_words_for_marks(marks: int, buckets: list[dict[str, int]]) -> int:
    for bucket in sorted(buckets, key=lambda b: b["min_marks"], reverse=True):
        if marks >= bucket["min_marks"]:
            return int(bucket["min_words"])
    return 0


def audit_file(
    path: Path,
    marks: int,
    rules: dict[str, Any] | None = None,
    require_source_header: bool = False,
) -> dict[str, Any]:
    if marks <= 0:
        raise ConfigError(f"--marks must be a positive integer, got {marks}")
    if not path.exists() or not path.is_file():
        raise ConfigError(f"Input file not found: {path}")

    raw = path.read_text(encoding="utf-8")
    cfg = rules if rules is not None else load_rules(None)
    metrics = analyze_tex(raw)
    no_code_no_comments = metrics["no_code_no_comments"]

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Word floor by marks bucket
    min_words = min_words_for_marks(marks, cfg.get("marks_buckets", []))
    if metrics["prose_words"] < min_words:
        errors.append(
            f"TOO SHORT: {metrics['prose_words']} prose words (minimum {min_words} for {marks}M)"
        )

    # 2. Required headings
    for heading in cfg.get("required_headings", []):
        if heading not in no_code_no_comments:
            errors.append(f"MISSING HEADING: expected {heading}{{QNN. ...}}")

    # 3. Required environments by marks
    strict_structure = bool(cfg.get("strict_structure", True))
    for req in cfg.get("required_envs", []):
        if marks >= req.get("min_marks", 1):
            env_tag = f"\\begin{{{req['env']}}}"
            if env_tag not in no_code_no_comments:
                sev = "error" if strict_structure else req.get("severity", "error")
                (errors if sev == "error" else warnings).append(req["message"])

    # 4. Independent structure checks (run against comment-stripped text so lstlisting/tabular are visible)
    no_comments = metrics["no_comments"]
    for chk in cfg.get("structure_checks", []):
        if marks >= chk.get("min_marks", 8):
            if not any(re.search(pat, no_comments) for pat in chk["any_of_regex"]):
                sev = "error" if strict_structure else chk.get("severity", "error")
                (errors if sev == "error" else warnings).append(chk["message"])

    # 5. Balanced environments & nested-brace heading/caption & checks
    errors.extend(check_environments(no_code_no_comments))
    errors.extend(check_headings_and_captions(no_code_no_comments))

    # 6. Stray .pdf references
    if cfg.get("check_stray_pdf", True):
        errors.extend(check_stray_pdf(no_code_no_comments))

    # 7. Verification/uncertainty tags (fail hard on unresolved gaps)
    for tag in cfg.get("verification_tags", ["[VERIFY:", "[UNCERTAIN:"]):
        if tag in raw:
            errors.append(f"UNRESOLVED VERIFICATION TAG: found '{tag}' in {path.name}")

    # 8. Traceability header (% SOURCE: ...)
    has_source_header = bool(re.search(r"(?m)^%\s*SOURCE:\s*\S+", raw))
    if not has_source_header:
        msg = "MISSING SOURCE HEADER: expected '% SOURCE: ...' traceability comment"
        if require_source_header:
            errors.append(msg)
        else:
            warnings.append(msg)

    # 9. Syntax & preset rules
    for rule in cfg.get("syntax_rules", []):
        target = no_code_no_comments if rule.get("scope") == "outside_code" else raw
        flags = re.MULTILINE if rule.get("multiline") else 0
        if re.search(rule["pattern"], target, flags):
            sev = rule.get("severity", "error")
            (errors if sev == "error" else warnings).append(f"SYNTAX/CLEANUP: {rule['message']}")

    return {
        "file": str(path),
        "marks": marks,
        "prose_words": metrics["prose_words"],
        "table_words": metrics["table_words"],
        "code_lines": metrics["code_lines"],
        "math_blocks": metrics["math_blocks"],
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit a modular LaTeX question file for depth, structure, and syntax."
    )
    parser.add_argument("file", type=Path, help="Path to modular .tex file")
    parser.add_argument("--marks", type=int, default=10, help="Question mark weightage (default: 10)")
    parser.add_argument(
        "--rules",
        type=Path,
        action="append",
        default=[],
        help="Optional extra JSON rules/preset file(s) layered over rules/common.json",
    )
    parser.add_argument(
        "--require-source-header",
        action="store_true",
        help="Treat missing '%% SOURCE: ...' traceability header as an error instead of a warning",
    )
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")

    args = parser.parse_args(argv)
    try:
        rules = load_rules(args.rules)
        result = audit_file(
            args.file,
            marks=args.marks,
            rules=rules,
            require_source_header=args.require_source_header,
        )
    except ConfigError as exc:
        if args.json:
            print(json.dumps({"file": str(args.file), "error": str(exc), "passed": False}))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        name = args.file.name
        if result["warnings"]:
            for w in result["warnings"]:
                print(f"WARN ({name}): {w}", file=sys.stderr)
        if not result["passed"]:
            print(f"FAIL ({name}):\n - " + "\n - ".join(result["errors"]))
        else:
            print(
                f"PASS: {name} ({result['prose_words']} prose words, "
                f"{result['table_words']} table words, {result['code_lines']} code lines, "
                f"{result['math_blocks']} math blocks, marks={result['marks']})"
            )
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
