"""Frozen classifier for osf.io/p6xet (Claude Haiku 5.5, Message Batches API).

Usage:
  python3 classify.py submit A|B input.jsonl [ids_file]   # writes batch id to batch_<pass>.id
  python3 classify.py collect A|B input.jsonl              # writes raw_<pass>.jsonl and labels_<pass>.jsonl
The API key is read from Secret Manager (secret Claude) at run time and never printed.
"""
import json, os, subprocess, sys, time, urllib.request

PROMPTS = json.load(open("prompts.json"))
COUNTRY = {"ng": "Nigeria", "ke": "Kenya", "za": "South Africa", "gh": "Ghana", "eg": "Egypt", "in": "India",
           "br": "Brazil", "us": "United States", "bw": "Botswana", "na": "Namibia", "zw": "Zimbabwe",
           "rw": "Rwanda", "tz": "Tanzania", "ug": "Uganda", "tg": "Togo", "sn": "Senegal",
           "ci": "Cote d'Ivoire", "et": "Ethiopia", "ma": "Morocco", "ao": "Angola", "mz": "Mozambique"}
VERTICALS = {"commerce and retail", "groceries", "food", "travel and hospitality", "transport", "events",
             "finance and payments", "telecoms and utilities", "health", "education", "government", "jobs",
             "news and media", "betting and gambling", "adult", "other"}
MODELS = {"direct merchant store", "marketplace", "booking or aggregator platform", "classifieds",
          "service business", "subscription or utility account", "fintech or wallet", "media",
          "public service", "brochure site"}
JOURNEYS = {"restaurant reservations", "event tickets", "travel booking", "groceries and household restock",
            "bills and recurring payments", "appointments and calling a business",
            "shopping with price and stock watch", "forms, budgets and subscriptions",
            "merchant payments by mobile money", "ordering food and goods by chat", "government services",
            "airtime, data and local transport"}
API = "https://api.anthropic.com/v1/messages/batches"


def key():
    return subprocess.check_output(["gcloud", "secrets", "versions", "access", "latest", "--secret=Claude"],
                                   text=True).strip()


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"x-api-key": key(), "anthropic-version": "2023-06-01", "anthropic-workspace-id": os.environ.get("ANTHROPIC_WORKSPACE", ""),
                                          "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read().decode()


def cut(s, n=300):
    return (s or "")[:n]


def block(r, p):
    lines = ["id: " + r["id"], "origin: " + r["origin"], "country: " + COUNTRY[r["cc"]],
             "page title: " + cut(r.get("title")), "meta description: " + cut(r.get("description")),
             "headings (h1 to h3): " + " | ".join(cut(h) for h in (r.get("headings") or [])[:20])]
    if p == "A":
        lines += ["schema.org types: " + ", ".join(r.get("schema_types") or []),
                  "technologies: " + ", ".join(r.get("technologies") or [])]
    return "\n".join(lines)


def requests_for(rows, p):
    out = []
    for i in range(0, len(rows), 50):
        grp = rows[i:i + 50]
        text = PROMPTS[p] + "\n\n" + "\n\n".join(block(r, p) for r in grp)
        out.append({"custom_id": f"{p}-{i // 50:05d}", "params": {
            "model": "claude-haiku-5-5", "max_tokens": 16000, "output_config": {"effort": "low"},
            "messages": [{"role": "user", "content": text}]}})
    return out


def parse(text):
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1].rsplit("```", 1)[0]
    try:
        v = json.loads(t)
    except json.JSONDecodeError:
        s, e = t.find("["), t.rfind("]")
        v = json.loads(t[s:e + 1])
    return v if isinstance(v, list) else [v]


def valid(o, p):
    if p == "A":
        return (o.get("vertical") in VERTICALS and o.get("business_model") in MODELS
                and o.get("local") in (True, False, "unknown", "true", "false"))
    j = o.get("critical_user_journeys")
    return isinstance(j, list) and all(x in JOURNEYS for x in j)


if __name__ == "__main__":
    if sys.argv[1] == "export":
        from google.cloud import bigquery
        q = "SELECT * FROM `YOUR_PROJECT.agentic_fork.labels_input` ORDER BY id"
        with open(sys.argv[2], "w") as f:
            for r in bigquery.Client(project="YOUR_PROJECT").query(q).result(page_size=10000):
                f.write(json.dumps(dict(r), default=str) + "\n")
        sys.exit()
    cmd, p, inp = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = [json.loads(l) for l in open(inp)]
    if len(sys.argv) > 4:
        keep = set(open(sys.argv[4]).read().split())
        rows = [r for r in rows if r["id"] in keep]
    if cmd == "test":
        req = requests_for(rows[:5], p)[0]["params"]
        r = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(req).encode(),
                                   headers={"x-api-key": key(), "anthropic-version": "2023-06-01", "anthropic-workspace-id": os.environ.get("ANTHROPIC_WORKSPACE", ""),
                                            "content-type": "application/json"})
        out = json.loads(urllib.request.urlopen(r, timeout=300).read())
        text = "".join(c.get("text", "") for c in out["content"] if c["type"] == "text")
        print(text[:3000]); print(out.get("usage"))
        objs = parse(text)
        print("valid", sum(valid(o, p) and o.get("id") in {x["id"] for x in rows[:5]} for o in objs), "of 5")
    elif cmd == "submit":
        reqs = requests_for(rows, p)
        res = json.loads(call("POST", API, {"requests": reqs}))
        open(f"batch_{p}.id", "w").write(res["id"])
        print(res["id"], res["processing_status"], len(reqs), "requests")
    elif cmd == "status":
        bid = open(f"batch_{p}.id").read().strip()
        print(call("GET", f"{API}/{bid}"))
    elif cmd == "collect":
        bid = open(f"batch_{p}.id").read().strip()
        meta = json.loads(call("GET", f"{API}/{bid}"))
        raw = call("GET", meta["results_url"])
        open(f"raw_{p}_{bid}.jsonl", "w").write(raw)
        got, bad = {}, set(r["id"] for r in rows)
        for line in raw.splitlines():
            res = json.loads(line)
            if res["result"]["type"] != "succeeded":
                continue
            text = "".join(c.get("text", "") for c in res["result"]["message"]["content"] if c["type"] == "text")
            try:
                for o in parse(text):
                    if isinstance(o, dict) and o.get("id") in bad and valid(o, p):
                        got[o["id"]] = o
            except Exception:
                pass
        bad -= set(got)
        with open(f"labels_{p}.jsonl", "a") as f:
            for o in got.values():
                f.write(json.dumps(o) + "\n")
        open(f"retry_{p}.ids", "w").write("\n".join(sorted(bad)))
        print("labelled", len(got), "failed", len(bad))
