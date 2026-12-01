import asyncio, threading, time, json, uuid, random, numpy as np, httpx, uvicorn
from fastapi import FastAPI, Request, Response
# ---------- (a) gateway overhead ----------
up = FastAPI()
@up.post("/v1/chat")
async def chat(req: Request):
    body = await req.json(); return {"text": "ok", "usage": {"input_tokens": 100, "output_tokens": 20}}
gw = FastAPI(); KEYS = {"team-claims": {"tpm": 10**9}}; LOG = []; BUCKET = {}
client = None
@gw.post("/v1/chat")
async def proxy(req: Request):
    global client
    key = req.headers.get("x-api-key")
    if key not in KEYS: return Response(status_code=401)
    now = time.monotonic(); b = BUCKET.setdefault(key, [KEYS[key]["tpm"], now])
    b[0] = min(KEYS[key]["tpm"], b[0] + (now - b[1]) * KEYS[key]["tpm"] / 60); b[1] = now
    if b[0] < 120: return Response(status_code=429)
    body = await req.json(); tid = uuid.uuid4().hex
    if client is None: client = httpx.AsyncClient(limits=httpx.Limits(max_connections=200))
    r = await client.post("http://127.0.0.1:8202/v1/chat", json=body, headers={"traceparent": f"00-{tid}-{tid[:16]}-01"})
    out = r.json(); b[0] -= out["usage"]["input_tokens"] + out["usage"]["output_tokens"]
    LOG.append(json.dumps({"trace": tid, "key": key, "tokens": out["usage"], "status": r.status_code}))
    return out
for app, port in [(up, 8202), (gw, 8201)]:
    threading.Thread(target=uvicorn.Server(uvicorn.Config(app, port=port, log_level="error")).run, daemon=True).start()
time.sleep(2)
async def bench(url, n, conc):
    lat = []
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=conc)) as c:
        sem = asyncio.Semaphore(conc)
        async def one():
            async with sem:
                t = time.perf_counter(); r = await c.post(url, json={"messages": [{"role": "user", "content": "hi"}]}, headers={"x-api-key": "team-claims"}); lat.append(time.perf_counter() - t); assert r.status_code == 200
        t0 = time.perf_counter(); await asyncio.gather(*[one() for _ in range(n)]); el = time.perf_counter() - t0
    return np.percentile(lat, 50) * 1000, np.percentile(lat, 95) * 1000, n / el
async def main():
    await bench("http://127.0.0.1:8202/v1/chat", 200, 1); await bench("http://127.0.0.1:8201/v1/chat", 200, 1)   # warm-up
    for conc in [1, 50]:
        d = await bench("http://127.0.0.1:8202/v1/chat", 2000, conc); g = await bench("http://127.0.0.1:8201/v1/chat", 2000, conc)
        print(f"concurrency {conc:2d}: direct p50 {d[0]:.2f} ms p95 {d[1]:.2f} ms ({d[2]:.0f} req/s) | via gateway p50 {g[0]:.2f} ms p95 {g[1]:.2f} ms ({g[2]:.0f} req/s) | added p50 {g[0]-d[0]:.2f} ms")
asyncio.run(main())
print(f"gateway log lines written: {len(LOG)}")
# ---------- (b) page throughput ----------
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import pypdf, pypdfium2 as pdfium
random.seed(0); c = canvas.Canvas("bulk.pdf", pagesize=A4)
for p in range(300):
    y = 800; c.setFont("Helvetica-Bold", 13); c.drawString(50, y, f"CITY CARE HOSPITAL - FINAL BILL  (page {p+1})"); c.setFont("Helvetica", 10)
    for i in range(45):
        y -= 16; c.drawString(50, y, f"Item {i+1:02d}  {random.choice(['Room rent','Medicines','Diagnostics','Consumables','Doctor fees'])}  qty {random.randint(1,9)}  amount {random.randint(100,20000):>7}")
    c.showPage()
c.save()
t = time.perf_counter(); r = pypdf.PdfReader("bulk.pdf"); txt = [pg.extract_text() for pg in r.pages]; el = time.perf_counter() - t
print(f"\npypdf text extraction: {len(txt)/el:.0f} pages/s (300 born-digital pages, 1 core)")
t = time.perf_counter(); doc = pdfium.PdfDocument("bulk.pdf"); txt2 = [doc[i].get_textpage().get_text_range() for i in range(len(doc))]; el = time.perf_counter() - t
print(f"pdfium text extraction: {len(txt2)/el:.0f} pages/s")
try:
    from rapidocr_onnxruntime import RapidOCR
except ImportError:
    from rapidocr import RapidOCR
ocr = RapidOCR(); imgs = [np.array(doc[i].render(scale=200/72).to_pil()) for i in range(10)]
ocr(imgs[0]); t = time.perf_counter()
for im in imgs: ocr(im)
el = time.perf_counter() - t; print(f"OCR (RapidOCR, 200 dpi render): {10/el:.2f} pages/s ({el/10:.2f} s/page)")
