"""Validation coding for osf.io/p6xet: two model coders on 300 origins.

python3 validate.py sample rows.jsonl              -> sample.jsonl (300 origins, seed fixed)
python3 validate.py build sample.jsonl input.jsonl html.jsonl hosts.jsonl sweep1.jsonl -> vreq.jsonl
python3 validate.py run claude|deepseek            -> raw_v_<coder>.jsonl (resumable)
The Claude key is read from Secret Manager and never printed. DeepSeek V4.1 Flash runs on Vertex AI
(global endpoint) with the Cloud Shell access token; it replaces GPT-6.2 Astra (deviation: OpenAI account without credits).
"""
import json, os, random, subprocess, sys, time, urllib.request, collections

CONF = ["ng", "ke", "za", "gh", "eg", "in", "br", "us"]
WS = os.environ.get("ANTHROPIC_WORKSPACE", "")
MAX_HTML = 600000


def key(name):
    return subprocess.check_output(["gcloud", "secrets", "versions", "access", "latest", f"--secret={name}"], text=True).strip()


def sample(rows_fn):
    rnd = random.Random(20261129)
    rows = [json.loads(l) for l in open(rows_fn)]
    out = []
    for i, c in enumerate(CONF):
        n = 38 if i < 4 else 37  # 4 x 38 + 4 x 37 = 300
        pool = [r for r in rows if r["cc"] == c and r["labelled_a"] and r["labelled_b"]]
        strata = collections.defaultdict(list)
        for r in pool:
            strata["not laddered" if r["tier"] is None else f"tier {r['tier']}"].append(r)
        for s in strata.values():
            rnd.shuffle(s)
        chosen = []
        # at least one origin for each journey the model assigns in this country, where one exists
        seen = set()
        for j in sorted({j for r in pool for j in r["journeys"]}):
            if any(j in r["journeys"] for r in chosen):
                continue
            cands = [r for r in pool if j in r["journeys"] and r["origin"] not in seen]
            if cands:
                pick = rnd.choice(cands)
                chosen.append(pick); seen.add(pick["origin"])
        # fill the rest in proportion to stratum size (largest remainder), counting the journey picks
        tot = len(pool)
        quota = {k: n * len(v) / tot for k, v in strata.items()}
        have = collections.Counter("not laddered" if r["tier"] is None else f"tier {r['tier']}" for r in chosen)
        need = {k: max(0, int(quota[k]) - have[k]) for k in strata}
        left = n - len(chosen) - sum(need.values())
        for k in sorted(strata, key=lambda k: -(quota[k] - int(quota[k])))[:max(0, left)]:
            need[k] += 1
        for k, m in need.items():
            for r in strata[k]:
                if m == 0 or len(chosen) >= n:
                    break
                if r["origin"] not in seen:
                    chosen.append(r); seen.add(r["origin"]); m -= 1
        out += [dict(cc=r["cc"], origin=r["origin"], stratum="not laddered" if r["tier"] is None else f"tier {r['tier']}",
                     stratum_size=len(strata["not laddered" if r["tier"] is None else f"tier {r['tier']}"]), country_pool=tot)
                for r in chosen[:n]]
    with open("sample.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    print(len(out), collections.Counter(r["cc"] for r in out))


def build(sample_fn, input_fn, html_fn, hosts_fn, sweep_fn):
    S = [json.loads(l) for l in open(sample_fn)]
    want = {(r["cc"], r["origin"]) for r in S}
    meta = {(r["cc"], r["origin"]): r for r in map(json.loads, open(input_fn)) if (r["cc"], r["origin"]) in want}
    pages = {m["page"] for m in meta.values()}
    html = {}
    for l in open(html_fn):
        r = json.loads(l)
        if r["page"] in pages and r["page"] not in html:
            html[r["page"]] = r.get("response_body") or ""
    hosts = {r["page"]: r["hosts"] for r in map(json.loads, open(hosts_fn)) if r["page"] in pages}
    tech = {r["page"]: r["technologies"] for r in map(json.loads, open("tech.jsonl")) if r["page"] in pages}
    robots = {}
    origins = {o for _, o in want}
    for l in open(sweep_fn):
        r = json.loads(l)
        if r["path"] == "/robots.txt" and r["origin"] in origins:
            robots[r["origin"]] = (r.get("status_class"), r.get("body", "") if r.get("status_class") == "ok" else "")
    prompts = json.load(open("prompts.json"))
    vprompt = open("validation_prompt.txt").read().strip()
    lists = open("detection_lists.md").read()
    with open("vreq.jsonl", "w") as f:
        for cc, o in sorted(want):
            m = meta[(cc, o)]
            h = html.get(m["page"], "")
            st, rb = robots.get(o, ("not fetched", ""))
            files = (f"id: {m['id']}\norigin: {o}\ncountry code: {cc}\n"
                     f"page title: {m.get('title') or ''}\nmeta description: {m.get('description') or ''}\n"
                     f"headings (h1 to h3): {' | '.join(m.get('headings') or [])}\n\n"
                     f"Technologies HTTP Archive detects: {', '.join(tech.get(m['page'], []))}\n\n"
                     f"Request hosts: {', '.join(hosts.get(m['page'], []))}\n\n"
                     f"robots.txt (policy sweep status {st}):\n{rb}\n\n"
                     f"Home page HTML (November 2026 mobile crawl{', cut at ' + str(MAX_HTML) + ' characters' if len(h) > MAX_HTML else ''}):\n{h[:MAX_HTML]}")
            text = (vprompt + "\n\nReference: Pass A lists\n" + prompts["A"] + "\n\nReference: Pass B list\n" + prompts["B"]
                    + "\n\nReference: detection lists\n" + lists + "\n\nPage and files:\n" + files)
            f.write(json.dumps({"id": m["id"], "cc": cc, "origin": o, "html_chars": len(h), "html_cut": len(h) > MAX_HTML,
                                "text": text}) + "\n")
    print("built", len(want))


def call_claude(text, k):
    body = {"model": "claude-opus-5-5", "max_tokens": 16000, "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
                                 headers={"x-api-key": k, "anthropic-version": "2023-06-01", "anthropic-workspace-id": WS,
                                          "content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read())


def call_openai(text, k):
    body = {"model": "gpt-6.2-astra", "max_output_tokens": 16000, "input": text}
    req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                 headers={"authorization": "Bearer " + k, "content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read())


def call_deepseek(text, k):
    tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
    body = {"model": "deepseek-ai/deepseek-v4.1-flash-maas", "max_tokens": 16000, "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request(VERTEX, data=json.dumps(body).encode(),
                                 headers={"authorization": "Bearer " + tok, "content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())


VERTEX = "https://aiplatform.googleapis.com/v1/projects/YOUR_PROJECT/locations/global/endpoints/openapi/chat/completions"
CALL = {"claude": call_claude, "openai": call_openai, "deepseek": call_deepseek}


def run(coder, limit=None):
    import os, glob
    k = key("Claude") if coder == "claude" else (key("OpenAI") if coder == "openai" else None)
    shard, nsh = int(os.environ.get("SHARD", 0)), int(os.environ.get("NSHARD", 1))
    fn = f"raw_v_{coder}.jsonl" if nsh == 1 else f"raw_v_{coder}_s{shard}.jsonl"
    done = set()
    for g in glob.glob(f"raw_v_{coder}.jsonl") + glob.glob(f"raw_v_{coder}_s*.jsonl"):
        for l in open(g):
            x = json.loads(l)
            if "error" not in x["response"]:
                done.add(x["id"])
    reqs = [json.loads(l) for l in open("vreq.jsonl")]
    if limit:
        reqs = reqs[:int(limit)]
    reqs = [r for i, r in enumerate(reqs) if i % nsh == shard]
    with open(fn, "a") as f:
        for r in reqs:
            if r["id"] in done:
                continue
            for attempt in range(3):
                try:
                    out = CALL[coder](r["text"], k)
                    break
                except urllib.error.HTTPError as e:
                    out = {"error": e.code, "body": e.read().decode()[:2000]}
                    if e.code not in (429, 500, 502, 503, 529):
                        break
                    time.sleep(20 * (attempt + 1))
                except Exception as e:
                    out = {"error": type(e).__name__}
                    time.sleep(20)
            f.write(json.dumps({"id": r["id"], "cc": r["cc"], "origin": r["origin"], "response": out}) + "\n")
            f.flush()
            print(coder, r["id"], "error" in out, flush=True)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "sample":
        sample(sys.argv[2])
    elif c == "build":
        build(*sys.argv[2:7])
    elif c == "run":
        run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
