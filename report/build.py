"""Build the report for osf.io/p6xet: HTML with inline SVG charts, printed to PDF with headless Chromium.
Every number in the text is read from report_data.json (md5 83396293fd77c80aa8fd5c22c183a136)."""
import json, os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charts import *

RAW = open(f"{HERE}/../results/report_data.json", "rb").read()
assert hashlib.md5(RAW).hexdigest() == "83396293fd77c80aa8fd5c22c183a136", "report_data.json changed"
D = json.loads(RAW)
# Values whose fourth decimal sits on a rounding boundary, re-read at six or more decimals from the unrounded outputs
# (precise.txt), so that every printed figure is rounded half up from the true value.
from decimal import Decimal, ROUND_HALF_UP
for line in open(f"{HERE}/../results/precise.txt"):
    path, val = line.rsplit(" : ", 1)
    parts = path.split(" / ")
    node = D
    for i, k in enumerate(parts):
        last = i == len(parts) - 1
        if isinstance(node, list):
            k = int(k)
        else:
            k = next(x for x in node if x.replace(" ", "") == k)
        if last:
            node[k] = float(val)
        else:
            node = node[k]
R, C, SPL, V = D["results"], D["countries"], D["split"], D["validation"]
SLUG = "agentic-fork"
DATE = "29 November 2026"
REV_DATE = "13 December 2026"
NAME = dict(ng="Nigeria", ke="Kenya", za="South Africa", gh="Ghana", eg="Egypt", **{"in": "India"}, br="Brazil", us="United States",
            ao="Angola", bw="Botswana", ci="Côte d'Ivoire", et="Ethiopia", ma="Morocco", mz="Mozambique", na="Namibia",
            rw="Rwanda", sn="Senegal", tg="Togo", tz="Tanzania", ug="Uganda", zw="Zimbabwe")
FOCUS = ["ng", "ke", "za", "gh", "eg"]
COMP = ["in", "br", "us"]
CONF = FOCUS + COMP
CONT = ["ao", "bw", "ci", "et", "ma", "mz", "na", "rw", "sn", "tg", "tz", "ug", "zw"]
def P(v, d=1):
    q = (Decimal(repr(v)) * 100).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q}%"
N = lambda v: f"{v:,.0f}"
rng = lambda vals, d=1: f"{P(min(vals), d)} to {P(max(vals), d)}"
GREY = "#8A969C"
GROUP_COL = {c: (TIDE if c in FOCUS else (GOLD if c != "us" else BASALT)) for c in CONF}

# ---------- derived numbers ----------
n_an = sum(R["n"].values())
n_an_conf = sum(R["n"][c] for c in CONF)
cov_total = 84037
leak_n = {c: round(C[c]["commercial_or_service"] * C[c]["dark_social_leakage"]) for c in CONF + CONT}
pool_leak_num = sum(leak_n[c] for c in FOCUS)
pool_leak_den = sum(C[c]["commercial_or_service"] for c in FOCUS)
pool_leak = pool_leak_num / pool_leak_den
t0 = {c: C[c]["tier_share"]["0"] for c in C}
t3 = {c: C[c]["tier_share"]["3"] for c in C}
t3_local = {c: 1 - R["H2"]["point"][c] for c in CONF}
t3_local_ci = {c: (1 - R["H2"]["ci"][c][1], 1 - R["H2"]["ci"][c][0]) for c in CONF}
sw = D["sweep"]
excluded_policy = sw["final"]["refused"] + sw["final"]["unreachable"] + sw["final"]["server_error"]

# ---------- charts ----------
SEGS = [("0", "Tier 0  Robots.txt refusal or bot defence", TIER_COL["0"], "#FFFFFF"), ("1", "Tier 1  Nothing else detected", TIER_COL["1"], BASALT),
        ("2", "Tier 2  Chat signal, no checkout detected", TIER_COL["2"], "#FFFFFF"), ("3", "Tier 3  Structured data + transaction signal", TIER_COL["3"], "#FFFFFF")]
ch_ladder = stacked100([(NAME[c], C[c]["tier_share"]) for c in CONF], SEGS, label_w=92, group_gaps=(5,), min_label=0.012, d=0)
leg_ladder = legend([(s[1], s[2]) for s in SEGS])

ch_walls = hbars([(NAME[c], t0[c]) for c in CONF], label_w=92, xmax=0.30, colours=[GROUP_COL[c] for c in CONF],
                 group_gaps=(5,), ticks=[0, 0.1, 0.2, 0.3])
ch_walls_lf = hbars([(NAME[c], SPL[c]["foreign"]["tier"]["0"]) for c in FOCUS] + [(NAME[c], SPL[c]["local"]["tier"]["0"]) for c in FOCUS],
                    label_w=92, xmax=0.30, colours=[BASALT] * 5 + [TIDE] * 5, group_gaps=(5,), ticks=[0, 0.1, 0.2, 0.3])

ch_leak = dot_ci([(NAME[c], R["H3"]["point"][c], *R["H3"]["ci"][c]) for c in CONF], 0, 0.13, label_w=92,
                 ticks=[0, 0.025, 0.05, 0.075, 0.1, 0.125], tick_fmt=lambda v: P(v, 1 if v * 1000 % 10 else 0),
                 group_gaps=(5,), colours=[GROUP_COL[c] for c in CONF])
ch_leak_lf = hbars([(NAME[c], SPL[c]["local"]["leak"]) for c in CONF], label_w=92, xmax=0.2, colours=[GROUP_COL[c] for c in CONF],
                   group_gaps=(5,), ticks=[0, 0.05, 0.1, 0.15, 0.2],
                   note=[f"·  foreign sites {P(SPL[c]['foreign']['leak'])}" for c in CONF])

ch_pay = None  # drawn after the card counts are loaded: raw fractions, no intervals
ch_chatonly = hbars([(NAME[c], C[c]["chat_only_rail_share"]) for c in CONF], label_w=92, xmax=0.9,
                    colours=[GROUP_COL[c] for c in CONF], group_gaps=(5,), ticks=[0, 0.25, 0.5, 0.75])

ch_pm = dot_ci([(NAME[c], R["H4"]["point"][c], *R["H4"]["ci"][c]) for c in CONF], 0, 0.6, label_w=92,
               ticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], group_gaps=(5,), colours=[GROUP_COL[c] for c in CONF],
               fmt=lambda v: P(v, 0))

ch_ready = dot_ci([(NAME[c], t3_local[c], *t3_local_ci[c]) for c in CONF], 0, 0.17, label_w=92, row_h=13,
                  ticks=[0, 0.05, 0.1, 0.15], group_gaps=(5,), colours=[GROUP_COL[c] for c in CONF])

QCOL = {"Open Agent Economy": TIDE, "Contested": CANOPY, "Social Leapfrog": GOLD, "Agentic Exclusion": "#4A5A62", "Thin cells": "#D4CCC0"}
QORDER = ["Open Agent Economy", "Contested", "Social Leapfrog", "Agentic Exclusion", "Thin cells"]
QTXT = {"Open Agent Economy": "#FFFFFF", "Contested": "#FFFFFF", "Social Leapfrog": "#FFFFFF", "Agentic Exclusion": "#FFFFFF", "Thin cells": BASALT}
ch_fork = stacked100([(NAME[c], D["fork_index"][c]) for c in CONF], [(q, q, QCOL[q], QTXT[q]) for q in QORDER], label_w=92,
                     group_gaps=(5,), min_label=0.05, d=0)
leg_fork = legend([(q, QCOL[q]) for q in QORDER])
FM = D["fork_map"]
pts = []
for cc, j, n, w, reach, chat, q in FM["cells"]:
    pts.append((reach, chat, 3 + 9 * (w ** 0.5), GROUP_COL[cc], None))
ch_scatter = scatter(pts, xmax=0.30, ymax=0.72, xcut=FM["median_reach"], ycut=FM["median_chat"],
                     quad_labels=("Social Leapfrog", "Contested", "Agentic Exclusion", "Open Agent Economy"), h=330,
                     xt=[0, 0.01, 0.05, 0.1, 0.2, 0.3], yt=[0, 0.2, 0.4, 0.6], xsqrt=True, bl_low=0.075,
                     xlab="Share of records serving the journey with structured data + a detected transaction signal (Tier 3)",
                     ylab="Share with a chat signal")
leg_groups = legend([("Five African focus markets", TIDE), ("India and Brazil", GOLD), ("United States", BASALT)])

# ---------- tables ----------
def verdict_pill(v):
    cls = {"supported": "yes", "partly supported": "part", "not supported": "no"}[v]
    return f'<span class="pill {cls}">{v.capitalize()}</span>'

cont_rows = "".join(
    f"<tr><td class='l'>{NAME[c]}</td><td>{N(R['n'][c])}</td><td>{P(t0[c])}</td><td>{P(t3[c])}</td><td>{P(C[c]['dark_social_leakage'])}</td>"
    f"<td>{P(C[c]['agent_payable_share'])}</td><td>{P(C[c]['platform_managed_wall_share'], 0)}</td></tr>"
    for c in sorted(CONT, key=lambda c: -C[c]["dark_social_leakage"]))
conf_rows = "".join(
    f"<tr><td class='l'>{NAME[c]}</td><td>{N(R['n'][c])}</td><td>{P(t0[c])}</td><td>{P(t3[c])}</td><td>{P(C[c]['dark_social_leakage'])}</td>"
    f"<td>{P(C[c]['agent_payable_share'])}</td><td>{P(C[c]['platform_managed_wall_share'], 0)}</td></tr>"
    for c in CONF)

app_rows = "".join(
    f"<tr><td class='l'>{NAME[c]}</td><td>{N(R['n'][c])}</td><td>{N(C[c]['laddered'])}</td><td>{P(C[c]['sovereignty_share'], 0)}</td>"
    f"<td>{P(C[c]['chat_exit'])}</td><td>{P(C[c]['social_exit'], 0)}</td><td>{P(C[c]['llms_txt'])}</td><td>{P(C[c]['no_policy_reading'])}</td></tr>"
    for c in CONF + sorted(CONT, key=lambda c: NAME[c]))

def vrow(label, k, kind="agree"):
    a = V[k]["agreement"]
    return (f"<tr><td class='l'>{label}</td><td>{P(a[0])}</td><td>{P(a[1][0], 0)} to {P(a[1][1], 0)}</td><td>{a[2]}</td>"
            f"<td>{P(V[k]['coder_disagreement'][0], 0)}</td></tr>")
VL = [("Tier", "tier"), ("Chat signal label", "chat_exit"), ("Transaction signal label", "transact"),
      ("Commerce or service structured data", "commerce_schema"), ("Bot defence label", "bot_management"),
      ("Robots.txt agent refusal label", "agent_wall"), ("Local or foreign", "local"), ("Vertical", "vertical"), ("Business model", "business_model")]
val_rows = "".join(vrow(l, k) for l, k in sorted(VL, key=lambda x: -V[x[1]]["agreement"][0]))
JN = sorted(V["journeys"].items(), key=lambda kv: -(kv[1]["p"] or 0))
jour_rows = "".join(f"<tr><td class='l'>{j[0].upper() + j[1:]}</td><td>{P(x['p'], 0)}</td><td>{x['pn']}</td><td>{P(x['r'], 0)}</td>"
                    f"<td>{'Below 0.80' if x['warn'] else ''}</td></tr>" for j, x in JN)

leg_lf = legend([("Foreign sites", BASALT), ("Local sites", TIDE)])
JSHORT = {"restaurant reservations": "restaurant reservations", "event tickets": "event tickets", "travel booking": "travel booking",
          "groceries and household restock": "groceries", "bills and recurring payments": "bills",
          "appointments and calling a business": "appointments", "shopping with price and stock watch": "shopping",
          "forms, budgets and subscriptions": "forms and subscriptions", "merchant payments by mobile money": "mobile money payments",
          "ordering food and goods by chat": "ordering by chat", "government services": "government services",
          "airtime, data and local transport": "airtime and transport"}
placed = {(cc, j) for cc, j, *_ in FM["cells"]}
thin_list = "; ".join(f"{NAME[c]}: " + ", ".join(JSHORT[j] for j in JSHORT if (c, j) not in placed) for c in CONF
                      if any((c, j) not in placed for j in JSHORT))
noncard = {c: 1 - C[c]["agent_payable_share"] for c in ["ke", "gh", "ug", "ci", "sn"]}
unk = {c: (SPL[c]["laddered"] - SPL[c]["local"]["n"] - SPL[c]["foreign"]["n"]) / SPL[c]["laddered"] for c in CONF}
unlab = [C[c]["unlabelled_b"] for c in CONF]

# exploratory ownership check (own_data.json, from own.py on the own_evidence2 table)
OWN = json.load(open(f"{HERE}/../results/own_data.json"))
OC = FOCUS + ["us"]
def orow(label, f):
    return f"<tr><td class='l'>{label}</td>" + "".join(f"<td>{f(OWN[c])}</td>" for c in OC) + "</tr>"
own_rows = "".join([
    orow("Model said local", lambda d: P(d["L"][1] / d["L"][0], 0)),
    orow("Model said foreign", lambda d: P(d["F"][1] / d["F"][0], 0)),
    orow("Model said unknown", lambda d: P(d["U"][1] / d["U"][0], 0)),
])
own_rows2 = "".join([
    orow("Unknown, model labels", lambda d: P(d["U"][0] / d["n"], 0)),
    orow("Unknown, after signs added", lambda d: P(d["X"] / d["n"], 0)),
])
own_rows3 = "".join([
    orow("Tier 0 composite, local sites", lambda d: P(d["xl"][1] / d["xl"][0])),
    orow("Tier 0 composite, foreign sites", lambda d: P(d["xf"][1] / d["xf"][0])),
    orow("Chat signal, no checkout: local commercial sites", lambda d: P(d["xl"][3] / d["xl"][2])),
    orow("Chat signal, no checkout: foreign commercial sites", lambda d: P(d["xf"][3] / d["xf"][2])),
    orow("Local share, H1 agent canon group", lambda d: P(d["h"][0][0] / d["h"][0][1], 0)),
    orow("Local share, H1 comparison group", lambda d: P(d["h"][1][0] / d["h"][1][1], 0)),
])
ev_loc = [OWN[c]["L"][1] / OWN[c]["L"][0] for c in FOCUS]
ev_for = [OWN[c]["F"][1] / OWN[c]["F"][0] for c in FOCUS]
ev_unk = [OWN[c]["U"][1] / OWN[c]["U"][0] for c in FOCUS]
unk_after = [OWN[c]["X"] / OWN[c]["n"] for c in FOCUS]
wl = [OWN[c]["xl"][1] / OWN[c]["xl"][0] for c in FOCUS]
lk = [OWN[c]["xl"][3] / OWN[c]["xl"][2] for c in FOCUS]
gap = lambda h: h[1][0] / h[1][1] - h[0][0] / h[0][1]
gh_gap, gh_reg = gap(OWN["gh"]["h"]), gap(OWN["gh"]["h_reg"])
wf = [OWN[c]["xf"][1] / OWN[c]["xf"][0] for c in FOCUS]
lkf = [OWN[c]["xf"][3] / OWN[c]["xf"][2] for c in FOCUS]
ccs = [OWN[c]["U"][2] / OWN[c]["U"][1] for c in FOCUS]
fcc = max(OWN[c]["F"][2] / OWN[c]["F"][0] for c in FOCUS)

# counts added in version 1.3.0 (v13_data.json, from code/v13.py on the site level data)
V13 = json.load(open(f"{HERE}/../results/v13_data.json"))
W, T3, T2 = V13["walls"], V13["tier3"], V13["tier2_five"]
assert T2["rows"] == pool_leak_num and T2["commercial_rows"] == pool_leak_den and V13["tier2_us"]["rows"] == leak_n["us"]
assert all(abs(T3[c]["original_share"] - t3[c]) < 6e-5 for c in CONF) and all(abs(W[c]["tier0"] / W[c]["laddered"] - t0[c]) < 6e-5 for c in CONF)
r3s = V13["strict_rule"]["h2_agent_actionable_local"]
CARD = V13["card"]
assert all(abs(CARD[c]["card_detected"] / CARD[c]["eligible"] - R["H6a"]["point"][c]) < 6e-5 for c in CONF)
ch_rr = hbars([(NAME[c], W[c]["robots_refusal_share"]) for c in CONF], label_w=92, bar_h=9, gap=3, xmax=0.16,
              colours=[GROUP_COL[c] for c in CONF], group_gaps=(5,), ticks=[0, 0.05, 0.1, 0.15])
ch_bd = hbars([(NAME[c], W[c]["bot_defence_share"]) for c in CONF], label_w=92, bar_h=9, gap=3, xmax=0.16,
              colours=[GROUP_COL[c] for c in CONF], group_gaps=(5,), ticks=[0, 0.05, 0.1, 0.15])
h6 = lambda c: f"{CARD[c]['card_detected']} of {CARD[c]['eligible']}"
ch_pay = hbars([(NAME[c], R["H6a"]["point"][c]) for c in CONF], label_w=92, xmax=1.32, colours=[GROUP_COL[c] for c in CONF],
               group_gaps=(5,), ticks=[0, 0.25, 0.5, 0.75, 1.0], note=[f"·  {h6(c)}" for c in CONF])
assert all(abs(V13["released_rule"]["h2_agent_actionable_local"][c] - t3_local[c]) < 6e-5 for c in CONF)

# ---------- text values ----------
T = dict(
    rev_date=REV_DATE, unread_focus=rng([W[c]["unread_policy"] / W[c]["laddered"] for c in FOCUS]), unread_us=P(W["us"]["unread_policy"] / W["us"]["laddered"]),
    rrr_us=P(W["us"]["robots_refusal_share_readable"]), rrr_focus=rng([W[c]["robots_refusal_share_readable"] for c in FOCUS]), ch_rr=ch_rr, ch_bd=ch_bd, distinct=N(V13["distinct_origins"]), multi=N(V13["origins_in_more_than_one_country"]),
    pm_us1=P(R["H4"]["point"]["us"]), t2_provider=T2["detected_payment_provider"],
    h6_ke=h6("ke"), h6_gh=h6("gh"), h6_us=h6("us"), h6_za=h6("za"),
    h6_cells="".join(f"<td>{CARD[c]['card_detected']}/{CARD[c]['eligible']}</td>" for c in CONF),
    t3b_cells="".join(f"<td>{P(T3[c]['original_share'])}</td>" for c in CONF),
    t3s_cells="".join(f"<td>{P(T3[c]['strict_share'])}</td>" for c in CONF),
    rr_cells="".join(f"<td>{P(W[c]['robots_refusal_share'])}</td>" for c in CONF), t2_distinct=N(T2["distinct_origins"]), t2_rule_label=N(T2["rule_label_payment_in_chat"]),
    t2_service=N(T2["business_model"]["service business"]), t2_store=N(T2["business_model"]["direct merchant store"]),
    t2_market=N(T2["business_model"]["marketplace"]), t2_edu=N(T2["vertical"]["education"]),
    t2_fin=N(T2["vertical"]["finance and payments"]), t2_retail=N(T2["vertical"]["commerce and retail"]),
    rr_us=P(W["us"]["robots_refusal_share"]), rr_focus=rng([W[c]["robots_refusal_share"] for c in FOCUS]),
    bd_us=P(W["us"]["bot_defence_share"]), bd_focus=rng([W[c]["bot_defence_share"] for c in FOCUS]),
    us_t0=N(W["us"]["tier0"]), us_rr_n=N(W["us"]["robots_refusal"]), us_bot_only=N(W["us"]["bot_defence_only"]),
    awnl_focus=rng([W[c]["named_agent_wall_share_laddered"] for c in FOCUS]), awnl_us=P(W["us"]["named_agent_wall_share_laddered"]),
    t3s_focus=rng([T3[c]["strict_share"] for c in FOCUS]), t3s_us=P(T3["us"]["strict_share"]),
    t3_ke=T3["ke"]["original"], t3s_ke=T3["ke"]["strict"], lad_ke=N(T3["ke"]["laddered"]),
    t3_five=T3["five"]["original"], t3_ecom_five=T3["five"]["original"] - T3["five"]["strict"],
    t3_us_n=T3["us"]["original"], t3_ecom_us=T3["us"]["original"] - T3["us"]["strict"],
    r3s_focus=rng([r3s[c] for c in FOCUS]), r3s_us=P(r3s["us"]), h5s_gap=f"{abs(V13['strict_rule']['h5_mean_gap']) * 100:.1f}",
    v_tier_dis1=P(V["tier"]["coder_disagreement"][0]),
    slug=SLUG, date=DATE, n_an=N(n_an), n_an_conf=N(n_an_conf), cov_total=N(cov_total),
    pool_leak=P(pool_leak), pool_leak_num=N(pool_leak_num), pool_leak_den=N(pool_leak_den),
    us_leak_n=leak_n["us"], us_comm=N(C["us"]["commercial_or_service"]),
    t0_focus=rng([t0[c] for c in FOCUS]), t0_us=P(t0["us"]), t0_cont=rng([t0[c] for c in CONT]),
    t3_focus=rng([t3[c] for c in FOCUS]), t3_us=P(t3["us"]),
    aw_focus=rng([C[c]["agent_wall"] for c in FOCUS]), aw_us=P(C["us"]["agent_wall"]),
    awn_focus=rng([C[c]["agent_wall_named"] for c in FOCUS]), awn_us=P(C["us"]["agent_wall_named"]),
    bot_focus=rng([C[c]["blocking_bot_mgmt"] for c in FOCUS]), bot_us=P(C["us"]["blocking_bot_mgmt"]),
    t0_foreign=rng([SPL[c]["foreign"]["tier"]["0"] for c in FOCUS]), t0_local=rng([SPL[c]["local"]["tier"]["0"] for c in FOCUS]),
    t0_us_local=P(SPL["us"]["local"]["tier"]["0"]),
    leak_focus=rng([R["H3"]["point"][c] for c in FOCUS]), leak_us=P(R["H3"]["point"]["us"], 2),
    leak_in=P(R["H3"]["point"]["in"]), leak_br=P(R["H3"]["point"]["br"]), leak_cont=rng([C[c]["dark_social_leakage"] for c in CONT]),
    leak_local=rng([SPL[c]["local"]["leak"] for c in FOCUS]), leak_foreign=rng([SPL[c]["foreign"]["leak"] for c in FOCUS]),
    chat_focus=rng([C[c]["chat_exit"] for c in FOCUS]), chat_us=P(C["us"]["chat_exit"]),
    social_focus=rng([C[c]["social_exit"] for c in FOCUS], 0), social_us=P(C["us"]["social_exit"], 0),
    et_local_leak=P(SPL["et"]["local"]["leak"], 0), tg_local_leak=P(SPL["tg"]["local"]["leak"], 0),
    pay_ke=P(R["H6a"]["point"]["ke"], 0), pay_gh=P(R["H6a"]["point"]["gh"], 0), pay_ng=P(R["H6a"]["point"]["ng"], 0),
    pay_eg=P(R["H6a"]["point"]["eg"], 0), pay_za=P(R["H6a"]["point"]["za"]), pay_us=P(R["H6a"]["point"]["us"], 0),
    pay_in=P(R["H6a"]["point"]["in"]), pay_br=P(R["H6a"]["point"]["br"]), pay_pool=P(R["H6c"]["pooled_focus"]),
    pay_sn=P(C["sn"]["agent_payable_share"], 0), pay_ci=P(C["ci"]["agent_payable_share"], 0), pay_ug=P(C["ug"]["agent_payable_share"], 0),
    chatonly_ng=P(C["ng"]["chat_only_rail_share"], 0), chatonly_ke=P(C["ke"]["chat_only_rail_share"], 0),
    chatonly_gh=P(C["gh"]["chat_only_rail_share"], 0), chatonly_br=P(C["br"]["chat_only_rail_share"], 0),
    card_ng=P(C["ng"]["rails"]["card"]), pic_ng=P(C["ng"]["rails"]["payment in chat"]),
    card_ke=P(C["ke"]["rails"]["card"]), pic_ke=P(C["ke"]["rails"]["payment in chat"]),
    pm_ng=P(R["H4"]["point"]["ng"], 0), pm_ke=P(R["H4"]["point"]["ke"], 0), pm_us=P(R["H4"]["point"]["us"], 0),
    pm_focus=rng([R["H4"]["point"][c] for c in FOCUS], 0), pm_et=P(C["et"]["platform_managed_wall_share"], 0),
    pm_ng_n=C["ng"]["platform_managed_wall"], tw_ng=C["ng"]["training_wall"], pm_us_n=C["us"]["platform_managed_wall"], tw_us=C["us"]["training_wall"],
    tw_focus_min=min(R["H4"]["walls"][c] for c in FOCUS), tw_focus_max=max(R["H4"]["walls"][c] for c in FOCUS),
    r3_eg=P(t3_local["eg"]), r3_gh=P(t3_local["gh"]), r3_ke=P(t3_local["ke"]), r3_za=P(t3_local["za"]), r3_ng=P(t3_local["ng"]),
    r3_us=P(t3_local["us"]), h5_gap=f"{abs(R['H5']['mean_gap']) * 100:.1f}",
    h1_gh=f"{R['H1']['point']['gh'] * 100:.0f}", h1_gh_p=R["H1"]["p_holm"]["gh"],
    llms_focus=rng([C[c]["llms_txt"] for c in FOCUS]), llms_us=P(C["us"]["llms_txt"]),
    sov_focus=rng([C[c]["sovereignty_share"] for c in FOCUS], 0), sov_us=P(C["us"]["sovereignty_share"], 0),
    sov_in=P(C["in"]["sovereignty_share"], 0), sov_br=P(C["br"]["sovereignty_share"], 0),
    robots=N(sw["robots_requests"]), retried=N(sw["retried"]), rec_ok=N(sw["retry"]["ok"]), rec_abs=N(sw["retry"]["absent"]),
    excl_pol=N(excluded_policy), excl_pol_p=P(excluded_policy / sw["robots_requests"]),
    final_ok=N(sw["final"]["ok"]), final_abs=N(sw["final"]["absent"]),
    v_tier=P(V["tier"]["agreement"][0]), v_tier_lo=P(V["tier"]["agreement"][1][0]), v_tier_hi=P(V["tier"]["agreement"][1][1]),
    v_tier_n=V["tier"]["agreement"][2], v_tier_dis=P(V["tier"]["coder_disagreement"][0], 0),
    v_chat=P(V["chat_exit"]["agreement"][0]), v_bm=P(V["business_model"]["agreement"][0]), v_bm_dis=P(V["business_model"]["coder_disagreement"][0], 0),
    v_cs_sens=P(V["commerce_schema"]["sensitivity"][0], 0), v_warn=sum(1 for x in V["journeys"].values() if x["warn"]),
    fi_us_ex=P(D["fork_index"]["us"]["Agentic Exclusion"], 0), fi_us_open=P(D["fork_index"]["us"]["Open Agent Economy"], 0),
    fi_eg_con=P(D["fork_index"]["eg"]["Contested"], 0), fi_br_con=P(D["fork_index"]["br"]["Contested"], 0),
    fi_ke_open=P(D["fork_index"]["ke"]["Open Agent Economy"], 0), fi_gh_open=P(D["fork_index"]["gh"]["Open Agent Economy"], 0),
    fi_ng_ex=P(D["fork_index"]["ng"]["Agentic Exclusion"], 0), fi_ng_sl=P(D["fork_index"]["ng"]["Social Leapfrog"], 0),
    fi_za_ex=P(D["fork_index"]["za"]["Agentic Exclusion"], 0), fm_reach=P(FM["median_reach"]), fm_chat=P(FM["median_chat"]),
    n_cells=len(FM["cells"]),
    ch_ladder=ch_ladder, leg_ladder=leg_ladder, ch_walls=ch_walls, ch_walls_lf=ch_walls_lf, ch_leak=ch_leak, ch_leak_lf=ch_leak_lf,
    ch_pay=ch_pay, ch_chatonly=ch_chatonly, ch_pm=ch_pm, ch_ready=ch_ready, ch_fork=ch_fork, leg_fork=leg_fork,
    ch_scatter=ch_scatter, leg_groups=leg_groups, cont_rows=cont_rows, conf_rows=conf_rows, app_rows=app_rows,
    val_rows=val_rows, jour_rows=jour_rows,
    vH1=verdict_pill(R["H1"]["verdict"]), vH2=verdict_pill(R["H2"]["verdict"]), vH3=verdict_pill(R["H3"]["verdict"]),
    vH4=verdict_pill(R["H4"]["verdict"]), vH5=verdict_pill(R["H5"]["verdict"]), vH6a=verdict_pill(R["H6a"]["verdict"]),
    vH6b=verdict_pill(R["H6b"]["verdict"]), vH6c=verdict_pill(R["H6c"]["verdict"]),
    tw_cells="".join(f"<td>{R['H4']['walls'][c]}</td>" for c in CONF), pm_cells="".join(f"<td>{C[c]['platform_managed_wall']}</td>" for c in CONF),
    wall_f_cells="".join(f"<td>{P(SPL[c]['foreign']['tier']['0'])}</td>" for c in FOCUS + ["us"]),
    wall_l_cells="".join(f"<td>{P(SPL[c]['local']['tier']['0'])}</td>" for c in FOCUS + ["us"]),
    leak_l_cells="".join(f"<td>{P(SPL[c]['local']['leak'])}</td>" for c in CONF),
    leak_f_cells="".join(f"<td>{P(SPL[c]['foreign']['leak'])}</td>" for c in CONF),
    adult=N(cov_total - n_an), leg_lf=leg_lf, thin_list=thin_list, noncard_range=rng(list(noncard.values()), 0),
    unk_focus=rng([unk[c] for c in FOCUS], 0), unk_us=P(unk["us"], 0), unlab_range=f"{min(unlab)} to {max(unlab)}",
    own_rows=own_rows, own_rows2=own_rows2, own_rows3=own_rows3, ev_loc=rng(ev_loc, 0), ev_for=rng(ev_for, 0), ev_unk=rng(ev_unk, 0),
    unk_after=rng(unk_after, 0), wl_after=rng(wl), lk_after=rng(lk), wf_after=rng(wf), lkf_after=rng(lkf), cc_share=rng(ccs, 0), f_cc_max=P(fcc, 0),
    gh_gap2=P(gh_gap, 0).rstrip("%"), gh_reg=P(gh_reg, 0).rstrip("%"), gh_n=f"{OWN['gh']['h'][0][1]}",
    us_ev_l=P(OWN["us"]["L"][1] / OWN["us"]["L"][0], 0), us_ev_f=P(OWN["us"]["F"][1] / OWN["us"]["F"][0], 0),
    title_full="24/7 Agents and the African Web: Where shopping agents may encounter chat: a website study across five African markets",
    meta_desc="On the top 5,000 websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 commercial or service website records showed a WhatsApp or Telegram signal and no web checkout detected by home page rules. The study did not test whether customers could order in chat or whether an agent could complete either path.",
)


def render(pages):
    html = open(f"{HERE}/head.html", encoding="utf-8").read() + open(f"{HERE}/body.html", encoding="utf-8").read()
    for k, v in dict(T, pages=pages).items():
        html = html.replace("{{" + k + "}}", str(v))
    assert "{{" not in html, html[html.find("{{"):html.find("{{") + 60]
    open(f"{HERE}/report.html", "w", encoding="utf-8").write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto("file://" + f"{HERE}/report.html")
        pg.wait_for_timeout(900)
        pg.pdf(path=f"{HERE}/24-7-Agents-African-Web.pdf", format="Letter", print_background=True, prefer_css_page_size=True)
        b.close()


if __name__ == "__main__":
    render("NN")
    import subprocess
    n = int([l for l in subprocess.check_output(["pdfinfo", f"{HERE}/24-7-Agents-African-Web.pdf"], text=True).splitlines() if l.startswith("Pages")][0].split()[-1])
    render(n)
    json.dump({k: v for k, v in T.items() if not k.startswith(("ch_", "leg_")) and not k.endswith("_rows")}, open(f"{HERE}/numbers.json", "w"), indent=1)
    print("built", n, "pages")
