"""Look and feel: the dark theme, logo, opening animation, and small HTML building blocks."""

import html
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
# One line, no indentation: Streamlit's markdown would otherwise show indented HTML as code.
LOGO_MARK = re.sub(r">\s+<", "><", (ASSETS / "logo-mark.svg").read_text()).strip()


def _flat(markup: str) -> str:
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())

SOURCE_COLORS = {"SEC": "#338ced", "Federal Register": "#00a888", "Congress": "#e24d8b", "EDGAR": "#d28e05"}

CSS = """
<style>
.block-container {padding-top: 1.6rem; max-width: 1240px;}
[data-testid="stDecoration"] {display: none;}
.stApp {background:
   radial-gradient(1200px 500px at 85% -10%, rgba(34,211,238,.07), transparent 60%),
   radial-gradient(900px 500px at -10% 10%, rgba(139,124,246,.08), transparent 60%), #0B0E13;}
.mono {font-family:'JetBrains Mono', ui-monospace, monospace;}

/* ---------- Opening animation (logo intro) ---------- */
@keyframes riSplashOut {to {opacity:0; visibility:hidden;}}
@keyframes riRingIn {from {opacity:0; transform:scale(.6);} to {opacity:1; transform:scale(1);}}
@keyframes riSweep {from {transform:rotate(-120deg);} to {transform:rotate(0deg);}}
@keyframes riBlip {0% {opacity:0; transform:scale(.3);} 60% {opacity:1; transform:scale(1.2);} 100% {opacity:1; transform:scale(1);}}
@keyframes riFadeUp {from {opacity:0; transform:translateY(12px);} to {opacity:1; transform:none;}}
.ri-splash {position:fixed; inset:0; z-index:999999; background:#07090C; display:flex; flex-direction:column;
  align-items:center; justify-content:center; animation:riSplashOut .7s ease-in 2.5s forwards; pointer-events:none;}
.ri-splash svg {width:132px; height:132px; filter:drop-shadow(0 0 28px rgba(34,211,238,.35));}
.ri-splash svg circle, .ri-splash svg rect {transform-origin:32px 32px; animation:riRingIn .7s cubic-bezier(.2,.8,.2,1) both;}
.ri-splash svg path {transform-origin:32px 32px; animation:riSweep 1.3s cubic-bezier(.3,.7,.2,1) .25s both;}
.ri-splash svg circle:nth-last-child(-n+2) {transform-origin:44.5px 17.8px; animation:riBlip .5s ease-out 1.35s both;}
.ri-splash .ri-word {margin-top:22px; font-size:2.1rem; font-weight:700; color:#E6EDF3; letter-spacing:-.02em;
  animation:riFadeUp .6s ease-out .9s both;}
.ri-splash .ri-word span {font-weight:300; color:#22D3EE; margin-left:8px;}
.ri-splash .ri-splash-tag {margin-top:8px; color:#8B949E; font-size:.78rem; letter-spacing:.24em; text-transform:uppercase;
  animation:riFadeUp .6s ease-out 1.15s both;}

/* ---------- Top bar ---------- */
.ri-top {display:flex; align-items:center; justify-content:space-between; padding:4px 0 14px;
  border-bottom:1px solid #1C232C; margin-bottom:18px;}
.ri-brand {display:flex; align-items:center; gap:12px;}
.ri-brand svg {width:38px; height:38px;}
.ri-brand .ri-name {font-size:1.35rem; font-weight:700; color:#E6EDF3; letter-spacing:-.02em; line-height:1;}
.ri-brand .ri-name span {font-weight:300; color:#22D3EE; margin-left:5px;}
.ri-brand .ri-sub {font-size:.72rem; color:#8B949E; letter-spacing:.14em; text-transform:uppercase; margin-top:4px;}
.ri-status {display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end;}
.ri-chip {font-family:'JetBrains Mono', ui-monospace, monospace; font-size:.7rem; color:#8B949E;
  border:1px solid #232A33; background:#10151C; border-radius:999px; padding:4px 10px;}
.ri-dot {display:inline-block; width:7px; height:7px; border-radius:50%; background:#3FB950; margin-right:6px;
  box-shadow:0 0 8px #3FB950; vertical-align:middle;}

/* ---------- Hero ---------- */
.ri-hero {border:1px solid #1F2630; border-radius:14px; padding:30px 32px 26px; margin-bottom:18px;
  background:linear-gradient(135deg, rgba(139,124,246,.10), rgba(34,211,238,.06) 55%, rgba(11,14,19,0) 100%), #0E1218;
  position:relative; overflow:hidden; animation:riFadeUp .6s ease-out both;}
.ri-hero:before {content:""; position:absolute; inset:0; pointer-events:none; opacity:.5;
  background-image:linear-gradient(#18202A 1px, transparent 1px), linear-gradient(90deg, #18202A 1px, transparent 1px);
  background-size:36px 36px; mask-image:radial-gradient(ellipse at 70% 30%, black 10%, transparent 70%);}
.ri-kicker {font-family:'JetBrains Mono', ui-monospace, monospace; font-size:.72rem; color:#22D3EE; letter-spacing:.12em;
  text-transform:uppercase; position:relative;}
.ri-title {font-size:2.35rem; line-height:1.12; font-weight:700; color:#E6EDF3; letter-spacing:-.025em;
  margin:10px 0 10px; max-width:820px; position:relative;}
.ri-title .ri-accent {background:linear-gradient(90deg,#8B7CF6,#22D3EE); -webkit-background-clip:text;
  background-clip:text; color:transparent;}
.ri-lede {color:#A8B3BF; font-size:1rem; max-width:760px; margin:0 0 18px; position:relative;}
.ri-steps {display:grid; grid-template-columns:repeat(3,1fr); gap:10px; position:relative;}
.ri-step {background:rgba(16,21,28,.85); border:1px solid #232A33; border-radius:10px; padding:11px 13px;}
.ri-step b {display:block; color:#E6EDF3; font-size:.88rem; margin-bottom:2px;}
.ri-step span {color:#8B949E; font-size:.8rem; line-height:1.4;}
.ri-step i {font-style:normal; font-family:'JetBrains Mono', monospace; color:#22D3EE; margin-right:7px;}
@media (max-width: 820px) {.ri-steps {grid-template-columns:1fr;} .ri-title {font-size:1.8rem;}}

/* ---------- Desk tiles ---------- */
.ri-tiles {display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:4px 0 16px;}
.ri-tile {background:#10151C; border:1px solid #1F2630; border-radius:10px; padding:12px 14px; position:relative; overflow:hidden;}
.ri-tile:before {content:""; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--c);}
.ri-tile .k {font-size:.7rem; color:#8B949E; text-transform:uppercase; letter-spacing:.08em;}
.ri-tile .v {font-size:1.7rem; font-weight:600; color:#E6EDF3; margin-top:2px; font-variant-numeric:tabular-nums;}
.ri-tile .s {font-size:.72rem; color:#8B949E;}
@media (max-width: 820px) {.ri-tiles {grid-template-columns:repeat(2,1fr);}}

/* ---------- Section labels, cards ---------- */
.ri-eyebrow {font-family:'JetBrains Mono', ui-monospace, monospace; font-size:.7rem; letter-spacing:.1em;
  text-transform:uppercase; color:#8B949E; margin:6px 0 8px;}
.ri-h {font-size:1.05rem; font-weight:600; color:#E6EDF3; margin:0;}
.ri-hsub {font-size:.8rem; color:#8B949E; margin:2px 0 8px;}
.stTabs [data-baseweb="tab-list"] {gap:26px; border-bottom:1px solid #1C232C;}
.stTabs [data-baseweb="tab"] {padding-left:0; padding-right:0; font-weight:500;}

/* Signal feed */
.ri-feed {display:flex; flex-direction:column; gap:8px;}
.ri-item {display:grid; grid-template-columns:92px 1fr; gap:14px; background:#10151C; border:1px solid #1F2630;
  border-radius:10px; padding:11px 14px; transition:border-color .15s, transform .15s;}
.ri-item:hover {border-color:#2F3B4A; transform:translateY(-1px);}
.ri-item .d {font-family:'JetBrains Mono', monospace; font-size:.74rem; color:#8B949E; padding-top:2px;}
.ri-item a {color:#E6EDF3; text-decoration:none; font-weight:500; font-size:.92rem; line-height:1.35;}
.ri-item a:hover {color:#7CC4FA;}
.ri-item .m {font-size:.76rem; color:#8B949E; margin-top:4px;}
.ri-tag {display:inline-flex; align-items:center; gap:5px; font-size:.68rem; color:#C9D1D9; border:1px solid #2A323D;
  border-radius:999px; padding:1px 8px; margin:5px 5px 0 0; background:#0E1218;}
.ri-tag:before {content:""; width:6px; height:6px; border-radius:50%; background:var(--c);}

/* Research answers */
.ri-query {font-size:1.3rem; font-weight:600; color:#E6EDF3; margin:4px 0 4px; letter-spacing:-.01em;}
.ri-meta {font-family:'JetBrains Mono', monospace; font-size:.72rem; color:#8B949E; margin-bottom:10px;}
.ri-meta b {color:#22D3EE; font-weight:500;}
.ri-sources {display:grid; grid-template-columns:repeat(auto-fill, minmax(260px,1fr)); gap:10px;}
.ri-card {border:1px solid #1F2630; border-radius:10px; padding:10px 12px; background:#10151C;}
.ri-card a {color:#E6EDF3; text-decoration:none; font-size:.86rem; font-weight:500; line-height:1.35; display:block; margin-top:6px;}
.ri-card a:hover {color:#7CC4FA;}
.ri-card .ri-date {font-size:.72rem; color:#8B949E; margin-top:4px;}
.ri-num {font-family:'JetBrains Mono', monospace; font-size:.7rem; color:#8B949E; margin-left:4px;}

/* Suggested questions */
.stButton button[kind="secondary"] {text-align:left; justify-content:flex-start; min-height:3.2rem;
  background:#10151C; border-color:#1F2630;}
.stButton button[kind="secondary"]:hover {border-color:#22D3EE;}
.stButton button[kind="secondary"] > div, .stButton button[kind="secondary"] > div > span,
.stButton button[kind="secondary"] [data-testid="stMarkdownContainer"] {width:100%; justify-content:flex-start;}
.stButton button[kind="secondary"] [data-testid="stMarkdownContainer"] {white-space:normal; overflow:visible;}
.stButton button[kind="secondary"] p {text-align:left; white-space:normal; overflow:visible; text-overflow:clip;}

.ri-footnote {font-size:.74rem; color:#6E7681; border-top:1px solid #1C232C; padding-top:10px; margin-top:24px;}
</style>
"""


def splash_html() -> str:
    """Full-screen logo intro that plays once when the site opens, then fades away."""
    return (f'<div class="ri-splash">{LOGO_MARK}'
            '<div class="ri-word">RegIntel<span>AI</span></div>'
            '<div class="ri-splash-tag">See it coming</div></div>')


def topbar_html(refreshed_at: str, ai_ready: bool, n_signals: int) -> str:
    ai = '<span class="ri-dot"></span>Live' if ai_ready else "AI offline"
    return _flat(f"""
<div class="ri-top">
  <div class="ri-brand">{LOGO_MARK}
    <div><div class="ri-name">RegIntel<span>AI</span></div>
    <div class="ri-sub">Regulatory &amp; deal intelligence</div></div></div>
  <div class="ri-status">
    <span class="ri-chip">{ai}</span>
    <span class="ri-chip">{n_signals} signals</span>
    <span class="ri-chip">12 agencies · EDGAR · Congress</span>
    <span class="ri-chip">updated {html.escape(refreshed_at)}</span>
  </div>
</div>""")


def hero_html() -> str:
    return _flat("""
<div class="ri-hero">
  <div class="ri-kicker">// Regulatory &amp; deal intelligence for financial institutions</div>
  <div class="ri-title">See regulatory and deal risk <span class="ri-accent">coming from a mile away.</span></div>
  <p class="ri-lede">One live view of what regulators, Congress and the market's own filings are signaling, sorted by
  the desk it hits: M&amp;A, ECM, DCM, bank capital, sanctions and trade, Latin America and emerging markets. Ask questions; every answer is sourced.</p>
  <div class="ri-steps">
    <div class="ri-step"><b><i>01</i>Detect</b><span>New rules, enforcement, deal filings and bills, pulled live from official sources.</span></div>
    <div class="ri-step"><b><i>02</i>Route</b><span>Each signal is tagged to the desks it affects, with deadlines on a forward horizon.</span></div>
    <div class="ri-step"><b><i>03</i>Verify</b><span>Every answer cites its source; any link the search didn't return is removed.</span></div>
  </div>
</div>""")


def desk_tiles_html(counts: dict, colors: dict, horizon_by_desk: dict) -> str:
    tiles = []
    for desk, n in counts.items():
        upcoming = horizon_by_desk.get(desk, 0)
        sub = f"{upcoming} upcoming date{'s' if upcoming != 1 else ''}" if upcoming else "no dated deadlines"
        tiles.append(f'<div class="ri-tile" style="--c:{colors[desk]}"><div class="k">{html.escape(desk)}</div>'
                     f'<div class="v">{n}</div><div class="s">{sub}</div></div>')
    return f'<div class="ri-tiles">{"".join(tiles)}</div>'


def tag(label: str, color: str) -> str:
    return f'<span class="ri-tag" style="--c:{color}">{html.escape(label)}</span>'


def feed_html(signals, colors: dict, limit: int = 40) -> str:
    rows = []
    for s in signals[:limit]:
        d = s["date"].strftime("%b %d, %Y") if s["date"] else "—"
        tags = "".join(tag(x, colors.get(x, "#8B949E")) for x in s["desks"])
        rows.append(
            f'<div class="ri-item"><div class="d">{d}</div><div>'
            f'<a href="{html.escape(s["link"])}" target="_blank">{html.escape(s["title"])}</a>'
            f'<div class="m">{html.escape(s["agency"])} · {html.escape(s["kind"])}</div>{tags}</div></div>')
    return f'<div class="ri-feed">{"".join(rows)}</div>'


def source_cards_html(sources: list[dict]) -> str:
    cards = []
    for i, s in enumerate(sources, 1):
        date = f'<div class="ri-date">{html.escape(s["date"])}</div>' if s.get("date") else ""
        cards.append(f'<div class="ri-card">{tag(s["kind"], SOURCE_COLORS.get(s["kind"], "#8B949E"))}'
                     f'<span class="ri-num">[{i}]</span>'
                     f'<a href="{html.escape(s["url"])}" target="_blank">{html.escape(s["title"])}</a>{date}</div>')
    return f'<div class="ri-sources">{"".join(cards)}</div>'


def answer_meta_html(n_searches: int, n_sources: int, removed: int, model: str | None) -> str:
    parts = [f"<b>{n_searches}</b> live search{'es' if n_searches != 1 else ''}",
             f"<b>{n_sources}</b> verified source{'s' if n_sources != 1 else ''}"]
    if removed:
        parts.append(f"<b>{removed}</b> unverified link{'s' if removed != 1 else ''} removed")
    if model:
        parts.append(html.escape(model))
    return f'<div class="ri-meta">{" · ".join(parts)}</div>'
