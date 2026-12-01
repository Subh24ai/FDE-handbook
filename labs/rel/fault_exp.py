import asyncio, random, threading, time, math, numpy as np, httpx, uvicorn
from fastapi import FastAPI, Response
from scipy.optimize import brentq
random.seed(0); np.random.seed(0)
def lognorm_params(mean, p95):   # fit lognormal to measured mean and p95 (Chapter 31)
    s = brentq(lambda s: math.exp(math.log(mean) - s*s/2 + 1.645*s) - p95, 0.01, 1.6); return math.log(mean) - s*s/2, s
STATE = {"primary": {"cap": 40, "inflight": 0, "hang": 0.0, "down": False}, "fallback": {"cap": 40, "inflight": 0, "hang": 0.0, "down": False}}
PARAMS = {"primary": lognorm_params(0.965, 1.641), "fallback": lognorm_params(0.388, 0.611)}
def make(name):
    app = FastAPI()
    @app.post("/generate")
    async def gen():
        st = STATE[name]
        if st["down"]: await asyncio.sleep(0.02); return Response(status_code=503)
        if st["inflight"] >= st["cap"]: await asyncio.sleep(0.05); return Response(status_code=529)
        st["inflight"] += 1
        try:
            mu, s = PARAMS[name]; d = random.lognormvariate(mu, s)
            if random.random() < st["hang"]: d = 30.0
            await asyncio.sleep(d); return {"text": "ok", "model": name}
        finally: st["inflight"] -= 1
    return app
for name, port in [("primary", 8101), ("fallback", 8102)]:
    cfg = uvicorn.Config(make(name), port=port, log_level="error"); srv = uvicorn.Server(cfg)
    threading.Thread(target=srv.run, daemon=True).start()
time.sleep(2)
URL = {"primary": "http://127.0.0.1:8101/generate", "fallback": "http://127.0.0.1:8102/generate"}
class Breaker:
    def __init__(s, n=5, cool=5.0): s.n, s.cool, s.fails, s.opened = n, cool, 0, None
    def allow(s):
        if s.opened is None: return True
        if time.monotonic() - s.opened >= s.cool: return True    # half-open: let a trial through
        return False
    def ok(s): s.fails, s.opened = 0, None
    def fail(s):
        s.fails += 1
        if s.fails >= s.n: s.opened = time.monotonic()
async def attempt(cl, which, timeout, counts):
    counts[which] += 1
    try:
        r = await cl.post(URL[which], timeout=timeout); return r.status_code == 200
    except httpx.TimeoutException: return False
    except httpx.HTTPError: return False
async def handle(cl, policy, counts, br):
    t0 = time.monotonic()
    if policy == "naive":
        ok = await attempt(cl, "primary", 60, counts); return ok, time.monotonic() - t0, "primary"
    deadline = t0 + 10.0
    if policy == "breaker" and not br.allow():
        ok = await attempt(cl, "fallback", 3, counts); return ok, time.monotonic() - t0, "fallback"
    for i in range(3):
        left = deadline - time.monotonic()
        if left <= 0.5: break
        ok = await attempt(cl, "primary", min(5.0, left), counts)
        if ok:
            if policy == "breaker": br.ok()
            return True, time.monotonic() - t0, "primary"
        if policy == "breaker":
            br.fail()
            if not br.allow(): break
        if i < 2: await asyncio.sleep(random.uniform(0, min(2.0, 0.2 * 2 ** i)))   # capped exponential backoff, full jitter
    if policy in ("fallback", "breaker"):
        ok = await attempt(cl, "fallback", 3, counts); return ok, time.monotonic() - t0, "fallback"
    return False, time.monotonic() - t0, "primary"
async def scenario(name, policy, rate=20, dur=20):
    STATE["primary"].update(cap=40, hang=0.0, down=False)
    if name == "overload": STATE["primary"]["cap"] = 12
    if name == "brownout": STATE["primary"]["hang"] = 0.2
    counts = {"primary": 0, "fallback": 0}; br = Breaker(); res = []
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=500)) as cl:
        tasks = []; t0 = time.monotonic(); t = 0.0
        async def outage_ctl():
            if name != "outage": return
            await asyncio.sleep(5); STATE["primary"]["down"] = True; await asyncio.sleep(10); STATE["primary"]["down"] = False
        ctl = asyncio.create_task(outage_ctl())
        while t < dur:
            t += random.expovariate(rate); await asyncio.sleep(max(0, t0 + t - time.monotonic()))
            tasks.append(asyncio.create_task(handle(cl, policy, counts, br)))
        res = await asyncio.gather(*tasks); await ctl
    n = len(res); ok = [r for r in res if r[0]]; lat = [r[1] for r in res]
    fb = sum(1 for r in ok if r[2] == "fallback")
    print(f"{name:9s} {policy:9s} | success {len(ok)/n:.3f} | p50 {np.percentile(lat,50):.2f}s p95 {np.percentile(lat,95):.2f}s p99 {np.percentile(lat,99):.2f}s | "
          f"primary calls/request {counts['primary']/n:.2f} | served by fallback {fb/n:.2f} | n={n}", flush=True)
async def main():
    for sc in ["normal", "overload", "brownout", "outage"]:
        for pol in ["naive", "retry", "fallback", "breaker"]:
            await scenario(sc, pol)
asyncio.run(main())
