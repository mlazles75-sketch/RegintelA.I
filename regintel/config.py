"""Settings and constants shared by every part of the app."""

import os

import streamlit as st


def secret(name, default=None):
    """Read a setting from Streamlit secrets first, then from environment variables.

    Streamlit Cloud provides st.secrets; GitHub Actions (daily digest, evals)
    provides environment variables. Never crashes when neither exists.
    """
    try:
        value = st.secrets.get(name)
    except Exception:
        value = None
    if value in (None, ""):
        value = os.environ.get(name)
    return value.strip() if isinstance(value, str) and value.strip() else default


# The SEC's fair-access policy requires a real contact email in the User-Agent
# of every automated request. It lives in secrets, so it isn't hard-coded here.
CONTACT_EMAIL = secret("SEC_CONTACT_EMAIL", "")
HEADERS = {"User-Agent": f"RegIntelAI student research project {CONTACT_EMAIL or '(no contact set)'}"}

DATA_GOV_KEY = secret("DATA_GOV_API_KEY", "DEMO_KEY")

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
