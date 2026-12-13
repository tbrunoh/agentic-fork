"""Web version of the report for tbrunoh.github.io/agentic-fork/, from the same numbers and charts as the PDF."""
import json, os, re, shutil, sys
import html as htmlmod
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B
T = B.T
SITE = "/home/claude/publish/gh2/tbrunoh__tbrunoh.github.io"
OUT = f"{SITE}/agentic-fork"
os.makedirs(OUT, exist_ok=True)
URL = "https://tbrunoh.github.io/agentic-fork/"
PDF = "24-7-Agents-African-Web.pdf"
import subprocess
PAGES = next(l.split()[-1] for l in subprocess.run(["pdfinfo", os.path.join(HERE, PDF)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages:"))
TITLE = "Where shopping agents may encounter chat: a website study across five African markets"
SHORT = "24/7 Agents and the African Web"
DESC = ("On the top 5,000 websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 commercial or service website records showed a WhatsApp or Telegram signal and no web checkout detected by home page rules. "
        "The study did not test whether customers could order in chat or whether an agent could complete either path.")
PUB = "2026-11-29T10:30:00-08:00"
MOD = "2026-12-13T11:45:00+03:00"
DOI = "10.5281/zenodo.24659288"


def fig(title, svg, note="", legend=""):
    n = f'<p class="rb-fs">{note}</p>' if note else ""
    return f'<figure class="rb-fig"><figcaption class="rb-ft">{title}</figcaption>{legend}{svg}{n}</figure>'


cards = f"""
<div class="rb-cards" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
 <div class="rb-card"><b>{T['pool_leak']}</b><span>of commercial or service website records in the five markets showed a chat signal and no detected web checkout: {T['pool_leak_num']} of {T['pool_leak_den']}.</span></div>
 <div class="rb-card gold"><b>Half</b><span>of detected AI training crawler refusals in Nigeria and Kenya sat entirely inside Cloudflare marked rules. In the United States: {T['pm_us_n']} of {T['tw_us']}.</span></div>
 <div class="rb-card gold"><b>{T['rr_us']}</b><span>of US laddered records had a robots.txt rule that disallowed at least one tracked AI user-agent identifier, against {T['rr_focus']} in the five markets. Neither figure shows how often an agent was blocked.</span></div>
</div>"""

body = f"""
<p>If you are building a shopping agent for Nigeria, Kenya, South Africa, Ghana or Egypt, test what happens when a site points users to messaging, and do not assume it replaces checkout. In this study, {T['pool_leak_num']} of {T['pool_leak_den']} sampled commercial or service website records showed a WhatsApp or Telegram signal and had no web checkout detected by the home page rules. Those records represent {T['t2_distinct']} distinct origins. The study did not test whether customers could order in chat, whether checkout existed elsewhere on the site, or whether an agent could complete either path.</p>
<p>The hypotheses, rules and prompts were registered on the Open Science Framework before the data were read, and the five African markets are compared with India, Brazil and the United States.</p>
<p><a class="rb-btn" href="/agentic-fork/{PDF}">Read the full report (PDF, {PAGES} pages)</a> <a class="rb-btn ghost" href="https://github.com/tbrunoh/agentic-fork">Data and code on GitHub</a> <a class="rb-btn ghost" href="https://osf.io/p6xet">Preregistration</a></p>
{cards}
<h2>What we measured</h2>
<p>Home page and policy signals on the top 5,000 websites of 21 countries: {T['n_an']} country and origin records, holding {T['distinct']} distinct origins, from the November 2026 HTTP Archive crawl, with a robots.txt and llms.txt sweep. A record is one origin in one country. Of {T['robots']} origins swept for policy files, {T['excl_pol']} could not be read after the retry. The robots.txt rates in this report count detected refusals; unread policies remain in the denominator and are not evidence of permission. No agent was run and no purchase was attempted.</p>
<p>Every record sits on one rung of a four step ladder set by detected signals. Tier 0 is the walled composite: a robots.txt rule disallows at least one tracked AI user-agent identifier, or an enterprise bot defence is detected. Tier 3, registered as Agent-Actionable, is commerce or service structured data with a detected transaction signal. Tier 2, registered as the WhatsApp Cliff, is a commercial record with a chat signal and no detected web checkout. Tier 1 is everything else. Tier 3 is thin everywhere: {T['t3_focus']} of laddered records in the five markets and {T['t3_us']} in the United States, or {T['t3s_focus']} and {T['t3s_us']} under a stricter, exploratory rule that drops HTTP Archive's Ecommerce category on its own.</p>
{fig("Share of records on each rung, by country", T['ch_ladder'], "Laddered records in each country's top 5,000 in the Chrome UX Report, November 2026 HTTP Archive crawl. News, betting and adult sites are left off the ladder.", T['leg_ladder'])}
<h2>Finding 1. One in 14 commercial website records in the five markets showed a chat signal and no detected web checkout</h2>
<p>The registered measure, the Dark Social Leakage Rate, counts commercial or service records that are outside Tier 0 and Tier 3, have no detected web checkout, and show a WhatsApp or Telegram signal. Across the five markets, {T['pool_leak_num']} of {T['pool_leak_den']} records fall in this group ({T['pool_leak']}). In the United States, {T['us_leak_n']} of {T['us_comm']} do. India ({T['leak_in']}) and Brazil ({T['leak_br']}) show the same pattern, and the registered hypothesis, H3, is supported in all five markets. The measure counts signals, not sales.</p>
<p>The {T['pool_leak_num']} records are {T['t2_distinct']} distinct origins. The rule can fire on a detected WhatsApp Business technology alone. It does not establish what a link is for, and it does not rule out a checkout elsewhere on the site. {T['t2_service']} of the {T['pool_leak_num']} are labelled service businesses and {T['t2_store']} direct merchant stores; {T['t2_rule_label']} carry the rule assigned label, chat signal with no other payment rail detected, {T['t2_provider']} also carry the registered transaction signal, in every case a detected mobile money provider, and 2 a cash on delivery phrase. The two US records are ck12.org and zerogpt.com, and zerogpt.com is also counted in all five markets. On 12 December 2026 the ck12.org home page offered free textbooks and carried one WhatsApp link with no pricing, cart or checkout link, and the zerogpt.com home page carried WhatsApp links, a Telegram bot link and a link to a web pricing page. Those observations do not recreate the November crawl and do not establish a US sales rate.</p>
{fig("Share of commercial or service records with a chat signal and no detected web checkout, with 95% intervals", T['ch_leak'], "The registered Dark Social Leakage Rate. Bootstrap intervals over 2,000 resamples.", T['leg_groups'])}
<h2>Finding 2. In the five markets, {T['pm_focus']} of records with a detected AI training crawler refusal had it entirely inside Cloudflare marked rules</h2>
<p>A training crawler refusal is a robots.txt rule that refuses a crawler which gathers data to train models, such as GPTBot or ClaudeBot. Cloudflare's managed robots.txt writes its directives between fixed markers, so the study can see where a refusal appears. In the United States, {T['pm_us_n']} of {T['tw_us']} records with a training crawler refusal have it entirely inside those markers ({T['pm_us1']}). The markers show where the directives appeared. They do not show who chose the settings, how the rules would change if Cloudflare changed its defaults, or whether a shopper's agent would be blocked: these rules name training crawlers, and this study tested no agent fetch.</p>
{fig("Share of training crawler refusals entirely inside Cloudflare marked rules, with 95% intervals", T['ch_pm'], "The registered Platform Managed Wall Share.", T['leg_groups'])}
<h2>Finding 3. A smaller share of records had a robots.txt rule disallowing a tracked AI user-agent identifier than in the United States, and far fewer showed a bot defence</h2>
<p>These are two separate measures. {T['rr_us']} of US laddered records had a robots.txt rule that disallowed at least one tracked AI user-agent identifier, against {T['rr_focus']} in the five markets. An enterprise bot defence is detected on {T['bd_us']}, against {T['bd_focus']}. The registered Tier 0 composite joins the two: {T['t0_us']} against {T['t0_focus']}, and of the {T['us_t0']} US records in it, {T['us_rr_n']} have a robots.txt refusal and {T['us_bot_only']} only a detected bot defence. Neither measure shows how often an agent was blocked, or whether a record with neither signal would admit one. On records with a readable robots.txt only, the refusal shares are {T['rrr_us']} against {T['rrr_focus']}. Among records the classifier could place as local or foreign, the composite covers {T['t0_foreign']} of foreign records against {T['t0_local']} of local ones.</p>
{fig("Robots.txt disallows at least one tracked AI user-agent identifier, share of laddered records", T['ch_rr'], "", T['leg_groups'])}
{fig("Enterprise bot defence detected, share of laddered records", T['ch_bd'], "Akamai Bot Manager, DataDome, PerimeterX or Kasada: a capability signal, not evidence that agents are blocked.", T['leg_groups'])}
<h2>Finding 4. Structured data with a detected transaction signal was rare everywhere: {T['t3_focus']} of laddered records in the five markets, {T['t3_us']} in the United States</h2>
<p>Among local sites serving at least one Critical User Journey, the Tier 3 share is {T['r3_eg']} in Egypt, {T['r3_gh']} in Ghana, {T['r3_ke']} in Kenya, {T['r3_za']} in South Africa and {T['r3_ng']} in Nigeria, against {T['r3_us']} in the United States (H2, not supported). The weighted Tier 3 share across the 12 journeys is {T['h5_gap']} points higher in the five markets than in the United States, so there is no gap to split (H5, not supported). Under the stricter, exploratory rule the Tier 3 shares of these local records are {T['r3s_focus']} against {T['r3s_us']}. Finding 6: the predicted ownership difference was not established. Records for restaurant reservations, tickets, travel and groceries are not measurably more foreign than news, finance, telecoms or government sites (H1, not supported).</p>
{fig("Share of local records serving a Critical User Journey with structured data and a detected transaction signal", T['ch_ready'], "One minus the registered H2 share, with 95% intervals.", T['leg_groups'])}
<h2>Finding 5. A card rail was detected on {T['h6_ke']} eligible records in Kenya and {T['h6_gh']} in Ghana, against {T['h6_us']} in the United States</h2>
<p>At least three of the agents in the table below document how they pay, and each names a card method: Tasks in Gemini pays with Google Pay; OpenAI's <a href="https://openai.com/index/introducing-chatgpt-wallet/">ChatGPT Wallet</a>, offered in dots, works with eligible cards issued in the United States; and Muse checks out with Link, which issues a one time use card. The eligible records are those serving a Critical User Journey with a detected payment rail other than the rule assigned chat label. Among them a card rail is detected on {T['pay_ke']} in Kenya and {T['pay_gh']} in Ghana, against {T['pay_us']} in the United States. South Africa ({T['pay_za']}) is the highest of the five. The registered name is the Agent Payable Share. It measures card support detected on home pages, not whether an agent can pay. Every listed provider common in the United States supports cards, so {T['h6_us']} follows in part from the provider list.</p>
{fig("Detected card support among eligible records", T['ch_pay'], "Records serving a Critical User Journey with a detected payment rail other than the chat label. A card rail is assigned when a listed payment provider that supports cards is detected on the home page; card logos alone do not count.", T['leg_groups'])}
<h2>What a builder should test next</h2>
<p>Each of these follows from something the study detected, and none was tested here. Test what your agent does when a home page shows a chat link and no checkout is detected. Test whether a checkout exists deeper in the site before you treat chat as the only path. Test which payment methods your agent can use on the {T['noncard_range']} of eligible records in Kenya, Ghana, Uganda, Côte d'Ivoire and Senegal with no detected card rail. Test real fetches under your agent's own user agent, because a robots.txt refusal or a detected bot defence is not an outcome. Check whether rules written for training crawlers name your agent.</p>
<h2>The scorecard</h2>
<p>Five of eight registered tests were supported: chat signals with no detected web checkout (H3), Cloudflare marked rules (H4) and detected card support (H6a, H6b and H6c). Three predicted differences were not supported (H1, H2 and H5). Every verdict is unchanged in the three registered sensitivity analyses. Two models, Claude Opus 5.5 and DeepSeek V4.1 Flash, coded a stratified sample of 300 sites (299 by both). They agreed on the tier of {T['v_tier_n']} of 299 (weighted disagreement {T['v_tier_dis1']}); on those {T['v_tier_n']} the classifier's weighted agreement is {T['v_tier']}, with six Tier 2 sites in the reference. The coders checked labels, not site behaviour. The report lists every departure from the registration, including the second coder, which replaced GPT-6.2 Astra.</p>
<h2>Background: where five shopper agents were available as of 29 November 2026</h2>
<p>This study is about the AI agents that keep working when their owner is away: they place calls, book, buy and pay on a person's behalf. Five launched for people in 2026, and as checked on 29 November 2026 none named an African country as a launch market. Tasks in Gemini was free in six countries; in Kenya it needed a Google AI Pro or Ultra plan, it was not offered in Nigeria, and its calls and payments worked only in the United States. Muse was live in seven countries and the Claude Duet preview in five, none of them in Africa. OpenAI's dots and SpaceXSI's Grok Bot came with paid plans. Meta offered its Business Agent, free to start, to businesses worldwide on WhatsApp.</p>
<style>.rb-tablewrap{{overflow-x:auto;margin:14px 0 22px}}.rb-table{{width:100%;min-width:620px;border-collapse:collapse;font-size:15px;line-height:1.45}}.rb-table th{{text-align:left;font-weight:600;color:var(--basalt);border-bottom:2px solid var(--line);padding:8px 10px;vertical-align:bottom}}.rb-table td{{border-bottom:1px solid var(--line);padding:8px 10px;color:var(--basalt);vertical-align:top}}</style>
<div class="rb-tablewrap"><table class="rb-table">
<tr><th>Agent and maker</th><th>Launched</th><th>What it does</th><th>Where people can use it</th></tr>
<tr><td><b><a href="https://blog.google/innovation-and-ai/products/gemini-app/tasks-in-gemini-free-new-features/">Tasks in Gemini</a></b>, Google</td><td>Testers, May 2026; free, 17 November</td><td>Calls businesses, books appointments and completes purchases with Google Pay</td><td>Free in the US, Canada, Japan, South Korea, Australia and India; with a Google AI Pro or Ultra plan in most other countries, including Kenya, but not Nigeria, the EEA, Switzerland or the UK; calls and payments in the US only</td></tr>
<tr><td><b><a href="https://x.ai/news/introducing-grok-bot">Grok Bot</a></b>, SpaceXSI, formerly xAI</td><td>Beta, 11 August 2026; 1.0, 11 November</td><td>A team of always-on Bots that share a cloud computer of their own, sign in to apps and run work</td><td>Paid plans</td></tr>
<tr><td><b><a href="https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/">Muse</a></b>, Meta</td><td>8 September 2026</td><td>Errands, shopping, bookings and email, in its own app or in WhatsApp</td><td>US, Canada, Japan, Singapore, Mexico, Australia and the UK</td></tr>
<tr><td><b><a href="https://openai.com/index/introducing-dots/">dots</a></b>, OpenAI</td><td>29 September 2026</td><td>Agents with their own cloud computer and browser, working across more than 4,000 apps</td><td>ChatGPT Pro, Business and Enterprise plans, with a limited test on Plus; Pro not offered in the EEA, Switzerland or the UK</td></tr>
<tr><td><b><a href="https://claude.com/resources/articles/claude-duet">Claude Duet</a></b>, Anthropic</td><td>Research preview, 21 October 2026</td><td>Watches connected apps and works in the background; asks before it sends, spends, signs or deletes</td><td>Waitlist for Pro, Max and Ultra subscribers in the US, Brazil, India, Indonesia and Japan</td></tr>
<tr><td><b><a href="https://about.fb.com/news/2026/06/meta-business-agent/">Meta Business Agent</a></b>, Meta, for businesses</td><td>Worldwide, 3 June 2026</td><td>Answers customers, recommends products and closes sales for the business inside WhatsApp, Messenger and Instagram</td><td>Businesses worldwide; Meta announced paid tiers for the coming months</td></tr>
</table></div>
<p class="rb-fs">Sources, checked 29 November 2026: Google's Tasks in Gemini post (17 November 2026) and Gemini Help; Meta's Muse announcements for the US, Canada, Japan, Singapore, Mexico, Australia and the UK; SpaceXSI's Grok Bot posts (11 August and 11 November 2026) and The X Subscription announcement (12 October 2026); OpenAI's dots launch (29 September 2026) and Help Center; Anthropic's Claude Duet preview (21 October 2026) and its 25 November expansion; Meta's Business Agent announcement (3 June 2026) and WhatsApp Business Platform pricing. This study runs none of these agents; it counts signals on pages such agents might visit. Availability has changed since then: on 2 December Google made Tasks in Gemini free in 190 countries and territories and OpenAI extended dots to ChatGPT Plus, and on 10 December 2026 Anthropic took Claude Duet out of research preview and offered it in more than 150 countries. This page records 29 November only.</p>
<h2>Back matter: the Agentic Fork Map, exploratory</h2>
<p>Each Critical User Journey in each country is placed by the share of records serving it that are in Tier 3 and by the share with a chat signal. The Fork Index adds up each country's task mix by quadrant. The US mix falls {T['fi_us_ex']} in Agentic Exclusion and {T['fi_us_open']} in the Open Agent Economy, with almost no chat. Egypt ({T['fi_eg_con']}) and Brazil ({T['fi_br_con']}) are mostly in the quadrant registered as Contested, with both shares at or above the median. Nigeria has the largest share of its mix ({T['fi_ng_sl']}) in the quadrant registered as Social Leapfrog. Quadrant names are registered labels for positions against this sample's medians, not states of an economy.</p>
{fig("The Fork Index: each country's task mix by quadrant", T['ch_fork'], "Weights are each Critical User Journey's share of all site and journey pairs in the country, a proxy for what the most visited sites serve. Thin cells have fewer than 10 sites.", T['leg_fork'])}
<h2>About this study</h2>
<p>This is personal research by Tom Bruno using public data and public models only: the Chrome UX Report and HTTP Archive in BigQuery, and a robots.txt and llms.txt sweep of {T['robots']} origins. No Google internal data was used and no agent was run. Hypotheses, tier rules, detection lists and prompts were registered on the Open Science Framework before the analysis.</p>
<p id="crawler"><b>The crawler.</b> If your logs show the user agent <code>AgentsAfricaStudy/1.0 (+https://osf.io/p6xet)</code>, it came from this study. It requested /robots.txt and /llms.txt once per origin from the United States in late November 2026, with one retry for refused, unreachable or server error responses, and it is not running now. Questions about the crawler: <a class="contact-btn" href="mailto:maintainers@korext.com">Contact</a></p>
<p class="rb-cite">Cite as: Tom Bruno (2026). Where shopping agents may encounter chat: a website study across five African markets. Version 1.3.1. Zenodo. <a href="https://doi.org/{DOI}">doi.org/{DOI}</a>, the DOI for all versions, which resolves to the latest. This version: <a href="https://github.com/tbrunoh/agentic-fork/releases/tag/v1.3.1">github.com/tbrunoh/agentic-fork/releases/tag/v1.3.1</a>. The Zenodo record holds the report, the data and the code. Preregistration: <a href="https://osf.io/p6xet">osf.io/p6xet</a>.</p>
<p class="rb-fs"><b>Corrected on 13 December 2026, version 1.3.0.</b> A correction after outside review. Unchanged: every registered result and verdict. Reworded: the title, summary, headlines, chart titles and recommendations, which no longer turn detected signals into claims about sales or about what agents can do. New descriptive analyses, not registered: distinct origins, the make-up of the chat group, robots.txt refusals apart from bot defences as shares of laddered records, a stricter Tier 3 rule, the card counts and two dated observations of the US records. Removed: the chart of sites whose only rail is the chat label, the recommendations page, and shares of all analysed records for robots.txt refusals. Version 1.2.1 stays available at <a href="https://doi.org/10.5281/zenodo.25028865">doi.org/10.5281/zenodo.25028865</a> and at its own <a href="https://github.com/tbrunoh/agentic-fork/releases/tag/v1.2.1">release</a>. Version 1.3.1 changes the report cover only: the author and date sit under the title.</p>
"""

wc = len(re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", " ", body, flags=re.S)).split())
jsonld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ScholarlyArticle", "@id": URL + "#article", "identifier": f"https://doi.org/{DOI}", "headline": TITLE, "description": DESC, "url": URL, "mainEntityOfPage": URL,
     "image": {"@type": "ImageObject", "url": URL + "og.png", "width": 1200, "height": 630}, "datePublished": PUB, "dateModified": MOD,
     "inLanguage": "en-US", "version": "1.3.1", "wordCount": wc, "isAccessibleForFree": True, "license": "https://creativecommons.org/licenses/by/4.0/",
     "keywords": "24/7 agents, AI agents, Tasks in Gemini, Meta Muse, OpenAI dots, Claude Duet, Grok Bot, Meta Business Agent, agentic commerce, African web, WhatsApp, mobile money, robots.txt, Cloudflare, HTTP Archive, Chrome UX Report, Critical User Journey, preregistration",
     "author": {"@id": "https://tbrunoh.github.io/#person"}, "publisher": {"@id": "https://tbrunoh.github.io/#person"},
     "isPartOf": {"@id": "https://tbrunoh.github.io/writing/#blog"},
     "encoding": {"@type": "MediaObject", "contentUrl": URL + PDF, "encodingFormat": "application/pdf"},
     "mentions": [{"@type": "SoftwareApplication", "name": "Tasks in Gemini", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "Google"}}, {"@type": "SoftwareApplication", "name": "Muse", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "Meta"}}, {"@type": "SoftwareApplication", "name": "dots", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "OpenAI"}}, {"@type": "SoftwareApplication", "name": "Claude Duet", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "Anthropic"}}, {"@type": "SoftwareApplication", "name": "Grok Bot", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "SpaceXSI"}}, {"@type": "SoftwareApplication", "name": "Meta Business Agent", "applicationCategory": "AI agent", "creator": {"@type": "Organization", "name": "Meta"}}],
     "isBasedOn": ["https://httparchive.org/", "https://developer.chrome.com/docs/crux", "https://osf.io/p6xet"],
     "breadcrumb": {"@id": URL + "#breadcrumb"}},
    {"@type": "Dataset", "@id": "https://github.com/tbrunoh/agentic-fork#dataset", "name": "24/7 Agents and the African Web: site level data, results and code",
     "description": "Site level data, aggregate results, validation scores, detection lists, prompts and code for the study.", "url": "https://github.com/tbrunoh/agentic-fork", "identifier": "https://doi.org/10.5281/zenodo.24659288",
     "license": "https://creativecommons.org/licenses/by/4.0/", "creator": {"@id": "https://tbrunoh.github.io/#person"}, "isAccessibleForFree": True},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Tom Bruno", "item": "https://tbrunoh.github.io/"},
        {"@type": "ListItem", "position": 2, "name": "Writing", "item": "https://tbrunoh.github.io/writing/"},
        {"@type": "ListItem", "position": 3, "name": SHORT, "item": URL}]},
    {"@type": "Blog", "@id": "https://tbrunoh.github.io/writing/#blog", "url": "https://tbrunoh.github.io/writing/", "name": "Writing by Tom Bruno",
     "author": {"@id": "https://tbrunoh.github.io/#person"}},
    {"@type": "Person", "@id": "https://tbrunoh.github.io/#person", "name": "Tom Bruno", "url": "https://tbrunoh.github.io/"},
    {"@type": "WebSite", "@id": "https://tbrunoh.github.io/#website", "url": "https://tbrunoh.github.io/", "name": "Tom Bruno"}]}

e = htmlmod.escape
rb = open(f"{SITE}/reading-bill/index.html", encoding="utf-8").read()
style = rb[rb.index('<link rel="preload"'):rb.index("</head>")]
header = rb[rb.index('<header class="topbar">'):rb.index('<main class="wrap">')]
footer = rb[rb.index('<footer id="connect"'):]
author = rb[rb.index('<aside class="author">'):rb.index('</aside>') + 8]

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SHORT} | Tom Bruno</title>
<meta name="description" content="{e(DESC)}">
<meta name="author" content="Tom Bruno">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="text/markdown" href="/llms.txt" title="Summary for AI agents">
<link rel="alternate" type="text/markdown" href="/llms-full.txt" title="Full text for AI agents">
<link rel="alternate" type="application/pdf" href="/agentic-fork/{PDF}" title="{SHORT} (PDF)">
<meta name="theme-color" content="#FFFFFF">
<meta name="citation_title" content="{e(TITLE)}">
<meta name="citation_author" content="Bruno, Tom">
<meta name="citation_publication_date" content="2026/11/29">
<meta name="citation_pdf_url" content="{URL}{PDF}">
<meta name="citation_online_date" content="2026/11/29">
<meta name="citation_doi" content="{DOI}">
<meta name="citation_abstract_html_url" content="{URL}">
<meta name="citation_language" content="en">
<meta name="citation_keywords" content="AI agents; agentic commerce; African web; WhatsApp; mobile money; robots.txt; HTTP Archive; Critical User Journey; preregistration">
<meta name="citation_technical_report_institution" content="Zenodo">
<meta name="citation_technical_report_number" content="doi:{DOI}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Tom Bruno">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(TITLE)}">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SHORT}">
<meta property="article:published_time" content="{PUB}">
<meta property="article:modified_time" content="{MOD}">
<meta property="article:author" content="https://tbrunoh.github.io/">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(TITLE)}">
<meta name="twitter:description" content="{e(DESC)}">
<meta name="twitter:image" content="{URL}og.png">
<meta name="twitter:image:alt" content="{SHORT}">
<script type="application/ld+json">
{json.dumps(jsonld, indent=2, ensure_ascii=False)}
</script>
{style}</head>
<body>
{header}<main class="wrap">
  <p class="crumbs"><a href="/">Tom Bruno</a> / <a href="/writing/">Writing</a></p>
  <article>
    <header>
      <div class="eyebrow">Research</div>
      <h1>Where shopping agents may encounter chat: a website study across five African markets</h1>
      <p class="dek">A preregistered study of home page and policy signals on the top 5,000 websites of 21 countries. It ran no agent and attempted no purchase.</p>
      <p class="meta">By <a href="/">Tom Bruno</a> · <time datetime="2026-11-29">29 November 2026</time> · Corrected <time datetime="2026-12-13">13 December 2026</time> · Original research</p>
    </header>
    <div class="body">
{body}
    </div>
    {author}
    <section class="sources" aria-labelledby="src-h">
      <h2 id="src-h">Sources</h2>
      <ol>
<li><a href="https://osf.io/p6xet">Preregistration on the Open Science Framework, osf.io/p6xet</a></li>
<li><a href="https://httparchive.org/">HTTP Archive, mobile crawl of 1 November 2026</a></li>
<li><a href="https://developer.chrome.com/docs/crux">Chrome UX Report, country tables, October 2026</a></li>
<li><a href="https://www.rfc-editor.org/rfc/rfc9309">RFC 9309, Robots Exclusion Protocol</a></li>
<li><a href="https://llmstxt.org/">The llms.txt proposal</a></li>
      </ol>
    </section>
    <p class="next">Read next: <a href="/reading-bill/">On the median African web page, 98% of the HTML an AI agent reads is markup, not text</a></p>
  </article>
</main>
{footer}"""
open(f"{OUT}/index.html", "w", encoding="utf-8").write(page)
shutil.copy(f"{HERE}/{PDF}", f"{OUT}/{PDF}")

og = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Inter;font-weight:600;src:url(node_modules/@fontsource/inter/files/inter-latin-600-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:400;src:url(node_modules/@fontsource/inter/files/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Newsreader;font-weight:500;src:url(node_modules/@fontsource/newsreader/files/newsreader-latin-500-normal.woff2)}}
body{{margin:0;width:1200px;height:630px;position:relative;overflow:hidden;background:#006B69;font-family:Inter}}
.k{{position:absolute;left:72px;top:60px;font-size:20px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#E8C69F}}
h1{{position:absolute;left:72px;top:96px;margin:0;width:700px;font-family:Newsreader;font-weight:500;font-size:54px;line-height:1.08;color:#fff}}
.n{{position:absolute;right:72px;top:96px;text-align:right;width:330px}}
.n b{{display:block;white-space:nowrap;font-family:Newsreader;font-weight:500;font-size:46px;color:#fff;line-height:1}}
.n span{{font-size:21px;color:#F4F1EC;line-height:1.35}}
.by{{position:absolute;left:74px;top:388px;font-size:21px;color:#F4F1EC}}
svg{{position:absolute;left:0;bottom:0}}
</style></head><body>
<div class="k">Original research · 24/7 Agents and the African Web</div>
<h1>Where shopping agents may encounter chat: a website study across five African markets</h1>
<div class="n"><b>777 of 11,042</b><span>commercial website records in five African markets showed a chat signal and no detected web checkout</span></div>
<div class="by">Tom Bruno · tbrunoh.github.io/agentic-fork</div>
<svg viewBox="0 0 1000 300" width="1200" height="190" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
<path d="M0,120 C150,72 300,160 470,115 C640,70 790,148 1000,100 L1000,300 L0,300 Z" fill="#E8C69F"/>
<path d="M0,188 C170,140 340,220 520,178 C700,138 840,200 1000,165 L1000,300 L0,300 Z" fill="#BE823C"/>
<path d="M0,248 C200,212 380,278 580,245 C760,218 880,258 1000,238 L1000,300 L0,300 Z" fill="#FFFFFF"/></svg>
</body></html>"""
open(f"{HERE}/og_built.html", "w").write(og)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.goto("file://" + f"{HERE}/og_built.html")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/og.png")
    b.close()
print("web built", wc, "words")
