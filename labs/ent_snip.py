import time, jwt
from cryptography.hazmat.primitives.asymmetric import rsa

# --- 1) validating an ID/access token (issuer, audience, expiry, signature) ---
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
ISS, AUD = "https://login.example-idp.test/tenant-123/v2.0", "api://claims-assist"
def issue(**over):
    claims = {"iss": ISS, "aud": AUD, "sub": "user-42", "exp": int(time.time()) + 600,
              "roles": ["Agent"], "groups": ["grp-pune-branch"], **over}
    return jwt.encode(claims, key, algorithm="RS256")
def validate(token):
    return jwt.decode(token, key.public_key(), algorithms=["RS256"], audience=AUD, issuer=ISS,
                      options={"require": ["exp", "iss", "aud", "sub"]})
print("valid:", validate(issue())["sub"])
for label, tok in [("wrong audience", issue(aud="api://other-app")),
                   ("expired", issue(exp=int(time.time()) - 5)),
                   ("alg none", jwt.encode({"iss": ISS, "aud": AUD, "sub": "x", "exp": 9999999999}, None, algorithm="none"))]:
    try: validate(tok); print(label, "-> ACCEPTED (bad!)")
    except jwt.InvalidTokenError as e: print(label, "->", type(e).__name__)

# --- 2) group overage: no 'groups' claim, but an overage marker ---
def user_groups(claims, graph_lookup):
    if "groups" in claims: return set(claims["groups"])
    if "hasgroups" in claims or "groups" in claims.get("_claim_names", {}):
        return set(graph_lookup(claims["sub"]))          # must call Graph for memberships
    return set()                                         # no groups at all -> least privilege
print("overage ->", user_groups({"sub": "u1", "hasgroups": True}, lambda s: ["grp-goa-branch"]))

# --- 3) permission-aware retrieval: pre-filter vs post-filter ---
docs = [  # (doc_id, score for the query, allowed groups)
    ("SOP-Mumbai-1", .95, {"grp-mumbai-branch"}), ("SOP-Mumbai-2", .93, {"grp-mumbai-branch"}),
    ("Exec-Memo",    .91, {"grp-leadership"}),     ("SOP-Pune-1",   .88, {"grp-pune-branch"}),
    ("Policy-Gen-1", .80, {"grp-all-staff"}),      ("SOP-Pune-2",   .77, {"grp-pune-branch"}),
]
me = {"grp-pune-branch", "grp-all-staff"}
k = 3
post = [d for d in sorted(docs, key=lambda d: -d[1])[:k] if d[2] & me]           # retrieve, then filter
pre = sorted([d for d in docs if d[2] & me], key=lambda d: -d[1])[:k]             # filter inside retrieval
print("post-filter top-3:", [d[0] for d in post])
print("pre-filter  top-3:", [d[0] for d in pre])
