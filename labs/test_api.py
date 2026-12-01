import asyncio
from fastapi.testclient import TestClient
from api_snip import app
H = {"X-API-Key": "key-portal-123"}
with TestClient(app) as c:
    r = c.post("/v1/answers:stream", json={"text": "room rent?"}, headers={"X-API-Key": "nope"})
    print("bad key:", r.status_code, r.headers["content-type"], r.json()["title"])
    r = c.post("/v1/answers:stream", json={"text": "room rent?"}, headers=H)
    print("sse content-type:", r.headers["content-type"])
    print(r.text.strip().replace("\n\n", " || "))
    body = {"claim_number": "SM-HC-0042", "document_urls": ["s3://bills/1.pdf"]}
    r1 = c.post("/v1/claim-intakes", json=body, headers={**H, "Idempotency-Key": "abc"})
    r2 = c.post("/v1/claim-intakes", json=body, headers={**H, "Idempotency-Key": "abc"})
    print("202:", r1.status_code, "| same job on retry:", r1.json()["job_id"] == r2.json()["job_id"])
    r3 = c.post("/v1/claim-intakes", json={**body, "claim_number": "X"}, headers={**H, "Idempotency-Key": "abc"})
    print("reuse with different body:", r3.status_code)
    print("job:", c.get(r1.json()["status_url"], headers=H).json())
