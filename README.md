# 24/7 Agents and the African Web

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24659288.svg)](https://doi.org/10.5281/zenodo.24659288)

**Where shopping agents may encounter chat: a website study across five African markets**

On the 5,000 most visited websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 sampled commercial or service website records (713 distinct origins; 7.0%; 5.0% to 8.7% by country) showed a WhatsApp or Telegram signal and had no web checkout detected by the home page rules, against 2 of 1,885 (0.11%) in the United States. The study did not test whether customers could order in chat, whether checkout existed elsewhere on the site, or whether an agent could complete either path. A smaller share of laddered records in the five markets had a robots.txt rule that disallowed at least one tracked AI user-agent identifier (4.3% to 6.4% against 8.8%), and fewer showed a detected bot defence (1.9% to 2.7% against 13.7%); neither measure shows how often an agent was blocked; records with structured data and a detected transaction signal are a similar share (1.4% to 3.0% against 2.1%, or 0.9% to 1.6% against 1.2% under a stricter, exploratory rule); a card rail was detected on 88 of 114 eligible records in Kenya and 84 of 112 in Ghana, against 247 of 247 in the United States; and 37% to 50% of detected AI training crawler refusals sat entirely inside Cloudflare marked rules, against 86 of 658 (13.1%). The study reads home pages; it ran no agent and attempted no purchase.

Version 1.3.0 (13 December 2026) is a correction after outside review. Unchanged: every registered result and verdict. Reworded: the title, summary, headlines, chart titles and recommendations, which no longer turn detected signals into claims about sales or about what agents can do. New descriptive analyses, not registered: distinct origins, the make-up of the chat group, robots.txt refusals apart from bot defences as shares of laddered records, a stricter Tier 3 rule, the card counts and two dated observations of the US records (`results/observations_2026-12-12.md`). Removed: the chart of sites whose only rail is the chat label, the recommendations page, and shares of all analysed records for robots.txt refusals. Version 1.2.1 stays available at [doi.org/10.5281/zenodo.25028865](https://doi.org/10.5281/zenodo.25028865) and at its own [release](https://github.com/tbrunoh/agentic-fork/releases/tag/v1.2.1). The added counts come from `code/v13.py`, which writes `results/v13_data.json` from the released site level data. Version 1.3.1 changes the report cover only: the author and date sit under the title.

The 24/7 agents are the AI agents that keep working when their owner is away, booking, buying and paying on a person's behalf: Google's Tasks in Gemini, Meta's Muse, OpenAI's dots, Anthropic's Claude Duet and SpaceXSI's Grok Bot, all launched in 2026. As checked on 29 November 2026, none named an African launch market: all five reached African users only through paid plans or not at all, while Meta offered its Business Agent, free to start, to businesses worldwide on WhatsApp. This study runs none of them; it counts signals on pages such agents might visit.

Original research by [Tom Bruno](https://tbrunoh.github.io/), 29 November 2026. Read the report: [paper/24-7-Agents-African-Web.pdf](paper/24-7-Agents-African-Web.pdf) or the [web version](https://tbrunoh.github.io/agentic-fork/). Preregistered on the Open Science Framework: [osf.io/p6xet](https://osf.io/p6xet).

## Findings

The study measured the top 5,000 origins by Chrome UX Report popularity in 21 countries (75,532 country and origin records holding 39,998 distinct origins): five African focus markets (Nigeria, Kenya, South Africa, Ghana, Egypt), three comparators (India, Brazil, the United States) and 13 further African countries. Each record was placed on a four step ladder set by detected signals, labelled for the 12 registered Critical User Journeys, and matched to the payment rails detected on its home page. No agent was run and no purchase was attempted.

| | Five African markets | United States |
|---|---|---|
| A robots.txt rule disallows at least one tracked AI user-agent identifier (share of laddered records) | 4.3% to 6.4% | 8.8% |
| Enterprise bot defence detected (share of laddered records) | 1.9% to 2.7% | 13.7% |
| Tier 0 composite of the two (registered) | 6.2% to 8.6% | 22.3% |
| Tier 3, registered as Agent-Actionable: commerce structured data and a detected transaction signal | 1.4% to 3.0% | 2.1% |
| Commercial or service records with a WhatsApp or Telegram signal and no detected web checkout (registered as the Dark Social Leakage Rate) | 5.0% to 8.7% (777 of 11,042) | 2 of 1,885 |
| Eligible records with a card rail detected (registered as the Agent Payable Share) | Kenya 88 of 114, Ghana 84 of 112 | 247 of 247 |
| Records with a training crawler refusal that have it entirely inside Cloudflare marked rules (registered as the Platform Managed Wall Share) | 37% to 50% | 86 of 658 (13.1%) |

Registered hypotheses: H1 not supported, H2 not supported, H3 supported, H4 supported, H5 not supported, H6a supported, H6b supported, H6c supported. Every verdict is unchanged in three registered sensitivity analyses. The report lists every departure from the registration, including the second validation coder (DeepSeek V4.1 Flash on Vertex AI in place of GPT-6.2 Astra).

## Contents

| Folder | What |
|---|---|
| `paper/` | The report (PDF) |
| `registration/` | The research plan, detection lists and classification prompts attached to the registration (PDF) |
| `code/` | BigQuery extraction (`labels_input.sql`, `signals.sql`, `gen_signals.py`), the policy sweep (`sweep.py`) and robots.txt reader (`robots_parse.py`), classification (`classify.py`, `prompts.json`), validation (`validate.py`, `vbatch.py`, `validate_score.py`), the confirmatory analysis (`analysis.py`), descriptives and the Agentic Fork Map (`descriptives.py`), error correction (`rg.py`), the report extract (`report_data.py`), and the exploratory ownership check added after review (`own_evidence.sql`, then `own.py`, which writes `results/own_data.json`), and the counts added in version 1.3.0 (`v13.py`, which writes `results/v13_data.json`) |
| `data/` | Site level data: one record per site (`sites.jsonl.gz`, the analysis dataset), the classifier labels, home page signals, the policy sweep, the ownership evidence and the raw validation responses, with a data dictionary in `data/README.md` |
| `results/` | `report_data.json`, every number in the report; `precise.txt`, values re-read at six decimals where the fourth decimal sits on a rounding boundary; `own_data.json`, the ownership check; `v13_data.json`, the counts added in version 1.3.0; and `observations_2026-12-12.md`, two home pages opened on that day |
| `report/` | The report build: `build.py` writes the PDF with headless Chromium; `build_web.py` writes the web page |

## Reproduce

Replace `YOUR_PROJECT` and `YOUR_BUCKET` with your own Google Cloud project and Cloud Storage bucket. Model keys are read from Secret Manager (`Claude`); set `ANTHROPIC_WORKSPACE` if your key belongs to a workspace. DeepSeek V4.1 Flash runs on Vertex AI with your gcloud credentials.

1. Build the frame from `chrome-ux-report.materialized.country_summary` (yyyymm 202610, rank 5,000 or better) and run the SQL in `code/` against the public `httparchive` tables for the 2026-11-01 mobile crawl.
2. Run `python3 code/sweep.py` for robots.txt and llms.txt, then `--retry`, then `code/robots_parse.py` on both files.
3. Run `code/classify.py` (Pass A and Pass B), then `code/final.sh` for the analysis, sensitivity analyses and descriptives.
4. Validation: `code/validate.py sample`, `build`, `run deepseek`, `code/vbatch.py submit` and `collect`, then `code/vfinish.sh`.
5. `code/report_data.py` writes `results/report_data.json`, and `python code/v13.py` writes `results/v13_data.json` from `data/sites.jsonl.gz` and `data/signals.jsonl.gz` with no cloud access. To recompute the descriptive results without BigQuery, run `code/descriptives.py` on the unzipped `data/sites.jsonl.gz`; every confirmatory statistic in `code/analysis.py` is a function of the fields in that file. `report/build.py` builds the PDF (`npm install` in `report/` first for the fonts).

## The crawler

The policy sweep identified itself as `AgentsAfricaStudy/1.0 (+https://osf.io/p6xet)`. It requested /robots.txt and /llms.txt once per origin from the United States in late November 2026, with one retry for refused, unreachable or server error responses. It is not running now. Questions about the crawler: [Contact](mailto:maintainers@korext.com)

## Scope and conflicts

The author works at Google. This is personal research using public data and public models only, with no Google internal data, and it was not commissioned by Google. Queries ran in a Google Cloud project of the author's company, Korext, which is not a subject of the study, and the author paid all costs. Apart from his employment and equity compensation at Google and his ownership of Korext, the author holds no financial interest in any company named in this report.

## Cite

Tom Bruno (2026). *Where shopping agents may encounter chat: a website study across five African markets.* Version 1.3.1. https://tbrunoh.github.io/agentic-fork/. Data and code: [doi:10.5281/zenodo.24659288](https://doi.org/10.5281/zenodo.24659288), the DOI for all versions, which resolves to the latest; this version is the [v1.3.1 release](https://github.com/tbrunoh/agentic-fork/releases/tag/v1.3.1). Preregistration: https://osf.io/p6xet

Text, figures and data are under CC BY 4.0 (see `LICENSE-CONTENT.md`); code is under Apache 2.0 (see `LICENSE`).
