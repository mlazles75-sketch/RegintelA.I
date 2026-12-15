"""
RegIntel AI — Regulatory & deal intelligence for financial institutions
Author: Matthew Lazo

The Streamlit user interface. All the logic (data sources, AI agent, citation
checker, signal radar) lives in the `regintel/` package so it can be tested and reused.
"""

import html
from collections import Counter

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="RegIntel AI · Regulatory & Deal Intelligence", page_icon="assets/logo-mark.svg",
                   layout="wide", initial_sidebar_state="collapsed")

from regintel.agent import ask_gemini, get_gemini  # noqa: E402
from regintel.charts import desk_activity_chart, horizon_chart  # noqa: E402
from regintel.citations import cited_urls, normalize  # noqa: E402
from regintel.config import CONTACT_EMAIL, DISCLAIMER, md_safe  # noqa: E402
from regintel.graph import graph_html  # noqa: E402
from regintel.http import get_article_text  # noqa: E402
from regintel.prompts import REPORT_PROMPT, build_knowledge, chat_system_prompt, rule_based_brief  # noqa: E402
from regintel.signals import DESK_COLORS, DESKS, build_signals, desk_counts, horizon_events  # noqa: E402
from regintel.sources.sec_press import load_announcements  # noqa: E402
from regintel.tools import TOOL_LABELS  # noqa: E402
from regintel.ui import (CSS, answer_meta_html, desk_tiles_html, feed_html, hero_html,  # noqa: E402
                         source_cards_html, splash_html, topbar_html)

st.markdown(CSS, unsafe_allow_html=True)

# Logo intro: plays once per visit, then fades away by itself.
if not st.session_state.get("splash_shown"):
    st.markdown(splash_html(), unsafe_allow_html=True)
    st.session_state.splash_shown = True


def explain_ai_failure(errors):
    """Show a plain-English reason plus the technical details."""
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


def render_answer(m: dict):
    """One question and its research brief: answer, verified source cards and search trail."""
    st.markdown('<div class="ri-eyebrow">// Research question</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ri-query">{html.escape(m["question"])}</div>', unsafe_allow_html=True)
    st.markdown(answer_meta_html(len(m["searches"]), len(m["sources"]), m["removed"], m["model"]),
                unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(md_safe(m["content"]))
    if m["sources"]:
        st.markdown('<div class="ri-eyebrow" style="margin-top:14px">// Sources cited</div>', unsafe_allow_html=True)
        st.markdown(source_cards_html(m["sources"]), unsafe_allow_html=True)
    if m["searches"]:
        with st.expander("Search trail"):
            for s in m["searches"]:
                st.markdown(f"- {s}")
    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)


@st.cache_data(ttl=1800, show_spinner="Scanning regulators and EDGAR…")
def load_signals(announcements):
    return build_signals(announcements)


# --------------------------------------------------------------------------
# Load data
# --------------------------------------------------------------------------
try:
    announcements, refreshed_at = load_announcements()
except Exception as e:
    st.error(f"Couldn't reach the SEC feed right now ({e}). Please refresh in a minute.")
    st.stop()

signals, problems = load_signals(announcements)
events = horizon_events(signals)
client, models = get_gemini()
ai_ready = client is not None

# Press releases are listed in the AI's instructions, so they count as real sources too.
press_info = {normalize(a["link"]): {"title": a["title"], "kind": "SEC", "date": a["date_text"], "url": a["link"]}
              for a in announcements if a["link"]}

# --------------------------------------------------------------------------
# Sidebar (collapsed by default)
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown("#### About RegIntel AI")
    st.markdown(
        "Regulatory and deal intelligence for financial institutions. It watches the SEC, banking "
        "regulators, antitrust and trade agencies, Congress and EDGAR filings, routes each signal to "
        "the desks it affects, and answers questions with verified sources."
    )
    st.markdown(f"**AI:** {'Connected' if ai_ready else 'Not configured'}  \n**Signals loaded:** {len(signals)}")
    if not CONTACT_EMAIL:
        st.warning("SEC_CONTACT_EMAIL isn't set in secrets. The SEC asks automated tools "
                   "to identify themselves with a real email and may block requests without one.")
    if st.button("Refresh data", icon=":material/refresh:", width="stretch"):
        load_announcements.clear()
        load_signals.clear()
        st.rerun()
    st.divider()
    st.caption(DISCLAIMER)
    st.caption("Built by **Matthew Lazo** · Villanova University")

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.markdown(topbar_html(refreshed_at, ai_ready, len(signals)), unsafe_allow_html=True)
if not st.session_state.get("messages"):
    st.markdown(hero_html(), unsafe_allow_html=True)

tab_radar, tab_chat, tab_report = st.tabs(["Signal radar", "Research assistant", "Briefings"],
                                         key="main_tab", on_change="rerun")

# --------------------------------------------------------------------------
# Signal radar
# --------------------------------------------------------------------------
with tab_radar:
    counts = desk_counts(signals)
    st.markdown(desk_tiles_html(counts, DESK_COLORS, Counter(e["desk"] for e in events)), unsafe_allow_html=True)

    st.markdown('<div class="ri-h">Signal graph</div><div class="ri-hsub">Every new rule, release and deal filing, '
                'linked to the desks and agencies it touches. Hover to trace connections.</div>',
                unsafe_allow_html=True)
    components.html(graph_html(signals), height=560)

    left, right = st.columns([7, 4], gap="large")
    with left:
        st.markdown('<div class="ri-h">Horizon</div><div class="ri-hsub">Upcoming comment deadlines (●) and '
                    'start dates (◆) over the next six months</div>', unsafe_allow_html=True)
        if events:
            st.altair_chart(horizon_chart(events, DESKS, DESK_COLORS), use_container_width=True)
        else:
            st.info("No dated deadlines in the next six months among current signals.")
    with right:
        st.markdown('<div class="ri-h">Desk activity</div><div class="ri-hsub">New signals per desk</div>',
                    unsafe_allow_html=True)
        st.altair_chart(desk_activity_chart(counts, DESK_COLORS), use_container_width=True)

    st.markdown('<div class="ri-h" style="margin-top:8px">Signal feed</div>', unsafe_allow_html=True)
    chosen = st.pills("Filter by desk", DESKS, selection_mode="multi", default=None, label_visibility="collapsed")
    feed = [s for s in signals if not chosen or set(chosen) & set(s["desks"])]
    st.markdown(feed_html(feed, DESK_COLORS), unsafe_allow_html=True)
    if problems:
        st.caption("Some sources couldn't be reached just now: " + "; ".join(p[:80] for p in problems[:3]))
    st.markdown(f'<div class="ri-footnote">Desk tags are keyword-based screening; always confirm against the '
                f'source. {DISCLAIMER}</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Research assistant
# --------------------------------------------------------------------------
with tab_chat:
    if not ai_ready:
        st.warning("The AI assistant isn't configured. Add GEMINI_API_KEY to the app's secrets.")
    else:
        if "messages" not in st.session_state:
            st.session_state.messages = []

        suggestions = [
            ("M&A · Antitrust", "What are the FTC and DOJ doing on merger review that could slow down deals?"),
            ("Bank capital", "What Fed, OCC or FDIC capital and liquidity rules are open for comment right now?"),
            ("Deal flow", "What merger, tender offer and activist 13D filings came in on EDGAR this week?"),
            ("Sanctions & trade", "What new sanctions, export controls or tariffs could affect cross-border deals?"),
            ("Company watch", "What has JPMorgan (JPM) filed with the SEC recently, and is anything material?"),
            ("Crypto & fintech", "Where do stablecoin and crypto market-structure rules stand right now?"),
        ]

        if not st.session_state.messages:
            st.markdown('<div class="ri-eyebrow" style="margin-top:8px">// Start with a question</div>',
                        unsafe_allow_html=True)
            cols = st.columns(2)
            for i, (label, q) in enumerate(suggestions):
                if cols[i % 2].button(f"**{label}**  \n{q}", key=f"suggest_{i}", width="stretch"):
                    st.session_state.pending_question = q
                    st.rerun()

        for m in st.session_state.messages:
            render_answer(m)

        typed = st.chat_input("Ask about rules, deals, filings, sanctions or legislation…")
        question = typed or st.session_state.pop("pending_question", None)

        if question:
            history = []
            for m in st.session_state.messages:
                history.append({"role": "user", "parts": [{"text": m["question"]}]})
                history.append({"role": "model", "parts": [{"text": m["content"]}]})
            history.append({"role": "user", "parts": [{"text": question}]})

            with st.status("Researching…", expanded=False) as status:
                result = ask_gemini(
                    history,
                    system_instruction=chat_system_prompt(build_knowledge(announcements)),
                    on_status=lambda msg: status.update(label=msg),
                    use_tools=True,
                    trusted_urls={i["url"] for i in press_info.values()},
                )
                status.update(label="Done" if result.text else "Couldn't get an answer",
                              state="complete" if result.text else "error")
            if result.text:
                info = {**press_info, **result.source_info}
                sources = [info.get(normalize(u)) or {"title": u, "kind": "Source", "date": "", "url": u}
                           for u in cited_urls(result.text)]
                searches = [f"{TOOL_LABELS.get(name, name)}: “{args.get('query') or args.get('ticker') or args.get('deal_type') or args.get('bill_number') or ''}”"
                            for name, args in result.tool_calls]
                st.session_state.messages.append({
                    "question": question, "content": result.text, "sources": sources,
                    "searches": searches, "removed": len(result.removed_links), "model": result.model})
                st.rerun()
            else:
                explain_ai_failure(result.errors)

        if st.session_state.messages:
            if st.button("Clear conversation", icon=":material/delete:"):
                st.session_state.messages = []
                st.rerun()

    st.markdown('<div class="ri-footnote">Answers are built from live searches of the SEC, Federal Register '
                '(banking, antitrust, sanctions and trade agencies), Congress.gov and SEC EDGAR. Links that did '
                f'not come from those searches are removed automatically. {DISCLAIMER}</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Briefings
# --------------------------------------------------------------------------
with tab_report:
    st.markdown("Pick an SEC release. The AI reads the **full release** and writes a structured briefing for "
                "coverage, deal and risk teams.")

    idx = st.selectbox("SEC release", range(len(announcements)),
                       format_func=lambda i: f"{announcements[i]['date_text']} · {announcements[i]['title']}")
    a = announcements[idx]

    if "reports" not in st.session_state:
        st.session_state.reports = {}

    if st.button("Generate briefing", type="primary", icon=":material/description:"):
        with st.spinner("Reading the full SEC release and writing the briefing…"):
            text = get_article_text(a["link"]) or a["description"]
            result = ask_gemini(
                REPORT_PROMPT.format(title=a["title"], date=a["date_text"], link=a["link"], text=text)
            )
        st.session_state.reports[a["link"]] = result

    if a["link"] in st.session_state.reports:
        result = st.session_state.reports[a["link"]]
        with st.container(border=True):
            st.markdown('<div class="ri-eyebrow">// Regulatory briefing</div>', unsafe_allow_html=True)
            st.markdown(f"## {md_safe(a['title'])}")
            st.markdown(f"**{a['date_text']}** · {a['action_type']} · [Official SEC source]({a['link']})")
            st.divider()
            if result.text:
                st.markdown(md_safe(result.text))
                st.caption(f"Generated by {result.model} from the full SEC release. {DISCLAIMER}")
            else:
                explain_ai_failure(result.errors)
                st.info("Here's the rule-based brief instead.")
                st.markdown(md_safe(rule_based_brief(a)))
                st.caption(DISCLAIMER)
