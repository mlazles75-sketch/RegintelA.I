"""Small helpers for talking to government APIs."""

import html as html_lib
import json
import re
import urllib.request

import streamlit as st
from bs4 import BeautifulSoup

from regintel.config import HEADERS


@st.cache_data(ttl=3600, show_spinner=False)
def http_json(url: str, body: dict | None = None, timeout: int = 12):
    """GET (or POST when body is given) a JSON API. Cached for an hour."""
    data = json.dumps(body).encode() if body is not None else None
    headers = dict(HEADERS, Accept="application/json")
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def clean(text: str, limit: int = 600) -> str:
    """Strip HTML tags and extra spaces, and cut long text to `limit` characters."""
    text = re.sub(r"<[^>]+>", " ", html_lib.unescape(text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] + ("…" if len(text) > limit else "")


def download_article(url: str, max_chars: int = 15000) -> str:
    """Download a web page and return its main readable text ('' on any failure)."""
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
    """Cached version of download_article (pages rarely change once published)."""
    return download_article(url, max_chars)
