"""Check AI-suggested Python dependencies before installing: does it exist, how old, how many releases?"""
import json, sys, urllib.request, urllib.error
from datetime import datetime, timezone

def check(name: str) -> str:
    try:
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/json", timeout=10) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return f"{name}: NOT ON PyPI (HTTP {e.code}) -> do not install; possible hallucination"
    uploads = [f["upload_time_iso_8601"] for files in data["releases"].values() for f in files]
    if not uploads:
        return f"{name}: exists but has no files -> suspicious"
    first = min(datetime.fromisoformat(u.replace("Z", "+00:00")) for u in uploads)
    age_days = (datetime.now(timezone.utc) - first).days
    flag = "REVIEW: very new package" if age_days < 90 else "ok"
    return f"{name}: {len(data['releases'])} releases, first upload {age_days} days ago -> {flag}"

for n in sys.argv[1:]:
    print(check(n))
