---
name: exam-notes-generator
description: >-
  Generate exam-ready LaTeX/PDF module study notes and a 2-page landscape cram sheet from a syllabus PDF,
  textbooks (text-layer or scanned), previous year question papers (PYQs), and optional existing notes.
  Use when asked to create comprehensive exam study materials, solve PYQ banks, or audit/upgrade existing
  course notes without compression, hallucinations, clipped diagrams, or LaTeX glyph glitches.
---

# Exam Notes Generator Skill

A carbon-proof, anti-compression pipeline that builds verified, diagram-backed exam study PDFs one question and one module at a time.

## Standard Subject Workspace Layout

```text
<subject>/
├── syllabus/        # Official syllabus PDF (strict scope authority)
├── textbook/        # Prescribed textbooks (text-layer or scanned PDFs)
├── pyqs/            # Previous year question papers
├── existing-notes/  # Optional secondary notes (for analogies/mnemonics only)
├── errata.md        # Known textbook typos / OCR corrections
├── assets/          # Cropped textbook figures, Graphviz/Matplotlib renders, M{M}_contact_sheet.png
├── scripts/         # check_depth.py, crop_figures.py, extract_tb.py, parse_pyqs.py, verify_math.py
├── sections/        # Granular per-question .tex files (m{M}_index.tex, m{M}_q01.tex...)
├── output/          # M{M}_notes.tex/.pdf, CramSheet.tex/.pdf
└── scratch/         # Per-page OCR JSON cache, topic JSONs, compile logs, PDF preview sheets
```

## End-to-End Execution Pipeline

1. **Scope & PYQ Mapping (`parse_pyqs.py` -> `pyq_map.json`):**
   - Lock exact scope from `syllabus/`. Strictly exclude out-of-syllabus chapters/topics.
   - Apply **Subject-Code Priority** when `pyqs/` mixes codes: tag target subject papers as Tier 1 (`[HIGH]`/`[MED]`) and filter Tier 2 papers strictly inside syllabus bounds.
2. **Verify All Math & Traces (`verify_math.py`):**
   - Assert every numerical worked example, formula calculation, and trace in Python before writing LaTeX. Log any textbook arithmetic/code typos in `errata.md`.
3. **Lazy Per-Module Extraction (`extract_tb.py --module M` -> `scratch/m{M}_topics.json`):**
   - **Never OCR an entire scanned textbook upfront.** OCR boundary pages first to verify chapter `pdf_page - book_page` offsets (offsets often shift between chapters), then OCR only the current module's pages with per-page JSON caching in `scratch/tb1_pages/`.
   - Build a dual-source JSON per topic with `{id, title, marks, pyq_tags, syllabus_ref, figures, textbook_truth, existing_notes_draft, audit_fixes}`. See [two-pass-ocr-pipeline.md](./references/two-pass-ocr-pipeline.md).
4. **Diagram Extraction & QA (`scripts/crop_figures.py`):**
   - **No TikZ.** Crop figures with caption-anchored search (`page.search_for` on text PDFs; `RapidOCR` bounding boxes on scanned PDFs at 200 DPI) + gutter-safe ink-snapping via [crop_figures.py](./scripts/crop_figures.py).
   - Generate `assets/M{M}_contact_sheet.png` and inspect it visually **before** embedding in LaTeX.
   - Replace corrupted or illegible scans with 300 DPI Graphviz (`dot`) or Matplotlib PNGs.
5. **Granular Question Drafting (One Module at a Time):**
   - **One Distinct Topic / 10M PYQ = One File:** Never batch a module into one file and never bundle two separate full-mark PYQs (e.g., `Q8a` and `Q8b` or `Q9a` and `Q9b`) into a single `.tex` file. Stitch `sections/m{M}_q{NN}.tex` into `output/M{M}_notes.tex` via `\input{}`.
   - **Turn Limit:** Draft **at most 1–2 question `.tex` files per turn** to prevent output-budget compression.
   - **Mandatory Answer Structure (8–10M):**
     1. `\subsection{Q{NN}. <Title> \hfill \pyq{10M | PYQ Tags}}` + `intuitionbox` (plain-English analogy before formulas)
     2. **Concept & Definition** (3–4 full sentences)
     3. **Architecture / Diagram / Syntax** (`\includegraphics` or syntax block)
     4. **Detailed Working / Components** (step-by-step numbered breakdown)
     5. **Worked Example / Verified Trace / Code**
     6. **Comparison Table / Trade-offs & Exam Takeaway**
6. **Automated Depth & Syntax Gate (`scripts/check_depth.py`):**
   - Run immediately after drafting **every** file:
     ```bash
     python scripts/check_depth.py sections/m{M}_q{NN}.tex --marks 10
     ```
   - Fix any failure (minimum 380 prose words for 8–10M, 220 for 5–7M; missing table/intuition; unescaped `&`; raw backticks `` ` ``; raw Unicode arrows `→`; missing space after HDFS commands; `.pdf` citations) before advancing.
7. **Double Compile & Visual Inspection:**
   - Use [module_template.tex](./resources/module_template.tex) (`\usepackage[T1]{fontenc}`, `\usepackage{lmodern}`, `\usepackage{upquote}`, `upquote=true`) so `=`, `_`, `[`, `]`, and quotes never disappear in code listings. Follow [latex-and-diagram-guide.md](./references/latex-and-diagram-guide.md).
   - Clear `.aux/.toc/.out`, compile twice with `pdflatex -interaction=nonstopmode`, confirm exit code `0` and zero `!` errors, render a multi-page preview PNG via `pymupdf`, and inspect visually before advancing to Module `M+1`.
8. **Revision Cram Sheet (`resources/cramsheet_template.tex`):**
   - After all modules pass QA, build a 2-page landscape 3-column `CramSheet.pdf` covering high-yield formulas, CLI syntax, comparison matrices, exam traps, and verified numerical anchors; compile twice and inspect visually.
