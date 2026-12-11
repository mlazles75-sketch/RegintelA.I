"""SEC press releases (the sec.gov RSS feed)."""

import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

import streamlit as st

from regintel.config import HEADERS
from regintel.http import get_article_text
from regintel.scoring import classify, crypto_relevance, score

SEC_FEED_URL = "https://www.sec.gov/news/pressreleases.rss"


def parse_feed(xml_bytes: bytes) -> list[dict]:
    """Turn the RSS XML into a list of scored, labeled releases, best first."""
    root = ET.fromstring(xml_bytes)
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
    return items


@st.cache_data(ttl=3600, show_spinner="Pulling the latest SEC press releases…")
def load_announcements():
    """Download the feed. Returns (releases, refreshed_at). Cached for an hour."""
    req = urllib.request.Request(SEC_FEED_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        items = parse_feed(resp.read())
    return items, datetime.now().strftime("%b %d, %Y %I:%M %p")


def search_sec_press_releases(query: str) -> dict:
    """Search the SEC's latest press releases (roughly the last 2–3 months of SEC
    announcements: enforcement actions, rule proposals, statements, events).

    Args:
        query: Keywords to look for, e.g. "crypto custody" or "fraud".
    """
    try:
        announcements, _ = load_announcements()
    except Exception as e:
        return {"error": f"SEC feed unavailable: {e}"}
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
