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
TITLE = "24/7 Agents and the African Web: In five African markets, one commercial website in 14 ends the sale in a chat app"
SHORT = "24/7 Agents and the African Web"
DESC = ("On the top 5,000 websites of Nigeria, Kenya, South Africa, Ghana and Egypt, one commercial site in 14 sends buyers to WhatsApp or Telegram with no web checkout; in the United States, 2 of 1,885 do. "
        "Fewer sites there refuse AI agents than in the United States; the sale, with its chat and payment, is where 24/7 agents would stop.")
PUB = "2026-11-29T10:30:00-08:00"
MOD = "2026-11-29T15:40:00-08:00"


def fig(title, svg, note="", legend=""):
    n = f'<p class="rb-fs">{note}</p>' if note else ""
    return f'<figure class="rb-fig"><figcaption class="rb-ft">{title}</figcaption>{legend}{svg}{n}</figure>'


cards = f"""
<div class="rb-cards" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
 <div class="rb-card"><b>3 times</b><span>as many US sites are walled to AI agents, by robots.txt rules or enterprise bot defences: {T['t0_us']}, against {T['t0_focus']} in the five markets.</span></div>
 <div class="rb-card gold"><b>Half</b><span>of the AI training walls in Nigeria and Kenya sit inside Cloudflare's managed block. In the United States: {T['pm_us']}.</span></div>
 <div class="rb-card gold"><b>{T['pay_ke']}</b><span>of sites with a payment rail other than chat in Kenya accept cards, the only method documented by the agent wallets in this study; {T['pay_gh']} in Ghana, {T['pay_us']} in the United States.</span></div>
</div>"""

body = f"""
<p>The AI agents that shop for people are built for web checkout and card payment: Google's Tasks in Gemini, Meta's Muse, OpenAI's dots, Anthropic's Claude Duet and SpaceXSI's Grok Bot all launched in 2026. Across the 5,000 most visited websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 commercial sites send buyers to WhatsApp or Telegram with no web checkout. Fewer sites than in the United States refuse AI agents or run bot defences; the sale is where agents would stop. In Kenya, 13% of local commercial sites take the order in a chat, and nearly a quarter of sites serving a Critical User Journey with a payment rail other than chat do not accept cards, the only method the agent wallets in this study document.</p>
<p>The bigger question is which way African commerce leans as agents arrive: toward an open web that agents can act on, or toward the chat apps and mobile money where many sales already happen. This study measured where five African markets stand at that fork, against India, Brazil and the United States, on {T['n_an']} home pages in 21 countries, with hypotheses registered before the data were read.</p>
<p><a class="rb-btn" href="/agentic-fork/{PDF}">Read the full report (PDF, {PAGES} pages)</a> <a class="rb-btn ghost" href="https://github.com/tbrunoh/agentic-fork">Data and code on GitHub</a> <a class="rb-btn ghost" href="https://osf.io/p6xet">Preregistration</a></p>
{cards}
<h2>No 24/7 agent for shoppers names an African launch market. In Nairobi, the merchant's agent is free to start; the shopper's is paid or out of reach.</h2>
<p>This study is about the AI agents that keep working when their owner is away: they place calls, book, buy and pay on a person's behalf. Five launched for people in 2026, and none names an African country as a launch market. Tasks in Gemini is free in six countries; in Kenya it needs a Google AI Pro or Ultra plan, it is not offered in Nigeria, and its calls and payments work only in the United States. Muse is live in seven countries and the Claude Duet preview in five, none of them in Africa. OpenAI's dots and SpaceXSI's Grok Bot come with paid plans. Meanwhile Meta offers its Business Agent, free to start, to businesses worldwide on WhatsApp.</p>
<style>.rb-tablewrap{{overflow-x:auto;margin:14px 0 22px}}.rb-table{{width:100%;min-width:620px;border-collapse:collapse;font-size:15px;line-height:1.45}}.rb-table th{{text-align:left;font-weight:600;color:var(--basalt);border-bottom:2px solid var(--line);padding:8px 10px;vertical-align:bottom}}.rb-table td{{border-bottom:1px solid var(--line);padding:8px 10px;color:var(--basalt);vertical-align:top}}</style>
<div class="rb-tablewrap"><table class="rb-table">
<tr><th>Agent and maker</th><th>Launched</th><th>What it does</th><th>Where people can use it</th></tr>
<tr><td><b>Tasks in Gemini</b>, Google</td><td>Testers, May 2026; free, 17 November</td><td>Calls businesses, books appointments and completes purchases with Google Pay</td><td>Free in the US, Canada, Japan, South Korea, Australia and India; with a Google AI Pro or Ultra plan in most other countries, including Kenya, but not Nigeria, the EEA, Switzerland or the UK; calls and payments in the US only</td></tr>
<tr><td><b>Grok Bot</b>, SpaceXSI, formerly xAI</td><td>Beta, 11 August 2026; 1.0, 11 November</td><td>A team of always-on Bots that share a cloud computer of their own, sign in to apps and run work</td><td>Paid Premium, Super and Ultra plans, and plans for teams</td></tr>
<tr><td><b>Muse</b>, Meta</td><td>8 September 2026</td><td>Errands, shopping, bookings and email, in its own app or in WhatsApp</td><td>US, Canada, Japan, Singapore, Mexico, Australia and the UK</td></tr>
<tr><td><b>dots</b>, OpenAI</td><td>29 September 2026</td><td>Agents with their own cloud computer and browser, working across more than 4,000 apps</td><td>ChatGPT Pro, Business and Enterprise plans, with a limited test on Plus; Pro not offered in the EEA, Switzerland or the UK</td></tr>
<tr><td><b>Claude Duet</b>, Anthropic</td><td>Research preview, 21 October 2026</td><td>Watches connected apps and works in the background; asks before it sends, spends, signs or deletes</td><td>Waitlist for Pro, Max and Ultra subscribers in the US, Brazil, India, Indonesia and Japan</td></tr>
<tr><td><b>Meta Business Agent</b>, Meta, for businesses</td><td>Worldwide, 3 June 2026</td><td>Answers customers, recommends products and closes sales for the business inside WhatsApp, Messenger and Instagram</td><td>Businesses worldwide, free to start; billed per token on the WhatsApp Business Platform from 1 August</td></tr>
</table></div>
<p class="rb-fs">Sources, checked 29 November 2026: Google's Tasks in Gemini post (17 November 2026) and Gemini Help; Meta's Muse announcements for the US, Canada, Japan, Singapore, Mexico, Australia and the UK; SpaceXSI's Grok Bot posts (11 August and 11 November 2026) and The X Subscription announcement (12 October 2026); OpenAI's dots launch (29 September 2026) and Help Center; Anthropic's Claude Duet preview (21 October 2026) and its 25 November expansion; Meta's Business Agent announcement (3 June 2026) and WhatsApp Business Platform pricing. This study runs none of these agents; it measures what they would meet on the web.</p>
<h2>Most of the web, everywhere, is a brochure an agent can read but not use</h2>
<p>Every site sits on one rung of a four step ladder. Tier 0 is walled: robots.txt refuses an AI agent, or enterprise bot defences are present. Tier 3 is Agent-Actionable: commerce or service structured data and a way to transact. Tier 2 is the WhatsApp Cliff: a commercial site with no web checkout and a chat exit. Tier 1 is everything else. Tier 3 is thin everywhere: {T['t3_focus']} in the five markets and {T['t3_us']} in the United States.</p>
{fig("Share of sites on each rung, by country", T['ch_ladder'], "Laddered origins in each country's top 5,000 in the Chrome UX Report, November 2026 HTTP Archive crawl. News, betting and adult sites are left off the ladder.", T['leg_ladder'])}
<h2>A third as many sites wall out AI agents in Africa, and foreign sites wall them out far more often than local ones</h2>
<p>{T['t0_us']} of US sites are walled, against {T['t0_focus']} in the five markets. Among sites the classifier could place as local or foreign, {T['t0_foreign']} of foreign sites are walled, close to the US level, against {T['t0_local']} of local ones. Walls that name an AI agent, rather than refusing every crawler, are {T['awn_focus']} of sites in the five markets and {T['awn_us']} in the United States. An exploratory second read of ownership, which counts unknown sites with public signs of a local base as local, gives the same contrast: local sites are walled {T['wl_after']} of the time. A Nairobi pharmacy has not closed its door to agents. It has not yet built one they can use.</p>
{fig("Share of laddered sites that are walled", T['ch_walls'], "Tier 0: robots.txt refuses at least one agent or AI search user agent of OpenAI, Anthropic, Meta or Google, or Akamai Bot Manager, DataDome, PerimeterX or Kasada is detected, a capability signal.", T['leg_groups'])}
<h2>One in 14 African commercial sites sends buyers to a chat with no web checkout</h2>
<p>The Dark Social Leakage Rate counts commercial or service sites that are not walled or Agent-Actionable, have no web checkout, and offer a WhatsApp or Telegram exit. Across the five markets combined, {T['pool_leak_num']} of {T['pool_leak_den']} commercial or service sites fall in this group. In the United States, {T['us_leak_n']} of {T['us_comm']} do. Among local commercial sites the rate is {T['leak_local']}. India ({T['leak_in']}) and Brazil ({T['leak_br']}) show the same pattern. The registered hypothesis, H3, is supported in all five markets.</p>
{fig("Dark Social Leakage Rate, with 95% intervals", T['ch_leak'], "Commercial or service sites with a chat exit and no web checkout. Bootstrap intervals over 2,000 resamples of sites.", T['leg_groups'])}
<h2>Agents pay by card. In Kenya and Ghana, a quarter of paying sites do not take one.</h2>
<p>Every consumer agent wallet in this study whose payment method is documented pays with a card or card token. Among sites serving a Critical User Journey with a payment rail other than chat, {T['pay_ke']} in Kenya and {T['pay_gh']} in Ghana accept cards, against {T['pay_us']} in the United States. South Africa ({T['pay_za']}) is the highest of the five. In Nigeria, payment arranged in chat ({T['pic_ng']} of laddered sites) is as common as card ({T['card_ng']}).</p>
{fig("Agent Payable Share, with 95% intervals", T['ch_pay'], "Sites serving a Critical User Journey with a payment rail other than payment in chat. Rails are read from home pages, where card badges show more readily than mobile money.", T['leg_groups'])}
<h2>In Nigeria and Kenya, Cloudflare's block holds half of all AI training walls</h2>
<p>When a training wall sits between Cloudflare's managed markers, the words come from Cloudflare's dashboard, chosen by the site owner or whoever runs the site. That is the case for {T['pm_focus']} of training walls in the five markets and {T['pm_us']} in the United States. When Cloudflare changes the wording or crawler list of that block, the training policy of every site relying on it changes too: close to 9% of the most visited sites in Nigeria and Kenya.</p>
{fig("Platform Managed Wall Share, with 95% intervals", T['ch_pm'], "Training walls written entirely inside a Cloudflare managed block, as a share of all training walls.", T['leg_groups'])}
<h2>Three registered hypotheses expected Africa to lag. None held.</h2>
<p>Among local sites serving at least one Critical User Journey, the Agent-Actionable share is {T['r3_eg']} in Egypt, {T['r3_gh']} in Ghana, {T['r3_ke']} in Kenya, {T['r3_za']} in South Africa and {T['r3_ng']} in Nigeria, against {T['r3_us']} in the United States (H2, not supported). Weighted reach across the tasks agents serve is {T['h5_gap']} points higher in the five markets than in the United States, so there is no reach gap to split (H5, not supported). Sites for restaurant reservations, tickets, travel and groceries are not measurably more foreign than news, finance, telecoms or government sites (H1, not supported). What separates the markets is the step after the page: the chat and the wallet.</p>
{fig("Agent-Actionable share of local sites serving a Critical User Journey", T['ch_ready'], "One minus the registered H2 share, with 95% intervals.", T['leg_groups'])}
<h2>The Agentic Fork Map</h2>
<p>Each Critical User Journey in each country is placed by its reach, the share of sites serving it that are Agent-Actionable, and by the share with a chat exit. The Fork Index adds up each country's task mix by quadrant. The US mix falls {T['fi_us_ex']} in Agentic Exclusion and {T['fi_us_open']} in the Open Agent Economy, with almost no chat. Egypt ({T['fi_eg_con']}) and Brazil ({T['fi_br_con']}) are mostly Contested, with both readiness and chat exits at or above the median. Nigeria leans furthest toward the Social Leapfrog. Quadrants are relative to the medians across all cells.</p>
{fig("The Fork Index: each country's task mix by quadrant", T['ch_fork'], "Weights are each Critical User Journey's share of all site and journey pairs in the country, a proxy for what the most visited sites serve. Thin cells have fewer than 10 sites.", T['leg_fork'])}
<h2>What should change</h2>
<p>Few sites in these markets refuse AI agents. The chat and the wallet are where agents would stop. Agent makers should treat the chat handoff as a first class step. Payment providers and mobile money operators should give agents a delegated, revocable credential, which would reach the {T['noncard_range']} of paying sites in Kenya, Ghana, Uganda, Côte d'Ivoire and Senegal that do not take cards. Messaging platforms should let agents take part in business chat with the person's consent. Infrastructure platforms should make plain the defaults behind many sites' AI training walls, and separate training crawlers from agents acting for a person. African businesses can climb to Agent-Actionable at low cost by adding product and offer structured data and one web payment path beside the chat.</p>
<h2>The scorecard</h2>
<p>Five of eight registered tests hold: the WhatsApp Cliff (H3), platform managed walls (H4) and the Wallet Gap (H6a, H6b and H6c). Three expected an African lag that did not appear (H1, H2 and H5). Every verdict is unchanged in the three registered sensitivity analyses. Two independent models, Claude Opus 5.5 and DeepSeek V4.1 Flash, coded a stratified sample of 300 sites (299 by both); the classifier agrees with their joint reference on the tier of {T['v_tier']} of sites. The report lists every departure from the registration, including the second coder, which replaced GPT-6.2 Astra.</p>
<h2>About this study</h2>
<p>This is personal research by Tom Bruno using public data and public models only: the Chrome UX Report and HTTP Archive in BigQuery, and a robots.txt and llms.txt sweep of {T['robots']} origins. No Google internal data was used and no agent was run. Hypotheses, tier rules, detection lists and prompts were registered on the Open Science Framework before the analysis.</p>
<p id="crawler"><b>The crawler.</b> If your logs show the user agent <code>AgentsAfricaStudy/1.0 (+https://osf.io/p6xet)</code>, it came from this study. It requested /robots.txt and /llms.txt once per origin from the United States in late November 2026, with one retry for refused, unreachable or server error responses, and it is not running now. Questions about the crawler: <a class="contact-btn" href="mailto:maintainers@korext.com">Contact</a></p>
<p class="rb-cite">Cite as: Tom Bruno (2026). 24/7 Agents and the African Web: In five African markets, one commercial website in 14 ends the sale in a chat app. https://tbrunoh.github.io/agentic-fork/. Data and code: <a href="https://doi.org/10.5281/zenodo.24659288">doi:10.5281/zenodo.24659288</a>. Preregistration: <a href="https://osf.io/p6xet">osf.io/p6xet</a>.</p>
"""

wc = len(re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", " ", body, flags=re.S)).split())
jsonld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ScholarlyArticle", "@id": URL + "#article", "headline": TITLE, "description": DESC, "url": URL, "mainEntityOfPage": URL,
     "image": {"@type": "ImageObject", "url": URL + "og.png", "width": 1200, "height": 630}, "datePublished": PUB, "dateModified": MOD,
     "inLanguage": "en-US", "wordCount": wc, "isAccessibleForFree": True, "license": "https://creativecommons.org/licenses/by/4.0/",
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
<meta name="citation_title" content="24/7 Agents and the African Web: In five African markets, one commercial website in 14 ends the sale in a chat app">
<meta name="citation_author" content="Bruno, Tom">
<meta name="citation_publication_date" content="2026/11/29">
<meta name="citation_pdf_url" content="{URL}{PDF}">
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
      <h1>In five African markets, one commercial website in 14 ends the sale in a chat app. In the United States, 2 of 1,885 do.</h1>
      <p class="dek">24/7 Agents and the African Web: a preregistered study of the top 5,000 websites in 21 countries, and where AI agents that shop for people would stop.</p>
      <p class="meta">By <a href="/">Tom Bruno</a> · <time datetime="2026-11-29">29 November 2026</time> · Original research</p>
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
    <p class="next">Read next: <a href="/reading-bill/">The Reading Bill: On the median African web page, 98% of the HTML an AI agent reads is markup</a></p>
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
h1{{position:absolute;left:72px;top:96px;margin:0;width:760px;font-family:Newsreader;font-weight:500;font-size:54px;line-height:1.08;color:#fff}}
.n{{position:absolute;right:72px;top:96px;text-align:right;width:280px}}
.n b{{display:block;white-space:nowrap;font-family:Newsreader;font-weight:500;font-size:64px;color:#fff;line-height:1}}
.n span{{font-size:21px;color:#F4F1EC;line-height:1.35}}
.by{{position:absolute;left:74px;top:388px;font-size:21px;color:#F4F1EC}}
svg{{position:absolute;left:0;bottom:0}}
</style></head><body>
<div class="k">Original research · 24/7 Agents and the African Web</div>
<h1>In five African markets, one commercial website in 14 ends the sale in a chat app</h1>
<div class="n"><b>2 of 1,885</b><span>commercial websites in the United States do the same</span></div>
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
