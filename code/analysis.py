"""Registered analysis for osf.io/p6xet. Reads JSONL extracts, writes rows.jsonl and results.json.

python3 analysis.py labels_input.jsonl signals.jsonl policy.jsonl labels_A.jsonl labels_B.jsonl [--sens NAME]
Sensitivity names: betting_in, walls_unread, unknown_foreign.
"""
import json, sys, collections
import numpy as np

FOCUS = ["ng", "ke", "za", "gh", "eg"]
CONF = FOCUS + ["in", "br", "us"]
J = ["restaurant reservations", "event tickets", "travel booking", "groceries and household restock",
     "bills and recurring payments", "appointments and calling a business", "shopping with price and stock watch",
     "forms, budgets and subscriptions", "merchant payments by mobile money", "ordering food and goods by chat",
     "government services", "airtime, data and local transport"]
AGENT4 = set(J[:4])
H5_DROP = {"ordering food and goods by chat", "merchant payments by mobile money", "government services"}
B = 2000
rng = np.random.default_rng(20261129)


def load(fn, key):
    out = {}
    for l in open(fn):
        x = json.loads(l)
        out[x[key]] = x
    return out


def tf(v):
    return v is True or v == "true" or v == "True"


def build(args, sens):
    li = [json.loads(l) for l in open(args[0])]
    sig = load(args[1], "page")
    pol = load(args[2], "origin")
    la = load(args[3], "id")
    lb = load(args[4], "id")
    rows = []
    for r in li:
        s, p, a, b = sig.get(r["page"], {}), pol.get(r["origin"]), la.get(r["id"]), lb.get(r["id"])
        vert = a["vertical"] if a else None
        bm = a["business_model"] if a else None
        loc = a["local"] if a else None
        loc = True if loc in (True, "true") else False if loc in (False, "false") else None
        if sens == "unknown_foreign" and loc is None and a:
            loc = False
        js = set(b["critical_user_journeys"]) if b else None
        provs = s.get("providers") or []
        rails = set()
        for pv in provs:
            rails |= set(pv["rails"].split(","))
        payable = any(tf(pv["payable"]) for pv in provs)
        if tf(s.get("pay_on_delivery")):
            rails.add("cash")
        excluded_betting = vert == "betting and gambling" and sens != "betting_in"
        laddered = a is not None and vert not in ("news and media", "adult") and not excluded_betting
        comm = laddered and bm not in ("media", "public service")
        chat = tf(s.get("chat_exit"))
        if comm and chat and not rails:
            rails.add("payment in chat")
        transact = bool(provs) or tf(s.get("cart_checkout")) or tf(s.get("schema_action"))
        card = any("card" in pv["rails"].split(",") for pv in provs)
        web_checkout = tf(s.get("cart_checkout")) or card
        reading = bool(p and p["policy_reading"])
        agent_wall = bool(p and p["agent_wall"])
        if sens == "walls_unread" and p is not None and not reading:
            agent_wall = True
        bot = tf(s.get("blocking_bot_mgmt"))
        tier = None
        if laddered:
            if agent_wall or bot:
                tier = 0
            elif tf(s.get("commerce_schema")) and transact:
                tier = 3
            elif comm and not web_checkout and chat:
                tier = 2
            else:
                tier = 1
        rows.append(dict(cc=r["cc"], origin=r["origin"], rank=r["country_rank"], vertical=vert, bm=bm, local=loc,
                         journeys=sorted(js) if js is not None else None, labelled_a=a is not None,
                         labelled_b=b is not None, laddered=laddered, comm=comm, tier=tier, chat=chat,
                         social=tf(s.get("social_exit")), rails=sorted(rails), payable=payable, transact=transact,
                         commerce_schema=tf(s.get("commerce_schema")), agent_wall=agent_wall, bot=bot,
                         reading=reading, policy_found=p is not None,
                         agent_wall_named=bool(p and p["agent_wall_named"]),
                         training_wall=bool(p and p["training_wall"]),
                         pm_wall=bool(p and p["platform_managed_wall"]),
                         llms=bool(p and p["llms_present"]), cf_block=bool(p and p["cf_block"]),
                         adult=vert == "adult", betting=vert == "betting and gambling",
                         img_ratio=s.get("img_html_ratio"),
                         has_product_offer=bool(set(s.get("schema_types") or []) & {"Product", "Offer"})))
    return [x for x in rows if not x["adult"]]


def ratio(n, d):
    return n / d if d else float("nan")


def arrays(rs, drop=frozenset()):
    """indicator arrays whose weighted sums give every registered statistic"""
    A = collections.OrderedDict()
    jl = [set(x["journeys"]) if x["journeys"] is not None else None for x in rs]
    def col(f):
        return np.array([1.0 if f(x, j) else 0.0 for x, j in zip(rs, jl)])
    g1 = lambda x, j: j is not None and bool(AGENT4 & j) and x["local"] is not None
    g2 = lambda x, j: (x["vertical"] in ("news and media", "finance and payments", "telecoms and utilities", "government")
                       and j is not None and not AGENT4 & j and x["local"] is not None)
    A["g1"] = col(g1); A["g1l"] = col(lambda x, j: g1(x, j) and x["local"])
    A["g2"] = col(g2); A["g2l"] = col(lambda x, j: g2(x, j) and x["local"])
    h2d = lambda x, j: x["laddered"] and x["local"] is True and bool(j)
    A["h2d"] = col(h2d); A["h2n"] = col(lambda x, j: h2d(x, j) and x["tier"] <= 2)
    A["h3d"] = col(lambda x, j: x["comm"]); A["h3n"] = col(lambda x, j: x["comm"] and x["tier"] == 2)
    A["h4d"] = col(lambda x, j: x["training_wall"]); A["h4n"] = col(lambda x, j: x["training_wall"] and x["pm_wall"])
    h6d = lambda x, j: x["laddered"] and bool(j) and bool(set(x["rails"]) - {"payment in chat"})
    A["h6d"] = col(h6d); A["h6n"] = col(lambda x, j: h6d(x, j) and x["payable"])
    for k, jn in enumerate(J):
        if jn in drop:
            continue
        A[f"c{k}"] = col(lambda x, j, jn=jn: x["laddered"] and j is not None and jn in j)
        A[f"t{k}"] = col(lambda x, j, jn=jn: x["laddered"] and j is not None and jn in j and x["tier"] == 3)
    return A


def sums(by, drop=frozenset()):
    """point sums (B=0 row) and bootstrap sums, dict country -> name -> array of length B+1"""
    out = {}
    for c in CONF:
        A = arrays(by[c], drop)
        M = np.vstack(list(A.values())).T  # n x k
        n = M.shape[0]
        W = rng.multinomial(n, np.full(n, 1.0 / n), size=B).astype(np.float64)
        S = np.vstack([M.sum(0), W @ M])  # (B+1) x k
        out[c] = {k: S[:, i] for i, k in enumerate(A.keys())}
    return out


def div(n, d):
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(d > 0, n / np.where(d > 0, d, 1), np.nan)


def stat(S, name):
    if name == "h1":
        return div(S["g2l"], S["g2"]) - div(S["g1l"], S["g1"])
    return div(S[name + "n"], S[name + "d"])


def decomp(S, drop=frozenset()):
    ks = [k for k, jn in enumerate(J) if jn not in drop]
    pooled = {k: div(sum(S[c][f"t{k}"] for c in CONF), sum(S[c][f"c{k}"] for c in CONF)) for k in ks}
    def wR(c, raw=False):
        tot = sum(S[c][f"c{k}"] for k in ks)
        w = {k: div(S[c][f"c{k}"], tot) for k in ks}
        R = {k: np.where(S[c][f"c{k}"] >= 10, div(S[c][f"t{k}"], S[c][f"c{k}"]), np.nan if raw else pooled[k]) for k in ks}
        imp = {k: S[c][f"c{k}"] < 10 for k in ks}
        return w, R, imp
    wu, Ru, iu = wR("us"); wur, Rur, _ = wR("us", True)
    by = {}
    for a in FOCUS:
        wa, Ra, ia = wR(a); war, Rar, _ = wR(a, True)
        comp = sum((wu[k] - wa[k]) * Ru[k] for k in ks)
        read = sum(wa[k] * (Ru[k] - Ra[k]) for k in ks)
        rev = sum((wu[k] - wa[k]) * Ra[k] for k in ks)
        part = {k: np.abs(wu[k] * Ru[k] - wa[k] * Ra[k]) for k in ks}
        imp_share = div(sum(np.where(ia[k] | iu[k], part[k], 0) for k in ks), sum(part[k] for k in ks))
        raw_gap = sum(np.nan_to_num(wur[k] * Rur[k]) for k in ks) - sum(np.nan_to_num(war[k] * Rar[k]) for k in ks)
        by[a] = dict(gap=comp + read, comp=comp, read=read, comp_rev=rev, imputed_share=imp_share, raw_gap=raw_gap)
    mg = np.mean([by[a]["gap"] for a in FOCUS], axis=0)
    mc = np.mean([by[a]["comp"] for a in FOCUS], axis=0)
    mrev = np.mean([by[a]["comp_rev"] for a in FOCUS], axis=0)
    share = np.where(mg > 0, mc / np.where(mg > 0, mg, 1), -np.inf)
    return by, mg, share, np.where(mg > 0, mrev / np.where(mg > 0, mg, 1), np.nan), np.where(mg > 0, (mc + mrev) / 2 / np.where(mg > 0, mg, 1), np.nan)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0] * len(ps), 0
    for k, i in enumerate(order):
        run = max(run, (len(ps) - k) * ps[i])
        adj[i] = min(1, run)
    return adj


def ci(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [None, None]


def f(x):
    x = float(x)
    return None if x != x or np.isinf(x) else x


def main():
    sens = sys.argv[sys.argv.index("--sens") + 1] if "--sens" in sys.argv else None
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a != sens]
    rows = build(args, sens)
    by = collections.defaultdict(list)
    for x in rows:
        by[x["cc"]].append(x)
    if sens is None:
        with open("rows.jsonl", "w") as fo:
            for x in rows:
                fo.write(json.dumps(x) + "\n")
    if "--rows-only" in sys.argv:
        print("rows", len(rows)); return
    S = sums(by)
    res = {"sensitivity": sens, "n": {c: len(by[c]) for c in sorted(by)}, "B": B}

    def directional(name, sign):
        v = {c: stat(S[c], name) for c in CONF}
        pt = {c: f(v[c][0]) for c in CONF}
        ps = []
        for a in FOCUS:
            d = sign * (v[a][1:] - v["us"][1:])
            ps.append(float(np.mean(~(d > 0))))
        adj = holm(ps)
        sup = [adj[i] < 0.05 and pt[a] is not None and pt["us"] is not None and sign * (pt[a] - pt["us"]) > 0 for i, a in enumerate(FOCUS)]
        k = sum(sup)
        return dict(point=pt, ci={c: ci(v[c][1:]) for c in CONF},
                    diff={a: f(v[a][0] - v["us"][0]) for a in FOCUS},
                    diff_ci={a: ci(v[a][1:] - v["us"][1:]) for a in FOCUS},
                    p=dict(zip(FOCUS, ps)), p_holm=dict(zip(FOCUS, adj)), supported=dict(zip(FOCUS, sup)),
                    verdict="supported" if k >= 4 else "partly supported" if k >= 1 else "not supported"), v

    res["H1"], _ = directional("h1", +1)
    res["H2"], _ = directional("h2", +1)
    res["H3"], _ = directional("h3", +1)
    v4 = {c: stat(S[c], "h4") for c in CONF}
    walls = {c: int(S[c]["h4d"][0]) for c in CONF}
    elig = [a for a in FOCUS if walls[a] >= 30]
    h4r = dict(point={c: f(v4[c][0]) for c in CONF}, ci={c: ci(v4[c][1:]) for c in CONF}, walls=walls, eligible=elig)
    if walls["us"] >= 30 and elig:
        ps = [float(np.mean(~((v4[a][1:] - v4["us"][1:]) > 0))) for a in elig]
        adj = holm(ps)
        sup = [adj[i] < 0.05 and v4[a][0] > v4["us"][0] for i, a in enumerate(elig)]
        need = int(np.ceil(0.8 * len(elig)))
        h4r.update(p=dict(zip(elig, ps)), p_holm=dict(zip(elig, adj)), supported=dict(zip(elig, sup)), needed=need,
                   verdict="supported" if sum(sup) >= need else "partly supported" if sum(sup) else "not supported")
    else:
        h4r["verdict"] = "not tested"
    res["H4"] = h4r
    dby, mg, share, srev, savg = decomp(S)
    lo, hi = float(np.percentile(share[1:], 2.5)), float(np.percentile(share[1:], 97.5))
    S3 = sums(by, H5_DROP)
    d3by, mg3, share3, _, _ = decomp(S3, H5_DROP)
    res["H5"] = dict(mean_gap=f(mg[0]), share=f(share[0]), ci=[f(lo), f(hi)], share_reverse=f(srev[0]), share_average=f(savg[0]),
                     by={a: {k: f(vv[0]) for k, vv in dby[a].items()} for a in FOCUS},
                     without_three=dict(mean_gap=f(mg3[0]), share=f(share3[0]), ci=[f(np.percentile(share3[1:], 2.5)), f(np.percentile(share3[1:], 97.5))]),
                     verdict="supported" if mg[0] > 0 and lo > 0.5 else "not supported")
    res["H6a"], v6 = directional("h6", -1)
    others = [a for a in FOCUS if a != "za"]
    ps = [float(np.mean(~((v6["za"][1:] - v6[a][1:]) > 0))) for a in others]
    adj = holm(ps)
    highest = all(v6["za"][0] > v6[a][0] for a in others)
    res["H6b"] = dict(p=dict(zip(others, ps)), p_holm=dict(zip(others, adj)), za_highest=bool(highest),
                      verdict="supported" if highest and all(p < 0.05 for p in adj) else "not supported")
    pool = np.mean([v6[a] for a in FOCUS], axis=0)
    lo6, hi6 = sorted([pool[0], v6["us"][0]])
    between = {c: bool(lo6 <= v6[c][0] <= hi6) for c in ("in", "br")}
    res["H6c"] = dict(pooled_focus=f(pool[0]), pooled_ci=ci(pool[1:]), between=between,
                      verdict="supported" if all(between.values()) else "not supported")
    json.dump(res, open(f"results{'_' + sens if sens else ''}.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps({k: v.get("verdict") for k, v in res.items() if isinstance(v, dict) and "verdict" in v}))


if __name__ == "__main__":
    main()
