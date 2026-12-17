# VTU Exam Notes Pipeline (BCS714D — Big Data Analytics)

> **Mandatory Reference:** Read and follow [LESSONS.md](LESSONS.md) before each module phase so past OCR, cropping, and LaTeX pitfalls are never repeated.

## 1. Source of Truth & Scope
- **Syllabus:** `syllabus/syllabus.pdf` (`BCS714D`). Strictly exclude out-of-syllabus topics (e.g., `TB2` Section 9.5 Social Network Graph Analysis, `TB2` 5.4–5.6, `TB1` Ch 7, `BIS701` Matrix Multiplication in MapReduce).
- **Textbooks:**
  - `textbook/tb1.pdf` (Seema Acharya & Subhashini Chellappan, 2nd Ed., scanned):
    - **M1:** Ch 1 (`1.1`), Ch 2 (`2.1–2.5, 2.7, 2.9–2.11`), Ch 3 (`3.2, 3.5 [incl. 3.5.1 Basic/Operationalized/Advanced/Monetized], 3.8, 3.12–3.14`), Ch 4 (`4.1–4.2`).
    - **M2:** Ch 5 (`5.1–5.8, 5.10–5.12`), Ch 8 (`8.1–8.8`).
    - **M3:** Ch 6 (`6.1–6.5`).
    - **M4:** Ch 9 (`9.1–9.6, 9.8` — `9.4` covers **TextFile, SequenceFile, and RCFile** as primary formats; mention ORC/Parquet only as a 1-line modern note), Ch 10 (`10.1–10.15, 10.22`).
  - `textbook/tb2.pdf` (Raj Kamal & Preeti Saxena, embedded text layer):
    - **M5:** Ch 5 (`5.2, 5.3`), Ch 9 (`9.1–9.4` ONLY).
- **PYQs:** `pyqs/*.pdf`.
  - **Tier 1 (`BCS714D` Primary):** `bda3.pdf` (Dec 2025/Jan 2026), `bda1.pdf` (June/July 2026), `bda2.pdf` (June/July 2026 Makeup).
  - **Tier 2 (`BAD601`/`BIS701` Supplementary, strictly filtered to `BCS714D` scope):** `BDA601-model-set-1-paper (1).pdf`, `BDA601-model-set-1-paper (2).pdf`, `BIS701-dec-2025-jan-2026-solution.pdf` (with official VTU evaluation schemes).
  - Every question in the notes MUST be tagged with PYQ frequency/marks (e.g., `[PYQ: Dec-25/Jan-26 10M, Jun/Jul-26 10M]`) and indexed in `sections/m{M}_index.tex` at the front of each module (`M{M}_notes.pdf` unified output ONLY; no separate `M{M}_PYQs.pdf`).
- **Known Fixes from Audit:** Ensure coverage of `2.1` Characteristics of Data (Composition, Condition, Context), `2.10–2.11` DW/Hadoop Environments, `3.5.1` First School of Thought (Basic, Operationalized, Advanced, Monetized), `3.8` 4-Quadrant BDA Importance, `3.13–3.14` BASE & Top Tools, `5.8` ClickStream Use Case, MongoDB `save()`/`NULL`/Arrays (`6.5`), Hive Data Types (separate from Pig), Hive `9.4` (`TextFile, SequenceFile, RCFile`), Hive UDF/Views/Subqueries (`9.5.8–9.5.9, 9.8`), Pig HDFS commands (`10.10`), SVM for Text Mining (`TB2 9.2.3`), Topic-Sensitive PageRank & Link Spam (`TB2 9.4.4`), and fix `M5 - BDA.pdf` Web Usage Mining figure mix-up.

## 2. Hard Generation Rules (Anti-Brevity Protocol)
- **LaTeX Template Standard (`M{M}_notes.tex`):** Load `\usepackage[T1]{fontenc}`, `\usepackage{lmodern}`, `\usepackage{upquote}`, and configure `\lstset` with `basicstyle=\ttfamily\small`, `columns=fullflexible`, `keepspaces=true`, `upquote=true`, `showstringspaces=false` so `=`, `_`, `[`, `]`, and quotes never disappear in HiveQL/Pig/Spark/Java blocks. Inside prose or `\texttt{...}`, write CLI flags as `-{}-db` (never bare `--`), escape `\$` inside `\texttt{...}` (never inside `\textbf{...}`), and use `\textasciicircum` for regex `^`.
- **ONE QUESTION PER FILE (NO OVER-BUNDLING):** Never write a full module in one file, and **never merge two distinct 10M PYQ topics** (e.g., two separate `8a`/`8b` or `9a`/`9b` 10M questions from the same paper, or Replication/Sharding + Import/Export) into a single `.tex` file. Keep **one distinct 10M PYQ topic per `sections/m{M}_q{NN}.tex`** (~11–13 questions for M4, ~10–12 for M5) and stitch in `output/M{M}_notes.tex` via `\input{}`.
- **TURN LIMIT (ANTI-BATCHING):** Draft **at most 1–2 `sections/m{M}_q{NN}.tex` files per turn**, and run `scripts/check_depth.py` immediately after each file.
- **LAZY PER-MODULE TWO-PASS WORKFLOW & DUAL-SOURCE TRUTH HIERARCHY:**
  1. **Lazy OCR:** Never OCR all of `tb1.pdf` at once. Run `scripts/extract_tb.py --module M` at the start of Module `M` (caching per-page JSON in `scratch/tb1_pages/`), and build `scratch/m{M}_topics.json` containing `{id, title, marks, pyq_tags, syllabus_ref, figures, textbook_truth, existing_notes_draft, audit_fixes}`.
  2. **Synthesis Rule:** When drafting `sections/m{M}_q{NN}.tex`, feed **both** `textbook_truth` and `existing_notes_draft` for that question. **`textbook_truth` is the strict authority** for all definitions, formulas, code syntax, step counts, and completeness; borrow plain-English phrasing, analogies, and mnemonics from `existing_notes_draft` ONLY after verifying against `textbook_truth` (discarding typos, broken syntax, wrong diagrams, and out-of-syllabus content).
- **VTU 10-MARK STRUCTURE (Mandatory for all 8M–10M questions):**
  1. `\subsection{Q{NN}. <Title> \hfill \pyq{10M | PYQ Tags}}` + a concise `intuitionbox` lead-in.
  2. **Concept & Definition:** 3–4 full sentences (no 3-word bullets).
  3. **Architecture / Diagram / Syntax:** Embed cropped figure (`\includegraphics`), Graphviz diagram, or complete syntax block.
  4. **Detailed Working / Components:** Step-by-step numbered breakdown with bold lead-ins and 2–3 sentences per point.
  5. **Worked Example / Verified Code:** Concrete input $\to$ intermediate $\to$ output trace (or valid MongoDB/Hive/Pig/HDFS/Spark code).
  6. **Comparison Table / Trade-offs:** At least one structured `tabular` or Advantages vs. Limitations block.
- **LENGTH FLOOR:** Every 8–10M `.tex` file MUST have $\ge 380$ prose words (excluding LaTeX commands). Every 5–7M file MUST have $\ge 220$ words.

## 3. Diagram & Cropping Rules
- **NO TikZ.**
- Use `scripts/crop_figures.py` with dual caption anchoring (`page.search_for` on `tb2.pdf`; `RapidOCR` bounding boxes on `tb1.pdf` at `200 DPI`) + **gutter-safe ink-snapping** (mask out outer 7% borders on all 4 sides, use `gray < 200` + row-density thresholding, stop upward expansion at the first $\ge 25\text{px}$ whitespace gap or previous OCR line, `+15px` padding).
- After cropping each module, generate `assets/M{M}_contact_sheet.png` (red borders + filenames) and visually inspect it before referencing figures in LaTeX.
- If a textbook scan is illegible for a simple box/hierarchy diagram, generate a `300 DPI` PNG via Graphviz (`/usr/bin/dot`), or use `matplotlib` for analytical/math plots.

## 4. Mandatory Verification Gate (Run After EVERY File)
Before moving to the next question, run:
`../.venv/bin/python scripts/check_depth.py sections/m{M}_q{NN}.tex --marks 10`
- If it exits non-zero, rewrite and expand immediately until it passes.
- Verify math/traces (`PageRank` using TB2 Ch 9.4's exact $nc$, $\alpha$, $E(v)$, `ch(u)`, margin `0.001`; MapReduce traces) via `scripts/verify_bda.py`.
- Compile each module twice with `/mnt/extra-maal/notes-generation/.tools/.TinyTeX/bin/x86_64-linux/pdflatex -interaction=nonstopmode M{M}_notes.tex` in `output/`, confirm zero errors, and visually inspect rendered page sheets before advancing to the next module.
