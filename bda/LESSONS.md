# Lessons Learned & Error Prevention Log (VTU BDA — BCS714D)

This file records every concrete pitfall encountered during M1 and pipeline setup so M2–M5 never repeat them.

## 1. Textbook Scanning & Page Offsets (`tb1.pdf` vs `tb2.pdf`)
- **`tb1.pdf` (370p) is 100% scanned images (0 text layer):** `page.search_for()` returns empty on `tb1.pdf`. Always use `RapidOCR` bounding boxes (`crop_figures.py`) for `tb1.pdf`, and native `page.search_for()` for `tb2.pdf`.
- **Chapter page offsets shift in `tb1.pdf`:** Do NOT assume a single global `pdf_page - book_page` offset!
  - Ch 1–2: `offset = +19` (`book p.1 == PDF p.20`)
  - Ch 3–4: `offset = +17` (`book p.42 == PDF p.59`)
  - Ch 5, Ch 6, Ch 8: `offset = +16` (`book p.82 == PDF p.98`, `book p.116 == PDF p.132`, `book p.224 == PDF p.240`)
  - Ch 9: `offset = +16` (`book p.235 == PDF p.251`, `book p.263 == PDF p.279`)
  - Ch 10: `offset = +15` (`book p.270 == PDF p.285`, `book p.290 == PDF p.305`)
  - **Rule:** Before running `extract_tb.py` on any chapter, OCR 1–2 boundary pages first to lock the exact PDF page range!
- **OCR space-gluing & dropped lines:** RapidOCR occasionally glues spaces (`Advantagesofa"Shared..."`), flips digits (`0999999999` -> `6666666660`), or skips a short line (`3.5.1` item 2).
  - **Fix:** Cross-check M1–M3 against the clean native text in `existing-notes/BIS701-module-{1,2,3}-pdf.pdf` (and `BIS701-dec-2025-jan-2026-solution.pdf` for code), and render raw PNGs of `tb1.pdf` whenever verifying code snippets, commands, or tables in M3/M4.

## 2. Diagram Cropping (`crop_figures.py`)
- **Prose mention vs. Caption anchor:** Text above a figure often mentions `"As depicted in Figure 1.1..."`. Matching the first occurrence crops the paragraph instead of the diagram.
  - **Fix:** Always match strict line-start captions (`^\s*fig(?:ure)?\.?\s*X\.Y\b`) first, falling back to the *last* match if needed.
- **Running headers & caption slivers:** Top `8–9%` of scanned `tb1.pdf` pages holds the running header (`28 • Big Data and Analytics`), and ending `6px` above `cap_y0` + `+15px` bottom pad re-introduces the top half of `"Figure X.Y"` (causing double captions in LaTeX).
  - **Fix:** Strip top `9.5%` (`y_min = int(h * 0.095)`), scan upward starting `16px` above `cap_y0`, and clamp `crop_y1 <= start_y` (`include_caption=False`).
- **Multi-row block diagrams:** Stopping at a `25px` blank row chops layered diagrams in half (`1267x125`). Using `gap_stop_px=42` keeps full multi-row architectures intact (`1191x537`).
- **QA:** Always inspect `assets/M{M}_contact_sheet.png` visually before referencing figures in `.tex`.

## 3. LaTeX & `check_depth.py` Hygiene
- **Font encoding & `listings` template (`[T1]{fontenc}`, `lmodern`, `upquote`):** Always load `\usepackage[T1]{fontenc}`, `\usepackage{lmodern}`, and `\usepackage{upquote}`, and set `upquote=true, showstringspaces=false, columns=fullflexible` in `\lstset` so `=`, `_`, `[`, `]`, `'`, and `\$` inside `\texttt{}` or `listings` never trigger missing `tctt1095`/`tcbx1095` PK font errors or drop characters.
- **Prevent `--` en-dash collapsing and caret distortion in prose/tables:** Outside `lstlisting` (including inside `\texttt{...}`), write CLI double-dash flags using `-{}-` (e.g., `\texttt{-{}-db}`, `\texttt{-{}-headerline}`) and use `\textasciicircum` for regex carets (`/\textasciicircum B/`) and `\$` escaped inside `\texttt{...}` (`/s\$/`).
- **Never emit raw Markdown backticks (`` ` ``) or raw Unicode math/arrows (`→`, `←`, `≥`, `≤`, `≠`, `×`) in `.tex`:** Raw `→` renders as `¿` in `pdflatex`! Always use `\texttt{...}` and `$\rightarrow$`, `$\ge$`, `$\le$`. Enforced automatically by `check_depth.py`.
- **Escape `&` inside `\subsubsection*{...}`, `\caption{...}`, and `tabular` text cells:** Unescaped `&` in headings causes `! Misplaced alignment tab character &`. Enforced by `check_depth.py`.
- **Title/Author line width & Page 1 layout:** Keep `\author{\small ...}` split across lines so `\maketitle` doesn't overflow (`88pt` overfull), and put `\newpage` before `\input{../sections/m{M}_index.tex}` so the Master Index starts cleanly at the top of page 2.
- **Never put `\$` inside `\textbf{...}`:** Even with `lmodern`, keep `\$` outside `\textbf{...}` in prose and headings.
- **Store logs in `bda/scratch/`, never `/tmp` or root `/`:** Root `/` only has ~`1.2 GB` free.

## 4. Dual-Source Truth Hierarchy & Anti-Bundling Granularity
- **One Distinct 10M PYQ Topic Per File:** Never bundle two separate 10M PYQ topics (e.g., Replication/Sharding + Import/Export in `M3 Q08`, Pig ETL + Pig Anatomy in `M4`, or Spark Features + 5-Layer Spark Stack `9a`/`9b` in `M5`) into a single `.tex` file. Give each distinct 10M PYQ its own dedicated 2–2.5 page `.tex` section (~11–13 questions for M4, ~10–12 for M5).
- `existing-notes/M{M} - BDA.pdf` has helpful VTU mnemonics (`K-D-C-G`, `D-P-P`, `F-S`), but also contains leaked bullets from unrelated questions (`S-A-H-S-N` inside M1 Q16, broken SQL `SELECT  FROM`, `ensure Index`, out-of-syllabus `M5 Q16` Social Network Analysis). Always verify every fact, syntax, and diagram against `textbook_truth` (`tb1.pdf`/`tb2.pdf`).
