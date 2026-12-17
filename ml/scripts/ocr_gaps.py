import json, os, time, pymupdf
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()

TARGETS = {
    "TB_M1.pdf": [20, 21, 22, 24, 36, 37, 38, 39],
    "TB_M2.pdf": [4, 5, 12, 13, 14, 15, 16, 20, 21, 32, 42, 43, 44],
    "TB_M4.pdf": [12, 25, 28, 29],
    "TB_M5.pdf": [13, 14, 26, 28, 30, 31, 32, 33],
}

os.makedirs("scratch/ocr", exist_ok=True)
all_out = {}
for pdf_name, pages in TARGETS.items():
    doc = pymupdf.open(os.path.join("textbook", pdf_name))
    all_out[pdf_name] = {}
    for p in pages:
        t0 = time.time()
        pix = doc[p - 1].get_pixmap(dpi=110)
        res, _ = ocr(pix.tobytes("png"))
        lines = [item[1] for item in (res or [])]
        all_out[pdf_name][p] = "\n".join(lines)
        print(f"{pdf_name} p.{p}: {len(lines)} lines ({time.time()-t0:.1f}s)", flush=True)

with open("scratch/ocr/tb_gaps_ocr.json", "w") as f:
    json.dump(all_out, f, indent=2)
print("Saved scratch/ocr/tb_gaps_ocr.json")
