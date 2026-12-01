import json, re, time, io, subprocess, tempfile
import pdfplumber, pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image, ImageFilter, ImageEnhance
from rapidocr_onnxruntime import RapidOCR
G = json.load(open("ground.json"))
def cer(ref, hyp):                              # character error rate via Levenshtein distance
    ref, hyp = " ".join(ref.split()), " ".join(hyp.split())
    prev = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        cur = [i]
        for j, b in enumerate(hyp, 1):
            cur.append(min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (a != b)))
        prev = cur
    return prev[-1] / max(1, len(ref))
def fields(text):
    t = " ".join(text.split())
    got = {"policy": re.search(r"SM-\d{6}", t), "diagnosis_code": re.search(r"\b[A-TV-Z]\d{2}\.\d\b", t),
           "total": re.search(r"TOTAL\s*([\d,]+\.\d{2})", t, re.I)}
    got = {k: (m.group(1) if k == "total" and m else (m.group(0) if m else None)) for k, m in got.items()}
    amounts = [a for _, a in G["items"]]
    got["item_amounts_found"] = sum(a in t for a in amounts)
    return got
def score(name, text, secs):
    f = fields(text)
    ok = sum(f[k] == G[k] for k in ("policy", "diagnosis_code", "total"))
    print(f"{name:34s} CER={cer(REF, text):.3f}  key fields {ok}/3  line amounts {f['item_amounts_found']}/5  {secs*1000:.0f} ms")

with pdfplumber.open("bill.pdf") as pdf:
    t = time.time(); REF = pdf.pages[0].extract_text(); tables = pdf.pages[0].extract_tables(); dt = time.time() - t
print("pdfplumber table rows:", len(tables[0]) if tables else 0, "| first row:", tables[0][0] if tables else None, "| last row:", tables[0][-1] if tables else None)
score("digital: pdfplumber text (reference)", REF, dt)
t = time.time(); txt = PdfReader("bill.pdf").pages[0].extract_text(); score("digital: pypdf text", txt, time.time() - t)

page = pdfium.PdfDocument("bill.pdf")[0]
ocr = RapidOCR()
def tesseract(img):
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        img.save(f.name); return subprocess.run(["tesseract", f.name, "-", "-l", "eng"], capture_output=True, text=True).stdout
def rapid(img):
    import numpy as np; res, _ = ocr(np.array(img)); return " ".join(r[1] for r in (res or []))
def phone_photo(img):                          # simulate a phone photo: slight rotation, blur, low contrast, JPEG
    img = img.convert("L").rotate(2.5, expand=True, fillcolor=255).filter(ImageFilter.GaussianBlur(1.2))
    img = ImageEnhance.Contrast(img).enhance(0.6)
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=35); return Image.open(buf).convert("RGB")
for label, scale, degrade in [("scan 200 dpi", 200/72, False), ("scan 100 dpi", 100/72, False), ("phone-like photo (150 dpi)", 150/72, True)]:
    img = page.render(scale=scale).to_pil()
    if degrade: img = phone_photo(img)
    for eng, fn in [("tesseract", tesseract), ("rapidocr", rapid)]:
        t = time.time(); out = fn(img); score(f"{label}: {eng}", out, time.time() - t)
