"""Descriptive numbers added in version 1.3.0, computed from the released site level data.

Run from the repository root: python code/v13.py
Writes results/v13_data.json. Nothing here changes a registered result: these are counts that say
what the classifier's groups contain, a breakdown of the walled group, and a stricter reading of
the transaction signal behind Tier 3.
"""
import collections, gzip, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis as A

R = os.path.join(HERE, "..")
rows = [json.loads(l) for l in gzip.open(f"{R}/data/sites.jsonl.gz", "rt")]
sig = {}
for l in gzip.open(f"{R}/data/signals.jsonl.gz", "rt"):
    x = json.loads(l)
    sig[x["page"]] = x
FOCUS, CONF = A.FOCUS, A.CONF
by = collections.defaultdict(list)
for r in rows:
    by[r["cc"]].append(r)
out = {}

# rows and distinct sites
oc = collections.Counter(r["origin"] for r in rows)
out["rows"] = len(rows)
out["distinct_origins"] = len(oc)
out["origins_in_more_than_one_country"] = sum(1 for v in oc.values() if v > 1)
out["rows_confirmatory"] = sum(1 for r in rows if r["cc"] in CONF)

# the Tier 2 group in the five markets
f2 = [r for r in rows if r["cc"] in FOCUS and r["comm"] and r["tier"] == 2]
out["tier2_five"] = {
    "rows": len(f2),
    "commercial_rows": sum(1 for r in rows if r["cc"] in FOCUS and r["comm"]),
    "distinct_origins": len({r["origin"] for r in f2}),
    "rule_label_payment_in_chat": sum(1 for r in f2 if "payment in chat" in r["rails"]),
    "business_model": dict(collections.Counter(r["bm"] for r in f2).most_common()),
    "vertical": dict(collections.Counter(r["vertical"] for r in f2).most_common()),
    "origins_in_all_five": sorted(o for o, n in collections.Counter(r["origin"] for r in f2).items() if n == 5),
}
out["tier2_five"]["detected_payment_provider"] = sum(1 for r in f2 if r["transact"])
us2 = [r for r in by["us"] if r["comm"] and r["tier"] == 2]
out["tier2_us"] = {"rows": len(us2), "commercial_rows": sum(1 for r in by["us"] if r["comm"]), "origins": sorted(r["origin"] for r in us2)}

# the walled group: robots.txt refusals and bot defences apart
out["walls"] = {}
for c in CONF:
    lad = [r for r in by[c] if r["laddered"]]
    t0 = [r for r in lad if r["tier"] == 0]
    out["walls"][c] = {
        "laddered": len(lad), "tier0": len(t0),
        "robots_refusal": sum(1 for r in t0 if r["agent_wall"]),
        "bot_defence_only": sum(1 for r in t0 if r["bot"] and not r["agent_wall"]),
        "robots_refusal_share": sum(1 for r in lad if r["agent_wall"]) / len(lad),
        "bot_defence_share": sum(1 for r in lad if r["bot"]) / len(lad),
        "unread_policy": sum(1 for r in lad if not r["reading"]),
        "robots_refusal_share_readable": sum(1 for r in lad if r["reading"] and r["agent_wall"]) / sum(1 for r in lad if r["reading"]),
        "named_agent_wall_share_laddered": sum(1 for r in lad if r["agent_wall_named"]) / len(lad),
    }

# detected card support: counts behind the registered Agent Payable Share
out["card"] = {}
for c in CONF:
    d = [r for r in by[c] if r["laddered"] and r["journeys"] and set(r["rails"]) - {"payment in chat"}]
    out["card"][c] = {"eligible": len(d), "card_detected": sum(1 for r in d if r["payable"])}

# Tier 3 under a stricter transaction signal: a payment provider or a structured data action,
# without the HTTP Archive Ecommerce technology category on its own
def strict_ok(r):
    s = sig[r["origin"] + "/"]
    return bool(s.get("providers")) or bool(s.get("schema_action"))

out["tier3"] = {}
strict_rows = []
for r in rows:
    r2 = dict(r)
    if r["tier"] == 3 and not strict_ok(r):
        r2["tier"] = 1   # a detected cart counts as a web checkout, so the site is not Tier 2
    strict_rows.append(r2)
for c in CONF:
    lad = [r for r in by[c] if r["laddered"]]
    t3 = [r for r in lad if r["tier"] == 3]
    keep = [r for r in t3 if strict_ok(r)]
    out["tier3"][c] = {"laddered": len(lad), "original": len(t3), "strict": len(keep),
                       "original_share": len(t3) / len(lad), "strict_share": len(keep) / len(lad)}
out["tier3"]["five"] = {"original": sum(out["tier3"][c]["original"] for c in FOCUS), "strict": sum(out["tier3"][c]["strict"] for c in FOCUS)}

def point(rs):
    b = collections.defaultdict(list)
    for x in rs:
        b[x["cc"]].append(x)
    S = {c: {k: np.array([v.sum()]) for k, v in A.arrays(b[c]).items()} for c in CONF}
    dby, mg, share, _, _ = A.decomp(S)
    return {"h5_mean_gap": float(mg[0]), "h2_agent_actionable_local": {c: 1 - float(A.stat(S[c], "h2")[0]) for c in CONF}}
out["released_rule"] = point(rows)
out["strict_rule"] = point(strict_rows)

json.dump(out, open(f"{R}/results/v13_data.json", "w"), indent=1)
print(json.dumps(out, indent=1))
