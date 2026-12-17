# Exam Notes Generator — Verified Study Hub & Agent Skill

A **carbon-proof, anti-compression** pipeline (and portable [Agent Skill](.agents/skills/exam-notes-generator/SKILL.md)) for converting official university syllabi, prescribed textbooks (both native text-layer and 100% scanned PDFs), and previous year question papers (PYQs) into **verified, exam-ready LaTeX/PDF module notes** and **2-page landscape cram sheets**.

Includes complete verified deliverables and helper pipelines for:
- **Big Data Analytics (`BCS714D`)** — [`bda/`](bda/): 5 complete modules (`M1_notes.pdf`–`M5_notes.pdf`, 22–29 pages each, 9–12 un-bundled questions per module), 19-page [`Diagrams.pdf`](bda/output/Diagrams.pdf) (47 indexed PYQ & textbook figures), and double-sided [`CramSheet.pdf`](bda/output/CramSheet.pdf).
- **Machine Learning (`BCS602` / `BIC703`)** — [`ml/`](ml/): 5 modules + PYQ banks, diagram compendium, formula/algorithm sheets, `CramSheet.pdf`, and interactive [`practice.html`](ml/output/practice.html).

---

## Key Architecture & Features

1. **Granular One-Question-Per-File Architecture (`\input{}` Stitching):**
   Prevents LLM output-budget compression by drafting each distinct 8–10M PYQ topic in its own `sections/m{M}_q{NN}.tex` file (never merging two separate 10M PYQs into one section) and stitching into `output/M{M}_notes.tex`.
2. **Automated Depth & Syntax Verification Gate (`check_depth.py`):**
   Audits every question file immediately after creation and fails on low word counts (`<380` prose words for 8–10M, `<220` for 5–7M), missing intuition boxes/tables, broken LaTeX environments, unescaped `&`, raw Markdown backticks, raw Unicode arrows (`→`), or stray `.pdf` strings.
3. **Lazy Per-Module OCR + Dual-Source Truth Hierarchy:**
   - Caches scanned textbook pages per module in `scratch/` JSON rather than running full-book OCR upfront.
   - Cross-verifies textbook authority (`textbook_truth`) against optional class notes (`existing_notes_draft`), preserving helpful analogies/mnemonics while stripping syntax errors, wrong diagrams, and out-of-syllabus material.
4. **Caption-Anchored, Gutter-Safe Diagram Cropping (`crop_figures.py`):**
   - Uses `PyMuPDF` `search_for()` on text PDFs and `RapidOCR` bounding boxes on scanned PDFs.
   - Strips scanned running headers (top `9.5%`), masks dark scan gutters (outer `7%`), snaps tightly above figure captions (`include_caption=False`), generates visual contact sheets (`M{M}_contact_sheet.png`) for QA, and falls back to 300 DPI Graphviz (`dot`) / Matplotlib renders for illegible scans.
5. **Code-Safe LaTeX & Math Verification:**
   - Enforces `\usepackage[T1]{fontenc}`, `\usepackage{lmodern}`, and `upquote=true` so `=`, `_`, `[`, `]`, and quotes render intact in `listings` and PDF text extraction.
   - Asserts all worked numerical examples and textbook algorithms in Python (`verify_bda.py`) prior to typesetting.

---

## Portable Skill Export

The self-contained skill lives at [`.agents/skills/exam-notes-generator/`](.agents/skills/exam-notes-generator/):

```text
.agents/skills/exam-notes-generator/
├── SKILL.md
├── scripts/
│   ├── check_depth.py
│   └── crop_figures.py
├── references/
│   ├── latex-and-diagram-guide.md
│   └── two-pass-ocr-pipeline.md
└── resources/
    ├── module_template.tex
    └── cramsheet_template.tex
```

To reuse or export the skill into any workspace or global Antigravity config:
```bash
# Workspace-level
cp -r .agents/skills/exam-notes-generator /path/to/new-project/.agents/skills/

# Global machine-wide
cp -r .agents/skills/exam-notes-generator ~/.gemini/config/skills/
```

---

## Setup & Requirements

### 1. System Dependencies
- **Python 3.12+** (recommended via [`uv`](https://docs.astral.sh/uv/))
- **LaTeX (`pdflatex`)**: [TinyTeX](https://yihui.org/tinytex/) or TeX Live with packages: `geometry`, `amsmath`, `amssymb`, `booktabs`, `graphicx`, `tcolorbox`, `enumitem`, `float`, `xcolor`, `listings`, `upquote`, `hyperref`, `multicol`, `lmodern`.
- **Graphviz (`dot`)**: required for 300 DPI architecture/flowchart fallbacks:
  ```bash
  sudo apt-get update && sudo apt-get install -y graphviz
  ```

### 2. Python Environment
```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

### 3. Rebuilding a Subject Module
Place your copyrighted source PDFs inside `<subject>/syllabus/`, `<subject>/textbook/`, and `<subject>/pyqs/` (excluded from Git via `.gitignore`), then run:
```bash
# 1. Verify math/traces
.venv/bin/python bda/scripts/verify_bda.py

# 2. Audit every modular .tex file
for f in bda/sections/m5_q*.tex; do
  .venv/bin/python bda/scripts/check_depth.py "$f" --marks 10
done

# 3. Compile any module twice cleanly
cd bda/output
pdflatex -interaction=nonstopmode M5_notes.tex
pdflatex -interaction=nonstopmode M5_notes.tex
```
