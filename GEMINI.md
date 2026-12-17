---
description: Universal rules for generating verified exam notes (LaTeX/PDF), cram sheets, and interactive practice tools from syllabus, textbooks, and PYQs.
---

# Universal Exam Study Hub — Workspace Rules

## 1. Standard Workspace Layout
Expect inputs and place outputs in these directories:
- `syllabus/` — Official syllabus PDF/text (defines exact scope).
- `textbook/` — Prescribed textbook PDFs (split by module/chapter if large).
- `pyqs/` — Previous year question papers.
- `existing-notes/` — Optional class/handwritten notes to audit and improve.
- `errata.md` — Optional subject-specific list of known textbook/note typos to fix.
- `assets/` — Cropped textbook diagrams (PNG/PDF) and clean SVGs.
- `scripts/` — Helper Python scripts (`parse_pyqs.py`, `verify_math.py`, `crop_diagrams.py`).
- `output/` — Final compiled PDFs (`M1.pdf`..`Mn.pdf`, `CramSheet.pdf`) and optional `practice.html`.

## 2. Source of Truth Hierarchy
1. **`syllabus/`** defines strict scope. Exclude out-of-syllabus textbook sections; explicitly cover every listed subtopic.
2. **`textbook/`** is the ground truth for definitions, derivations, algorithms, and diagrams.
3. **`pyqs/`** defines exam priority, question phrasing, and mark weightage (`[6M]`, `[8M]`, `[10M]`, `[12M]`).
   - **Subject-Code Priority Rule (Mixed QPs):** When `pyqs/` contains question papers from multiple subject codes (e.g., `BIC703` alongside `BCS602` or `21CS54`), **always prioritize papers matching the target subject code (`BIC703`)** from `syllabus/`. Secondary papers with different subject codes may only be used as supplementary practice *if and only if* the specific question falls strictly within the `syllabus/` scope; exclude any questions/topics belonging only to other subject codes (e.g., AI search/BFS/DFS/8-puzzle in `21CS54`, or module-shifted topics outside `BIC703`).
4. **`existing-notes/`** is secondary. Audit it against `syllabus/` and `textbook/`—fill missing gaps and never blindly copy errors.
5. **`errata.md`** (if present) overrides textbook/note errors. Log any newly discovered typos there.

## 3. Accuracy & Verification Invariants
- **Verify All Math in Python:** Before writing any numerical solution, formula evaluation, or worked example into notes, compute and assert it in `scripts/verify_math.py`. If the textbook has an arithmetic typo, show the mathematically correct result and add a brief footnote noting the textbook's printed value.
- **No Unverified Claims:** Never invent page numbers, PYQ years, or citations. Only tag `[PYQ: Year / Marks]` if directly extracted from `pyqs/`.
- **Evidence Before Completion:** Never report a PDF or HTML file as finished until it compiles with exit code `0` and is visually/structurally verified.

## 4. LaTeX & Diagram Standards (Notes + Cram Sheet)
- Use a clean, minimal `article` template (`geometry`, `amsmath`, `amssymb`, `booktabs`, `graphicx`, `tcolorbox`, `hyperref`).
- Wrap `title={#1}` in `\newtcolorbox` definitions so commas inside box titles never break `pgfkeys`.
- **No TikZ for complex figures:** Avoid hand-coding complex diagrams in TikZ. Instead, write a Python script (`pymupdf`) to crop figures directly from `textbook/` into `assets/` and embed them via `\includegraphics[width=0.85\linewidth]{...}`. When raw textbook scans have overlapping body text, watermarks, or blurry small fonts, replace them with crisp clean `matplotlib` renders.
- **Balanced Visual Layout:** Never place figures with very different aspect ratios (e.g., a tall square diagram and a wide short flowchart) side-by-side in `minipage`s; stack them cleanly centered so captions align and labels remain legible.
- **Exam-Oriented, Learn-From-Scratch Structure (Anti-Compression Standard):**
  - **One-Module-At-A-Time Discipline:** Never generate multiple modules back-to-back in a single rushed pass (which causes progressive "completion compression" in later modules). Complete, compile, visually inspect, and sign off on **one module's Notes + PYQ Bank at a time**.
  - **Consistent Subsection Depth (~250–650 words per subsection; ~15–25 pages per module):** Every syllabus subtopic gets its own dedicated subsection—never bundle multiple major topics (e.g., Analytics + Big Data Framework + Data Collection) into a single short paragraph.
  - **Mandatory 1:1 Intuition Coverage:** **100% of subsections** (from start to end of the document, not just the first half) must begin with a plain-English intuition box (`intuitionbox`) and a concrete everyday analogy *before* introducing symbols and formulas, followed by full definitions, algorithm/formula boxes, clean diagrams, and completely worked intermediate numerical tables (never skip arithmetic steps).
  - **Mark-Scaled PYQ Bank Parity:** Scale every answer in `M{x}_PYQs.tex` to its marks (`4M` $\approx 0.4$–$0.5$p, `6M–8M` $\approx 0.8$–$1.2$p, `10M–12M` $\approx 1.25$–$1.75$p), including full distance/iteration tables and required diagrams—never downgrade Tier 2 `10M` questions into 3-line bullet summaries at the end of a file.
  - **Automated Depth Audit:** After writing each `.tex`, check per-subsection word count (`<180` words or missing `intuitionbox` = red flag to expand before finalizing).
- **Escape Characters:** Properly escape `_`, `%`, `&` (`\&`), `#` in prose, headings, titles, and **inside `tabular` text cells** (keeping column-separator `&` untouched).
- **Compile Loop:** Delete stale `.aux`/`.toc`/`.out` after any error, compile twice with `pdflatex -interaction=nonstopmode`, check `!` errors (`0`), inspect any large `Overfull \hbox` warnings, and render preview sheets via `pymupdf` to verify visually before reporting done.

## 5. Interactive Practice Standards (Optional `output/practice.html`)
- Pure static HTML + CSS + vanilla JS + KaTeX CDN + inline SVGs. **No npm, React, or build steps.**
- Include an **Active Recall Toggle** (blur/reveal formulas and key terms) and interactive step-through widgets for algorithmic/procedural topics.
- Verify in `/browser` for zero console errors, clean KaTeX rendering, and no horizontal overflow.

## 6. Default Execution & Storage Pipeline
When asked to build study material for a workspace:
1. **Plan (`/plan`):** Inspect `syllabus/`, `pyqs/`, `textbook/`, and `existing-notes/`, then list missing topics and planned deliverables.
2. **OCR Targeted Image PDFs:** Use `rapidocr-onnxruntime` in a workspace `.venv` rather than dumping every full textbook page into context as images; inspect raw page PNGs only to verify formulas/errata/diagrams.
3. **Map PYQs:** Run `scripts/parse_pyqs.py` → `pyq_map.json` (applying Subject-Code Priority Rule).
4. **Verify Math:** Run `scripts/verify_math.py` for all numericals and log textbook/QP discrepancies in `errata.md`.
5. **Extract & Clean Diagrams:** Run `scripts/crop_diagrams.py` (capped to $\le 2$ retries) and clean `matplotlib` scripts → `assets/`.
6. **Generate & Compile Strictly One Module at a Time:** Build `M{x}.tex` + `M{x}_PYQs.tex`, run the automated depth/intuition audit, compile twice to PDF (`exit=0`), and visually inspect page thumbnails before starting the next module. Do `CramSheet.tex` and `output/practice.html` once modules are verified.
7. **Storage Hygiene:** If root `/` is tight on space, install heavy tools (`.venv`, TinyTeX) and store scratch OCR/renders strictly inside the workspace volume, checking `df -h` afterward.