import json, os, time, pymupdf
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()

def ocr_pages(pdf_path, pages_1based, dpi=110):
    doc = pymupdf.open(pdf_path)
    out = {}
    for p in pages_1based:
        if p < 1 or p > len(doc):
            continue
        t0 = time.time()
        pix = doc[p - 1].get_pixmap(dpi=dpi)
        res, _ = ocr(pix.tobytes("png"))
        lines = [item[1] for item in (res or [])]
        out[p] = "\n".join(lines)
        print(f"{os.path.basename(pdf_path)} p.{p}: {len(lines)} lines ({time.time()-t0:.1f}s)", flush=True)
    return out

if __name__ == "__main__":
    os.makedirs("scratch/ocr", exist_ok=True)
    # Key TB_M3 pages: Ch4 numericals/theory (1-10), Ch5 formulas/examples (13-21, 23-26), Ch6 algorithms & examples (29-31, 35-44, 48-52, 60-64)
    m3_pages = [1,2,3,4,5,6,7,8,9,10, 13,14,15,16,17,18,19,20,21,23,24,25,26, 29,30,31,35,36,37,38,39,40,41,42,43,44, 48,49,50,51,52,56,60,61,62,63,64]
    res = ocr_pages("textbook/TB_M3.pdf", m3_pages, dpi=110)
    with open("scratch/ocr/tb_m3_ocr.json", "w") as f:
        json.dump(res, f, indent=2)
    print("Done TB_M3 selected OCR:", len(res), "pages")
