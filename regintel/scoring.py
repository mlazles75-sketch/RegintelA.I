"""Keyword rules that label and rank SEC releases (one place, so every part of the app agrees)."""

import re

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


def has_word(text: str, phrase: str) -> bool:
    """True if `phrase` appears as a whole word (plural 's' allowed): 'token' matches 'tokens', not 'tokenomics'."""
    return re.search(r"\b" + re.escape(phrase) + r"s?\b", text) is not None


def classify(title: str, description: str = "") -> str:
    text = f"{title} {description}".lower()
    for label, words in ACTION_TYPES:
        if any(has_word(text, w) for w in words):
            return label
    return "Other update"


def score(title: str, description: str = ""):
    """Return (points, matched_keywords) so the dashboard can show *why* something ranked."""
    text = f"{title} {description}".lower()
    matched = [(kw, pts) for kw, pts in RELEVANCE_POINTS.items() if has_word(text, kw)]
    return sum(p for _, p in matched), [kw for kw, _ in matched]


def crypto_relevance(title: str, description: str = "") -> str:
    text = f"{title} {description}".lower()
    if any(has_word(text, w) for w in DIRECT_CRYPTO):
        return "Direct"
    if any(has_word(text, w) for w in INDIRECT):
        return "Indirect"
    return "Background"
