"""SEC EDGAR full-text search: what companies themselves say in their filings."""

import re
import urllib.parse
from datetime import datetime

from regintel.http import http_json

EDGAR_FTS_URL = "https://efts.sec.gov/LATEST/search-index"


def build_url(query: str, forms: str = "", start_date: str = "", end_date: str = "") -> str:
    params = {"q": query}
    forms = ",".join(f.strip().upper() for f in forms.split(",") if f.strip())
    if forms:
        params["forms"] = forms
    if start_date or end_date:
        params["dateRange"] = "custom"
        params["startdt"] = start_date or "2001-01-01"
        params["enddt"] = end_date or datetime.now().strftime("%Y-%m-%d")
    return EDGAR_FTS_URL + "?" + urllib.parse.urlencode(params)


def _company_name(display_name: str) -> str:
    """'Coinbase Global, Inc.  (COIN)  (CIK 0001679788)' -> 'Coinbase Global, Inc. (COIN)'."""
    name = re.sub(r"\(CIK \d+\)", "", display_name or "")
    return re.sub(r"\s+", " ", name).strip()


def parse_hits(data: dict, limit: int = 10) -> list[dict]:
    """Turn the raw search response into one row per filing, with working sec.gov links."""
    filings, seen = [], set()
    for hit in (data.get("hits") or {}).get("hits", []):
        src = hit.get("_source") or {}
        accession, _, filename = (hit.get("_id") or "").partition(":")
        accession = accession or src.get("adsh", "")
        if not accession or accession in seen:
            continue   # one filing can have many matching documents; keep the first
        seen.add(accession)
        ciks = src.get("ciks") or []
        cik = ciks[0].lstrip("0") if ciks else ""
        folder = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}"
        filings.append({
            "company": _company_name((src.get("display_names") or [""])[0]),
            "form": src.get("form") or src.get("file_type"),
            "filed": src.get("file_date"),
            "period_ending": src.get("period_ending"),
            "document": src.get("file_description") or filename,
            "link": f"{folder}/{filename}" if cik and filename else "",
            "filing_index": f"{folder}/{accession}-index.htm" if cik else "",
        })
        if len(filings) >= limit:
            break
    return filings


def search_edgar_filings(query: str, forms: str = "", start_date: str = "", end_date: str = "") -> dict:
    """Full-text search of SEC EDGAR company filings (10-K, 10-Q, 8-K, S-1 and more,
    2001 to today). Use it for what companies themselves disclose, e.g. crypto
    holdings, digital-asset risk factors, or which companies mention stablecoins.

    Args:
        query: Words to find. Put an exact phrase in double quotes, e.g. "tokenized deposits".
        forms: Optional comma-separated form types, e.g. "10-K" or "10-K,10-Q,8-K". Empty for all.
        start_date: Optional earliest filing date, YYYY-MM-DD.
        end_date: Optional latest filing date, YYYY-MM-DD.
    """
    try:
        data = http_json(build_url(query, forms, start_date, end_date))
    except Exception as e:
        return {"error": f"EDGAR full-text search failed: {e}"}
    total = ((data.get("hits") or {}).get("total") or {}).get("value", 0)
    filings = parse_hits(data)
    return {"source": "SEC EDGAR full-text search (efts.sec.gov)", "total_matches": total,
            "results": filings,
            "note": "Matches mean the words appear in the filing, not that the company endorses them."
                    if filings else "No filings matched. Try fewer or broader words."}
