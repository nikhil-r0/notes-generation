# Lazy Two-Pass Extraction & Dual-Source Truth Hierarchy

## 1. Lazy Per-Module OCR
Running CPU OCR across a 350+ page scanned textbook upfront risks timeouts and wastes resources.
1. Before extracting Module `M`, OCR **1–2 chapter boundary pages** to lock exact `pdf_page - book_page` offsets (chapters in scanned editions frequently shift offsets by `1–4` pages due to frontmatter or unnumbered sections).
2. Extract only the syllabus-mapped page range for Module `M` and cache raw per-page OCR JSON in `scratch/tb1_pages/p_{NNN}.json` so re-runs are instantaneous.
3. For critical code blocks, schemas, or numerical tables, render targeted raw PNGs (`scratch/tb1_p{NNN}.png`) and inspect visually rather than trusting OCR digits/symbols blindly.

## 2. Dual-Source Truth Hierarchy (`scratch/m{M}_topics.json`)
Combine textbook extracts and optional existing notes into one per-module JSON:
```json
{
  "id": "m2_q05",
  "title": "Anatomy of HDFS File Read and File Write Operations",
  "marks": 10,
  "pyq_tags": ["Dec-25/Jan-26 Q4a 10M", "Jun/Jul-26 Q4b 10M"],
  "syllabus_ref": "TB1 5.10.2--5.10.4",
  "figures": ["Figure 5.18", "Figure 5.19", "Figure 5.20"],
  "textbook_truth": "<authoritative textbook OCR/text extract>",
  "existing_notes_draft": "<matching section from existing-notes/>",
  "audit_fixes": ["Check all 6 read steps and 7 write steps"]
}
```
- **`textbook_truth` is the sole factual authority** for definitions, formulas, notation, algorithms, and code syntax.
- **`existing_notes_draft` is a clarity layer only**: keep plain-English intuition and exam mnemonics while discarding typos, broken queries, wrong diagrams, and out-of-syllabus material.

## 3. Anti-Bundling Rule
Keep **1 distinct 10M PYQ topic = 1 `.tex` file**. If an exam paper asks `Q8a (10M)` and `Q8b (10M)` on two distinct syllabus concepts, author two separate `.tex` files rather than cramming 20 marks into one summary section.
