"""The signal radar: everything new from regulators and EDGAR, sorted by the desk it affects.

A "signal" is one rule, press release or filing. Each one is tagged with the
banking desks it matters to (M&A, DCM, ECM...), and rules with a future
comment deadline or start date go on the horizon timeline.
"""

from datetime import date, datetime, timedelta

from regintel.http import clean, http_json
from regintel.latam import LATAM_WORDS, NOT_LATAM, is_latam
from regintel.scoring import has_word
from regintel.sources import federal_register as fr
from regintel.sources.edgar_live import DEAL_FORMS, latest_filings

# Desk order is fixed so each desk always keeps its color (checked with a palette validator).
DESKS = ["M&A", "Activism", "ECM", "DCM", "Banking & capital", "Sanctions & trade",
         "Crypto & fintech", "Markets & enforcement", "LATAM & EM"]
DESK_COLORS = dict(zip(DESKS, ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b",
                               "#0aac23", "#9887ef", "#eb6263", "#22b8cf"]))

DESK_KEYWORDS = {
    "M&A": ["merger", "acquisition", "acquire", "tender offer", "business combination", "takeover",
            "premerger", "hart-scott-rodino", "divestiture", "antitrust", "going private"],
    "Activism": ["activist", "beneficial ownership", "proxy contest", "schedule 13d", "shareholder proposal"],
    "ECM": ["initial public offering", "ipo", "registration statement", "equity offering", "spac",
            "capital formation", "crowdfunding", "private placement"],
    "DCM": ["bond", "debt", "notes", "treasury market", "securitization", "asset-backed", "credit rating",
            "municipal", "fixed income", "interest rate", "repo", "clearing"],
    "Banking & capital": ["capital requirement", "basel", "liquidity", "stress test", "deposit insurance",
                          "bank holding", "leverage ratio", "resolution plan", "community reinvestment",
                          "capital rule", "risk-based capital"],
    "Sanctions & trade": ["sanction", "export control", "tariff", "cfius", "foreign investment",
                          "entity list", "blocked", "embargo", "outbound investment"],
    "Crypto & fintech": ["crypto", "digital asset", "stablecoin", "token", "tokenization", "tokenized",
                         "blockchain", "payment", "fintech"],
    "LATAM & EM": LATAM_WORDS,
}
AGENCY_DESK = {   # default desk when no keyword matches
    "federal-reserve-system": "Banking & capital", "comptroller-of-the-currency": "Banking & capital",
    "federal-deposit-insurance-corporation": "Banking & capital", "treasury-department": "DCM",
    "federal-trade-commission": "M&A", "antitrust-division": "M&A",
    "foreign-assets-control-office": "Sanctions & trade", "industry-and-security-bureau": "Sanctions & trade",
    "trade-representative-office-of-united-states": "Sanctions & trade",
}
SHORT_AGENCY = {v: k.replace("_", " ") for k, v in fr.AGENCY_SLUGS.items()}


def desks_for(text: str, default: str = "Markets & enforcement") -> list[str]:
    text = (text or "").lower()
    for phrase in NOT_LATAM:   # e.g. "New Mexico" is not Mexico
        text = text.replace(phrase, " ")
    found = [d for d, words in DESK_KEYWORDS.items() if any(has_word(text, w) for w in words)]
    return found or [default]


def from_press_releases(announcements) -> list[dict]:
    return [{
        "title": a["title"], "date": a["date"].date() if a["date"] else None, "source": "SEC",
        "agency": "SEC", "kind": a["action_type"], "link": a["link"],
        "desks": desks_for(f"{a['title']} {a['description']}"), "summary": a["description"][:300],
        "horizon": [],
    } for a in announcements]


def from_rules(docs: list[dict]) -> list[dict]:
    out = []
    for d in docs:
        slugs = [s for s in (d.get("agencies_slugs") or [])]
        agency = next((SHORT_AGENCY[s] for s in slugs if s in SHORT_AGENCY), (d.get("agency_names") or ["Agency"])[0])
        default = next((AGENCY_DESK[s] for s in slugs if s in AGENCY_DESK), "Markets & enforcement")
        horizon = []
        if d.get("comments_close_on"):
            horizon.append(("Comment deadline", d["comments_close_on"]))
        if d.get("effective_on"):
            horizon.append(("Takes effect", d["effective_on"]))
        out.append({
            "title": d.get("title") or "Untitled rule", "date": _to_date(d.get("publication_date")),
            "source": "Federal Register", "agency": agency,
            "kind": {"Rule": "Final rule", "Proposed Rule": "Proposed rule"}.get(d.get("type"), d.get("type") or "Rule"),
            "link": d.get("html_url") or "", "summary": clean(d.get("abstract"), 300),
            "desks": desks_for(f"{d.get('title', '')} {d.get('abstract', '')}", default), "horizon": horizon,
        })
    return out


def from_filings(rows: list[dict]) -> list[dict]:
    return [{
        "title": f"{r['company']} · {r['form']}", "date": _to_date(r["filed"]), "source": "EDGAR",
        "agency": "SEC filing", "kind": r["meaning"], "link": r["link"], "summary": r["meaning"],
        "desks": [r["desk"]] + (["LATAM & EM"] if is_latam(r["company"]) else []), "horizon": [],
    } for r in rows]


def _to_date(value):
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def fetch_recent_rules(days: int = 45) -> list[dict]:
    """Proposed and final rules from every tracked agency, published in the last `days` days."""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    url = fr.build_url("", "any", "all", since, order="newest", per_page=100)
    url += "&fields[]=agencies"
    data = http_json(url)
    docs = data.get("results", [])
    for d in docs:
        d["agencies_slugs"] = [a.get("slug") for a in (d.get("agencies") or []) if isinstance(a, dict)]
    return docs


def build_signals(announcements, include_live: bool = True) -> tuple[list[dict], list[str]]:
    """All signals, newest first, plus a list of sources that couldn't be reached."""
    signals, problems = from_press_releases(announcements), []
    if include_live:
        try:
            signals += from_rules(fetch_recent_rules())
        except Exception as e:
            problems.append(f"Federal Register: {e}")
        for form in DEAL_FORMS:
            try:
                signals += from_filings(latest_filings(form, 15))
            except Exception as e:
                problems.append(f"EDGAR {form}: {e}")
    signals.sort(key=lambda s: s["date"] or date.min, reverse=True)
    return signals, problems


def horizon_events(signals, today: date | None = None, days_ahead: int = 180) -> list[dict]:
    """Upcoming comment deadlines and start dates: what's coming, and when."""
    today = today or date.today()
    events = []
    for s in signals:
        for label, when in s["horizon"]:
            d = _to_date(when)
            if d and today <= d <= today + timedelta(days=days_ahead):
                events.append({"date": d, "event": label, "title": s["title"], "desk": s["desks"][0],
                               "agency": s["agency"], "link": s["link"], "days_away": (d - today).days})
    return sorted(events, key=lambda e: e["date"])


def desk_counts(signals) -> dict:
    counts = dict.fromkeys(DESKS, 0)
    for s in signals:
        for d in s["desks"]:
            counts[d] = counts.get(d, 0) + 1
    return counts
