"""Descriptive outputs for osf.io/p6xet from rows.jsonl: tiers, Fork Map, Fork Index, shares. Writes descriptives.json."""
import json, collections, statistics, sys

FOCUS = ["ng", "ke", "za", "gh", "eg"]
CONF = FOCUS + ["in", "br", "us"]
J = ["restaurant reservations", "event tickets", "travel booking", "groceries and household restock",
     "bills and recurring payments", "appointments and calling a business", "shopping with price and stock watch",
     "forms, budgets and subscriptions", "merchant payments by mobile money", "ordering food and goods by chat",
     "government services", "airtime, data and local transport"]


def share(n, d):
    return round(n / d, 4) if d else None


rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "rows.jsonl")]
by = collections.defaultdict(list)
for r in rows:
    by[r["cc"]].append(r)
out = {"countries": {}}
for c, rs in sorted(by.items()):
    lad = [r for r in rs if r["laddered"]]
    comm = [r for r in rs if r["comm"]]
    tiers = collections.Counter(r["tier"] for r in lad)
    known_local = [r for r in rs if r["local"] is not None]
    rails = collections.Counter(x for r in lad for x in r["rails"])
    railed = [r for r in lad if r["journeys"] and set(r["rails"]) - {"payment in chat"}]
    out["countries"][c] = dict(
        analysable=len(rs), laddered=len(lad), commercial_or_service=len(comm),
        unlabelled_a=sum(not r["labelled_a"] for r in rs), unlabelled_b=sum(not r["labelled_b"] for r in rs),
        betting_share=share(sum(r["betting"] for r in rs), len(rs)),
        tier_share={str(t): share(tiers[t], len(lad)) for t in (0, 1, 2, 3)},
        dark_social_leakage=share(sum(r["tier"] == 2 for r in comm), len(comm)),
        sovereignty_share=share(sum(r["local"] for r in known_local), len(known_local)),
        local_commerce_share=share(sum(r["comm"] and r["local"] is True for r in rs), len(rs)),
        flyer_tax=share(sum(1 for r in comm if (r["img_ratio"] or 0) >= 10 and not r["has_product_offer"]), len(comm)),
        agent_payable_share=share(sum(r["payable"] for r in railed), len(railed)),
        chat_only_rail_share=share(sum(r["rails"] == ["payment in chat"] for r in lad if r["journeys"] and r["rails"]),
                                   sum(1 for r in lad if r["journeys"] and r["rails"])),
        rails={k: share(v, len(lad)) for k, v in rails.most_common()},
        agent_wall=share(sum(r["agent_wall"] for r in rs), len(rs)),
        agent_wall_named=share(sum(r["agent_wall_named"] for r in rs), len(rs)),
        training_wall=sum(r["training_wall"] for r in rs),
        platform_managed_wall=sum(r["pm_wall"] for r in rs),
        platform_managed_wall_share=share(sum(r["pm_wall"] for r in rs), sum(r["training_wall"] for r in rs)),
        no_policy_reading=share(sum(not r["reading"] for r in rs), len(rs)),
        llms_txt=share(sum(r["llms"] for r in rs), len(rs)),
        blocking_bot_mgmt=share(sum(r["bot"] for r in rs), len(rs)),
        chat_exit=share(sum(r["chat"] for r in lad), len(lad)),
        social_exit=share(sum(r["social"] for r in lad), len(lad)),
    )
# Fork Map and Fork Index on the confirmatory set
cells, weights = [], {}
for c in CONF:
    lad = [r for r in by[c] if r["laddered"] and r["journeys"]]
    pairs = sum(len(r["journeys"]) for r in lad)
    for j in J:
        s = [r for r in lad if j in r["journeys"]]
        w = share(len(s), pairs)
        weights[(c, j)] = w or 0
        if len(s) >= 10:
            cells.append(dict(cc=c, journey=j, n=len(s), weight=w,
                              reach=share(sum(r["tier"] == 3 for r in s), len(s)),
                              chat=share(sum(r["chat"] for r in s), len(s))))
mr = statistics.median(x["reach"] for x in cells)
mc = statistics.median(x["chat"] for x in cells)
for x in cells:
    hi_r, hi_c = x["reach"] >= mr, x["chat"] >= mc
    x["quadrant"] = ("Contested" if hi_r and hi_c else "Open Agent Economy" if hi_r else
                     "Social Leapfrog" if hi_c else "Agentic Exclusion")
fork = {}
for c in CONF:
    q = collections.Counter()
    placed = {x["journey"] for x in cells if x["cc"] == c}
    for x in cells:
        if x["cc"] == c:
            q[x["quadrant"]] += x["weight"] or 0
    q["Thin cells"] = sum(weights[(c, j)] for j in J if j not in placed)
    fork[c] = {k: round(v, 4) for k, v in q.items()}
out["fork_map"] = dict(median_reach=mr, median_chat=mc, cells=cells)
out["fork_index"] = fork
json.dump(out, open("descriptives.json", "w"), indent=1)
print(json.dumps({c: [out["countries"][c]["tier_share"], out["countries"][c]["dark_social_leakage"]] for c in CONF}))
print(json.dumps(fork))
