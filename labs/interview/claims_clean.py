from __future__ import annotations
import csv, io, re
from dataclasses import dataclass
from datetime import date

POLICY_RE = re.compile(r"^SM-POL-\d{6}$")

@dataclass(frozen=True)
class Claim:
    claim_no: str
    policy_no: str | None
    amount: int
    admitted: date

def parse_claims(text: str) -> tuple[list[Claim], list[tuple[int, str]]]:
    """Parse a messy claims CSV. Returns (valid claims, rejected rows with reasons). Keeps the latest row per claim_no."""
    good: dict[str, Claim] = {}
    rejected: list[tuple[int, str]] = []
    for i, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):   # line 1 is the header
        claim_no = (row.get("claim_no") or "").strip().upper()
        if not claim_no:
            rejected.append((i, "missing claim_no")); continue
        pol = (row.get("policy_no") or "").strip().upper() or None
        if pol is not None and not POLICY_RE.match(pol):
            rejected.append((i, f"bad policy_no {pol!r}")); continue
        raw_amt = (row.get("amount") or "").replace(",", "").replace("₹", "").strip()
        if not raw_amt.isdigit():
            rejected.append((i, f"bad amount {row.get('amount')!r}")); continue
        try:
            admitted = date.fromisoformat((row.get("admitted") or "").strip())
        except ValueError:
            rejected.append((i, f"bad date {row.get('admitted')!r}")); continue
        good[claim_no] = Claim(claim_no, pol, int(raw_amt), admitted)       # later rows replace earlier ones
    return list(good.values()), rejected

if __name__ == "__main__":
    sample = """claim_no,policy_no,amount,admitted
SM-HC-0001,SM-POL-482913,"31,650",2026-11-03
sm-hc-0002,,₹12000,2026-11-05
SM-HC-0001,SM-POL-482913,"32,100",2026-11-03
SM-HC-0003,POL-12,5000,2026-11-07
SM-HC-0004,SM-POL-100001,abc,2026-11-08
SM-HC-0005,SM-POL-100002,9000,05/11/2026
,SM-POL-100003,100,2026-11-09
"""
    claims, rejected = parse_claims(sample)
    assert [c.claim_no for c in claims] == ["SM-HC-0001", "SM-HC-0002"]
    assert claims[0].amount == 32100 and claims[1].policy_no is None and claims[1].amount == 12000
    assert [r[0] for r in rejected] == [5, 6, 7, 8]
    print(claims); print(rejected)
