"""Exploratory ownership check (added after review), osf.io/p6xet. Writes own_data.json.

Input own.csv, one row per country and origin, from the collapsed evidence table:
  bq extract --destination_format=CSV agentic_fork.own_evidence2 gs://YOUR_BUCKET/own2.csv; gsutil cp gs://YOUR_BUCKET/own2.csv own.csv
Evidence of a local base: the country's domain ending (cctld), a phone number with its dialling code (phone),
a schema.org addressCountry in the country (addr), or its currency (cur). Evidence is not proof of ownership.

Output per country: n laddered sites; L = [model local, with evidence]; F = [model foreign, with evidence, with cctld];
U = [unknown, with evidence, cctld, phone, addr, cur]; X = laddered sites still unknown after unknown sites with
evidence are counted as local; xl and xf = [sites, walled (Tier 0), commercial, WhatsApp Cliff (Tier 2) among
commercial] for local and foreign after that step; h and h_reg = [[local, known] for the registered H1 agent canon
group, [local, known] for the registered H1 comparison group], with the exploratory and the registered labels.
"""
import json, csv

AGENT4 = {"restaurant reservations", "event tickets", "travel booking", "groceries and household restock"}
CMP = ("news and media", "finance and payments", "telecoms and utilities", "government")
ev = {}
for r in csv.DictReader(open("own.csv")):
    ev[(r["cc"], r["origin"])] = {k: r[k].lower() == "true" for k in ("cctld", "phone", "addr", "cur")}
rows = [json.loads(l) for l in open("rows.jsonl")]
out = {}
for c in sorted({r["cc"] for r in rows}):
    allc = [r for r in rows if r["cc"] == c]
    lad = [r for r in allc if r["laddered"]]
    e = lambda r: ev.get((c, r["origin"]), {})
    anyev = lambda r: any(e(r).values())
    cnt = lambda s, k: sum(e(r).get(k, False) for r in s)
    L = [r for r in lad if r["local"] is True]
    F = [r for r in lad if r["local"] is False]
    U = [r for r in lad if r["local"] is None]
    own2 = lambda r: r["local"] if r["local"] is not None else (True if anyev(r) else None)
    d = {"n": len(lad), "L": [len(L), sum(map(anyev, L))], "F": [len(F), sum(map(anyev, F)), cnt(F, "cctld")],
         "U": [len(U), sum(map(anyev, U))] + [cnt(U, k) for k in ("cctld", "phone", "addr", "cur")],
         "X": sum(own2(r) is None for r in lad)}
    for key, val in (("xl", True), ("xf", False)):
        s = [r for r in lad if own2(r) is val]
        cm = [r for r in s if r["comm"]]
        d[key] = [len(s), sum(r["tier"] == 0 for r in s), len(cm), sum(r["tier"] == 2 for r in cm)]
    # registered H1 groups (analysis.py g1, g2): all analysed sites with journey labels present
    j = lambda r: set(r["journeys"]) if r["journeys"] is not None else None
    g1 = [r for r in allc if j(r) is not None and AGENT4 & j(r)]
    g2 = [r for r in allc if r["vertical"] in CMP and j(r) is not None and not AGENT4 & j(r)]
    def share(s, f):
        k = [f(r) for r in s if f(r) is not None]
        return [sum(k), len(k)]
    d["h"] = [share(g1, own2), share(g2, own2)]
    d["h_reg"] = [share(g1, lambda r: r["local"]), share(g2, lambda r: r["local"])]
    out[c] = d
json.dump(out, open("own_data.json", "w"), separators=(",", ":"))
print("OWN_OK", len(out))
