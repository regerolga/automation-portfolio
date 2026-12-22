#!/usr/bin/env python3
"""Generate flow diagrams (SVG) for the automation portfolio.

Each diagram = columns of nodes, left to right, plus edges.
Node kinds set the colour: src, step, ai, out, human, note.
SVGs carry their own light/dark styles, so they read on GitHub in both themes.
"""
import html, math, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "diagrams"
os.makedirs(OUT, exist_ok=True)

NODE_W, LINE_H, PAD_Y, COL_GAP, ROW_GAP = 190, 17, 12, 46, 16
MARGIN_X, TOP, BOTTOM = 24, 64, 46

CSS = """
.bg{fill:#ffffff;stroke:#d0d7de}
.t{font:600 15px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#1f2328}
.l{font:13px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#1f2328}
.s{font:11.5px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#59636e}
.e{stroke:#8c959f;stroke-width:1.4;fill:none}
.ah{fill:#8c959f}
.src{fill:#ddf4ff;stroke:#54aeff}.step{fill:#f6f8fa;stroke:#afb8c1}
.ai{fill:#fbefff;stroke:#c297ff}.out{fill:#dafbe1;stroke:#4ac26b}
.human{fill:#fff8c5;stroke:#d4a72c}.note{fill:#ffffff;stroke:#afb8c1;stroke-dasharray:4 3}
@media (prefers-color-scheme: dark){
.bg{fill:#0d1117;stroke:#30363d}.t,.l{fill:#e6edf3}.s{fill:#9198a1}
.e{stroke:#656c76}.ah{fill:#656c76}
.src{fill:#0c2d6b;stroke:#1f6feb}.step{fill:#161b22;stroke:#3d444d}
.ai{fill:#3c1e70;stroke:#8957e5}.out{fill:#033a16;stroke:#238636}
.human{fill:#4b3800;stroke:#9e6a03}.note{fill:#0d1117;stroke:#3d444d}}
"""

LEGEND = [("src", "data source"), ("step", "automation step"), ("ai", "LLM step"),
          ("out", "output"), ("human", "human decision")]


def node_h(lines):
    return PAD_Y * 2 + LINE_H * len(lines)


def cols_index(cols, nid):
    for i, col in enumerate(cols):
        if any(n[0] == nid for n in col):
            return i


def render(name, title, cols, edges, caption=""):
    # cols: list of lists of (id, kind, "line1|line2")
    pos, col_heights = {}, []
    for col in cols:
        col_heights.append(sum(node_h(t.split("|")) for _, _, t in col) + ROW_GAP * (len(col) - 1))
    body_h = max(col_heights)
    width = MARGIN_X * 2 + len(cols) * NODE_W + (len(cols) - 1) * COL_GAP
    has_loop = any(cols_index(cols, b) < cols_index(cols, a) for a, b in edges)
    loop_y = TOP + body_h + 14
    height = TOP + body_h + BOTTOM + (18 if caption else 0) + (22 if has_loop else 0)
    parts = []
    for ci, col in enumerate(cols):
        x = MARGIN_X + ci * (NODE_W + COL_GAP)
        y = TOP + (body_h - col_heights[ci]) / 2
        for nid, kind, text in col:
            lines = text.split("|")
            h = node_h(lines)
            pos[nid] = (x, y, h)
            parts.append(f'<rect class="{kind}" x="{x}" y="{y:.1f}" width="{NODE_W}" height="{h}" rx="8"/>')
            for li, ln in enumerate(lines):
                cls = "l" if li == 0 else "s"
                ty = y + PAD_Y + LINE_H * li + 12.5
                parts.append(f'<text class="{cls}" x="{x + 12}" y="{ty:.1f}">{html.escape(ln)}</text>')
            y += h + ROW_GAP
    arrows = []
    for a, b in edges:
        ax, ay, ah = pos[a]
        bx, by, bh = pos[b]
        x1, y1 = ax + NODE_W, ay + ah / 2
        x2, y2 = bx - 6, by + bh / 2
        if bx == ax:  # same column: straight down
            x1 = x2 = ax + NODE_W / 2
            y1, y2 = ay + ah, by - 7
            arrows.append(f'<path class="e" d="M{x1},{y1:.1f} V{y2:.1f}"/>')
            arrows.append(f'<path class="ah" d="M{x2-4.5:.1f},{y2:.1f} L{x2:.1f},{y2+7:.1f} L{x2+4.5:.1f},{y2:.1f} Z"/>')
            continue
        if bx < ax:  # loop back: route under every node
            yb = loop_y
            x1, y1 = ax + NODE_W / 2, ay + ah
            x2, y2 = bx + NODE_W / 2, by + bh + 6
            arrows.append(f'<path class="e" d="M{x1},{y1:.1f} V{yb:.1f} H{x2} V{y2:.1f}"/>')
            arrows.append(f'<path class="ah" d="M{x2-4.5},{y2+7} L{x2},{y2} L{x2+4.5},{y2+7} Z"/>')
            continue
        mx = (x1 + x2) / 2
        arrows.append(f'<path class="e" d="M{x1},{y1:.1f} C{mx},{y1:.1f} {mx},{y2:.1f} {x2},{y2:.1f}"/>')
        arrows.append(f'<path class="ah" d="M{x2},{y2-4.5:.1f} L{x2+6},{y2:.1f} L{x2},{y2+4.5:.1f} Z"/>')
    # legend: only kinds used
    used = {k for col in cols for _, k, _ in col}
    lg, lx = [], MARGIN_X
    ly = height - 22 - (18 if caption else 0)
    for kind, label in LEGEND:
        if kind not in used:
            continue
        lg.append(f'<rect class="{kind}" x="{lx}" y="{ly-9}" width="12" height="12" rx="3"/>')
        lg.append(f'<text class="s" x="{lx+17}" y="{ly+1}">{label}</text>')
        lx += 30 + len(label) * 6.4
    cap = f'<text class="s" x="{MARGIN_X}" y="{height-12}">{html.escape(caption)}</text>' if caption else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
           f'height="{height}" role="img" aria-label="{html.escape(title)}"><title>{html.escape(title)}</title>'
           f'<style>{CSS}</style><rect class="bg" x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="10"/>'
           f'<text class="t" x="{MARGIN_X}" y="36">{html.escape(title)}</text>'
           + "".join(arrows) + "".join(parts) + "".join(lg) + cap + "</svg>")
    with open(os.path.join(OUT, name + ".svg"), "w") as f:
        f.write(svg)


D = {}

D["spend-pacing"] = ("Cross-channel spend pacing", [
    [("g", "src", "Google Ads"), ("m", "src", "Meta"), ("li", "src", "LinkedIn"),
     ("x", "src", "X Ads|no connector: emailed .xlsx")],
    [("w", "step", "Windsor.ai REST API|one call per platform"), ("gm", "step", "Gmail attachment parser")],
    [("n", "step", "Normalise|region from campaign name|USD → EUR at a fixed rate|drop foreign ad accounts")],
    [("s", "out", "Month-to-date pacing sheet|daily, by region × channel"), ("p", "out", "Monthly plan tab|weekly write")],
    [("d", "out", "HTML digest email|spend · conversions · CPA")],
], [("g", "w"), ("m", "w"), ("li", "w"), ("x", "gm"), ("w", "n"), ("gm", "n"), ("n", "s"), ("n", "p"), ("s", "d")],
    "v1 used native Make connectors; v2 moved to Windsor to cut modules and operations.")

D["campaign-change-log"] = ("Campaign change log", [
    [("ui", "human", "Change made by hand|in the ad platform UI")],
    [("c", "ai", "Claude session|change-log skill")],
    [("wh", "step", "Webhook|instant"), ("dr", "step", "Drive inbox|JSON file per change"),
     ("q", "step", "Data-store queue|flushed daily 09:00")],
    [("sh", "out", "Change-log sheet|who · what · why · when")],
    [("r", "out", "Weekly report|change markers next to|KPI shifts")],
], [("ui", "c"), ("c", "wh"), ("c", "dr"), ("c", "q"), ("wh", "sh"), ("dr", "sh"), ("q", "sh"), ("sh", "r")],
    "Three intake paths because no single one worked from every environment the changes were made in.")

D["llm-gtm-tagging"] = ("LLM-assisted GTM tagging", [
    [("rq", "human", "Tracking request|in plain English")],
    [("wh", "step", "Make webhook")],
    [("cl", "ai", "Claude API|plans variables, triggers|and tags as JSON")],
    [("v", "step", "GTM API|create variables"), ("t", "step", "GTM API|create triggers"), ("tg", "step", "GTM API|create tags")],
    [("ws", "out", "Workspace ready|for Preview"), ("qa", "ai", "Tracking QA skill|validates the export")],
], [("rq", "wh"), ("wh", "cl"), ("cl", "v"), ("cl", "t"), ("cl", "tg"), ("v", "ws"), ("t", "ws"), ("tg", "ws"), ("ws", "qa")],
    "Nothing is published automatically: a person reviews the workspace in Preview first.")

D["regional-dashboard"] = ("Regional paid-media dashboard (Apps Script)", [
    [("w", "src", "Windsor.ai REST API|all ad platforms"), ("crm", "src", "CRM funnel export|pasted weekly")],
    [("tr", "step", "Daily time-driven trigger|script lock · retry 429/5xx|run log")],
    [("core", "step", "Core.gs (pure logic)|region rules · FX|account exclusions")],
    [("sum", "out", "Channel summary|7 days WoW · MTD MoM"), ("fun", "out", "Weekly funnel|spend → lead → MQL → SQL"),
     ("day", "out", "Daily view|28 zero-filled days")],
], [("w", "tr"), ("crm", "tr"), ("tr", "core"), ("core", "sum"), ("core", "fun"), ("core", "day")],
    "One tab per region plus Unassigned. Logic is unit-tested in Node without touching Sheets.")

D["weekly-dashboard-watchdog"] = ("Weekly dashboard with a watchdog", [
    [("a", "src", "Mon 09:00|Google Ads · SEO metrics"), ("b", "src", "Mon 09:05|GA4 via Windsor"),
     ("c", "src", "Mon 09:10|competitors · AI citations")],
    [("raw", "step", "Raw layer sheet|+ run log per ingest")],
    [("wd", "step", "Mon 09:30 watchdog|any ingest stale|or incomplete?")],
    [("al", "out", "Alert email|only when broken"), ("ll", "ai", "LLM weekly task|numbers → written summary")],
    [("db", "out", "HTML dashboard|for the client")],
], [("a", "raw"), ("b", "raw"), ("c", "raw"), ("raw", "wd"), ("wd", "al"), ("wd", "ll"), ("ll", "db")],
    "Ingests are staggered by five minutes so a slow API never blocks the next one.")

D["linkedin-abm"] = ("LinkedIn ABM → CRM", [
    [("e", "src", "LinkedIn ads|companies that engaged|this week")],
    [("en", "step", "Enrich|decision makers:|CTO · CHRO · L&D")],
    [("crm", "step", "CRM|create or update contacts")],
    [("aud", "step", "Matched audience|segments by engagement")],
    [("ca", "out", "Conversation Ad|self-serve assessment|offer, no sales call")],
], [("e", "en"), ("en", "crm"), ("crm", "aud"), ("aud", "ca")],
    "The conversation runs inside LinkedIn, so near-zero site clicks are expected, not a tracking bug.")

D["technical-seo-audit"] = ("Technical SEO audit package", [
    [("cr", "src", "Ahrefs Site Audit crawl|issues + affected URLs")],
    [("t1", "step", "Drop empty issue types"), ("t2", "step", "Indexable variant only|halves the real workload"),
     ("t3", "step", "Check hostnames|before calling a blocker")],
    [("wb", "out", "Workbook|one tab per issue"), ("tk", "out", "Umbrella ticket|in the team's tracker")],
], [("cr", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "wb"), ("t3", "tk")],
    "Raw crawl counts overstate the work about 2x; the triage is where the value is.")

D["ai-answer-visibility"] = ("AI-answer visibility (AEO)", [
    [("p", "human", "Tracked prompts|written by buyer intent")],
    [("br", "src", "Ahrefs Brand Radar|ChatGPT · Perplexity|Gemini · AI Overviews")],
    [("sov", "step", "Share of voice"), ("m", "step", "Mentions vs competitors"), ("cd", "step", "Cited domains & pages")],
    [("o", "out", "Outreach list|sites models already cite"), ("ct", "out", "Content plan|pages built to be cited")],
], [("p", "br"), ("br", "sov"), ("br", "m"), ("br", "cd"), ("cd", "o"), ("m", "ct"), ("sov", "ct")])

D["ads-radar"] = ("Ads Radar: platform updates digest", [
    [("rss", "src", "12 RSS feeds|trade media + platform blogs|EN · DE · RU")],
    [("mk", "step", "Make, daily 05:47|last 26 hours|keyword filter: Meta,|Google, ChatGPT Ads")],
    [("raw", "step", "Raw sheet|one row per article")],
    [("ll", "ai", "Weekly LLM task|dedupe · group:|updates, tests, outages|rank by impact")],
    [("em", "out", "Weekly digest email|what changed, what to test")],
], [("rss", "mk"), ("mk", "raw"), ("raw", "ll"), ("ll", "em")],
    "Collection is cheap and daily; judgement runs once a week on the whole batch.")

D["ads-radar-monthly-digest"] = ("Ads Radar: monthly digest skill", [
    [("w", "src", "4–5 weekly digests|from the mailbox")],
    [("g", "step", "Gap check|every week of the|month accounted for")],
    [("m", "ai", "Merge stories|one change = one item|latest state wins")],
    [("v", "ai", "Re-check dates|primary source, today|official vs practitioners")],
    [("r", "ai", "Group by action|on by default · bidding|measurement · formats|didn't happen")],
    [("d", "out", "Monthly digest"), ("p", "out", "LinkedIn post|links in first comment")],
    [("h", "human", "Read, edit, post")],
], [("w", "g"), ("g", "m"), ("m", "v"), ("v", "r"), ("r", "d"), ("r", "p"), ("p", "h")],
    "A paused launch from week 1 must not survive into the monthly list as 'coming soon'.")

D["competitor-hiring-monitor"] = ("Competitor hiring monitor", [
    [("cl", "src", "Company list|name · ATS · board slug")],
    [("gh", "step", "Greenhouse / Ashby|public board APIs (GET)"), ("wd", "step", "Workday CXS|POST + paging"),
     ("wk", "step", "Heavy boards|weekly route only")],
    [("f", "step", "Filters|role keywords · seniority|location")],
    [("dd", "step", "Dedup|by job URL")],
    [("sh", "out", "Sheet|new roles by company|and date")],
], [("cl", "gh"), ("cl", "wd"), ("cl", "wk"), ("gh", "f"), ("wd", "f"), ("wk", "f"), ("f", "dd"), ("dd", "sh")],
    "A new Head of Paid Social or a first hire in a new country usually shows up here months before the ads do.")

D["role-demand-index"] = ("Weekly demand index for marketing roles", [
    [("api", "src", "Public job-search API|national employment agency")],
    [("q", "step", "7 role queries|× 2 areas|(country, city + 25 km)")],
    [("row", "step", "One row per week|empty cell = failed call|never a zero")],
    [("tr", "out", "Trend chart|demand by role over time")],
], [("api", "q"), ("q", "row"), ("row", "tr")],
    "Runs Mondays: 14 calls and 14 appends, about 30 operations a week.")

D["chatgpt-ads-test"] = ("Testing a new ad channel: ChatGPT Ads", [
    [("h", "human", "Hypothesis + success metric|fixed before launch")],
    [("st", "step", "Structure|1 campaign, ad group = angle|context hints per group")],
    [("px", "step", "Pixel via GTM|verify events reach the|platform, not just Preview")],
    [("run", "step", "Run 2–3 weeks|spend cap via end date|read with 1-day lag")],
    [("ro", "ai", "Readout|same analytics base as search|stage-by-stage significance")],
    [("dc", "human", "Decision|scale · rework · stop")],
], [("h", "st"), ("st", "px"), ("px", "run"), ("run", "ro"), ("ro", "dc")])

D["experiment-framework"] = ("Test-and-learn framework for B2B paid", [
    [("bl", "human", "Backlog|one card per hypothesis")],
    [("g", "step", "Gate|max cost per meeting|kill criteria written first")],
    [("r", "step", "2 tests per month|fixed budget and window")],
    [("w", "step", "Weekly read|against the gate, not vibes")],
    [("s", "out", "Scale"), ("k", "out", "Kill"), ("i", "human", "Rework the angle")],
    [("log", "out", "Decision log|what we learned")],
], [("bl", "g"), ("g", "r"), ("r", "w"), ("w", "s"), ("w", "i"), ("w", "k"), ("s", "log"), ("i", "log"), ("k", "log"), ("i", "bl")])

D["competitive-one-pager"] = ("Competitive one-pager in hours", [
    [("d", "human", "Target domain|+ 3–5 competitors")],
    [("t", "src", "Ahrefs MCP|traffic mix · keywords|paid pages"), ("b", "src", "Brand Radar|AI-answer visibility")],
    [("c", "ai", "Claude|channel read · SWOT|test hypotheses")],
    [("o", "out", "One-page HTML|charts and tables,|little prose")],
], [("d", "t"), ("d", "b"), ("t", "c"), ("b", "c"), ("c", "o")],
    "Built to be talked over: charts for the reader, the narrative stays with the presenter.")

D["ad-account-audit"] = ("Two-step ad audit", [
    [("site", "src", "Website + market|no access needed yet")],
    [("lib", "src", "Ad libraries|Meta · Google Transparency"), ("serp", "src", "5 live searches|who wins the queries"),
     ("comp", "ai", "Competitors|sub-agent, sourced table")],
    [("d1", "out", "Step 1 document|4 findings · SWOT|5 tests with stop rules")],
    [("acc", "human", "View access|+ funnel numbers")],
    [("d2", "out", "Step 2 audit|structure · tracking · cost per|step · kill/scale ad map")],
], [("site", "lib"), ("site", "serp"), ("site", "comp"), ("lib", "d1"), ("serp", "d1"), ("comp", "d1"), ("d1", "acc"), ("acc", "d2")],
    "Every finding is an observed fact with a consequence, dated, with its source.")

D["weekly-paid-dashboard-from-exports"] = ("Weekly paid dashboard from exports + decision log", [
    [("ex", "src", "Ad platform export|uploaded Monday"), ("wa", "src", "Web analytics|via connector, daily")],
    [("m", "step", "Model|closed weeks + WoW|one target action per product")],
    [("db", "out", "Dashboard|product switcher")],
    [("bk", "human", "Hypothesis backlog|one spec doc per task")],
    [("dl", "out", "Decision log|weekly note to the team")],
], [("ex", "m"), ("wa", "m"), ("m", "db"), ("db", "bk"), ("bk", "dl")],
    "Goals from different products are never summed; non-product campaigns are excluded before any CPA.")

D["skill-upkeep"] = ("Skills that maintain themselves", [
    [("w", "human", "Working session")],
    [("f", "step", "Something new surfaces|rule · tool limit|workaround · error")],
    [("q", "step", "Durable rule|or one-off fact?")],
    [("e", "ai", "Edit the owning skill|in the same session|action + reason + case")],
    [("p", "out", "Updated skill package")],
], [("w", "f"), ("f", "q"), ("q", "e"), ("e", "p"), ("p", "w")],
    "One owner per rule: it goes into the skill that does that job, not the nearest similar one.")

D["skill-bodyguards-loop"] = ("How a skill edit gets out", [
    [("u", "human", "Correction in a session"), ("au", "ai", "Audit|8 criteria, read-only")],
    [("up", "ai", "Upkeep|one rule, same day"), ("re", "ai", "Refine|repairs, keeps the rules")],
    [("t", "step", "Trigger test"), ("r", "step", "Regression test"), ("s", "step", "Secret guard")],
    [("y", "human", "User saves it")],
    [("o", "out", "Next session|reads the new version")],
], [("u", "up"), ("au", "re"), ("up", "t"), ("up", "r"), ("up", "s"), ("re", "t"), ("re", "r"), ("re", "s"),
    ("t", "y"), ("r", "y"), ("s", "y"), ("y", "o")],
    "A failed check sends the edit back. Critic guards the output, economy the price, retirement the size of the library.")

D["make-patterns"] = ("Make.com scheduling and cost patterns", [
    [("s", "step", "Fixed-time windows|interval + 1-minute restrict|windows per day")],
    [("c", "step", "Cost model first|ops = fixed + per item|sets the schedule")],
    [("r", "step", "Mixed cadences|one router route runs|only on Mondays")],
    [("w", "step", "Targeted sheet writes|batchUpdate by key|no clear-and-rewrite")],
    [("e", "step", "Error routes|onerror → Ignore|for 404 on polled APIs")],
], [("s", "c"), ("c", "r"), ("r", "w"), ("w", "e")])

D["competitor-conquesting"] = ("Competitor conquesting: how the P1 tactics connect", [
    [("ai", "src", "Auction Insights|who bids on your brand"), ("lib", "src", "Ad libraries · Reddit|their offers, buyers' words")],
    [("s", "step", "Search: competitor brand|+ alternative · vs · pricing|bare brand = negative")],
    [("lp", "out", "Comparison page|per competitor and intent|dated, checkable facts")],
    [("cl", "step", "LinkedIn company list|their customers"), ("cs", "step", "Custom segment|per competitor")],
    [("k", "human", "Kill line set before launch|cost per lead · lead → SQL")],
], [("ai", "s"), ("lib", "s"), ("s", "lp"), ("lp", "cl"), ("lp", "cs"), ("cl", "k"), ("cs", "k")],
    "Platform rules and GDPR draw the line; tactics outside it are listed separately, not ranked.")

D["market-watchdog"] = ("Market-relative watchdog (Apps Script)", [
    [("ex", "src", "Ad export|campaign + ad names|spend · leads · qualified")],
    [("n", "step", "Parse the naming convention|market · concept · format|country from the name")],
    [("c", "step", "Market × concept cells|vs rolling median|of the same market"), ("dq", "out", "Data quality|holes reported, not used")],
    [("d", "out", "Daily control|over · watch · learning|paid above market"), ("m", "out", "Monthly concept choice|pick per market")],
    [("h", "human", "Decision log|people decide")],
], [("ex", "n"), ("n", "c"), ("n", "dq"), ("c", "d"), ("c", "m"), ("d", "h"), ("m", "h")],
    "No cell is judged before it has spent what 20 qualified leads cost in its market.")

D["intent-signals-to-bdr"] = ("Intent signals → BDR tasks", [
    [("p", "src", "Product events|in the CRM"), ("w", "src", "Pricing-page visits|third-party intent")],
    [("sc", "step", "CRM score + reasons|rule sales can read")],
    [("mk", "step", "Make, weekdays 07:30|top N by score|N = rep capacity")],
    [("b", "ai", "Claude brief|why now · who · opener"), ("ho", "step", "Holdout|no task"), ("no", "step", "No owner|for RevOps")],
    [("t", "out", "CRM call task|for the account owner"), ("lg", "out", "Log sheet|every account, every group")],
    [("r", "human", "Readout every 2 weeks|meetings: routed vs holdout")],
], [("p", "sc"), ("w", "sc"), ("sc", "mk"), ("mk", "ho"), ("mk", "b"), ("mk", "no"), ("b", "t"), ("ho", "lg"), ("no", "lg"), ("t", "r"), ("lg", "r")],
    "The kill line is written before launch: no lift over the holdout after ~150 accounts means stop.")

D["local-service-landing"] = ("Landing page for a local service, without the client's developer", [
    [("b", "human", "Brief|verified facts · what|they don't do · who answers")],
    [("m", "step", "Message map|search cluster → promise|→ proof → next step")],
    [("p", "step", "One static page|client's brand · phone first|form → webhook → lead log")],
    [("t", "step", "Measurement|consent · Ads + GA4|click IDs · test lead")],
    [("q", "out", "QA script + manual checks|HTTPS · legal · 390 px")],
    [("g", "human", "Spend gate + stop rule|written before the switch")],
    [("d", "out", "Decision log|keep · iterate · roll back")],
], [("b", "m"), ("m", "p"), ("p", "t"), ("t", "q"), ("q", "g"), ("g", "d")],
    "Small accounts never reach significance on conversion rate, so the test is a pre-registered decision rule.")

def render_ring(name, title, outer, inner, caption):
    """Nine guards on an ellipse, exchangeable skills in the middle."""
    w, h, cx, cy, rx, ry, bw, bh = 960, 600, 480, 312, 372, 208, 178, 56
    out = [f'<ellipse class="e" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke-dasharray="5 5"/>']
    for i, (label, sub) in enumerate(outer):
        a = math.radians(-90 + i * 360 / len(outer))
        x, y = cx + rx * math.cos(a) - bw / 2, cy + ry * math.sin(a) - bh / 2
        out.append(f'<rect class="out" x="{x:.1f}" y="{y:.1f}" width="{bw}" height="{bh}" rx="8"/>')
        out.append(f'<text class="t" text-anchor="middle" x="{x + bw / 2:.1f}" y="{y + 24:.1f}">{html.escape(label)}</text>')
        out.append(f'<text class="s" text-anchor="middle" x="{x + bw / 2:.1f}" y="{y + 43:.1f}">{html.escape(sub)}</text>')
    iw, ih, gap = 124, 40, 12
    x0, y0 = cx - (3 * iw + 2 * gap) / 2, cy - (3 * ih + 2 * gap) / 2 + 12
    out.append(f'<text class="t" text-anchor="middle" x="{cx}" y="{y0 - 16:.1f}">Your skills, any topic</text>')
    for i, label in enumerate(inner):
        x, y = x0 + (i % 3) * (iw + gap), y0 + (i // 3) * (ih + gap)
        kind = "note" if label.endswith("…") else "step"
        out.append(f'<rect class="{kind}" x="{x:.1f}" y="{y:.1f}" width="{iw}" height="{ih}" rx="6"/>')
        out.append(f'<text class="l" text-anchor="middle" x="{x + iw / 2:.1f}" y="{y + 25:.1f}">{html.escape(label)}</text>')
    out.append(f'<text class="s" x="{MARGIN_X}" y="{h - 14}">{html.escape(caption)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
           f'aria-label="{html.escape(title)}"><title>{html.escape(title)}</title><style>{CSS}</style>'
           f'<rect class="bg" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>'
           f'<text class="t" x="{MARGIN_X}" y="36">{html.escape(title)}</text>' + "".join(out) + "</svg>")
    with open(os.path.join(OUT, name + ".svg"), "w") as f:
        f.write(svg)


for k, (title, cols, edges, *cap) in D.items():
    render(k, title, cols, edges, cap[0] if cap else "")
render_ring("skill-bodyguards", "Skill bodyguards", [
    ("Upkeep", "saves what we learned"), ("Audit", "finds the errors"), ("Refine", "fixes them"),
    ("Critic", "sends drafts back"), ("Trigger test", "right skill wakes up"),
    ("Regression test", "same task, before/after"), ("Economy", "looks for a cheaper way"),
    ("Secret guard", "stops passwords"), ("Retirement", "archives the unused"),
], ["ads", "reporting", "hiring", "support", "taxes", "travel", "legal", "recipes", "your topic…"],
    "Swap the middle. The nine around it stay the same.")
print(f"{len(D) + 1} diagrams → {OUT}")
