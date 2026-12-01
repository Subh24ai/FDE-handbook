import duckdb, polars as pl, re

con = duckdb.connect()
con.execute("""
CREATE TABLE claim_events AS SELECT * FROM (VALUES
  ('SM-HC-0042','2027-01-03 10:00'::TIMESTAMP,'registered', 48250.50),
  ('SM-HC-0042','2027-01-05 16:30'::TIMESTAMP,'docs_received', 48250.50),
  ('SM-HC-0042','2027-01-09 11:15'::TIMESTAMP,'amount_revised', 45100.00),
  ('SM-HC-0043','2027-01-04 09:00'::TIMESTAMP,'registered', 12000.00),
  ('SM-HC-0043','2027-01-04 09:00'::TIMESTAMP,'registered', 12000.00)  -- duplicate from a retried extract
) t(claim_no, event_ts, event_type, amount_inr)
""")
# Latest state per claim + days since first event: CTE + window functions
print(con.sql("""
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (PARTITION BY claim_no ORDER BY event_ts DESC) AS rn,
         MIN(event_ts) OVER (PARTITION BY claim_no)                       AS first_ts
  FROM claim_events
)
SELECT claim_no, event_type AS latest_event, amount_inr,
       date_diff('day', first_ts, event_ts) AS days_open
FROM ranked WHERE rn = 1 ORDER BY claim_no
""").fetchall())
print("exact duplicates:", con.execute("SELECT COUNT(*) - COUNT(DISTINCT (claim_no, event_ts, event_type, amount_inr)) FROM claim_events").fetchone()[0])

# Quality checks with polars
df = pl.DataFrame({
    "claim_no": ["SM-HC-0042", "SM-HC-0043", None, "SM-HC-0045"],
    "amount_inr": [45100.0, 12000.0, 900.0, -50.0],
    "admit_date": ["2027-01-02", "2027-01-03", "2027-01-04", "2027-13-01"],
})
checks = df.select(
    (pl.col("claim_no").is_null().sum()).alias("null_claim_no"),
    ((pl.col("amount_inr") <= 0).sum()).alias("non_positive_amount"),
    (pl.col("admit_date").str.to_date("%Y-%m-%d", strict=False).is_null().sum()).alias("bad_dates"),
)
print(checks.to_dicts()[0])

# PII masking (fake identifiers)
PAN = re.compile(r"\b[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]\b")
AADHAAR = re.compile(r"\b(\d{4})[ -]?(\d{4})[ -]?(\d{4})\b")
def mask(text: str) -> str:
    text = PAN.sub("[PAN]", text)
    return AADHAAR.sub(lambda m: f"XXXX-XXXX-{m.group(3)}", text)
print(mask("Insured PAN ABCPE1234F, Aadhaar 2345 6789 0123, policy 1234 refund."))
