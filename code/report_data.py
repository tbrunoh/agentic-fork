"""Compact numbers for the report (osf.io/p6xet). Reads results*.json, descriptives.json, validation.json, rg.json,
rows.jsonl and the sweep files; writes report_data.json (rounded to 4 decimals)."""
import json, collections

FOCUS = ["ng", "ke", "za", "gh", "eg"]
CONF = FOCUS + ["in", "br", "us"]


def rd(o):
    if isinstance(o, float):
        return round(o, 4)
    if isinstance(o, dict):
        return {k: rd(v) for k, v in o.items()}
    if isinstance(o, list):
        return [rd(v) for v in o]
    return o


R = json.load(open("results.json"))
out = {"results": {k: R[k] for k in ("n", "H1", "H2", "H3", "H4", "H5", "H6a", "H6b", "H6c")}}
for k in ("H1", "H2", "H3", "H6a"):
    out["results"][k].pop("p", None)
out["sens"] = {}
for s in ("betting_in", "walls_unread", "unknown_foreign"):
    x = json.load(open(f"results_{s}.json"))
    out["sens"][s] = {k: dict(verdict=x[k].get("verdict"), point=x[k].get("point")) for k in ("H1", "H2", "H3", "H4", "H6a")}
    out["sens"][s]["H5"] = dict(verdict=x["H5"]["verdict"], mean_gap=x["H5"]["mean_gap"])
    out["sens"][s]["H6b"] = x["H6b"]["verdict"]
    out["sens"][s]["H6c"] = x["H6c"]["verdict"]
D = json.load(open("descriptives.json"))
keep = ["analysable", "laddered", "commercial_or_service", "unlabelled_a", "unlabelled_b", "betting_share", "tier_share",
        "dark_social_leakage", "sovereignty_share", "local_commerce_share", "flyer_tax", "agent_payable_share",
        "chat_only_rail_share", "agent_wall", "agent_wall_named", "training_wall", "platform_managed_wall",
        "platform_managed_wall_share", "no_policy_reading", "llms_txt", "blocking_bot_mgmt", "chat_exit", "social_exit"]
out["countries"] = {c: {k: v[k] for k in keep} | {"rails": dict(list(v["rails"].items())[:6])} for c, v in D["countries"].items()}
out["fork_map"] = dict(median_reach=D["fork_map"]["median_reach"], median_chat=D["fork_map"]["median_chat"],
                       cells=[[x["cc"], x["journey"], x["n"], x["weight"], x["reach"], x["chat"], x["quadrant"]] for x in D["fork_map"]["cells"]])
out["fork_index"] = D["fork_index"]
V = json.load(open("validation.json"))
val = {k: V[k] for k in ("sampled", "coded_by_both", "missing_or_unparsed")}
for k in ("vertical", "business_model", "local", "tier", "chat_exit", "commerce_schema", "transact", "bot_management", "agent_wall"):
    d = V[k]
    val[k] = {m: (d[m]["value"], d[m]["ci"], d[m]["n"]) if isinstance(d.get(m), dict) and "value" in d[m] else d.get(m)
              for m in ("agreement", "coder_disagreement", "sensitivity", "specificity", "reference_n")}
val["journeys"] = {j: dict(p=(x["precision"] or {}).get("value"), pn=(x["precision"] or {}).get("n"),
                           r=(x["recall"] or {}).get("value"), dis=(x["coder_disagreement"] or {}).get("value"), warn=x["warning"])
                   for j, x in V["critical_user_journeys"].items()}
val["tier_confusion"] = V["tier_confusion_model_by_reference"]
out["validation"] = val
out["rg"] = json.load(open("rg.json"))
# local and foreign split of the ladder, from rows.jsonl
rows = [json.loads(l) for l in open("rows.jsonl")]
split = {}
for c in sorted({r["cc"] for r in rows}):
    rs = [r for r in rows if r["cc"] == c and r["laddered"]]
    cuj = [r for r in rs if r["journeys"]]
    g = {}
    for name, f in (("local", lambda r: r["local"] is True), ("foreign", lambda r: r["local"] is False)):
        s = [r for r in rs if f(r)]
        cm = [r for r in s if r["comm"]]
        t = collections.Counter(r["tier"] for r in s)
        g[name] = dict(n=len(s), tier={str(k): t[k] / len(s) if s else None for k in (0, 1, 2, 3)},
                       leak=sum(r["tier"] == 2 for r in cm) / len(cm) if cm else None,
                       chat=sum(r["chat"] for r in s) / len(s) if s else None)
    split[c] = dict(laddered=len(rs), serving_journey=len(cuj), share_serving=len(cuj) / len(rs) if rs else None,
                    local_share_serving=(sum(r["local"] is True for r in cuj) / max(1, sum(r["local"] is not None for r in cuj))),
                    **g)
out["split"] = split
vc = collections.Counter((r["cc"], r["vertical"]) for r in rows if r["cc"] in CONF)
out["verticals"] = {c: dict(sorted(((v, n) for (cc, v), n in vc.items() if cc == c), key=lambda x: -x[1])[:8]) for c in CONF}
# policy sweep status for /robots.txt
def st(fn):
    m = {}
    for l in open(fn):
        x = json.loads(l)
        if x["path"] == "/robots.txt":
            m[x["origin"]] = x["status_class"]
    return m
s1, s2 = st("sweep1b.jsonl"), st("sweep_retry.jsonl")
fin = dict(s1); fin.update(s2)
out["sweep"] = dict(robots_requests=len(s1), first=dict(collections.Counter(s1.values())),
                    retried=len(s2), retry=dict(collections.Counter(s2.values())), final=dict(collections.Counter(fin.values())))
json.dump(rd(out), open("report_data.json", "w"), separators=(",", ":"))
print(len(json.dumps(rd(out), separators=(",", ":"))))
s = json.dumps(rd(out), separators=(",", ":"))
with open("report_chunks.jsonl", "w") as f:
    for i in range(0, len(s), 9000):
        f.write(json.dumps({"i": i // 9000, "c": s[i:i + 9000]}) + "\n")
