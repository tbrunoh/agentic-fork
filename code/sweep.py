"""Policy sweep for osf.io/p6xet: fetch /robots.txt and /llms.txt for each analysable origin.

Registered rules: user agent AgentsAfricaStudy/1.0, up to 5 redirects, 10 second timeout,
401, 403 and 429 count as refused; refused, 5xx and unreachable origins get one retry
24 hours later (run with --retry on the earlier output) and are then excluded and counted.

Usage:
  python3 sweep.py origins.txt out.jsonl
  python3 sweep.py --retry out.jsonl out_retry.jsonl
"""
import asyncio, json, sys, time
import aiohttp

UA = "AgentsAfricaStudy/1.0 (+https://osf.io/p6xet)"
TIMEOUT = aiohttp.ClientTimeout(total=10)
MAX_BODY = 512 * 1024
PATHS = ("/robots.txt", "/llms.txt")
CONCURRENCY = 40


def status_class(code):
    if code is None:
        return "unreachable"
    if code in (401, 403, 429):
        return "refused"
    if code >= 500:
        return "server_error"
    if 200 <= code < 300:
        return "ok"
    if code == 404 or code == 410:
        return "absent"
    return "other_" + str(code)


async def fetch(session, origin, path):
    url = origin.rstrip("/") + path
    rec = {"origin": origin, "path": path, "url": url, "ts": time.time()}
    try:
        async with session.get(url, allow_redirects=True, max_redirects=5) as r:
            body = await r.content.read(MAX_BODY)
            rec.update(code=r.status, final_url=str(r.url), redirects=len(r.history),
                       content_type=r.headers.get("content-type", ""),
                       body=body.decode("utf-8", "replace"))
    except aiohttp.TooManyRedirects:
        rec.update(code=None, error="too_many_redirects")
    except Exception as e:  # timeouts, DNS, TLS, resets
        rec.update(code=None, error=type(e).__name__)
    rec["status_class"] = status_class(rec.get("code"))
    return rec


async def main(targets, out_path):
    sem = asyncio.Semaphore(CONCURRENCY)
    conn = aiohttp.TCPConnector(limit=CONCURRENCY, ttl_dns_cache=300)
    async with aiohttp.ClientSession(headers={"User-Agent": UA}, timeout=TIMEOUT, connector=conn) as s:
        async def one(o, p):
            async with sem:
                return await fetch(s, o, p)
        tasks = [one(o, p) for o, p in targets]
        done = 0
        with open(out_path, "w") as f:
            for coro in asyncio.as_completed(tasks):
                f.write(json.dumps(await coro) + "\n")
                done += 1
                if done % 5000 == 0:
                    print(done, "of", len(tasks), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--retry":
        prev = [json.loads(l) for l in open(sys.argv[2])]
        targets = [(r["origin"], r["path"]) for r in prev
                   if r["status_class"] in ("refused", "server_error", "unreachable")]
        out = sys.argv[3]
    else:
        origins = sorted({l.strip() for l in open(sys.argv[1]) if l.strip()})
        targets = [(o, p) for o in origins for p in PATHS]
        out = sys.argv[2]
    print(len(targets), "requests", flush=True)
    asyncio.run(main(targets, out))
