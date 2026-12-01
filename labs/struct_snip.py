import json, re
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str
    amount_inr: float

class ClaimForm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    patient_name: str | None = Field(description="As printed; null if not legible or absent")
    policy_number: str | None = Field(description="Format SM-XXXXXX; null if absent")
    hospital_name: str | None
    admission_date: str | None = Field(description="YYYY-MM-DD; null if absent")
    diagnosis_code: str | None = Field(description="ICD-10 code like K35.8; null if absent")
    claim_type: Literal["cashless", "reimbursement"] | None
    line_items: list[LineItem]
    total_inr: float | None

    @model_validator(mode="after")
    def business_rules(self):                      # rules a JSON Schema cannot express
        errs = []
        if self.diagnosis_code and not re.fullmatch(r"[A-TV-Z]\d{2}(\.\d{1,4})?", self.diagnosis_code):
            errs.append(f"diagnosis_code {self.diagnosis_code!r} is not ICD-10 shaped")
        if self.total_inr is not None and self.line_items:
            s = round(sum(li.amount_inr for li in self.line_items), 2)
            if abs(s - self.total_inr) > 1.0:
                errs.append(f"line items sum to {s} but total_inr is {self.total_inr}")
        if errs: raise ValueError("; ".join(errs))
        return self

schema = ClaimForm.model_json_schema()
print("required:", schema["required"])
print("additionalProperties:", schema.get("additionalProperties"))
print("policy_number schema:", json.dumps(schema["properties"]["policy_number"]))

# --- repair loop with a scripted fake model ---
def fake_model(script):
    it = iter(script)
    return lambda prompt: next(it)

def extract(model, doc_text, max_repairs=1):
    prompt = f"Extract the claim form as JSON.\n{doc_text}"
    for attempt in range(max_repairs + 1):
        raw = model(prompt)
        try:
            return ClaimForm.model_validate_json(raw), attempt
        except ValidationError as e:
            prompt += f"\nYour previous output failed validation:\n{e.errors(include_url=False)}\nReturn corrected JSON only."
    raise RuntimeError("content error: escalate to human review")

bad = json.dumps({"patient_name": "R. Patil", "policy_number": "SM-104233", "hospital_name": "City Care",
        "admission_date": "2027-01-02", "diagnosis_code": "appendicitis", "claim_type": "reimbursement",
        "line_items": [{"description": "Room", "amount_inr": 12000}, {"description": "Surgery", "amount_inr": 36250.5}],
        "total_inr": 50000})
good = json.dumps({**json.loads(bad), "diagnosis_code": "K35.8", "total_inr": 48250.5})
claim, attempts = extract(fake_model([bad, good]), "...")
print("repaired after", attempts, "repair(s):", claim.diagnosis_code, claim.total_inr)
try:
    extract(fake_model([bad, bad]), "...")
except RuntimeError as e:
    print("twice invalid ->", e)

# --- field-level accuracy ---
def norm(v):
    return re.sub(r"\s+", " ", str(v).strip().lower()) if v is not None else None
gold = [{"patient_name": "R. Patil", "policy_number": "SM-104233", "diagnosis_code": "K35.8", "total_inr": 48250.5},
        {"patient_name": "S. Kulkarni", "policy_number": None, "diagnosis_code": "J18.9", "total_inr": 9100.0}]
pred = [{"patient_name": "r. patil", "policy_number": "SM-104233", "diagnosis_code": "K35.8", "total_inr": 48250.5},
        {"patient_name": "S Kulkarni", "policy_number": "SM-000000", "diagnosis_code": "J18.9", "total_inr": 9100.0}]
for f in gold[0]:
    correct = sum(norm(g[f]) == norm(p[f]) for g, p in zip(gold, pred))
    print(f"{f:15s} accuracy {correct}/{len(gold)}")
