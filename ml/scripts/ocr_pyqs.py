import os
import json
import time
import pymupdf
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()

def ocr_pdf_pages(pdf_path, page_indices=None, dpi=130):
    doc = pymupdf.open(pdf_path)
    if page_indices is None:
        page_indices = list(range(len(doc)))
    results = {}
    for idx in page_indices:
        t0 = time.time()
        pix = doc[idx].get_pixmap(dpi=dpi)
        res, _ = ocr(pix.tobytes("png"))
        lines = [item[1] for item in (res or [])]
        results[idx + 1] = "\n".join(lines)
        print(f"  {os.path.basename(pdf_path)} p.{idx+1}/{len(doc)}: {len(lines)} lines ({time.time()-t0:.1f}s)", flush=True)
    return results

if __name__ == "__main__":
    os.makedirs("scratch/ocr", exist_ok=True)
    pyq_files = [
        "pyqs/ml1.pdf",
        "pyqs/ml2.pdf",
        "pyqs/Dec.2025- Jan.2026 - BCS602.pdf",
        "pyqs/June-July.2025 - BCS602 Make-Up Exam.pdf",
        "pyqs/June-July.2025 - BCS602.pdf",
    ]
    out = {}
    for p in pyq_files:
        print("OCR:", p, flush=True)
        out[os.path.basename(p)] = ocr_pdf_pages(p, dpi=140)
    with open("scratch/ocr/pyqs_ocr.json", "w") as f:
        json.dump(out, f, indent=2)
    print("Saved scratch/ocr/pyqs_ocr.json")
