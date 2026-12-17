# LaTeX, Listings, and Diagram Quality Reference

## 1. Preventing Missing Code Glyphs in `listings` & `\texttt{}`
Older OT1 TeX setups (`cmtt`) drop or mangle `=`, `_`, `[`, `]`, `:`, and quotes (`'`, `"`) in PDF output and text extraction, and raise missing PK font errors (`tctt1095`) on `\$` inside typewriter fonts.
- **Always load in preamble:**
  ```latex
  \usepackage[T1]{fontenc}
  \usepackage{lmodern}
  \usepackage{upquote}
  ```
- **Always configure `\lstset` with:**
  ```latex
  \lstset{
    basicstyle=\ttfamily\small,
    columns=fullflexible,
    keepspaces=true,
    upquote=true,
    showstringspaces=false,
    breaklines=true
  }
  ```
- **Escaping rules outside `lstlisting` (including inside `\texttt{}` and `tabular`):**
  - Double-dash CLI flags: write `-{}-db`, `-{}-headerline` so LaTeX never collapses `--` into an en-dash.
  - Regex carets: write `\textasciicircum` inside `\texttt{/\textasciicircum B/}`.
  - Literal dollar signs: escape `\$` inside prose and `\texttt{\$gt}`, never inside `\textbf{...}`.
  - Headings & table cells: escape `&` as `\&` in prose/headings/text cells while leaving column separators untouched.
  - Never emit raw Markdown backticks `` ` `` or raw Unicode math/arrows (`→`, `←`, `≥`, `≤`).

## 2. Diagram Cropping & Clean Replacements
- **Scanned PDFs (`page.search_for()` returns empty):** Anchor captions using `RapidOCR` bounding boxes at `200 DPI`, matching strict line-start captions (`^\s*fig(?:ure)?\.?\s*X\.Y\b`) rather than prose mentions ("As seen in Fig. X.Y...").
- **Gutter & Running Header Safety:** Strip the top `9.5%` running header band, mask outer `7%` borders, threshold `gray < 200`, clamp bottom crop `16px` above caption `y0` (`include_caption=False`) to prevent double captions, and use `gap_stop_px=42` so multi-row architectures are not chopped in half.
- **Corrupted or Blurry Scans:** Never embed noisy or corrupted raster text. Regenerate flowcharts/stacks via `dot -Tpng -Gdpi=300` (Graphviz) and analytical plots (hyperplanes, matrices, curves) via `matplotlib`.
- **Contact-Sheet QA:** Always generate `assets/M{M}_contact_sheet.png` and inspect it visually before compiling `.tex`.

## 3. Revision Cram Sheet Layout
- Use `9pt` landscape A4 with `\begin{multicols}{3}` across strictly **2 pages** (double-sided print).
- Set `before upper=\raggedright` on `tcolorbox` definitions so dense code snippets never trigger stretched `Underfull \hbox` lines.
