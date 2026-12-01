import asyncio, random

class TransientError(Exception): ...
class PermanentError(Exception): ...

def full_jitter(attempt: int, base: float = 0.5, cap: float = 20.0) -> float:
    """Full-jitter backoff: random wait between 0 and min(cap, base * 2**attempt)."""
    return random.uniform(0, min(cap, base * 2 ** attempt))

async def with_retries(call, *, attempts: int = 4, timeout_s: float = 30.0):
    for attempt in range(attempts):
        try:
            async with asyncio.timeout(timeout_s):
                return await call()
        except (TransientError, TimeoutError):
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(full_jitter(attempt))
        # PermanentError is not caught: retrying a bad request wastes money

async def run_all(prompts, call_llm, max_concurrency: int = 8):
    sem = asyncio.Semaphore(max_concurrency)
    async def one(p):
        async with sem:
            return await with_retries(lambda: call_llm(p))
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(one(p)) for p in prompts]
    return [t.result() for t in tasks]

# --- tiny test harness with a fake LLM ---
calls = {"n": 0}
async def fake_llm(p):
    calls["n"] += 1
    if calls["n"] % 3 == 0:
        raise TransientError("429")
    await asyncio.sleep(0.01)
    return p.upper()

async def main():
    out = await run_all([f"q{i}" for i in range(10)], fake_llm, max_concurrency=3)
    assert out == [f"Q{i}" for i in range(10)], out
    async def bad(p): raise PermanentError("400")
    try:
        await run_all(["x"], bad)
    except* PermanentError:
        print("permanent error surfaced without retry: OK")
    print("results OK, total calls:", calls["n"])
random.seed(1)
asyncio.run(main())
