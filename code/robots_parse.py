"""Read the policy sweep by the registered rules (osf.io/p6xet) and write one row per origin.

Usage: python3 robots_parse.py sweep1.jsonl [sweep_retry.jsonl] > policy.jsonl
RFC 9309: the most specific matching user agent group applies, groups naming the same agent are merged,
the longest matching rule wins and Allow wins a tie. A site wide disallow means path / is disallowed.
"""
import json, re, sys

AGENT = ["ChatGPT-User", "OAI-SearchBot", "Claude-User", "Claude-SearchBot", "Claude-Agent",
         "Meta-ExternalFetcher", "Meta-WebIndexer", "Google-Agent"]
TRAIN = ["GPTBot", "ClaudeBot", "CCBot", "Amazonbot", "Bytespider", "Meta-ExternalAgent",
         "Google-Extended", "Applebot-Extended"]
CF = [("# begin cloudflare managed content", "# end cloudflare managed content"),
      ("# begin cloudflare bot preference sync", "# end cloudflare bot preference sync")]


def cf_lines(lines):
    inside, out, end = False, set(), None
    for i, raw in enumerate(lines):
        low = raw.strip().lower()
        if not inside:
            for b, e in CF:
                if low.startswith(b):
                    inside, end = True, e
                    break
            if inside:
                out.add(i)
        else:
            out.add(i)
            if low.startswith(end):
                inside = False
    return out


def parse(body):
    lines = body.splitlines()
    groups, cur, last_rule = [], None, False
    for i, raw in enumerate(lines):
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if cur is None or last_rule:
                cur = {"agents": [], "rules": []}
                groups.append(cur)
                last_rule = False
            cur["agents"].append(v.lower())
        elif k in ("allow", "disallow") and cur is not None:
            last_rule = True
            if v:
                cur["rules"].append((k == "allow", v, i))
    return lines, groups


def matches(pattern, path="/"):
    rx = "^" + "".join(".*" if c == "*" else ("$" if c == "$" and n == len(pattern) - 1 else re.escape(c))
                       for n, c in enumerate(pattern))
    return re.match(rx, path) is not None


def decide(groups, token):
    t = token.lower()
    named = [g for g in groups if any(a == t or a.split("/")[0] == t for a in g["agents"])]
    star = False
    if not named:
        named = [g for g in groups if "*" in g["agents"]]
        star = bool(named)
    best = None
    for g in named:
        for allow, pat, line in g["rules"]:
            if matches(pat):
                key = (len(pat), allow)
                if best is None or key > best[0]:
                    best = (key, allow, line)
    if best is None or best[1]:
        return False, False, None
    return True, star, best[2]


def row(origin, robots, llms):
    r = {"origin": origin, "robots_class": robots["status_class"], "robots_code": robots.get("code"),
         "llms_class": llms["status_class"] if llms else None,
         "llms_present": bool(llms and llms["status_class"] == "ok" and "html" not in llms.get("content_type", "").lower()
                              and not llms.get("body", "").lstrip().lower().startswith(("<!doctype", "<html")))}
    reading = robots["status_class"] in ("ok", "absent") or robots["status_class"].startswith("other_")
    r["policy_reading"] = reading
    body = robots.get("body", "") if robots["status_class"] == "ok" else ""
    lines, groups = parse(body)
    cf = cf_lines(lines)
    r["cf_block"] = bool(cf)
    for tok in AGENT + TRAIN:
        d, star, line = decide(groups, tok) if reading else (False, False, None)
        key = tok.lower().replace("-", "_")
        r["dis_" + key] = d
        r["star_" + key] = d and star
        r["cf_" + key] = d and line in cf
    r["agent_wall"] = any(r["dis_" + t.lower().replace("-", "_")] for t in AGENT)
    r["agent_wall_named"] = any(r["dis_" + t.lower().replace("-", "_")] and not r["star_" + t.lower().replace("-", "_")] for t in AGENT)
    tw = [t.lower().replace("-", "_") for t in TRAIN if r["dis_" + t.lower().replace("-", "_")]]
    r["training_wall"] = bool(tw)
    r["platform_managed_wall"] = bool(tw) and all(r["cf_" + t] for t in tw)
    r["agent_wall_platform"] = r["agent_wall"] and all(r["cf_" + t.lower().replace("-", "_")] for t in AGENT
                                                       if r["dis_" + t.lower().replace("-", "_")])
    return r


if __name__ == "__main__":
    recs = {}
    for fn in sys.argv[1:]:
        for l in open(fn):
            x = json.loads(l)
            recs[(x["origin"], x["path"])] = x  # a later file (the retry) replaces the first reading
    origins = sorted({o for o, _ in recs})
    for o in origins:
        print(json.dumps(row(o, recs[(o, "/robots.txt")], recs.get((o, "/llms.txt")))))
