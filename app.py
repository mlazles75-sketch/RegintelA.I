"""
RegIntel AI — SEC Regulatory Intelligence for Crypto & Fintech
Author: Matthew Lazo

The Streamlit user interface. All the logic (data sources, AI agent, citation
checker) lives in the `regintel/` package so it can be tested and reused.
"""

import html

import pandas as pd
import streamlit as st

st.set_page_config(page_title="RegIntel AI · Regulatory Intelligence", page_icon="📈", layout="wide")

from regintel.agent import ask_gemini, get_gemini  # noqa: E402
from regintel.citations import cited_urls, normalize  # noqa: E402
from regintel.config import CONTACT_EMAIL, DISCLAIMER, md_safe  # noqa: E402
from regintel.http import get_article_text  # noqa: E402
from regintel.prompts import REPORT_PROMPT, build_knowledge, chat_system_prompt, rule_based_brief  # noqa: E402
from regintel.sources.sec_press import load_announcements  # noqa: E402
from regintel.tools import TOOL_LABELS  # noqa: E402
from regintel.charts import action_type_chart, relevance_timeline_chart  # noqa: E402
from regintel.ui import CSS, answer_meta_html, header_html, hero_html, source_cards_html  # noqa: E402

st.markdown(CSS, unsafe_allow_html=True)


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
    st.markdown('<div class="ri-eyebrow">Research question</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ri-query">{html.escape(m["question"])}</div>', unsafe_allow_html=True)
    st.markdown(answer_meta_html(len(m["searches"]), len(m["sources"]), m["removed"], m["model"]),
                unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(md_safe(m["content"]))
    if m["sources"]:
        st.markdown('<div class="ri-eyebrow" style="margin-top:14px">Sources cited</div>', unsafe_allow_html=True)
        st.markdown(source_cards_html(m["sources"]), unsafe_allow_html=True)
    if m["searches"]:
        with st.expander("Search trail"):
            for s in m["searches"]:
                st.markdown(f"- {s}")
    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)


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

# Press releases are listed in the AI's instructions, so they count as real sources too.
press_info = {normalize(a["link"]): {"title": a["title"], "kind": "SEC", "date": a["date_text"], "url": a["link"]}
              for a in announcements if a["link"]}

# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown("#### About RegIntel AI")
    st.markdown(
        "A research assistant for U.S. financial regulation affecting crypto and fintech. "
        "Every answer is built from live searches of official sources, and every link is "
        "verified against those searches before it is shown."
    )
    st.markdown("**Sources**\n"
                "- SEC press releases\n"
                "- Federal Register (SEC & CFTC rules)\n"
                "- Congress.gov (bills)\n"
                "- SEC EDGAR (company filings)")
    st.markdown(f"**SEC releases loaded:** {len(announcements)}  \n"
                f"**AI:** {'Connected' if ai_ready else 'Not configured'}")
    if not CONTACT_EMAIL:
        st.warning("SEC_CONTACT_EMAIL isn't set in secrets. The SEC asks automated tools "
                   "to identify themselves with a real email and may block requests without one.")
    if st.button("Refresh SEC data", icon=":material/refresh:", width="stretch"):
        load_announcements.clear()
        st.rerun()
    st.divider()
    st.caption(DISCLAIMER)
    st.caption("Built by **Matthew Lazo** · Villanova University")

# --------------------------------------------------------------------------
# Header + metrics
# --------------------------------------------------------------------------
# A big intro on first visit; a compact header once a conversation has started.
if st.session_state.get("messages"):
    st.markdown(header_html(refreshed_at, ai_ready), unsafe_allow_html=True)
else:
    st.markdown(hero_html(refreshed_at, len(announcements)), unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("SEC releases tracked", len(announcements))
c2.metric("Direct crypto relevance", sum(a["crypto_relevance"] == "Direct" for a in announcements))
c3.metric("Proposed / final rules", sum(a["action_type"] in ("Proposed rule", "Final rule / adopted") for a in announcements))
c4.metric("Enforcement actions", sum(a["action_type"] == "Enforcement" for a in announcements))

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
tab_chat, tab_dash, tab_report = st.tabs(["Research assistant", "Release monitor", "Briefings"])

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
            ("SEC activity", "What has the SEC done recently that a crypto company should pay attention to?"),
            ("Legislation", "What crypto bills are in Congress right now, and where do they stand?"),
            ("Rulemaking", "Are there any open SEC comment periods on crypto rules?"),
            ("Company filings", "Which companies mention stablecoins in recent 10-K filings?"),
        ]

        if not st.session_state.messages:
            st.markdown('<div class="ri-eyebrow" style="margin-top:8px">Start with a question</div>',
                        unsafe_allow_html=True)
            cols = st.columns(2)
            for i, (label, q) in enumerate(suggestions):
                if cols[i % 2].button(f"**{label}**  \n{q}", key=f"suggest_{i}", width="stretch"):
                    st.session_state.pending_question = q
                    st.rerun()

        for m in st.session_state.messages:
            render_answer(m)

        typed = st.chat_input("Ask about SEC rules, bills in Congress, or company filings…")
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
                searches = [f"{TOOL_LABELS.get(name, name)}: “{args.get('query') or args.get('bill_number') or ''}”"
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

    st.markdown('<div class="ri-footnote">Answers are built from live searches of SEC press releases, '
                'the Federal Register, Congress.gov and SEC EDGAR. Links that did not come from those '
                f'searches are removed automatically. {DISCLAIMER}</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Release monitor
# --------------------------------------------------------------------------
with tab_dash:
    g1, g2 = st.columns([5, 6], gap="large")
    with g1:
        st.markdown('<div class="ri-chart-title">What the SEC is doing</div>'
                    '<div class="ri-chart-sub">Recent press releases by type of action</div>', unsafe_allow_html=True)
        st.altair_chart(action_type_chart(announcements), use_container_width=True)
    with g2:
        st.markdown('<div class="ri-chart-title">How much of it touches crypto</div>'
                    '<div class="ri-chart-sub">Releases per week, by crypto relevance</div>', unsafe_allow_html=True)
        st.altair_chart(relevance_timeline_chart(announcements), use_container_width=True)

    st.markdown("**All releases**, ranked by a relevance score for crypto & fintech firms. "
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
# Briefings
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
            st.markdown('<div class="ri-eyebrow">Regulatory briefing</div>', unsafe_allow_html=True)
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
