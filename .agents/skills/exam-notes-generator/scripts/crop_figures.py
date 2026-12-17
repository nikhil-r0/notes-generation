"""
Portable caption-anchored, gutter-safe diagram cropper, Graphviz renderer, and contact-sheet QA generator.
Works with both text-layer PDFs (PyMuPDF search_for) and scanned PDFs (RapidOCR).
"""

import argparse
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

_OCR = None


def get_ocr():
    global _OCR
    if _OCR is None:
        _OCR = RapidOCR()
    return _OCR


def render_page_pil(pdf_path: Path, page_1based: int, dpi: int = 200) -> Image.Image:
    doc = pymupdf.open(str(pdf_path))
    pix = doc[page_1based - 1].get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def find_caption_and_lines_text(page: pymupdf.Page, caption_query: str, dpi: int):
    scale = dpi / 72.0
    m = re.search(r"(\d+\.\d+)", caption_query)
    num_pat = re.escape(m.group(1)) if m else re.escape(caption_query)
    start_re = re.compile(rf"^\s*fig(?:ure)?\.?\s*{num_pat}\b", re.IGNORECASE)

    lines, cap_box = [], None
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
            r = hits[-1]
            cap_box = (r.x0 * scale, r.y0 * scale, r.x1 * scale, r.y1 * scale)
    return cap_box, lines


def find_caption_and_lines_ocr(img: Image.Image, caption_query: str):
    res, _ = get_ocr()(np.array(img))
    m = re.search(r"(\d+\.\d+)", caption_query)
    num_pat = re.escape(m.group(1)).replace(r"\.", r"[\.\s]*") if m else re.escape(caption_query)
    strict_re = re.compile(rf"^\s*fig(?:ure)?\.?\s*{num_pat}\b", re.IGNORECASE)
    loose_re = re.compile(rf"(?:fig(?:ure)?\.?\s*){num_pat}", re.IGNORECASE)

    lines = []
    for item in (res or []):
        poly, txt, _conf = item
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        lines.append((min(xs), min(ys), max(xs), max(ys), txt))

    cap_box = None
    strict_matches = [(x0, y0, x1, y1, txt) for x0, y0, x1, y1, txt in lines if strict_re.match(txt)]
    short_strict = [x for x in strict_matches if len(x[4].strip()) <= 68]
    if short_strict:
        cap_box = short_strict[-1][:4]
    elif strict_matches:
        cap_box = strict_matches[-1][:4]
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
    """Mask outer gutter margins, strip top running header band, and snap tightly above caption."""
    arr = np.array(img.convert("L"))
    h, w = arr.shape
    x_min, x_max = int(w * margin_frac), int(w * (1.0 - margin_frac))
    y_min, y_max = int(h * max(margin_frac, 0.095)), int(h * (1.0 - margin_frac))

    row_dark = (arr[:, x_min:x_max] < ink_thresh).sum(axis=1)
    row_has_ink = row_dark >= max(5, int(0.004 * (x_max - x_min)))

    cap_y0, cap_y1 = int(cap_box[1]), int(cap_box[3])
    start_y = max(y_min, cap_y0 - 16)

    y = start_y
    while y > y_min and not row_has_ink[y] and (start_y - y) < 80:
        y -= 1

    if y <= y_min:
        top_y = max(y_min, cap_y0 - int(0.32 * h))
        bot_y = min(y_max, cap_y1 + pad_px) if include_caption else start_y
    else:
        bot_y = min(y_max, cap_y1 + 6) if include_caption else min(start_y, y + 2)
        prev_text_y1 = y_min
        for _lx0, _ly0, _lx1, ly1, ltxt in lines:
            st = ltxt.strip()
            if ly1 < cap_y0 - 110 and (len(st) >= 50 or (len(st) >= 28 and st.endswith((".", ":", "?")))):
                prev_text_y1 = max(prev_text_y1, int(ly1) + 4)

        consec_blank, last_ink_y, cur = 0, y, y
        while cur > max(y_min, prev_text_y1):
            if row_has_ink[cur]:
                last_ink_y, consec_blank = cur, 0
            else:
                consec_blank += 1
                if consec_blank >= gap_stop_px and (bot_y - last_ink_y) >= 60:
                    break
            cur -= 1
        top_y = max(y_min, last_ink_y - pad_px)

    col_dark = (arr[top_y:bot_y, x_min:x_max] < ink_thresh).sum(axis=0)
    col_has_ink = np.where(col_dark >= 3)[0]
    if len(col_has_ink) > 0:
        crop_x0 = max(0, x_min + int(col_has_ink[0]) - pad_px)
        crop_x1 = min(w, x_min + int(col_has_ink[-1]) + pad_px)
    else:
        crop_x0, crop_x1 = x_min, x_max

    crop_y1 = min(h, bot_y + 4) if include_caption else min(start_y, bot_y + 4)
    return img.crop((crop_x0, max(0, top_y), crop_x1, crop_y1))


def crop_figure(pdf_path: Path, page_1based: int, caption_query: str, out_path: Path, dpi: int = 200, include_caption: bool = False):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_1based - 1]
    img = render_page_pil(pdf_path, page_1based, dpi=dpi)
    if len(page.get_text().strip()) > 30:
        cap_box, lines = find_caption_and_lines_text(page, caption_query, dpi=dpi)
    else:
        cap_box, lines = find_caption_and_lines_ocr(img, caption_query)
    if cap_box is None:
        raise RuntimeError(f"Caption '{caption_query}' not found on {pdf_path.name} p.{page_1based}")
    cropped = snap_figure_above_caption(img, cap_box, lines, include_caption=include_caption)
    cropped.save(out_path)
    print(f"Cropped {out_path.name} ({cropped.width}x{cropped.height})")


def render_graphviz(dot_source: str, out_path: Path, dpi: int = 300):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(["dot", "-Tpng", f"-Gdpi={dpi}", "-o", str(out_path)], input=dot_source.encode("utf-8"), capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode())


def generate_contact_sheet(paths: list[Path], out_path: Path, cols: int = 3):
    paths = [p for p in paths if p.exists()]
    if not paths:
        raise RuntimeError("No images provided for contact sheet")
    cell_w, cell_h, pad, lbl_h = 520, 380, 18, 34
    rows = math.ceil(len(paths) / cols)
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * (cell_h + lbl_h) + (rows + 1) * pad), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        x0, y0 = pad + c * (cell_w + pad), pad + r * (cell_h + lbl_h + pad)
        im = Image.open(p).convert("RGB")
        orig = f"{im.width}x{im.height}"
        im.thumbnail((cell_w - 8, cell_h - 8), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0 + (cell_w - im.width) // 2, y0 + (cell_h - im.height) // 2))
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], outline="#dc2626", width=3)
        draw.text((x0 + 4, y0 + cell_h + 6), f"{p.name} ({orig})", fill="#111827", font=font)
    sheet.save(out_path)
    print(f"Saved contact sheet: {out_path}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Caption-anchored diagram cropper & contact-sheet builder.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("crop")
    c.add_argument("--pdf", type=Path, required=True)
    c.add_argument("--page", type=int, required=True, help="1-based PDF page number")
    c.add_argument("--caption", type=str, required=True)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--dpi", type=int, default=200)
    s = sub.add_parser("sheet")
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("images", type=Path, nargs="+")
    args = p.parse_args()
    if args.cmd == "crop":
        crop_figure(args.pdf, args.page, args.caption, args.out, dpi=args.dpi)
    else:
        generate_contact_sheet(args.images, args.out)
