"""Citation checker: every link in an AI answer must come from a real tool result.

Language models sometimes invent plausible-looking URLs. After the model writes
its answer, we compare every link in it against the links our tools actually
returned. Any link that wasn't returned is removed (the link text stays, the
URL goes) and a note tells the reader how many were removed.
"""

import re
from urllib.parse import urlsplit, urlunsplit

# Either a markdown link [text](url) or a bare url. The markdown form is tried first,
# so the url inside a markdown link isn't also treated as a bare url.
_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)|(https?://[^\s)\]>\"'<]+)")
_URL = re.compile(r"https?://[^\s)\]>\"'<]+")
_TRAILING = ".,;:!?*_"


def normalize(url: str) -> str:
    """Compare links fairly: ignore http vs https, 'www.', a trailing slash and #anchors."""
    url = url.strip().rstrip(_TRAILING)
    parts = urlsplit(url)
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path.rstrip("/")
    return urlunsplit(("https", host, path, parts.query, ""))


def collect_urls(obj) -> set[str]:
    """Find every URL anywhere inside a tool result (nested dicts, lists and text)."""
    found = set()
    if isinstance(obj, dict):
        for v in obj.values():
            found |= collect_urls(v)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            found |= collect_urls(v)
    elif isinstance(obj, str):
        found |= {u.rstrip(_TRAILING) for u in _URL.findall(obj)}
    return found


def check_citations(answer: str, allowed_urls) -> tuple[str, list[str]]:
    """Return (cleaned_answer, removed_urls).

    Links found in `allowed_urls` are kept. Others are removed: a markdown link
    keeps its text, a bare URL disappears.
    """
    allowed = {normalize(u) for u in allowed_urls if u}
    removed: list[str] = []

    def replace(m: re.Match) -> str:
        text, md_url, bare_url = m.group(1), m.group(2), m.group(3)
        if md_url:
            if normalize(md_url) in allowed:
                return m.group(0)
            removed.append(md_url)
            return text
        stripped = bare_url.rstrip(_TRAILING)
        tail = bare_url[len(stripped):]
        if normalize(stripped) in allowed:
            return bare_url
        removed.append(stripped)
        return "[link removed]" + tail

    cleaned = _LINK.sub(replace, answer or "")
    if removed:
        n = len(removed)
        cleaned += (f"\n\n_Citation check: removed {n} link{'s' if n > 1 else ''} that did not "
                    "come from the official sources searched for this answer._")
    return cleaned, removed


def count_links(answer: str) -> int:
    """How many markdown links an answer contains."""
    return sum(1 for m in _LINK.finditer(answer or "") if m.group(2))


def cited_urls(answer: str) -> list[str]:
    """The URLs an answer links to, in order of first appearance, without repeats."""
    seen, out = set(), []
    for m in _LINK.finditer(answer or ""):
        url = (m.group(2) or m.group(3) or "").rstrip(_TRAILING)
        key = normalize(url)
        if url and key not in seen:
            seen.add(key)
            out.append(url)
    return out
