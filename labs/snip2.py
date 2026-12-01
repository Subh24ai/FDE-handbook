from pydantic import BaseModel, Field, ValidationError
from typing import Literal

class ClaimTriage(BaseModel):
    claim_type: Literal["cashless", "reimbursement"]
    amount_inr: float = Field(gt=0)
    needs_human_review: bool
    reason: str = Field(min_length=10)

raw = '{"claim_type": "reimbursement", "amount_inr": "48250.50", "needs_human_review": true, "reason": "Bill exceeds room-rent sub-limit"}'
print(ClaimTriage.model_validate_json(raw))
try:
    ClaimTriage.model_validate_json('{"claim_type": "cash", "amount_inr": -5, "needs_human_review": "maybe", "reason": "x"}')
except ValidationError as e:
    print(e.error_count(), "errors:", [err["loc"][0] for err in e.errors()])
