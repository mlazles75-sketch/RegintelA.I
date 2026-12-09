"""
RegIntel AI — SEC Regulatory Intelligence for Crypto & Fintech
Author: Matthew Lazo

Pulls the latest SEC press releases, ranks them by relevance to crypto and
fintech companies, writes AI regulatory reports, and lets users chat with an
assistant that answers only from the official SEC releases.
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
CONTACT_EMAIL = secret("SEC_CONTACT_EMAIL", "regintel-ai@example.com")
HEADERS = {"User-Agent": f"RegIntelAI student research project {CONTACT_EMAIL}"}
TOP_N_FOR_CHAT = 6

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


@st.cache_data(ttl=86400, show_spinner=False)
def get_article_text(url: str, max_chars: int = 15000) -> str:
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20) as resp:
            page = resp.read().decode("utf-8", errors="replace")
        soup = BeautifulSoup(page, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "noscript", "aside"]):
            tag.decompose()
        body = soup.find("article") or soup.find("main") or soup.body or soup
        time.sleep(0.2)  # stay well under the SEC's fair-access limit
        return re.sub(r"\s+", " ", body.get_text(" ", strip=True))[:max_chars]
    except Exception:
        return ""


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

    client = genai.Client(api_key=key)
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


def ask_gemini(contents, system_instruction=None, retries_per_model=2):
    """Returns (text, model_used) or (None, None)."""
    client, models = get_gemini()
    if client is None:
        return None, None
    from google.genai import types

    config = types.GenerateContentConfig(system_instruction=system_instruction) if system_instruction else None
    last_good = st.session_state.get("last_good_model")
    order = sorted(models, key=lambda m: m != last_good)
    errors = []

    for model in order:
        for attempt in range(retries_per_model):
            try:
                resp = client.models.generate_content(model=model, contents=contents, config=config)
                if resp.text:
                    st.session_state["last_good_model"] = model
                    return resp.text, model
                break
            except Exception as e:
                msg = str(e)
                if attempt == retries_per_model - 1 or not any(c in msg for c in TEMPORARY_ERRORS):
                    errors.append(f"{model}: {msg[:300]}")
                if "API_KEY_INVALID" in msg or "PERMISSION_DENIED" in msg:
                    st.session_state["ai_errors"] = errors
                    return None, None   # bad key: no point trying other models
                if any(code in msg for code in TEMPORARY_ERRORS):
                    time.sleep(2 ** (attempt + 1) + random.uniform(0, 1))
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


@st.cache_data(ttl=86400, show_spinner=False)
def build_knowledge(announcements_key: str, _announcements) -> str:
    parts = []
    for i, a in enumerate(_announcements):
        block = (f"[{i}] {a['title']}\nDate: {a['date_text']} | Type: {a['action_type']} | "
                 f"Crypto relevance: {a['crypto_relevance']}\nLink: {a['link']}\nSummary: {a['description']}")
        if i < TOP_N_FOR_CHAT:
            full = get_article_text(a["link"], max_chars=6000)
            if full:
                block += f"\nFull text (excerpt): {full}"
        parts.append(block)
    return "\n\n".join(parts)


def chat_system_prompt(knowledge: str) -> str:
    return f"""You are RegIntel AI, a friendly assistant that explains recent SEC activity
to people interested in crypto and fintech. Your data is the SEC press releases below.

Rules:
- Answer ONLY from the releases below. If the answer isn't there, say it isn't in the current SEC feed.
- Cite the releases you use by title and include their link as a markdown link.
- Be clear whether something is proposed, final, or an allegation (charges are allegations, not findings).
- Keep answers concise and explain jargon simply when helpful.
- This is research help, not legal advice; say so when giving anything that sounds like compliance guidance.

SEC RELEASES:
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
        "and fintech firms, and answers questions grounded **only** in the official releases."
    )
    st.divider()
    st.markdown(f"**Data refreshed:** {refreshed_at}")
    st.markdown(f"**Releases loaded:** {len(announcements)}")
    st.markdown(f"**AI status:** {'🟢 Connected' if ai_ready else '🔴 Not configured'}")
    if st.button("🔄 Refresh SEC data", width="stretch"):
        load_announcements.clear()
        build_knowledge.clear()
        st.rerun()
    st.divider()
    st.caption(f"⚠️ {DISCLAIMER}")
    st.caption("Built by **Matthew Lazo** · Villanova University")

# --------------------------------------------------------------------------
# Header + metrics
# --------------------------------------------------------------------------
st.title("RegIntel AI")
st.markdown("##### What is the SEC doing, and why should crypto & fintech companies care?")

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
            "Which of these are proposed rules, and do any mention comment deadlines?",
            "Explain the most important crypto release like I'm new to finance.",
            "Summarize the recent enforcement actions in 3 bullets.",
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
                with st.spinner("Reading the SEC releases…"):
                    key = "|".join(a["link"] for a in announcements)
                    knowledge = build_knowledge(key, announcements)
                    history = [
                        {"role": "user" if m["role"] == "user" else "model",
                         "parts": [{"text": m["content"]}]}
                        for m in st.session_state.messages
                    ]
                    answer, model = ask_gemini(history, system_instruction=chat_system_prompt(knowledge))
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

        st.caption(f"Answers are grounded in the {len(announcements)} SEC releases loaded. {DISCLAIMER}")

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
