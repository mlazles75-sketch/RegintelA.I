"""
RegIntel AI — SEC Regulatory Intelligence for Crypto & Fintech
Author: Matthew Lazo

Pulls the latest SEC press releases, ranks them by relevance to crypto and
fintech companies, writes AI regulatory reports, and lets users chat with an
assistant that searches SEC press releases, the Federal Register and
Congress.gov live and cites every source.
"""

import random
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

import pandas as pd
import streamlit as st
from bs4 import BeautifulSoup

# --------------------------------------------------------------------------
# Page setup
# --------------------------------------------------------------------------
st.set_page_config(page_title="RegIntel AI · SEC Tracker", page_icon="📈", layout="wide")

def secret(name, default=None):
    """Read a secret without crashing when no secrets file exists."""
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


SEC_FEED_URL = "https://www.sec.gov/news/pressreleases.rss"
# The SEC's fair-access policy requires a real contact email in the User-Agent
# of every automated request. It lives in secrets, so it isn't hard-coded here.
CONTACT_EMAIL = (secret("SEC_CONTACT_EMAIL") or "").strip()
HEADERS = {"User-Agent": f"RegIntelAI student research project {CONTACT_EMAIL or '(no contact set)'}"}

PREFERRED_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-2.5-flash-lite",
]

DISCLAIMER = "For research and informational purposes only. Not legal advice."


def md_safe(text: str) -> str:
    """Escape dollar signs so Streamlit doesn't render '$37 million' as math."""
    return (text or "").replace("$", r"\$")


# --------------------------------------------------------------------------
# Classification & scoring (one place, so every part of the app agrees)
# --------------------------------------------------------------------------
ACTION_TYPES = [
    ("Final rule / adopted", ["adopts", "adopted", "final rule", "final amendments"]),
    ("Proposed rule", ["proposes", "proposal", "proposed", "rescission", "request for comment"]),
    ("Enforcement", ["charges", "charged", "fraud", "defraud", "defrauding", "settles",
                     "censures", "obtains judgment", "bars"]),
    ("International cooperation", ["mou", "memorandum of understanding", "cooperation"]),
    ("Meeting / outreach", ["meeting", "seminar", "roundtable", "outreach", "awareness",
                            "committee", "conference"]),
    ("Guidance / statement", ["statement", "guidance", "staff bulletin", "faq"]),
]

RELEVANCE_POINTS = {
    "crypto": 5, "digital asset": 5, "stablecoin": 5, "token": 4, "tokenization": 4,
    "tokenized": 4, "blockchain": 4, "custody": 4, "broker-dealer": 2, "exchange": 2,
    "proposed": 3, "proposes": 3, "proposal": 3, "final rule": 4, "adopts": 4,
    "comment period": 2, "request for comment": 2,
    "capital formation": 2, "crowdfunding": 2, "ipo": 2, "private markets": 2,
    "investment adviser": 1, "registered fund": 1, "private fund": 1,
    "compliance": 1, "fraud": 1, "defraud": 1, "charges": 1,
}

DIRECT_CRYPTO = ["crypto", "digital asset", "stablecoin", "token", "tokenization",
                 "tokenized", "blockchain"]
INDIRECT = ["custody", "broker-dealer", "exchange", "investment adviser",
            "registered fund", "private fund"]


def _has(text: str, phrase: str) -> bool:
    return re.search(r"\b" + re.escape(phrase) + r"s?\b", text) is not None


def classify(title: str, description: str = "") -> str:
    text = f"{title} {description}".lower()
    for label, words in ACTION_TYPES:
        if any(_has(text, w) for w in words):
            return label
    return "Other update"


def score(title: str, description: str = ""):
    text = f"{title} {description}".lower()
    matched = [(kw, pts) for kw, pts in RELEVANCE_POINTS.items() if _has(text, kw)]
    return sum(p for _, p in matched), [kw for kw, _ in matched]


def crypto_relevance(title: str, description: str = "") -> str:
    text = f"{title} {description}".lower()
    if any(_has(text, w) for w in DIRECT_CRYPTO):
        return "Direct"
    if any(_has(text, w) for w in INDIRECT):
        return "Indirect"
    return "Background"


# --------------------------------------------------------------------------
# SEC data
# --------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner="Pulling the latest SEC press releases…")
def load_announcements():
    req = urllib.request.Request(SEC_FEED_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        root = ET.fromstring(resp.read())

    items = []
    for node in root.findall(".//item"):
        raw_date = (node.findtext("pubDate") or "").strip()
        try:
            date = parsedate_to_datetime(raw_date)
        except Exception:
            date = None
        title = " ".join((node.findtext("title") or "Untitled").split())
        desc = " ".join((node.findtext("description") or "").split())
        pts, kws = score(title, desc)
        items.append({
            "title": title,
            "link": (node.findtext("link") or "").strip(),
            "date": date,
            "date_text": date.strftime("%b %d, %Y") if date else "Unknown date",
            "description": desc,
            "action_type": classify(title, desc),
            "score": pts,
            "keywords": kws,
            "crypto_relevance": crypto_relevance(title, desc),
        })

    items.sort(key=lambda a: (a["score"], a["date"].timestamp() if a["date"] else 0), reverse=True)
    return items, datetime.now().strftime("%b %d, %Y %I:%M %p")


def _download_article(url: str, max_chars: int = 15000) -> str:
    """Plain (uncached) download, safe to run in parallel threads."""
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=8) as resp:
            page = resp.read().decode("utf-8", errors="replace")
        soup = BeautifulSoup(page, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "noscript", "aside"]):
            tag.decompose()
        body = soup.find("article") or soup.find("main") or soup.body or soup
        return re.sub(r"\s+", " ", body.get_text(" ", strip=True))[:max_chars]
    except Exception:
        return ""


@st.cache_data(ttl=86400, show_spinner=False)
def get_article_text(url: str, max_chars: int = 15000) -> str:
    return _download_article(url, max_chars)


# --------------------------------------------------------------------------
# Live research tools: the AI calls these to look things up for each question
# --------------------------------------------------------------------------
import json
import html as html_lib
import urllib.parse

DATA_GOV_KEY = (secret("DATA_GOV_API_KEY") or "DEMO_KEY").strip()


def current_congress(today=None) -> int:
    year = (today or datetime.now()).year
    return (year - 1789) // 2 + 1   # 2025–2026 → 119th Congress


@st.cache_data(ttl=3600, show_spinner=False)
def _http_json(url: str, body: dict | None = None, timeout: int = 12):
    """GET (or POST when body is given) a JSON API. Cached for an hour."""
    data = json.dumps(body).encode() if body is not None else None
    headers = dict(HEADERS, Accept="application/json")
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _clean(text: str, limit: int = 600) -> str:
    text = re.sub(r"<[^>]+>", " ", html_lib.unescape(text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] + ("…" if len(text) > limit else "")


# ---- SEC press releases (already loaded) ----------------------------------
def search_sec_press_releases(query: str) -> dict:
    """Search the SEC's latest press releases (roughly the last 2–3 months of SEC
    announcements: enforcement actions, rule proposals, statements, events).

    Args:
        query: Keywords to look for, e.g. "crypto custody" or "fraud".
    """
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2]
    scored = []
    for i, a in enumerate(announcements):
        text = f"{a['title']} {a['description']}".lower()
        hits = sum(text.count(w) for w in words)
        if hits:
            scored.append((hits, i))
    scored.sort(reverse=True)
    results = []
    for rank, (_, i) in enumerate(scored[:6]):
        a = announcements[i]
        item = {"title": a["title"], "date": a["date_text"], "type": a["action_type"],
                "link": a["link"], "summary": a["description"]}
        if rank < 2:   # read the two best matches in full
            item["full_text_excerpt"] = get_article_text(a["link"], 5000)
        results.append(item)
    return {"source": "SEC press releases (sec.gov)", "results": results,
            "note": "No matching press releases." if not results else ""}


# ---- Federal Register: official proposed & final rules --------------------
FR_AGENCIES = {
    "SEC": ["securities-and-exchange-commission"],
    "CFTC": ["commodity-futures-trading-commission"],
    "both": ["securities-and-exchange-commission", "commodity-futures-trading-commission"],
}
FR_TYPES = {"proposed": ["PRORULE"], "final": ["RULE"], "any": ["PRORULE", "RULE"]}


def search_federal_register(query: str, rule_type: str = "any", agency: str = "SEC") -> dict:
    """Search the Federal Register, the official U.S. government record of proposed
    and final rules, for SEC and/or CFTC rulemaking of any date. Results include
    comment deadlines and effective dates.

    Args:
        query: Keywords, e.g. "crypto custody", "stablecoin", "transfer agent".
        rule_type: "proposed", "final", or "any".
        agency: "SEC", "CFTC", or "both".
    """
    params = [("conditions[term]", query), ("order", "relevance"), ("per_page", "8")]
    for slug in FR_AGENCIES.get(agency, FR_AGENCIES["SEC"]):
        params.append(("conditions[agencies][]", slug))
    for t in FR_TYPES.get(rule_type, FR_TYPES["any"]):
        params.append(("conditions[type][]", t))
    for f in ["title", "type", "abstract", "publication_date", "comments_close_on",
              "effective_on", "html_url", "docket_ids", "agency_names"]:
        params.append(("fields[]", f))
    url = "https://www.federalregister.gov/api/v1/documents.json?" + urllib.parse.urlencode(params)
    try:
        data = _http_json(url)
    except Exception as e:
        return {"error": f"Federal Register search failed: {e}"}
    results = [{
        "title": d.get("title"),
        "type": d.get("type"),
        "agencies": d.get("agency_names"),
        "published": d.get("publication_date"),
        "comments_close_on": d.get("comments_close_on"),
        "effective_on": d.get("effective_on"),
        "docket_ids": d.get("docket_ids"),
        "abstract": _clean(d.get("abstract"), 700),
        "link": d.get("html_url"),
    } for d in data.get("results", [])]
    return {"source": "Federal Register (federalregister.gov)", "total_matches": data.get("count", 0),
            "results": results, "today": datetime.now().strftime("%Y-%m-%d")}


# ---- Congress: bills ---------------------------------------------------------
BILL_PAGE = {"hr": "house-bill", "s": "senate-bill", "hjres": "house-joint-resolution",
             "sjres": "senate-joint-resolution", "hres": "house-resolution",
             "sres": "senate-resolution", "hconres": "house-concurrent-resolution",
             "sconres": "senate-concurrent-resolution"}
BILL_LABEL = {"hr": "H.R.", "s": "S.", "hjres": "H.J.Res.", "sjres": "S.J.Res.", "hres": "H.Res.",
              "sres": "S.Res.", "hconres": "H.Con.Res.", "sconres": "S.Con.Res."}
VERSION_STAGE = {"ih": "Introduced in House", "is": "Introduced in Senate",
                 "rh": "Reported in House", "rs": "Reported in Senate",
                 "rfs": "Passed House, referred to Senate", "rfh": "Passed Senate, referred to House",
                 "eh": "Passed House", "es": "Passed Senate", "eah": "House agreed to Senate amendment",
                 "eas": "Senate agreed to House amendment", "pcs": "Placed on Senate calendar",
                 "pch": "Placed on House calendar", "enr": "Passed both chambers (sent to President)"}


def _congress_url(congress: int, bill_type: str, number) -> str:
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(congress % 10 if congress % 100 not in (11, 12, 13) else 0, "th")
    return f"https://www.congress.gov/bill/{congress}{suffix}-congress/{BILL_PAGE.get(bill_type, 'house-bill')}/{number}"


def search_congress_bills(query: str, congress: int = 0) -> dict:
    """Search bills introduced in the U.S. Congress (legislation, not agency rules),
    e.g. crypto market-structure or stablecoin bills. Returns each bill's number,
    title, and the furthest stage its text has reached.

    Args:
        query: Keywords, e.g. "digital asset market structure" or "stablecoin".
        congress: Congress number (e.g. 119). Use 0 for the current Congress.
    """
    congress = congress or current_congress()
    body = {"query": f"({query}) collection:BILLS congress:{congress}",
            "pageSize": "25", "offsetMark": "*",
            "sorts": [{"field": "score", "sortOrder": "DESC"}]}
    try:
        data = _http_json(f"https://api.govinfo.gov/search?api_key={DATA_GOV_KEY}", body)
    except Exception as e:
        return {"error": f"Bill search failed: {e}"}

    bills = {}
    for r in data.get("results", []):
        pid = r.get("packageId") or ""
        m = re.match(r"BILLS-(\d+)([a-z]+?)(\d+)([a-z]+)$", pid)
        if not m:
            continue
        c, btype, num, version = int(m[1]), m[2], int(m[3]), m[4]
        key = (c, btype, num)
        entry = bills.setdefault(key, {
            "bill": f"{BILL_LABEL.get(btype, btype.upper())} {num}",
            "congress": c, "bill_type": btype, "bill_number": num,
            "title": r.get("title"), "versions": [], "link": _congress_url(c, btype, num)})
        entry["versions"].append({"stage": VERSION_STAGE.get(version, version), "date": r.get("dateIssued")})
    results = list(bills.values())[:8]
    for b in results:
        b["versions"].sort(key=lambda v: v["date"] or "")
        b["latest_text_version"] = b["versions"][-1] if b["versions"] else None
        del b["versions"]
    return {"source": "GovInfo / Congress.gov", "congress": congress, "results": results,
            "note": "Use get_bill_status for the latest action, sponsor and summary."}


def get_bill_status(congress: int, bill_type: str, bill_number: int) -> dict:
    """Get the latest status of one bill from Congress.gov: latest action, sponsor,
    cosponsor count, and the official Congressional Research Service summary.

    Args:
        congress: Congress number, e.g. 119.
        bill_type: "hr", "s", "hjres", "sjres", "hres", "sres", "hconres" or "sconres".
        bill_number: The bill number, e.g. 3633.
    """
    base = f"https://api.congress.gov/v3/bill/{congress}/{bill_type.lower()}/{bill_number}"
    try:
        bill = _http_json(f"{base}?format=json&api_key={DATA_GOV_KEY}").get("bill", {})
    except Exception as e:
        return {"error": f"Congress.gov lookup failed: {e}"}
    summary = ""
    try:
        sums = _http_json(f"{base}/summaries?format=json&api_key={DATA_GOV_KEY}").get("summaries", [])
        if sums:
            latest = sorted(sums, key=lambda s: s.get("updateDate") or "")[-1]
            summary = _clean(latest.get("text"), 2500)
    except Exception:
        pass
    sponsors = bill.get("sponsors") or []
    latest = bill.get("latestAction") or {}
    return {
        "source": "Congress.gov",
        "bill": f"{BILL_LABEL.get(bill_type.lower(), bill_type.upper())} {bill_number}",
        "title": bill.get("title"),
        "introduced": bill.get("introducedDate"),
        "sponsor": sponsors[0].get("fullName") if sponsors else None,
        "cosponsors": (bill.get("cosponsors") or {}).get("count"),
        "policy_area": (bill.get("policyArea") or {}).get("name"),
        "latest_action": {"date": latest.get("actionDate"), "text": latest.get("text")},
        "became_law": bool(bill.get("laws")),
        "crs_summary": summary or "No official summary yet.",
        "link": _congress_url(congress, bill_type.lower(), bill_number),
    }


TOOLS = {f.__name__: f for f in [search_sec_press_releases, search_federal_register,
                                 search_congress_bills, get_bill_status]}
TOOL_LABELS = {
    "search_sec_press_releases": "Searching SEC press releases",
    "search_federal_register": "Searching the Federal Register for rules",
    "search_congress_bills": "Searching bills in Congress",
    "get_bill_status": "Checking bill status on Congress.gov",
}


# --------------------------------------------------------------------------
# Gemini (retries + backup models)
# --------------------------------------------------------------------------
def get_gemini():
    """Return (client, model_order) or (None, []) if not configured."""
    key = secret("GEMINI_API_KEY")
    if not key:
        return None, []
    return _connect_gemini(key.strip())


@st.cache_resource(show_spinner=False)
def _connect_gemini(key):
    from google import genai

    from google.genai import types
    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=45_000))  # 45s max per request
    try:
        available = {
            m.name.replace("models/", "")
            for m in client.models.list()
            if "generateContent" in (m.supported_actions or [])
        }
        models = [m for m in PREFERRED_MODELS if m in available]
    except Exception:
        models = []
    return client, models or PREFERRED_MODELS


TEMPORARY_ERRORS = ("429", "500", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED",
                    "high demand", "overloaded")


def _run_with_tools(client, model, contents, config, use_tools, on_status):
    """One model attempt. If tools are on, let the model call them (up to 5 rounds)."""
    from google.genai import types

    for _ in range(5 if use_tools else 1):
        resp = client.models.generate_content(model=model, contents=contents, config=config)
        calls = resp.function_calls if use_tools else None
        if not calls:
            return resp.text
        contents.append(resp.candidates[0].content)   # keep the model's tool request
        parts = []
        for call in calls:
            args = dict(call.args or {})
            if on_status:
                hint = args.get("query") or args.get("bill_number") or ""
                on_status(f"{TOOL_LABELS.get(call.name, call.name)}… {hint}".strip())
            fn = TOOLS.get(call.name)
            try:
                result = fn(**args) if fn else {"error": f"Unknown tool {call.name}"}
            except Exception as e:
                result = {"error": str(e)[:300]}
            parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))
        contents.append(types.Content(role="user", parts=parts))
    # Too many lookups: ask for a final answer with what it has
    final_cfg = config.model_copy(update={"tools": None})
    return client.models.generate_content(model=model, contents=contents, config=final_cfg).text


def ask_gemini(contents, system_instruction=None, retries_per_model=2, on_status=None, use_tools=False):
    """Returns (text, model_used) or (None, None)."""
    client, models = get_gemini()
    if client is None:
        return None, None
    from google.genai import types

    if isinstance(contents, str):
        contents = [{"role": "user", "parts": [{"text": contents}]}]
    base_contents = [c if isinstance(c, types.Content) else types.Content.model_validate(c) for c in contents]
    cfg = {"system_instruction": system_instruction} if system_instruction else {}
    if use_tools:
        cfg["tools"] = list(TOOLS.values())
        cfg["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
    config = types.GenerateContentConfig(**cfg)

    last_good = st.session_state.get("last_good_model")
    order = sorted(models, key=lambda m: m != last_good)
    errors = []

    for model in order[:3]:   # at most 3 models, so a bad moment can't hang for minutes
        for attempt in range(retries_per_model):
            if on_status:
                on_status(f"Asking {model}…" if attempt == 0 else f"{model} is busy, retrying…")
            try:
                text = _run_with_tools(client, model, list(base_contents), config, use_tools, on_status)
                if text:
                    st.session_state["last_good_model"] = model
                    return text, model
                break
            except Exception as e:
                msg = str(e)
                if attempt == retries_per_model - 1 or not any(c in msg for c in TEMPORARY_ERRORS):
                    errors.append(f"{model}: {msg[:300]}")
                if "API_KEY_INVALID" in msg or "PERMISSION_DENIED" in msg:
                    st.session_state["ai_errors"] = errors
                    return None, None   # bad key: no point trying other models
                if any(code in msg for code in TEMPORARY_ERRORS):
                    time.sleep(2 + random.uniform(0, 1))
                else:
                    break
    st.session_state["ai_errors"] = errors
    return None, None


def explain_ai_failure():
    """Show a plain-English reason plus the technical details."""
    errors = st.session_state.get("ai_errors", [])
    text = " ".join(errors)
    if "API_KEY_INVALID" in text or "API key not valid" in text:
        st.error("The Gemini API key isn't valid. Re-copy it into the app's Secrets.")
    elif "RESOURCE_EXHAUSTED" in text or "429" in text:
        st.error("The free Gemini usage limit was reached. Try again later or check your quota in Google AI Studio.")
    elif "503" in text or "UNAVAILABLE" in text or "high demand" in text:
        st.error("Google's AI models are overloaded right now. Please try again in a minute.")
    else:
        st.error("The AI request failed. Details below.")
    if errors:
        with st.expander("Technical details"):
            for e in errors:
                st.code(e)


# --------------------------------------------------------------------------
# Prompts
# --------------------------------------------------------------------------
REPORT_PROMPT = """You are a regulatory intelligence analyst. Using ONLY the SEC release below,
write a structured report for crypto and fintech companies (e.g., Coinbase).

Rules:
- Do not invent facts, dates, deadlines, or legal requirements. If something isn't in the text, say so.
- State clearly whether this is a proposed rule, final rule, guidance, enforcement action, or outreach.
- Charges are allegations, not findings.
- If the impact on crypto/fintech firms can't be determined from the text, say that plainly.

Use these headers (as markdown ### headings):
### Summary
### Type of action
### What changed & why it matters
### Relevance to Coinbase & fintech companies
### Deadlines / effective dates
(or "None stated")
### Open questions for legal review

Title: {title}
Date: {date}
Source: {link}

Full text:
{text}
"""


def build_knowledge(_announcements) -> str:
    """A short index of the latest SEC press releases (titles + summaries)."""
    return "\n".join(
        f"- {a['title']} ({a['date_text']}, {a['action_type']}) {a['link']}\n  {a['description']}"
        for a in _announcements
    )


def chat_system_prompt(knowledge: str) -> str:
    today = datetime.now().strftime("%B %d, %Y")
    return f"""You are RegIntel AI, a research assistant on U.S. financial regulation and
legislation for people interested in crypto and fintech. Today is {today}; the current
Congress is the {current_congress()}th.

You have live research tools. Use them; don't answer from memory about current events:
- search_sec_press_releases: the SEC's latest announcements (enforcement, proposals, statements).
- search_federal_register: official SEC/CFTC proposed and final rules of any date, with comment deadlines.
- search_congress_bills: bills in Congress (legislation). Follow up with get_bill_status for
  the latest action, sponsor and official summary of the most relevant 1–3 bills.

How to answer:
- For anything about rules, deadlines, legislation, or events, call the relevant tool(s) first.
  If a search finds nothing, try once more with different or broader keywords.
- Every specific fact (a rule, bill, date, deadline, status, dollar amount) must come from a tool
  result, cited with a markdown link to its source. Never invent bills, rules, numbers, or dates.
- You MAY explain general concepts (e.g. what a broker-dealer or a comment period is) from general
  knowledge, labeled as background.
- Be precise about status: proposed vs. final rules; a bill that was introduced or passed one chamber
  is NOT law; charges are allegations, not findings. Mention open comment deadlines vs. today's date.
- If the tools truly don't cover a question, say what you checked and suggest where to look.
- Be concise. Use short sections or bullets. End compliance-style answers with: "Not legal advice."

Latest SEC press releases (index):
{knowledge}
"""


def rule_based_brief(a) -> str:
    return (f"**Type (keyword-based):** {a['action_type']}  \n"
            f"**Crypto relevance:** {a['crypto_relevance']}  \n"
            f"**Matched keywords:** {', '.join(a['keywords']) or 'none'}\n\n"
            f"**SEC description:** {a['description'] or 'No description in the feed.'}\n\n"
            "**Next steps:** read the full release, confirm who it applies to, check its status "
            "(proposed / adopted / effective), and note any comment deadline.")


# --------------------------------------------------------------------------
# Load data
# --------------------------------------------------------------------------
try:
    announcements, refreshed_at = load_announcements()
except Exception as e:
    st.error(f"Couldn't reach the SEC feed right now ({e}). Please refresh in a minute.")
    st.stop()

client, models = get_gemini()
ai_ready = client is not None

# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📈 RegIntel AI")
    st.caption("SEC regulatory intelligence for crypto & fintech")
    st.markdown(
        "Tracks the latest **SEC press releases**, ranks them by relevance to crypto "
        "and fintech firms, and answers questions using **live official sources**."
    )
    st.divider()
    st.markdown(f"**Data refreshed:** {refreshed_at}")
    st.markdown(f"**Releases loaded:** {len(announcements)}")
    st.markdown(f"**AI status:** {'🟢 Connected' if ai_ready else '🔴 Not configured'}")
    if not CONTACT_EMAIL:
        st.warning("SEC_CONTACT_EMAIL isn't set in secrets. The SEC asks automated tools "
                   "to identify themselves with a real email and may block requests without one.")
    st.markdown("**Sources the bot searches:**\n"
                "- SEC press releases\n"
                "- Federal Register (SEC & CFTC rules)\n"
                "- Congress.gov (bills)")
    if st.button("🔄 Refresh SEC data", width="stretch"):
        load_announcements.clear()
        st.rerun()
    st.divider()
    st.caption(f"⚠️ {DISCLAIMER}")
    st.caption("Built by **Matthew Lazo** · Villanova University")

# --------------------------------------------------------------------------
# Header + metrics
# --------------------------------------------------------------------------
st.title("RegIntel AI")
st.markdown("##### What are the SEC and Congress doing, and why should crypto & fintech companies care?")

c1, c2, c3, c4 = st.columns(4)
c1.metric("SEC releases tracked", len(announcements))
c2.metric("Direct crypto relevance", sum(a["crypto_relevance"] == "Direct" for a in announcements))
c3.metric("Proposed / final rules", sum(a["action_type"] in ("Proposed rule", "Final rule / adopted") for a in announcements))
c4.metric("Enforcement actions", sum(a["action_type"] == "Enforcement" for a in announcements))

tab_chat, tab_dash, tab_report = st.tabs(["💬 Ask the bot", "📊 Dashboard", "📄 Regulatory reports"])

# --------------------------------------------------------------------------
# Chat tab
# --------------------------------------------------------------------------
with tab_chat:
    if not ai_ready:
        st.warning("The AI assistant isn't configured. Add GEMINI_API_KEY to the app's secrets.")
    else:
        if "messages" not in st.session_state:
            st.session_state.messages = []

        suggestions = [
            "What has the SEC done recently that a crypto company should pay attention to?",
            "What crypto bills are in Congress right now, and where do they stand?",
            "Are there any open SEC comment periods on crypto rules?",
            "Summarize the SEC's recent enforcement actions in 3 bullets.",
        ]

        if not st.session_state.messages:
            st.markdown("**Try a question:**")
            cols = st.columns(2)
            for i, q in enumerate(suggestions):
                if cols[i % 2].button(q, key=f"suggest_{i}", width="stretch"):
                    st.session_state.pending_question = q
                    st.rerun()

        for m in st.session_state.messages:
            with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "📈"):
                st.markdown(md_safe(m["content"]))

        typed = st.chat_input("Ask about recent SEC activity…")
        question = typed or st.session_state.pop("pending_question", None)

        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user", avatar="🧑"):
                st.markdown(md_safe(question))

            with st.chat_message("assistant", avatar="📈"):
                with st.status("Thinking…", expanded=False) as status:
                    knowledge = build_knowledge(announcements)
                    history = [
                        {"role": "user" if m["role"] == "user" else "model",
                         "parts": [{"text": m["content"]}]}
                        for m in st.session_state.messages
                    ]
                    answer, model = ask_gemini(
                        history,
                        system_instruction=chat_system_prompt(knowledge),
                        on_status=lambda msg: status.update(label=msg),
                        use_tools=True,
                    )
                    status.update(label="Done" if answer else "Couldn't get an answer",
                                  state="complete" if answer else "error")
                if answer:
                    st.markdown(md_safe(answer))
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.session_state.messages.pop()
                    explain_ai_failure()

        if st.session_state.messages:
            if st.button("🗑️ Clear conversation"):
                st.session_state.messages = []
                st.rerun()

        st.caption("Answers come from live searches of SEC press releases, the Federal Register, "
                   f"and Congress.gov, with links to every source. {DISCLAIMER}")

# --------------------------------------------------------------------------
# Dashboard tab
# --------------------------------------------------------------------------
with tab_dash:
    st.markdown("Releases ranked by a **relevance score** for crypto & fintech firms. "
                "Higher scores mean more crypto keywords and stronger regulatory actions.")

    f1, f2 = st.columns(2)
    all_types = sorted({a["action_type"] for a in announcements})
    type_filter = f1.multiselect("Type of action", all_types, default=all_types)
    rel_filter = f2.multiselect("Crypto relevance", ["Direct", "Indirect", "Background"],
                                default=["Direct", "Indirect", "Background"])

    df = pd.DataFrame([{
        "Score": a["score"],
        "Date": a["date"].date() if a["date"] else None,
        "Announcement": a["title"],
        "Type": a["action_type"],
        "Crypto relevance": a["crypto_relevance"],
        "Why it ranked": ", ".join(a["keywords"]) or "—",
        "Source": a["link"],
    } for a in announcements if a["action_type"] in type_filter and a["crypto_relevance"] in rel_filter])

    if df.empty:
        st.info("No releases match those filters.")
    else:
        st.dataframe(
            df,
            hide_index=True,
            width="stretch",
            height=min(38 * (len(df) + 1), 700),
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score", min_value=0, max_value=max(int(df["Score"].max()), 1), format="%d"),
                "Date": st.column_config.DateColumn("Date", format="MMM D, YYYY"),
                "Announcement": st.column_config.TextColumn("Announcement", width="large"),
                "Source": st.column_config.LinkColumn("Source", display_text="SEC release ↗"),
            },
        )
    st.caption("Types and scores are keyword-based screening. Always confirm against the SEC source.")

# --------------------------------------------------------------------------
# Report tab
# --------------------------------------------------------------------------
with tab_report:
    st.markdown("Pick a release. The AI reads the **full SEC release** and writes a structured "
                "briefing for a crypto/fintech compliance team.")

    idx = st.selectbox(
        "SEC release",
        range(len(announcements)),
        format_func=lambda i: f"[{announcements[i]['score']}] {announcements[i]['title']}",
    )
    a = announcements[idx]

    if "reports" not in st.session_state:
        st.session_state.reports = {}

    if st.button("Generate report", type="primary"):
        with st.spinner("Reading the full SEC release and writing the report…"):
            text = get_article_text(a["link"]) or a["description"]
            report, model = ask_gemini(
                REPORT_PROMPT.format(title=a["title"], date=a["date_text"], link=a["link"], text=text)
            )
        if report:
            st.session_state.reports[a["link"]] = (report, model)
        else:
            st.session_state.reports[a["link"]] = (None, None)

    if a["link"] in st.session_state.reports:
        report, model = st.session_state.reports[a["link"]]
        st.markdown(f"## {md_safe(a['title'])}")
        st.markdown(f"**{a['date_text']}** · [Official SEC source]({a['link']})")
        if report:
            st.markdown(md_safe(report))
            st.caption(f"Generated by {model} from the full SEC release. {DISCLAIMER}")
        else:
            explain_ai_failure()
            st.info("Here's the rule-based brief instead.")
            st.markdown(md_safe(rule_based_brief(a)))
            st.caption(DISCLAIMER)
