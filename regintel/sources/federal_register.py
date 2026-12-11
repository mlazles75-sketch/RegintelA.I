"""Federal Register: the official record of SEC and CFTC proposed and final rules."""

import urllib.parse
from datetime import datetime

from regintel.http import clean, http_json

FR_API = "https://www.federalregister.gov/api/v1/documents.json"
FR_AGENCIES = {
    "SEC": ["securities-and-exchange-commission"],
    "CFTC": ["commodity-futures-trading-commission"],
    "both": ["securities-and-exchange-commission", "commodity-futures-trading-commission"],
}
FR_TYPES = {"proposed": ["PRORULE"], "final": ["RULE"], "any": ["PRORULE", "RULE"]}
FR_FIELDS = ["title", "type", "abstract", "publication_date", "comments_close_on",
             "effective_on", "html_url", "docket_ids", "agency_names"]


def build_url(query: str, rule_type: str = "any", agency: str = "SEC",
              published_since: str = "", order: str = "relevance") -> str:
    params = [("conditions[term]", query), ("order", order), ("per_page", "8")]
    for slug in FR_AGENCIES.get(agency, FR_AGENCIES["SEC"]):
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
    and final rules, for SEC and/or CFTC rulemaking of any date. Results include
    comment deadlines and effective dates.

    Args:
        query: Keywords, e.g. "crypto custody", "stablecoin", "transfer agent".
        rule_type: "proposed", "final", or "any".
        agency: "SEC", "CFTC", or "both".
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
