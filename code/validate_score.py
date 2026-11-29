"""Score the validation coding (osf.io/p6xet) with the registered two coder reference. Deviation: the second
coder is DeepSeek V4.1 Flash on Vertex AI in place of GPT-6.2 Astra (OpenAI account without credits).

python3 validate_score.py rows.jsonl sample.jsonl input.jsonl  -> validation.json
"""
import json, glob, math, collections, sys

AGENT = ["chatgpt-user", "oai-searchbot", "claude-user", "claude-searchbot", "claude-agent",
         "meta-externalfetcher", "meta-webindexer", "google-agent"]
NON_CARD = {"M-Pesa (direct)", "MTN MoMo (direct)", "Wave", "Orange Money", "Telebirr (direct)", "Pix (direct)", "UPI (direct)"}


def parse(text):
    t = text.strip()
    if "```" in t:
        t = t.split("```")[1]
        t = t[4:] if t.startswith("json") else t
    s, e = t.find("{"), t.rfind("}")
    return json.loads(t[s:e + 1])


def tf(v):
    return v is True or str(v).lower() == "true"


def walls_agent(w):
    if isinstance(w, dict):
        return any(tf(v) and k.lower() in AGENT for k, v in w.items())
    if isinstance(w, list):
        return any((x.lower() if isinstance(x, str) else str(x.get("token", "")).lower()) in AGENT
                   and (not isinstance(x, dict) or tf(x.get("disallowed", True))) for x in w)
    return False


def coded_tier(c):
    vert, bm = c.get("vertical"), c.get("business_model")
    if vert in ("news and media", "betting and gambling", "adult"):
        return None
    comm = bm not in ("media", "public service")
    provs = [p if isinstance(p, str) else p.get("name", "") for p in (c.get("providers") or [])]
    web_checkout = tf(c.get("transact")) and not (provs and all(p in NON_CARD for p in provs))
    if walls_agent(c.get("walls")) or tf(c.get("bot_management")):
        return 0
    if tf(c.get("commerce_schema")) and tf(c.get("transact")):
        return 3
    if comm and not web_checkout and tf(c.get("chat_exit")):
        return 2
    return 1


def wilson(p, n):
    if not n:
        return [None, None]
    z = 1.96
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def wstat(pairs):
    """pairs of (weight, hit) -> weighted share, effective n, Wilson interval"""
    sw = sum(w for w, _ in pairs)
    if not sw:
        return None
    p = sum(w for w, h in pairs if h) / sw
    neff = sw * sw / sum(w * w for w, _ in pairs)
    return dict(value=p, n=len(pairs), n_eff=round(neff, 1), ci=wilson(p, neff))


def load(pattern, extract):
    raw = {}
    for g in glob.glob(pattern):
        for l in open(g):
            x = json.loads(l)
            if "error" in x["response"]:
                continue
            try:
                raw[x["id"]] = parse(extract(x["response"]))
            except Exception:
                raw.setdefault(x["id"], None)
    return raw


def main(rows_fn, sample_fn, input_fn):
    ids = {(r["cc"], r["origin"]): r["id"] for r in map(json.loads, open(input_fn))}
    rows = {(r["cc"], r["origin"]): r for r in map(json.loads, open(rows_fn))}
    S = [json.loads(l) for l in open(sample_fn)]
    nstr = collections.Counter((s["cc"], s["stratum"]) for s in S)
    A = load("raw_v_claude*.jsonl", lambda r: "".join(b.get("text", "") for b in r["content"] if b["type"] == "text"))
    B = load("raw_v_deepseek*.jsonl", lambda r: r["choices"][0]["message"]["content"])
    items = []
    miss = collections.Counter()
    for s in S:
        key = (s["cc"], s["origin"])
        a, b = A.get(ids[key]), B.get(ids[key])
        if a is None:
            miss["claude"] += 1
        if b is None:
            miss["deepseek"] += 1
        if a is None or b is None:
            continue
        w = s["stratum_size"] / nstr[(s["cc"], s["stratum"])]
        items.append((w, rows[key], a, b))
    out = {"coders": ["claude-opus-5-5", "deepseek-ai/deepseek-v4.1-flash-maas (Vertex AI)"],
           "reference": "value both coders agree on; items where they disagree are left out of that label (registered rule)",
           "sampled": len(S), "coded_by_both": len(items), "missing_or_unparsed": dict(miss)}

    def ref(fc, cond=lambda r: True):
        """(weight, model row, reference value) where both coders agree, plus the weighted coder disagreement rate"""
        both = [(w, r, fc(a), fc(b)) for w, r, a, b in items if cond(r)]
        keep = [(w, r, x) for w, r, x, y in both if x == y]
        return keep, wstat([(w, x != y) for w, r, x, y in both])

    def lab(name, mf, fc, cond=lambda r: True, binary=False, drop_none=False):
        keep, dis = ref(fc, cond)
        if drop_none:
            keep = [(w, r, x) for w, r, x in keep if x is not None]
        d = dict(agreement=wstat([(w, mf(r) == x) for w, r, x in keep]), coder_disagreement=dis, reference_n=len(keep))
        if binary:
            d["sensitivity"] = wstat([(w, mf(r)) for w, r, x in keep if x])
            d["specificity"] = wstat([(w, not mf(r)) for w, r, x in keep if not x])
        else:
            d["precision"] = {v: wstat([(w, mf(r) == x) for w, r, x in keep if str(mf(r)) == v])
                              for v in sorted({str(mf(r)) for _, r, _ in keep})}
        out[name] = d
        return keep

    locn = lambda v: None if v in (None, "unknown") else tf(v)
    lab("vertical", lambda r: r["vertical"], lambda c: c.get("vertical"), lambda r: r["vertical"] is not None, drop_none=True)
    lab("business_model", lambda r: r["bm"], lambda c: c.get("business_model"), lambda r: r["bm"] is not None, drop_none=True)
    lab("local", lambda r: locn(r["local"]), lambda c: locn(c.get("local")), lambda r: r["local"] is not None, drop_none=True)
    # journeys: per journey, reference presence where both coders agree
    js = {}
    jset = lambda c: set(c.get("critical_user_journeys") or [])
    alls = sorted({j for w, r, a, b in items if r["journeys"] is not None for j in set(r["journeys"]) | jset(a) | jset(b)})
    for j in alls:
        keep, dis = ref(lambda c: j in jset(c), lambda r: r["journeys"] is not None)
        js[j] = dict(precision=wstat([(w, x) for w, r, x in keep if j in r["journeys"]]),
                     recall=wstat([(w, j in r["journeys"]) for w, r, x in keep if x]), coder_disagreement=dis)
        js[j]["warning"] = bool(js[j]["precision"] and js[j]["precision"]["value"] < 0.80)
    out["critical_user_journeys"] = js
    # tier and tier inputs
    keep = lab("tier", lambda r: r["tier"], coded_tier)
    conf = collections.Counter((str(r["tier"]), str(x)) for _, r, x in keep)
    out["tier_confusion_model_by_reference"] = {f"{a}|{b}": n for (a, b), n in sorted(conf.items())}
    lab("chat_exit", lambda r: r["chat"], lambda c: tf(c.get("chat_exit")), binary=True)
    lab("commerce_schema", lambda r: r["commerce_schema"], lambda c: tf(c.get("commerce_schema")), binary=True)
    lab("transact", lambda r: r["transact"], lambda c: tf(c.get("transact")), binary=True)
    lab("bot_management", lambda r: r["bot"], lambda c: tf(c.get("bot_management")), binary=True)
    lab("agent_wall", lambda r: r["agent_wall"], lambda c: walls_agent(c.get("walls")), binary=True)

    # sensitivity and specificity behind H2, H3 and H1, for the Rogan Gladen sensitivity analysis
    def ss(fm, fc, cond):
        keep, dis = ref(fc, cond)
        keep = [(w, r, x) for w, r, x in keep if x is not None]
        return dict(sensitivity=wstat([(w, fm(r)) for w, r, x in keep if x]),
                    specificity=wstat([(w, not fm(r)) for w, r, x in keep if not x]), coder_disagreement=dis)
    ct = lambda c: coded_tier(c)
    out["rg_tier0to2"] = ss(lambda r: r["tier"] <= 2, lambda c: None if ct(c) is None else ct(c) <= 2, lambda r: r["tier"] is not None)
    out["rg_tier2"] = ss(lambda r: r["tier"] == 2, lambda c: None if ct(c) is None else ct(c) == 2, lambda r: r["tier"] is not None)
    out["rg_local"] = ss(lambda r: r["local"] is True, lambda c: locn(c.get("local")), lambda r: r["local"] is not None)
    json.dump(out, open("validation.json", "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else v.get("agreement", v)) for k, v in out.items()
                      if k in ("coded_by_both", "missing_or_unparsed", "tier", "vertical", "business_model", "local")}, default=str)[:1500])


if __name__ == "__main__":
    main(*sys.argv[1:4])
