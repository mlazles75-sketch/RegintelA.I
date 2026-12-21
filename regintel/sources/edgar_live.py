"""Live SEC EDGAR feeds: the newest deal-related filings, and any company's recent filings."""

import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import streamlit as st

from regintel.config import HEADERS
from regintel.latam import is_latam

CURRENT_FEED = "https://www.sec.gov/cgi-bin/browse-edgar"
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
ATOM = "{http://www.w3.org/2005/Atom}"

# Filing types that signal deals, and the desk that cares about them.
DEAL_FORMS = {
    "S-4": ("M&A", "Registration for a merger or exchange offer"),
    "DEFM14A": ("M&A", "Definitive merger proxy (shareholder vote on a deal)"),
    "PREM14A": ("M&A", "Preliminary merger proxy"),
    "SC TO-T": ("M&A", "Third-party tender offer"),
    "SC 14D9": ("M&A", "Target's response to a tender offer"),
    "SC 13D": ("Activism", "5%+ stake with intent to influence (activist)"),
    "SCHEDULE 13D": ("Activism", "5%+ stake with intent to influence (activist)"),
    "S-1": ("ECM", "IPO / new share registration"),
    "F-1": ("ECM", "Foreign issuer IPO registration"),
    "424B5": ("DCM", "Shelf takedown prospectus (bond or share offering)"),
}


def _get(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers=dict(HEADERS, Accept="*/*"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_current_feed(xml_bytes: bytes, form: str) -> list[dict]:
    """Parse EDGAR's 'latest filings' Atom feed into rows."""
    desk, meaning = DEAL_FORMS.get(form, ("Other", form))
    rows = []
    for entry in ET.fromstring(xml_bytes).findall(f"{ATOM}entry"):
        title = (entry.findtext(f"{ATOM}title") or "").strip()
        link_el = entry.find(f"{ATOM}link")
        link = link_el.get("href", "") if link_el is not None else ""
        updated = (entry.findtext(f"{ATOM}updated") or "")[:10]
        # Title looks like: "S-4 - Acme Corp (0001234567) (Filer)"
        m = re.match(r"^(.*?)\s+-\s+(.*?)\s+\((\d{10})\)\s*\((.*?)\)", title)
        actual_form = m[1] if m else form
        company = m[2] if m else title
        role = m[4] if m else ""
        if role and role not in ("Filer", "Subject"):
            continue   # skip "Reporting" duplicates of the same filing
        rows.append({"form": actual_form, "company": company, "role": role, "filed": updated,
                     "desk": desk, "meaning": meaning, "link": link})
    return rows


@st.cache_data(ttl=1800, show_spinner=False)
def latest_filings(form: str, count: int = 40) -> list[dict]:
    """The newest filings of one form type, straight from EDGAR (refreshed every 30 minutes)."""
    params = {"action": "getcurrent", "type": form, "owner": "include", "count": str(count), "output": "atom"}
    return parse_current_feed(_get(CURRENT_FEED + "?" + urllib.parse.urlencode(params)), form)


def search_recent_deal_filings(deal_type: str = "all") -> dict:
    """List the newest deal-related filings on SEC EDGAR (today and the last few days):
    mergers and tender offers, activist stakes (13D), IPO registrations, and shelf
    offerings of bonds or shares. "LATAM & EM" keeps only filings by Latin American
    companies and governments (e.g. Mexican, Brazilian or Chilean issuers).

    Args:
        deal_type: "M&A", "Activism", "ECM" (IPOs and share offerings), "DCM" (debt offerings),
            "LATAM & EM" (Latin American issuers, any deal type), or "all".
    """
    latam_only = deal_type == "LATAM & EM"
    wanted = [f for f, (desk, _) in DEAL_FORMS.items() if latam_only or deal_type in ("all", "", desk)]
    results, errors = [], []
    for form in wanted:
        try:
            results += latest_filings(form, 20)
        except Exception as e:
            errors.append(f"{form}: {e}")
    if latam_only:
        results = [r for r in results if is_latam(r["company"])]
    results.sort(key=lambda r: r["filed"], reverse=True)
    out = {"source": "SEC EDGAR latest filings (sec.gov)", "results": results[:25]}
    if latam_only and not results and not errors:
        out["note"] = "No filings by Latin American issuers in EDGAR's latest feed right now."
    if errors and not results:
        out["error"] = "; ".join(errors)[:300]
    return out


@st.cache_data(ttl=86400, show_spinner=False)
def _ticker_map() -> dict:
    data = json.loads(_get(TICKERS_URL))
    return {row["ticker"].upper(): (int(row["cik_str"]), row["title"]) for row in data.values()}


def parse_submissions(data: dict, cik: int, forms: list[str], limit: int = 15) -> list[dict]:
    recent = (data.get("filings") or {}).get("recent") or {}
    rows = []
    for i, form in enumerate(recent.get("form", [])):
        if forms and form.upper() not in forms:
            continue
        acc = recent["accessionNumber"][i]
        doc = recent.get("primaryDocument", [""] * (i + 1))[i]
        rows.append({
            "form": form, "filed": recent["filingDate"][i],
            "description": (recent.get("primaryDocDescription") or [""] * (i + 1))[i] or form,
            "link": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}",
        })
        if len(rows) >= limit:
            break
    return rows


def get_company_filings(ticker: str, forms: str = "") -> dict:
    """Get a public company's most recent SEC filings by stock ticker (e.g. JPM, GS, MS, AAPL):
    annual and quarterly reports, 8-K material events, proxies, deal documents.

    Args:
        ticker: Stock ticker, e.g. "JPM".
        forms: Optional comma-separated form types to keep, e.g. "8-K" or "10-K,10-Q". Empty for all.
    """
    try:
        cik, name = _ticker_map()[ticker.strip().upper()]
    except KeyError:
        return {"error": f"No SEC-registered company with ticker {ticker}."}
    except Exception as e:
        return {"error": f"Ticker lookup failed: {e}"}
    try:
        data = json.loads(_get(SUBMISSIONS_URL.format(cik=cik)))
    except Exception as e:
        return {"error": f"EDGAR lookup failed: {e}"}
    wanted = [f.strip().upper() for f in forms.split(",") if f.strip()]
    return {"source": "SEC EDGAR (data.sec.gov)", "company": name, "ticker": ticker.upper(),
            "results": parse_submissions(data, cik, wanted)}
