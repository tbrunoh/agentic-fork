# Site level data: 24/7 Agents and the African Web

Tom Bruno (2026). Site level data for 24/7 Agents and the African Web: In five African markets, one commercial website in 14 ends the sale in a chat app. doi:10.5281/zenodo.24659288 · Report: https://tbrunoh.github.io/agentic-fork/ · Code: https://github.com/tbrunoh/agentic-fork · Preregistration: https://osf.io/p6xet

These files hold one record per site, policy check, ownership check and validation call behind every number in the report. All files are gzipped JSON Lines (one JSON object per line) unless noted. Origins are public websites taken from the Chrome UX Report, October 2026, matched to home pages in the November 2026 HTTP Archive mobile crawl.

## Files

| File | Rows | What it holds |
|---|---|---|
| `sites.jsonl.gz` | 75,532 | The analysis dataset: one row per country and origin, adult sites removed. Every confirmatory statistic in `analysis.py` is a function of these fields, and `descriptives.py` runs on this file directly. |
| `labels_vertical.jsonl.gz` | 83,985 | Classifier labels (Claude, first pass): vertical, business model and local or foreign ownership. |
| `labels_journeys.jsonl.gz` | 82,760 | Classifier labels (Claude, second pass): the Critical User Journeys each site serves. |
| `signals.jsonl.gz` | 42,300 | Signals read from each home page and its requests: structured data, checkout, chat and social exits, payment providers, bot management. Keyed by page, shared across countries. |
| `policy.jsonl.gz` | 53,587 | The policy sweep: robots.txt and llms.txt for each origin, the rule for each AI agent, and Cloudflare managed blocks. |
| `ownership_evidence.csv.gz` | 84,037 | The exploratory ownership check added after review: public evidence of a local base in each home page. CSV. |
| `validation/sample.jsonl.gz` | 300 | The stratified validation sample. |
| `validation/opus*.jsonl.gz` | 454 | Raw responses from Claude Opus 5.5 as second coder: an early unsharded run (7 records), the first run in six shards (293, failed calls included) and the batch run (154). The scorer skips failed calls and keeps a parsed response per site. |
| `validation/deepseek_*.jsonl.gz` | 300 | Raw responses from DeepSeek V4.1 Flash on Vertex AI as third coder, in six shards. |
| `results/` | | `results.json` and the three sensitivity runs, `descriptives.json`, `validation.json`, `rg.json` (error corrected estimates), `report_data.json` and `own_data.json` (the ownership check). Plain JSON. |

## Fields in sites.jsonl

| Field | Meaning |
|---|---|
| `cc` | Country code of the Chrome UX Report list (five focus markets ng, ke, za, gh, eg; comparators in, br, us; 13 further African countries) |
| `origin` | Site origin |
| `rank` | Chrome UX Report rank bucket in that country (1,000 or 5,000) |
| `vertical`, `bm` | Vertical and business model from the classifier; null when unlabelled |
| `local` | true for a business based in the country, false for foreign, null when the classifier could not tell |
| `journeys` | Critical User Journeys the site serves; an empty list for none, null when unlabelled |
| `labelled_a`, `labelled_b` | Whether each classifier pass returned a valid label |
| `laddered` | On the readiness ladder (news and media, betting and adult sites are left off) |
| `comm` | Laddered and commercial (business model not media or public service) |
| `tier` | 0 Walled, 1 Brochureware, 2 WhatsApp Cliff, 3 Agent-Actionable; null when not laddered. Rules apply in order 0, 3, 2, 1 |
| `chat`, `social` | A chat exit (WhatsApp or Telegram) or a social exit on the home page |
| `rails` | Payment rails detected: card, mobile money, bank transfer, cash, payment in chat |
| `payable` | A detected provider accepts cards on the merchant checkout |
| `transact` | A way to transact on the web: a detected provider, a cart or checkout, or a structured data action |
| `commerce_schema` | Commerce or service structured data |
| `agent_wall` | robots.txt refuses at least one AI agent (named or by a blanket rule) |
| `agent_wall_named` | robots.txt refuses an AI agent by name |
| `training_wall` | robots.txt refuses a training crawler |
| `pm_wall` | Every training crawler refusal comes from Cloudflare's managed robots.txt lines |
| `bot` | Enterprise bot management detected (Akamai Bot Manager, DataDome, PerimeterX, Kasada) |
| `policy_found`, `reading` | The origin has a sweep record, and its robots.txt could be read (found or absent, not a server error or failed fetch) |
| `llms` | An llms.txt file is present |
| `cf_block` | robots.txt carries Cloudflare's managed block of AI crawlers |
| `adult`, `betting` | Vertical flags (adult rows are removed) |
| `img_ratio` | Image bytes per HTML byte on the home page |
| `has_product_offer` | Product or Offer structured data |

## Fields in ownership_evidence.csv

`cc`, `origin`; `cctld` (the origin ends in the country's domain); `phone` (a phone number with the country dialling code); `addr` (a structured data addressCountry in the country); `cur` (the country's currency); `has_html` (home page HTML was available); `n_docs` (rows collapsed into this record). Evidence of a local base is not proof of ownership.

## Notes

- Labels come from language models, not people. Agreement with two independent coders is reported in the report's Validation section.
- Bot defences show capability, not blocking: HTTP Archive's crawler fetched every analysed page.
- Inputs come from public sources under their own terms, including the HTTP Archive and the Chrome UX Report. Page text and HTML are not redistributed here.

## Licence

© 2026 Tom Bruno, licensed under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
