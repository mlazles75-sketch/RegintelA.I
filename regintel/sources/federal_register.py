"""Federal Register: the official record of SEC and CFTC proposed and final rules."""

import urllib.parse
from datetime import datetime

from regintel.http import clean, http_json

FR_API = "https://www.federalregister.gov/api/v1/documents.json"
# Short names the AI can use -> the Federal Register's agency identifiers.
AGENCY_SLUGS = {
    "SEC": "securities-and-exchange-commission",
    "CFTC": "commodity-futures-trading-commission",
    "FED": "federal-reserve-system",
    "OCC": "comptroller-of-the-currency",
    "FDIC": "federal-deposit-insurance-corporation",
    "TREASURY": "treasury-department",
    "FTC": "federal-trade-commission",
    "DOJ_ANTITRUST": "antitrust-division",
    "CFPB": "consumer-financial-protection-bureau",
    "OFAC": "foreign-assets-control-office",
    "BIS": "industry-and-security-bureau",
    "USTR": "trade-representative-office-of-united-states",
}
FR_AGENCIES = {k: [v] for k, v in AGENCY_SLUGS.items()}
FR_AGENCIES["both"] = [AGENCY_SLUGS["SEC"], AGENCY_SLUGS["CFTC"]]
FR_AGENCIES["all"] = list(AGENCY_SLUGS.values())
FR_TYPES = {"proposed": ["PRORULE"], "final": ["RULE"], "notice": ["NOTICE"], "any": ["PRORULE", "RULE"]}


def agency_slugs(agency: str) -> list[str]:
    """'SEC', 'both', 'all' or a comma-separated list like 'FED,OCC,FDIC' -> identifiers."""
    slugs = []
    for part in (agency or "SEC").split(","):
        key = part.strip()
        slugs += FR_AGENCIES.get(key) or FR_AGENCIES.get(key.upper()) or []
    return list(dict.fromkeys(slugs)) or FR_AGENCIES["SEC"]
FR_FIELDS = ["title", "type", "abstract", "publication_date", "comments_close_on",
             "effective_on", "html_url", "docket_ids", "agency_names"]


def build_url(query: str, rule_type: str = "any", agency: str = "SEC",
              published_since: str = "", order: str = "relevance", per_page: int = 8) -> str:
    params = [("order", order), ("per_page", str(per_page))]
    if query:
        params.insert(0, ("conditions[term]", query))
    for slug in agency_slugs(agency):
        params.append(("conditions[agencies][]", slug))
    for t in FR_TYPES.get(rule_type, FR_TYPES["any"]):
        params.append(("conditions[type][]", t))
    if published_since:
        params.append(("conditions[publication_date][gte]", published_since))
    for f in FR_FIELDS:
        params.append(("fields[]", f))
    return FR_API + "?" + urllib.parse.urlencode(params)


def search_federal_register(query: str, rule_type: str = "any", agency: str = "SEC",
                            published_since: str = "") -> dict:
    """Search the Federal Register, the official U.S. government record of proposed
    and final rules, for rulemaking by financial, antitrust and trade agencies of any
    date. Results include comment deadlines and effective dates.

    Args:
        query: Keywords, e.g. "capital requirements", "merger notification", "export controls".
        rule_type: "proposed", "final", "notice", or "any" (proposed + final).
        agency: One or more of SEC, CFTC, FED, OCC, FDIC, TREASURY, FTC, DOJ_ANTITRUST, CFPB,
            OFAC, BIS, USTR, comma-separated (e.g. "FED,OCC,FDIC"), or "all".
        published_since: Optional earliest publication date, YYYY-MM-DD. Leave empty for any date.
    """
    order = "newest" if published_since else "relevance"
    try:
        data = http_json(build_url(query, rule_type, agency, published_since, order))
    except Exception as e:
        return {"error": f"Federal Register search failed: {e}"}
    results = [{
        "title": d.get("title"),
        "type": d.get("type"),
        "agencies": d.get("agency_names"),
        "published": d.get("publication_date"),
        "comments_close_on": d.get("comments_close_on"),
        "effective_on": d.get("effective_on"),
        "docket_ids": d.get("docket_ids"),
        "abstract": clean(d.get("abstract"), 700),
        "link": d.get("html_url"),
    } for d in data.get("results", [])]
    return {"source": "Federal Register (federalregister.gov)", "total_matches": data.get("count", 0),
            "results": results, "today": datetime.now().strftime("%Y-%m-%d")}
