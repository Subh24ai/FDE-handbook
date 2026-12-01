"""Check 'Chapter N' cross-references: every referenced chapter must exist.

Run from the repo root:  python3 build/check_xrefs.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
existing = {int(p.name[:2]) for p in (ROOT / "chapters").glob("[0-9][0-9]-*.md")}
pat = re.compile(r"Chapters? (\d{1,2})(?:[–-](\d{1,2}))?((?:, \d{1,2})*)(?: and (\d{1,2}))?")
bad, total = [], 0
for f in sorted(list((ROOT / "chapters").glob("*.md")) + list((ROOT / "appendices").glob("*.md"))):
    for m in pat.finditer(f.read_text(encoding="utf-8")):
        total += 1
        if m.group(2):
            nums = list(range(int(m.group(1)), int(m.group(2)) + 1))
        else:
            nums = [int(m.group(1))] + [int(x) for x in re.findall(r"\d+", m.group(3) or "")] + ([int(m.group(4))] if m.group(4) else [])
        bad += [(f.name, m.group(0)) for n in nums if n not in existing]
print(f"{total} references checked; {len(bad)} point to missing chapters")
for b in bad:
    print("  ", *b)
raise SystemExit(1 if bad else 0)
