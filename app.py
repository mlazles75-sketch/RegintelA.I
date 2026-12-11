"""
RegIntel AI — SEC Regulatory Intelligence for Crypto & Fintech
Author: Matthew Lazo

The Streamlit user interface. All the logic (data sources, AI agent, citation
checker) lives in the `regintel/` package so it can be tested and reused.
"""

import pandas as pd
import streamlit as st

st.set_page_config(page_title="RegIntel AI · SEC Tracker", page_icon="📈", layout="wide")

from regintel.agent import ask_gemini, get_gemini  # noqa: E402
from regintel.config import CONTACT_EMAIL, DISCLAIMER, md_safe  # noqa: E402
from regintel.http import get_article_text  # noqa: E402
from regintel.prompts import REPORT_PROMPT, build_knowledge, chat_system_prompt, rule_based_brief  # noqa: E402
from regintel.sources.sec_press import load_announcements  # noqa: E402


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
                "- Congress.gov (bills)\n"
                "- SEC EDGAR (company filings)")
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
            "Which companies mention stablecoins in recent 10-K filings?",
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

        typed = st.chat_input("Ask about SEC rules, bills in Congress, or company filings…")
        question = typed or st.session_state.pop("pending_question", None)

        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user", avatar="🧑"):
                st.markdown(md_safe(question))

            with st.chat_message("assistant", avatar="📈"):
                with st.status("Thinking…", expanded=False) as status:
                    history = [
                        {"role": "user" if m["role"] == "user" else "model",
                         "parts": [{"text": m["content"]}]}
                        for m in st.session_state.messages
                    ]
                    result = ask_gemini(
                        history,
                        system_instruction=chat_system_prompt(build_knowledge(announcements)),
                        on_status=lambda msg: status.update(label=msg),
                        use_tools=True,
                        # The press-release index is in the prompt, so its links are real sources too.
                        trusted_urls={a["link"] for a in announcements},
                    )
                    status.update(label="Done" if result.text else "Couldn't get an answer",
                                  state="complete" if result.text else "error")
                if result.text:
                    st.markdown(md_safe(result.text))
                    st.session_state.messages.append({"role": "assistant", "content": result.text})
                else:
                    st.session_state.messages.pop()
                    explain_ai_failure(result.errors)

        if st.session_state.messages:
            if st.button("🗑️ Clear conversation"):
                st.session_state.messages = []
                st.rerun()

        st.caption("Answers come from live searches of SEC press releases, the Federal Register, "
                   "Congress.gov and SEC EDGAR. Every link is checked against those search results. "
                   f"{DISCLAIMER}")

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
            result = ask_gemini(
                REPORT_PROMPT.format(title=a["title"], date=a["date_text"], link=a["link"], text=text)
            )
        st.session_state.reports[a["link"]] = result

    if a["link"] in st.session_state.reports:
        result = st.session_state.reports[a["link"]]
        st.markdown(f"## {md_safe(a['title'])}")
        st.markdown(f"**{a['date_text']}** · [Official SEC source]({a['link']})")
        if result.text:
            st.markdown(md_safe(result.text))
            st.caption(f"Generated by {result.model} from the full SEC release. {DISCLAIMER}")
        else:
            explain_ai_failure(result.errors)
            st.info("Here's the rule-based brief instead.")
            st.markdown(md_safe(rule_based_brief(a)))
            st.caption(DISCLAIMER)
