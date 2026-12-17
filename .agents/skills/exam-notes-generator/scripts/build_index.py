"""
Declarative PYQ & syllabus index builder.

Reads subject.yaml + pyqs.yaml and idempotently emits:
  - pyq_map.json (structured syllabus, papers, canonical_questions, questions_by_module)
  - sections/m{M}_index.tex (LaTeX PYQ & Syllabus Master Index tables)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml


def tex_escape(s: str) -> str:
    """Escape LaTeX special characters without double-escaping existing \\&, \\%, \\_, \\#."""
    s = re.sub(r"(?<!\\)&", r"\\&", s)
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    s = re.sub(r"(?<!\\)_", r"\\_", s)
    s = re.sub(r"(?<!\\)#", r"\\#", s)
    return s


def build_index(
    subject_path: Path,
    pyqs_path: Path | None = None,
    out_map: Path | None = None,
    sections_dir: Path | None = None,
) -> dict[str, Any]:
    subject_cfg = yaml.safe_load(subject_path.read_text(encoding="utf-8"))
    base_dir = subject_path.parent
    pyqs_file = pyqs_path or (base_dir / subject_cfg.get("pyqs_file", "pyqs.yaml"))
    pyqs_cfg = yaml.safe_load(pyqs_file.read_text(encoding="utf-8"))

    subj_meta = subject_cfg.get("subject", {})
    modules_cfg = subject_cfg.get("modules", {})
    papers = pyqs_cfg.get("papers", [])
    canonical_by_mod = pyqs_cfg.get("canonical_questions", {})
    questions = pyqs_cfg.get("questions", [])

    # Build canonical lookup & validate all question targets
    known_targets: set[str] = set()
    for mod, items in canonical_by_mod.items():
        for item in items:
            qid = item["id"]
            if qid in known_targets:
                raise ValueError(f"Duplicate canonical question ID: {qid}")
            known_targets.add(qid)

    by_module: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_target: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for q in questions:
        target = q["target"]
        if target not in known_targets:
            raise ValueError(f"Question target '{target}' not found in canonical_questions")
        by_module[q["module"]].append(q)
        by_target[target].append(q)

    target_summary: dict[str, dict[str, Any]] = {}
    for mod, items in canonical_by_mod.items():
        for item in items:
            qid = item["id"]
            matched = by_target.get(qid, [])
            t1 = [m for m in matched if m.get("tier") == 1]
            t2 = [m for m in matched if m.get("tier") == 2]
            tags = [f"{m['code']} {m['exam']} Q.{m['q']} ({m['marks']}M)" for m in matched]
            schemes = [m["scheme"] for m in matched if "scheme" in m]
            target_summary[qid] = {
                "module": mod,
                "title": item["title"],
                "syllabus_ref": item["syllabus_ref"],
                "marks": int(item.get("marks", 10)),
                "tier1_count": len(t1),
                "tier2_count": len(t2),
                "priority_score": len(t1) * 100 + sum(int(m["marks"]) for m in t1) * 3 + len(t2) * 15,
                "pyq_tags": tags,
                "schemes": schemes,
            }

    syllabus_summary = {
        mod: {
            "title": minfo["title"],
            "chapters": minfo["chapters"],
        }
        for mod, minfo in modules_cfg.items()
    }

    pyq_map = {
        "syllabus": syllabus_summary,
        "papers": papers,
        "canonical_questions": target_summary,
        "questions_by_module": {mod: by_module[mod] for mod in modules_cfg if mod in by_module},
    }

    map_path = out_map or (base_dir / "pyq_map.json")
    map_path.parent.mkdir(parents=True, exist_ok=True)
    map_path.write_text(json.dumps(pyq_map, indent=2) + "\n", encoding="utf-8")

    sec_dir = sections_dir or (base_dir / "sections")
    sec_dir.mkdir(parents=True, exist_ok=True)

    tier1_tex = subj_meta.get("tier1_tex") or (
        r"\texttt{" + tex_escape(subj_meta.get("tier1_label", subj_meta.get("code", "Tier 1"))) + "}"
    )
    tier2_tex = subj_meta.get("tier2_tex") or (
        r"\texttt{" + tex_escape(subj_meta.get("tier2_label", "Supplementary (Syllabus-filtered)")) + "}"
    )

    index_paths: list[Path] = []
    for mod, items in canonical_by_mod.items():
        mnum = mod[1:] if mod.upper().startswith("M") else mod
        chapters = modules_cfg[mod]["chapters"]
        scope_line = (
            r"{\small\textbf{Scope:} "
            + tex_escape(chapters)
            + r". \textbf{Tier 1:} "
            + tier1_tex
            + r". \textbf{Tier 2:} "
            + tier2_tex
            + r".}"
        )
        lines = [
            r"\vspace{4pt}",
            r"\section*{PYQ \& Syllabus Master Index --- Module " + mnum + "}",
            r"\addcontentsline{toc}{section}{PYQ \& Syllabus Master Index}",
            scope_line,
            r"\vspace{4pt}",
            r"\begin{center}",
            r"\small",
            r"\begin{tabular}{@{}p{1.2cm}p{5.5cm}p{2.3cm}p{5.6cm}@{}}",
            r"\toprule",
            r"\textbf{Q.\ No.} & \textbf{Topic / Question Title} & \textbf{TB Ref} & \textbf{PYQ Appearances \& Priority} \\",
            r"\midrule",
        ]
        for idx, item in enumerate(items, 1):
            qid = item["id"]
            info = target_summary[qid]
            t1c, t2c = info["tier1_count"], info["tier2_count"]
            if t1c >= 2:
                prio = r"\textbf{[HIGH]}"
            elif t1c == 1 or t2c >= 1:
                prio = r"\textbf{[MED]}"
            else:
                prio = r"[SYLLABUS]"
            pyq_str = (
                tex_escape("; ".join(info["pyq_tags"]))
                if info["pyq_tags"]
                else tex_escape(item.get("syllabus_note", "Core Syllabus Coverage (Audit Fix)"))
            )
            q_label = f"Q{idx:02d} ({info['marks']}M)"
            title_tex = item.get("title_tex") or tex_escape(item["title"])
            ref_tex = tex_escape(info["syllabus_ref"])
            lines.append(f"{tex_escape(q_label)} & {title_tex} & {ref_tex} & {prio} {pyq_str} \\\\")

        lines.extend(
            [
                r"\bottomrule",
                r"\end{tabular}",
                r"\end{center}",
                r"\vspace{6pt}",
                r"\hrule",
                "",
            ]
        )
        idx_path = sec_dir / f"m{mnum}_index.tex"
        idx_path.write_text("\n".join(lines), encoding="utf-8")
        index_paths.append(idx_path)

    return {
        "pyq_map_path": str(map_path),
        "index_paths": [str(p) for p in index_paths],
        "counts": {mod: len(items) for mod, items in canonical_by_mod.items()},
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build pyq_map.json and m{M}_index.tex from subject.yaml and pyqs.yaml.")
    p.add_argument("--subject", type=Path, required=True, help="Path to subject.yaml")
    p.add_argument("--pyqs", type=Path, default=None, help="Optional path to pyqs.yaml (defaults to <subject_dir>/pyqs.yaml)")
    p.add_argument("--out-map", type=Path, default=None, help="Output pyq_map.json path")
    p.add_argument("--out-dir", type=Path, default=None, help="Output sections/ directory")
    args = p.parse_args(argv)

    try:
        res = build_index(args.subject, pyqs_path=args.pyqs, out_map=args.out_map, sections_dir=args.out_dir)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Generated {res['pyq_map_path']} | counts={res['counts']}")
    for p_str in res["index_paths"]:
        print(f"  wrote {p_str}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
