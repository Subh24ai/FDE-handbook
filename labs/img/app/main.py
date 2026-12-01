import asyncio, hashlib, json, uuid
from typing import Annotated
from fastapi import FastAPI, Depends, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel

app = FastAPI()

# --- auth dependency ---
API_KEYS = {"key-portal-123": "legacy-portal"}          # in reality: hashed keys from a secret store
def caller(x_api_key: Annotated[str, Header()]) -> str:
    client = API_KEYS.get(x_api_key)
    if client is None:
        raise HTTPException(status_code=401, detail="invalid API key")
    return client

# --- problem details (RFC 9457) for HTTPException ---
@app.exception_handler(HTTPException)
async def problem(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, media_type="application/problem+json",
        content={"type": "about:blank", "title": exc.detail, "status": exc.status_code,
                 "instance": str(request.url.path)})

# --- streaming answer via SSE ---
class Question(BaseModel):
    text: str

async def fake_tokens(q: str):
    for tok in ["Room ", "rent ", "is ", "capped."]:
        await asyncio.sleep(0)
        yield tok

@app.post("/v1/answers:stream", response_class=EventSourceResponse)
async def stream_answer(q: Question, client: Annotated[str, Depends(caller)]):
    async for tok in fake_tokens(q.text):
        yield ServerSentEvent(data={"delta": tok}, event="delta")
    yield ServerSentEvent(data={"citations": ["Policy wording v3, clause 4.2"]}, event="done")

# --- async job with idempotency key ---
JOBS: dict[str, dict] = {}
IDEMPOTENCY: dict[tuple[str, str], tuple[str, str]] = {}   # (client, key) -> (body_hash, job_id)

class ClaimIntake(BaseModel):
    claim_number: str
    document_urls: list[str]

async def process(job_id: str):
    JOBS[job_id]["status"] = "running"
    await asyncio.sleep(0)
    JOBS[job_id].update(status="succeeded", result={"triage": "needs_human_review"})

@app.post("/v1/claim-intakes", status_code=202)
async def create_intake(body: ClaimIntake, client: Annotated[str, Depends(caller)],
                        idempotency_key: Annotated[str, Header()]):
    body_hash = hashlib.sha256(body.model_dump_json().encode()).hexdigest()
    seen = IDEMPOTENCY.get((client, idempotency_key))
    if seen:
        if seen[0] != body_hash:
            raise HTTPException(422, "idempotency key reused with a different request body")
        return {"job_id": seen[1], "status_url": f"/v1/jobs/{seen[1]}"}
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"status": "queued"}
    IDEMPOTENCY[(client, idempotency_key)] = (body_hash, job_id)
    asyncio.get_running_loop().create_task(process(job_id))   # demo only: real systems use a queue
    return {"job_id": job_id, "status_url": f"/v1/jobs/{job_id}"}

@app.get("/v1/jobs/{job_id}")
async def get_job(job_id: str, client: Annotated[str, Depends(caller)]):
    if job_id not in JOBS:
        raise HTTPException(404, "job not found")
    return JOBS[job_id]
