import re, io
exec(open("extract.py").read().split("for label, scale, degrade")[0])
img200 = page.render(scale=200/72).to_pil()
t200 = " ".join(tesseract(img200).split()); print("200dpi tesseract head:", t200[:230], "\n")
ph = phone_photo(page.render(scale=150/72).to_pil())
tp = " ".join(tesseract(ph).split()); rp = " ".join(rapid(ph).split())
for lab, t in [("phone tesseract", tp), ("phone rapidocr", rp)]:
    for pat in [r"SM.{0,3}1.{0,8}", r"K3.{0,4}", r"TOTAL.{0,15}", r"Patient.{0,25}"]:
        m = re.search(pat, t, re.I); print(f"{lab:16s} {pat:14s} ->", m.group(0) if m else None)
