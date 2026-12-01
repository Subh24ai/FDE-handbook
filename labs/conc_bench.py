import asyncio, time, httpx, statistics
URL = "http://localhost:18080/v1/chat/completions"
BODY = {"messages": [{"role": "user", "content": "Explain in about 100 words why insurers have waiting periods."}],
        "max_tokens": 128, "temperature": 0}
async def one(c):
    t = time.perf_counter(); r = await c.post(URL, json=BODY, timeout=300); r.raise_for_status()
    return time.perf_counter() - t, r.json()["usage"]["completion_tokens"]
async def run(n):
    async with httpx.AsyncClient() as c:
        t = time.perf_counter(); res = await asyncio.gather(*[one(c) for _ in range(n)]); wall = time.perf_counter() - t
    lat = [r[0] for r in res]; toks = sum(r[1] for r in res)
    print(f"concurrency={n}: latency p50={statistics.median(lat):.2f}s max={max(lat):.2f}s  aggregate={toks/wall:.0f} tok/s  wall={wall:.2f}s")
async def main():
    await run(1)  # warm-up
    for n in (1, 2, 4, 8): await run(n)
asyncio.run(main())
