"""Finish the Opus validation coding through the Message Batches API (osf.io/p6xet).

python3 vbatch.py submit    -> codes every sampled origin without a successful Opus code; writes vbatch.id
python3 vbatch.py status
python3 vbatch.py collect   -> raw_v_claude_batch.jsonl, same record format as validate.py run
"""
import json, glob, os, subprocess, sys, urllib.request

API = "https://api.anthropic.com/v1/messages/batches"
WS = os.environ.get("ANTHROPIC_WORKSPACE", "")


def key():
    return subprocess.check_output(["gcloud", "secrets", "versions", "access", "latest", "--secret=Claude"], text=True).strip()


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"x-api-key": key(), "anthropic-version": "2023-06-01", "anthropic-workspace-id": WS,
                                          "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read().decode()


def done_ids():
    ok = set()
    for g in glob.glob("raw_v_claude*.jsonl"):
        for l in open(g):
            x = json.loads(l)
            if "error" not in x["response"]:
                ok.add(x["id"])
    return ok


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "submit":
        ok = done_ids()
        reqs = [json.loads(l) for l in open("vreq.jsonl")]
        todo = [r for r in reqs if r["id"] not in ok]
        body = {"requests": [{"custom_id": r["id"], "params": {"model": "claude-opus-5-5", "max_tokens": 16000,
                                                               "messages": [{"role": "user", "content": r["text"]}]}} for r in todo]}
        res = json.loads(call("POST", API, body))
        open("vbatch.id", "w").write(res["id"])
        print(res["id"], res["processing_status"], len(todo), "requests")
    elif cmd == "status":
        d = json.loads(call("GET", f"{API}/{open('vbatch.id').read().strip()}"))
        print(d["processing_status"], d["request_counts"])
    elif cmd == "collect":
        meta = {r["id"]: r for r in map(json.loads, open("vreq.jsonl"))}
        d = json.loads(call("GET", f"{API}/{open('vbatch.id').read().strip()}"))
        n = 0
        with open("raw_v_claude_batch.jsonl", "w") as f:
            for line in call("GET", d["results_url"]).splitlines():
                x = json.loads(line)
                m = meta[x["custom_id"]]
                resp = x["result"]["message"] if x["result"]["type"] == "succeeded" else {"error": x["result"]["type"], "body": json.dumps(x["result"])[:2000]}
                f.write(json.dumps({"id": m["id"], "cc": m["cc"], "origin": m["origin"], "response": resp}) + "\n")
                n += "error" not in resp
        print("coded", n)
