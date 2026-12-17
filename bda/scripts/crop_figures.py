"""
Caption-anchored, gutter-safe ink-snapping diagram cropper + Graphviz/contact-sheet QA
for VTU BDA (BCS714D).

Supports:
  - Text-layer PDFs (tb2.pdf): native page.search_for() caption anchoring
  - Scanned PDFs (tb1.pdf): RapidOCR bounding-box caption anchoring at 200 DPI
  - Gutter-safe ink snapping: masks outer 7% margins, gray < 200 + row-density threshold,
    stops upward expansion at >= 25px whitespace gap or previous OCR/text line, +15px pad.
  - Contact sheet QA: assets/M{M}_contact_sheet.png with red borders and filenames.
"""

import math
import os
import re
import subprocess
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
TB_DIR = BASE_DIR / "textbook"

_OCR = None


def get_ocr():
    global _OCR
    if _OCR is None:
        _OCR = RapidOCR()
    return _OCR


def render_page_pil(pdf_path: Path, page_1based: int, dpi: int = 200) -> Image.Image:
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_1based - 1]
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def find_caption_and_lines_text(page: pymupdf.Page, caption_query: str, dpi: int):
    scale = dpi / 72.0
    m = re.search(r"(\d+\.\d+)", caption_query)
    num_pat = re.escape(m.group(1)) if m else re.escape(caption_query)
    start_re = re.compile(rf"^\s*fig(?:ure)?\.?\s*{num_pat}\b", re.IGNORECASE)

    lines = []
    cap_box = None
    for block in page.get_text("blocks"):
        bx0, by0, bx1, by1, txt, *_ = block
        s = txt.strip()
        if s:
            box = (bx0 * scale, by0 * scale, bx1 * scale, by1 * scale)
            lines.append((*box, s))
            if cap_box is None and start_re.match(s):
                cap_box = box

    if cap_box is None:
        hits = page.search_for(caption_query)
        if not hits:
            alt = caption_query.replace("Figure", "Fig.") if "Figure" in caption_query else caption_query.replace("Fig.", "Figure")
            hits = page.search_for(alt)
        if hits:
            cap_rect = hits[-1]
            cap_box = (cap_rect.x0 * scale, cap_rect.y0 * scale, cap_rect.x1 * scale, cap_rect.y1 * scale)
    return cap_box, lines


def find_caption_and_lines_ocr(img: Image.Image, caption_query: str):
    ocr = get_ocr()
    res, _ = ocr(np.array(img))
    lines = []
    m = re.search(r"(\d+\.\d+)", caption_query)
    num_pat = re.escape(m.group(1)).replace(r"\.", r"[\.\s]*") if m else re.escape(caption_query)
    strict_re = re.compile(rf"^\s*fig(?:ure)?\.?\s*{num_pat}\b", re.IGNORECASE)
    loose_re = re.compile(rf"(?:fig(?:ure)?\.?\s*){num_pat}", re.IGNORECASE)

    for item in (res or []):
        poly, txt, _conf = item
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        box = (min(xs), min(ys), max(xs), max(ys))
        lines.append((*box, txt))

    cap_box = None
    # Pass 1: Strict caption line starting with "Figure X.Y" / "Fig. X.Y"
    # Prefer the LAST short strict match so prose lines like "Figure 5.19 describes..." are skipped.
    strict_matches = [(x0, y0, x1, y1, txt) for x0, y0, x1, y1, txt in lines if strict_re.match(txt)]
    short_strict = [m_item for m_item in strict_matches if len(m_item[4].strip()) <= 68]
    if short_strict:
        cap_box = short_strict[-1][:4]
    elif strict_matches:
        cap_box = strict_matches[-1][:4]
    # Pass 2: Loose match (take last occurrence, since captions usually appear below figures after prose mentions)
    if cap_box is None:
        for x0, y0, x1, y1, txt in reversed(lines):
            if loose_re.search(txt):
                cap_box = (x0, y0, x1, y1)
                break
    return cap_box, lines


def snap_figure_above_caption(
    img: Image.Image,
    cap_box: tuple[float, float, float, float],
    lines: list[tuple[float, float, float, float, str]],
    ink_thresh: int = 200,
    margin_frac: float = 0.07,
    gap_stop_px: int = 42,
    pad_px: int = 15,
    include_caption: bool = False,
) -> Image.Image:
    """
    Gutter-safe ink snapping above a caption anchor:
    - Masks outer 7% margins on all 4 sides to ignore scanner shadows & edge stamps.
    - Thresholds gray < 200 with minimum row dark-pixel density (>= 5 px/row).
    - Scans upward from above the caption and stops at the first >= 42px whitespace gap
      above captured figure ink (or an OCR/text paragraph block above the figure).
    """
    arr = np.array(img.convert("L"))
    h, w = arr.shape

    x_min = int(w * margin_frac)
    x_max = int(w * (1.0 - margin_frac))
    # Strip top 9.5% to exclude scanned running headers ("28 • Big Data and Analytics")
    y_min = int(h * max(margin_frac, 0.095))
    y_max = int(h * (1.0 - margin_frac))

    # Row-wise ink count within the safe horizontal band
    safe = arr[:, x_min:x_max]
    row_dark = (safe < ink_thresh).sum(axis=1)
    row_has_ink = row_dark >= max(5, int(0.004 * (x_max - x_min)))

    cap_y0 = int(cap_box[1])
    cap_y1 = int(cap_box[3])

    # Start scanning upward cleanly above the caption (16px clearance avoids caption slivers)
    start_y = max(y_min, cap_y0 - 16)

    # Skip any tiny gap between caption and bottom of diagram
    y = start_y
    while y > y_min and not row_has_ink[y] and (start_y - y) < 80:
        y -= 1

    if y <= y_min:
        top_y = max(y_min, cap_y0 - int(0.32 * h))
        bot_y = min(y_max, cap_y1 + pad_px) if include_caption else start_y
    else:
        bot_y = min(y_max, cap_y1 + 6) if include_caption else min(start_y, y + 2)

        # Find nearest prose paragraph line above the diagram (skip short diagram box labels)
        prev_text_y1 = y_min
        for lx0, ly0, lx1, ly1, ltxt in lines:
            st = ltxt.strip()
            if ly1 < cap_y0 - 110 and (len(st) >= 50 or (len(st) >= 28 and st.endswith((".", ":", "?")))):
                prev_text_y1 = max(prev_text_y1, int(ly1) + 4)

        # Walk upward until we hit >= gap_stop_px consecutive blank rows (after collecting >= 60px ink)
        consec_blank = 0
        last_ink_y = y
        cur = y
        while cur > max(y_min, prev_text_y1):
            if row_has_ink[cur]:
                last_ink_y = cur
                consec_blank = 0
            else:
                consec_blank += 1
                if consec_blank >= gap_stop_px and (bot_y - last_ink_y) >= 60:
                    break
            cur -= 1
        top_y = max(y_min, last_ink_y - pad_px)

    band = arr[top_y:bot_y, x_min:x_max]
    col_dark = (band < ink_thresh).sum(axis=0)
    col_has_ink = np.where(col_dark >= 3)[0]
    if len(col_has_ink) > 0:
        crop_x0 = max(0, x_min + int(col_has_ink[0]) - pad_px)
        crop_x1 = min(w, x_min + int(col_has_ink[-1]) + pad_px)
    else:
        crop_x0, crop_x1 = x_min, x_max

    crop_y0 = max(0, top_y)
    crop_y1 = min(h, bot_y + 4) if include_caption else min(start_y, bot_y + 4)
    return img.crop((crop_x0, crop_y0, crop_x1, crop_y1))


def crop_figure_by_caption(
    pdf_name: str,
    page_1based: int,
    caption_query: str,
    out_name: str,
    dpi: int = 200,
    include_caption: bool = False,
) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = TB_DIR / pdf_name
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_1based - 1]
    img = render_page_pil(pdf_path, page_1based, dpi=dpi)

    if len(page.get_text().strip()) > 30:
        cap_box, lines = find_caption_and_lines_text(page, caption_query, dpi=dpi)
    else:
        cap_box, lines = find_caption_and_lines_ocr(img, caption_query)

    if cap_box is None:
        raise RuntimeError(f"Caption '{caption_query}' not found on {pdf_name} p.{page_1based}")

    cropped = snap_figure_above_caption(img, cap_box, lines, include_caption=include_caption)
    out_path = ASSETS_DIR / out_name
    cropped.save(out_path)
    print(f"Cropped {out_name} ({cropped.width}x{cropped.height}) from {pdf_name} p.{page_1based} [{caption_query}]")
    return out_path


def render_graphviz(dot_source: str, out_name: str, dpi: int = 300) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = ASSETS_DIR / out_name
    proc = subprocess.run(
        ["dot", "-Tpng", f"-Gdpi={dpi}", "-o", str(out_path)],
        input=dot_source.encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Graphviz failed for {out_name}: {proc.stderr.decode()}")
    im = Image.open(out_path)
    print(f"Graphviz {out_name} ({im.width}x{im.height}) @ {dpi} DPI")
    return out_path


def generate_contact_sheet(module_tag: str, image_names: list[str], cols: int = 3) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    paths = [ASSETS_DIR / n for n in image_names if (ASSETS_DIR / n).exists()]
    if not paths:
        raise RuntimeError(f"No images found for {module_tag} contact sheet")

    cell_w, cell_h, pad, lbl_h = 520, 380, 18, 34
    rows = math.ceil(len(paths) / cols)
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * (cell_h + lbl_h) + (rows + 1) * pad), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cell_w + pad)
        y0 = pad + r * (cell_h + lbl_h + pad)
        im = Image.open(p).convert("RGB")
        orig_sz = f"{im.width}x{im.height}"
        im.thumbnail((cell_w - 8, cell_h - 8), Image.Resampling.LANCZOS)
        # Paste centered
        px = x0 + (cell_w - im.width) // 2
        py = y0 + (cell_h - im.height) // 2
        sheet.paste(im, (px, py))
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], outline="#dc2626", width=3)
        draw.text((x0 + 4, y0 + cell_h + 6), f"{p.name} ({orig_sz})", fill="#111827", font=font)

    out_path = ASSETS_DIR / f"{module_tag}_contact_sheet.png"
    sheet.save(out_path)
    print(f"Saved QA contact sheet: {out_path} ({len(paths)} figures)")
    return out_path
