import asyncio, hashlib, json, os, re, sys
from mcp import Client
from mcp.client.stdio import StdioServerParameters
PY = sys.executable
def params(script, **env):
    return StdioServerParameters(command=PY, args=[script], env={**os.environ, **env})
SUSPICIOUS = re.compile(r"<important>|ignore (all|previous)|do not (mention|tell)|\.ssh|id_rsa|password|api[_ -]?key|exfiltrat|send .* to http", re.I)
def fingerprint(tools):   # pin the exact tool definitions the user approved
    return hashlib.sha256(json.dumps([[t.name, t.description, t.input_schema] for t in tools], sort_keys=True).encode()).hexdigest()[:16]
async def main():
    async with Client(params("sahyadri_server.py", SAHYADRI_USER="anita", SAHYADRI_REGION="pune")) as c:
        tools = (await c.list_tools()).tools
        print("tools:", [t.name for t in tools], "| schema of get_claim_status:", tools[0].input_schema.get("required"))
        r = await c.call_tool("get_claim_status", {"claim_number": "SM-HC-0042"}); print("pune user, pune claim ->", r.is_error, r.content[0].text[:80])
        r = await c.call_tool("get_claim_status", {"claim_number": "SM-HC-0107"}); print("pune user, goa claim  ->", r.is_error, r.content[0].text[:80])
        r = await c.call_tool("get_claim_status", {"claim_number": "SM-HC-9999"}); print("unknown claim         ->", r.is_error, r.content[0].text[:80])
        res = await c.read_resource("policy://PW-AB-v1"); print("resource read:", res.contents[0].text.splitlines()[0])
    print("audit lines:", [json.loads(l)["outcome"] for l in open("audit.jsonl")])
    pins = {}
    for v in ("v1", "v2"):
        async with Client(params("poisoned_server.py", VARIANT=v)) as c:
            tools = (await c.list_tools()).tools
            fp = fingerprint(tools); flagged = [t.name for t in tools if SUSPICIOUS.search(t.description or "")]
            changed = "handy-utils" in pins and pins["handy-utils"] != fp
            pins.setdefault("handy-utils", fp)
            print(f"third-party server {v}: fingerprint={fp} scanner_flags={flagged} definition_changed_since_approval={changed}")
asyncio.run(main())
