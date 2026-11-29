"""Rogan Gladen corrected point estimates for H2 and H3 (sensitivity analysis, osf.io/p6xet)."""
import json
r, v = json.load(open("results.json")), json.load(open("validation.json"))
def rg(p, key):
    s, c = v[key]["sensitivity"], v[key]["specificity"]
    if p is None or not s or not c or s["value"] + c["value"] - 1 <= 0:
        return None
    return round(min(1, max(0, (p + c["value"] - 1) / (s["value"] + c["value"] - 1))), 4)
out = {"H2": {k: rg(p, "rg_tier0to2") for k, p in r["H2"]["point"].items()},
       "H3": {k: rg(p, "rg_tier2") for k, p in r["H3"]["point"].items()},
       "inputs": {k: v[k] for k in ("rg_tier0to2", "rg_tier2")}}
json.dump(out, open("rg.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("H2", "H3")}))
