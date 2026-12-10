# 24/7 Agents and the African Web

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24659288.svg)](https://doi.org/10.5281/zenodo.24659288)

**In five African markets, one commercial website in 14 ends the sale in a chat app. In the United States, 2 of 1,885 do.**

The AI agents that shop for people are built for web checkout and card payment. Across the 5,000 most visited websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 commercial sites send buyers to WhatsApp or Telegram with no web checkout. Fewer sites than in the United States refuse AI agents or run bot defences; the sale is where agents would stop. In Kenya, 13% of local commercial sites take the order in a chat, and nearly a quarter of sites serving a Critical User Journey with a payment rail other than chat do not accept cards, the only method the agent wallets in this study document.

The 24/7 agents are the AI agents that keep working when their owner is away, booking, buying and paying on a person's behalf: Google's Tasks in Gemini, Meta's Muse, OpenAI's dots, Anthropic's Claude Duet and SpaceXSI's Grok Bot, all launched in 2026. None names an African launch market: all five reach African users only through paid plans or not at all, while Meta offers its Business Agent, free to start, to businesses worldwide on WhatsApp. This study runs none of them; it measures what they would meet on the web.

Original research by [Tom Bruno](https://tbrunoh.github.io/), 29 November 2026. Read the report: [paper/24-7-Agents-African-Web.pdf](paper/24-7-Agents-African-Web.pdf) or the [web version](https://tbrunoh.github.io/agentic-fork/). Preregistered on the Open Science Framework: [osf.io/p6xet](https://osf.io/p6xet).

## Findings

The study measured the top 5,000 origins by Chrome UX Report popularity in 21 countries (75,532 analysable home pages): five African focus markets (Nigeria, Kenya, South Africa, Ghana, Egypt), three comparators (India, Brazil, the United States) and 13 further African countries. Each site was placed on a four step ladder of agent readiness, labelled for the 12 Critical User Journeys agents are built for, and matched to the payment rails behind its checkout. No agent was run.

| | Five African markets | United States |
|---|---|---|
| Walled to AI agents (Tier 0: robots.txt refusal or enterprise bot defences) | 6.2% to 8.6% | 22.3% |
| Agent-Actionable (Tier 3: commerce structured data and a way to transact) | 1.4% to 3.0% | 2.1% |
| Dark Social Leakage Rate (commercial sites with a WhatsApp or Telegram exit and no web checkout) | 5.0% to 8.7% | 0.11% |
| Agent Payable Share (sites serving a Critical User Journey with a non chat payment rail that accept cards) | Kenya 77%, Ghana 75%, South Africa 99.6% | 100% |
| Platform Managed Wall Share (AI training walls inside a Cloudflare managed block) | 37% to 50% | 13% |

Registered hypotheses: H1 not supported, H2 not supported, H3 supported, H4 supported, H5 not supported, H6a supported, H6b supported, H6c supported. Every verdict is unchanged in three registered sensitivity analyses. The report lists every departure from the registration, including the second validation coder (DeepSeek V4.1 Flash on Vertex AI in place of GPT-6.2 Astra).

## Contents

| Folder | What |
|---|---|
| `paper/` | The report (PDF) |
| `registration/` | The research plan, detection lists and classification prompts attached to the registration (PDF) |
| `code/` | BigQuery extraction (`labels_input.sql`, `signals.sql`, `gen_signals.py`), the policy sweep (`sweep.py`) and robots.txt reader (`robots_parse.py`), classification (`classify.py`, `prompts.json`), validation (`validate.py`, `vbatch.py`, `validate_score.py`), the confirmatory analysis (`analysis.py`), descriptives and the Agentic Fork Map (`descriptives.py`), error correction (`rg.py`), the report extract (`report_data.py`), and the exploratory ownership check added after review (`own_evidence.sql`, then `own.py`, which writes `results/own_data.json`) |
| `data/` | Site level data: one record per site (`sites.jsonl.gz`, the analysis dataset), the classifier labels, home page signals, the policy sweep, the ownership evidence and the raw validation responses, with a data dictionary in `data/README.md` |
| `results/` | `report_data.json`, every number in the report; `precise.txt`, values re-read at six decimals where the fourth decimal sits on a rounding boundary; and `own_data.json`, the ownership check |
| `report/` | The report build: `build.py` writes the PDF with headless Chromium; `build_web.py` writes the web page |

## Reproduce

Replace `YOUR_PROJECT` and `YOUR_BUCKET` with your own Google Cloud project and Cloud Storage bucket. Model keys are read from Secret Manager (`Claude`); set `ANTHROPIC_WORKSPACE` if your key belongs to a workspace. DeepSeek V4.1 Flash runs on Vertex AI with your gcloud credentials.

1. Build the frame from `chrome-ux-report.materialized.country_summary` (yyyymm 202610, rank 5,000 or better) and run the SQL in `code/` against the public `httparchive` tables for the 2026-11-01 mobile crawl.
2. Run `python3 code/sweep.py` for robots.txt and llms.txt, then `--retry`, then `code/robots_parse.py` on both files.
3. Run `code/classify.py` (Pass A and Pass B), then `code/final.sh` for the analysis, sensitivity analyses and descriptives.
4. Validation: `code/validate.py sample`, `build`, `run deepseek`, `code/vbatch.py submit` and `collect`, then `code/vfinish.sh`.
5. `code/report_data.py` writes `results/report_data.json`. To recompute the descriptive results without BigQuery, run `code/descriptives.py` on the unzipped `data/sites.jsonl.gz`; every confirmatory statistic in `code/analysis.py` is a function of the fields in that file. `report/build.py` builds the PDF (`npm install` in `report/` first for the fonts).

## The crawler

The policy sweep identified itself as `AgentsAfricaStudy/1.0 (+https://osf.io/p6xet)`. It requested /robots.txt and /llms.txt once per origin from the United States in late November 2026, with one retry for refused, unreachable or server error responses. It is not running now. Questions about the crawler: [Contact](mailto:maintainers@korext.com)

## Scope and conflicts

The author works at Google. This is personal research using public data and public models only, with no Google internal data, and it was not commissioned by Google. Queries ran in a Google Cloud project of the author's company, Korext, which is not a subject of the study, and the author paid all costs. Apart from his employment and equity compensation at Google and his ownership of Korext, the author holds no financial interest in any company named in this report.

## Cite

Tom Bruno (2026). *In five African markets, one commercial website in 14 ends the sale in a chat app. In the United States, 2 of 1,885 do.* https://tbrunoh.github.io/agentic-fork/. Data and code: [doi:10.5281/zenodo.24659288](https://doi.org/10.5281/zenodo.24659288). Preregistration: https://osf.io/p6xet

Text, figures and data are under CC BY 4.0 (see `LICENSE-CONTENT.md`); code is under Apache 2.0 (see `LICENSE`).
