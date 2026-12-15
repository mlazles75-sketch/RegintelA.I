"""Look and feel: page styling and small HTML building blocks for the Streamlit app."""

import html

SOURCE_COLORS = {          # muted colors for the source badges
    "SEC": "#1F3A5F",
    "Federal Register": "#0F6E6E",
    "Congress": "#7A2E3A",
    "EDGAR": "#8A6116",
}

CSS = """
<style>
/* Page width and spacing */
.block-container {padding-top: 2.2rem; max-width: 1180px;}
[data-testid="stDecoration"] {display: none;}

/* Header */
.ri-header {display:flex; justify-content:space-between; align-items:flex-end;
            border-bottom:1px solid #E2E6EC; padding-bottom:14px; margin-bottom:18px;}
.ri-brand {font-family:'Source Serif 4', Georgia, serif; font-size:2.05rem; font-weight:700;
           color:#1B2430; letter-spacing:-0.01em; line-height:1.1;}
.ri-brand span {color:#1F5FAD;}
.ri-tagline {color:#5B6676; font-size:0.95rem; margin-top:4px;}
.ri-live {text-align:right; color:#5B6676; font-size:0.78rem; line-height:1.6;}
.ri-dot {display:inline-block; width:7px; height:7px; border-radius:50%; background:#2E8B57;
         margin-right:6px; vertical-align:middle;}

/* Metric cards */
[data-testid="stMetric"] {background:#F8F9FB; border:1px solid #E2E6EC; border-radius:8px;
                          padding:14px 16px;}
[data-testid="stMetricLabel"] p {font-size:0.72rem !important; text-transform:uppercase;
                                 letter-spacing:0.06em; color:#5B6676;}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {gap:28px; border-bottom:1px solid #E2E6EC;}
.stTabs [data-baseweb="tab"] {padding-left:0; padding-right:0; font-weight:500;}

/* Labels, query, answer meta */
.ri-eyebrow {font-size:0.7rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase;
             color:#5B6676; margin:2px 0 6px;}
.ri-query {font-family:'Source Serif 4', Georgia, serif; font-size:1.35rem; font-weight:600;
           color:#1B2430; margin:6px 0 4px;}
.ri-meta {font-size:0.78rem; color:#5B6676; margin-bottom:10px;}
.ri-meta b {color:#1B2430; font-weight:600;}

/* Source cards */
.ri-sources {display:grid; grid-template-columns:repeat(auto-fill, minmax(260px, 1fr)); gap:10px;
             margin-top:4px;}
.ri-card {border:1px solid #E2E6EC; border-radius:8px; padding:10px 12px; background:#FFFFFF;}
.ri-card a {color:#1B2430; text-decoration:none; font-size:0.86rem; font-weight:500; line-height:1.35;
            display:block; margin-top:6px;}
.ri-card a:hover {color:#1F5FAD; text-decoration:underline;}
.ri-card .ri-date {font-size:0.74rem; color:#5B6676; margin-top:4px;}
.ri-badge {display:inline-block; font-size:0.66rem; font-weight:600; letter-spacing:0.05em;
           text-transform:uppercase; color:#FFFFFF; padding:2px 7px; border-radius:4px;}
.ri-num {font-size:0.72rem; color:#5B6676; margin-left:6px;}

/* Suggested questions */
.stButton button[kind="secondary"] {text-align:left; justify-content:flex-start; min-height:3.2rem;}
.stButton button[kind="secondary"] > div,
.stButton button[kind="secondary"] > div > span,
.stButton button[kind="secondary"] [data-testid="stMarkdownContainer"] {width:100%; justify-content:flex-start;}
.stButton button[kind="secondary"] [data-testid="stMarkdownContainer"] {white-space:normal; overflow:visible;}
.stButton button[kind="secondary"] p {text-align:left; white-space:normal; overflow:visible; text-overflow:clip;}

/* Intro (shown when the page first opens) */
@keyframes riFadeUp {from {opacity:0; transform:translateY(14px);} to {opacity:1; transform:none;}}
.ri-hero {background:linear-gradient(135deg, #0E2240 0%, #1F3A5F 60%, #2B5283 100%); color:#FFFFFF;
          border-radius:12px; padding:38px 40px 30px; margin-bottom:22px; position:relative; overflow:hidden;
          animation:riFadeUp .6s ease-out both;}
.ri-hero:after {content:""; position:absolute; right:-80px; top:-80px; width:320px; height:320px;
                border-radius:50%; background:radial-gradient(circle, rgba(255,255,255,.10), rgba(255,255,255,0) 70%);}
.ri-hero .ri-kicker {font-size:0.72rem; font-weight:600; letter-spacing:0.12em; text-transform:uppercase;
                     color:#A9C3E6; animation:riFadeUp .6s ease-out .05s both;}
.ri-hero .ri-title {font-family:'Source Serif 4', Georgia, serif; font-size:2.5rem; line-height:1.15; font-weight:700;
             color:#FFFFFF !important; margin:10px 0 10px; padding:0; max-width:760px; animation:riFadeUp .6s ease-out .12s both;}
.ri-hero .ri-accent {color:#9CC2F2;}
.ri-hero p.ri-sub {color:#D5E0EE; font-size:1.02rem; max-width:720px; margin:0 0 22px;
                   animation:riFadeUp .6s ease-out .2s both;}
.ri-steps {display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; animation:riFadeUp .6s ease-out .3s both;}
.ri-step {background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.16); border-radius:8px; padding:12px 14px;}
.ri-step b {display:block; color:#FFFFFF; font-size:0.9rem; margin-bottom:3px;}
.ri-step span {color:#C9D6E8; font-size:0.8rem; line-height:1.4;}
.ri-step i {font-style:normal; color:#9CC2F2; font-weight:700; margin-right:6px;}
.ri-pills {margin-top:18px; animation:riFadeUp .6s ease-out .4s both;}
.ri-pill {display:inline-block; font-size:0.72rem; color:#E4ECF7; border:1px solid rgba(255,255,255,.25);
          border-radius:999px; padding:3px 10px; margin:0 6px 6px 0;}
.ri-pill .ri-dot {width:6px; height:6px;}
@media (max-width: 800px) {.ri-steps {grid-template-columns:1fr;} .ri-hero .ri-title {font-size:1.9rem;}}

/* Chart cards */
.ri-chart-title {font-weight:600; font-size:0.95rem; color:#1B2430; margin-bottom:0;}
.ri-chart-sub {font-size:0.78rem; color:#5B6676; margin-bottom:6px;}

.ri-footnote {font-size:0.75rem; color:#7A8494; border-top:1px solid #E2E6EC; padding-top:10px;
              margin-top:24px;}
</style>
"""


def header_html(refreshed_at: str, ai_ready: bool) -> str:
    status = "Live sources" if ai_ready else "Live sources · AI not configured"
    return f"""
<div class="ri-header">
  <div>
    <div class="ri-brand">RegIntel <span>AI</span></div>
    <div class="ri-tagline">Regulatory intelligence for crypto &amp; fintech, sourced from official U.S. government records</div>
  </div>
  <div class="ri-live">
    <div><span class="ri-dot"></span>{status}</div>
    <div>SEC · Federal Register · Congress.gov · EDGAR</div>
    <div>SEC feed updated {html.escape(refreshed_at)}</div>
  </div>
</div>"""


def badge(kind: str) -> str:
    color = SOURCE_COLORS.get(kind, "#5B6676")
    return f'<span class="ri-badge" style="background:{color}">{html.escape(kind)}</span>'


def source_cards_html(sources: list[dict]) -> str:
    cards = []
    for i, s in enumerate(sources, 1):
        date = f'<div class="ri-date">{html.escape(s["date"])}</div>' if s.get("date") else ""
        cards.append(
            f'<div class="ri-card">{badge(s["kind"])}<span class="ri-num">[{i}]</span>'
            f'<a href="{html.escape(s["url"])}" target="_blank">{html.escape(s["title"])}</a>{date}</div>')
    return f'<div class="ri-sources">{"".join(cards)}</div>'


def answer_meta_html(n_searches: int, n_sources: int, removed: int, model: str | None) -> str:
    parts = [f"<b>{n_searches}</b> search{'es' if n_searches != 1 else ''} of official sources",
             f"<b>{n_sources}</b> verified source{'s' if n_sources != 1 else ''} cited"]
    if removed:
        parts.append(f"<b>{removed}</b> unverified link{'s' if removed != 1 else ''} removed")
    if model:
        parts.append(html.escape(model))
    return f'<div class="ri-meta">{" · ".join(parts)}</div>'


def hero_html(refreshed_at: str, n_releases: int) -> str:
    """The intro banner shown when someone first opens the site."""
    return f"""
<div class="ri-hero">
  <div class="ri-kicker">RegIntel AI · Regulatory intelligence for crypto &amp; fintech</div>
  <div class="ri-title">What are regulators and Congress doing, and <span class="ri-accent">why does it matter for crypto?</span></div>
  <p class="ri-sub">Ask a question in plain English. RegIntel searches official U.S. government records live
  and answers with a verified source for every fact.</p>
  <div class="ri-steps">
    <div class="ri-step"><b><i>01</i>Ask</b><span>Rules, bills, enforcement or company disclosures.</span></div>
    <div class="ri-step"><b><i>02</i>Search official records</b><span>SEC, Federal Register, Congress.gov and EDGAR, searched live.</span></div>
    <div class="ri-step"><b><i>03</i>Verify every link</b><span>Any link that didn't come from those searches is removed.</span></div>
  </div>
  <div class="ri-pills">
    <span class="ri-pill"><span class="ri-dot"></span>Live</span>
    <span class="ri-pill">{n_releases} SEC releases tracked</span>
    <span class="ri-pill">SEC feed updated {html.escape(refreshed_at)}</span>
  </div>
</div>"""
