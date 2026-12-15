"""Bills in Congress: keyword search (GovInfo) and status lookups (Congress.gov)."""

import re
from datetime import datetime

from regintel.config import DATA_GOV_KEY
from regintel.http import clean, http_json

BILL_PAGE = {"hr": "house-bill", "s": "senate-bill", "hjres": "house-joint-resolution",
             "sjres": "senate-joint-resolution", "hres": "house-resolution",
             "sres": "senate-resolution", "hconres": "house-concurrent-resolution",
             "sconres": "senate-concurrent-resolution"}
BILL_LABEL = {"hr": "H.R.", "s": "S.", "hjres": "H.J.Res.", "sjres": "S.J.Res.", "hres": "H.Res.",
              "sres": "S.Res.", "hconres": "H.Con.Res.", "sconres": "S.Con.Res."}
VERSION_STAGE = {"ih": "Introduced in House", "is": "Introduced in Senate",
                 "rh": "Reported in House", "rs": "Reported in Senate",
                 "rfs": "Passed House, referred to Senate", "rfh": "Passed Senate, referred to House",
                 "eh": "Passed House", "es": "Passed Senate", "eah": "House agreed to Senate amendment",
                 "eas": "Senate agreed to House amendment", "pcs": "Placed on Senate calendar",
                 "pch": "Placed on House calendar", "enr": "Passed both chambers (sent to President)"}


def current_congress(today=None) -> int:
    year = (today or datetime.now()).year
    return (year - 1789) // 2 + 1   # 2025–2026 → 119th Congress


def congress_url(congress: int, bill_type: str, number) -> str:
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(congress % 10 if congress % 100 not in (11, 12, 13) else 0, "th")
    return f"https://www.congress.gov/bill/{congress}{suffix}-congress/{BILL_PAGE.get(bill_type, 'house-bill')}/{number}"


def group_bill_versions(results: list[dict]) -> list[dict]:
    """GovInfo returns one row per *version* of a bill; merge them into one row per bill."""
    bills = {}
    for r in results:
        m = re.match(r"BILLS-(\d+)([a-z]+?)(\d+)([a-z]+)$", r.get("packageId") or "")
        if not m:
            continue
        c, btype, num, version = int(m[1]), m[2], int(m[3]), m[4]
        entry = bills.setdefault((c, btype, num), {
            "bill": f"{BILL_LABEL.get(btype, btype.upper())} {num}",
            "congress": c, "bill_type": btype, "bill_number": num,
            "title": r.get("title"), "versions": [], "link": congress_url(c, btype, num)})
        entry["versions"].append({"stage": VERSION_STAGE.get(version, version), "date": r.get("dateIssued")})
    out = list(bills.values())[:8]
    for b in out:
        b["versions"].sort(key=lambda v: v["date"] or "")
        b["latest_text_version"] = b["versions"][-1] if b["versions"] else None
        del b["versions"]
    return out


def search_congress_bills(query: str, congress: int = 0) -> dict:
    """Search bills introduced in the U.S. Congress (legislation, not agency rules),
    e.g. crypto market-structure or stablecoin bills. Returns each bill's number,
    title, and the furthest stage its text has reached.

    Args:
        query: Keywords, e.g. "digital asset market structure" or "stablecoin".
        congress: Congress number (e.g. 119). Use 0 for the current Congress.
    """
    congress = congress or current_congress()
    body = {"query": f"({query}) collection:BILLS congress:{congress}",
            "pageSize": "25", "offsetMark": "*",
            "sorts": [{"field": "score", "sortOrder": "DESC"}]}
    try:
        data = http_json(f"https://api.govinfo.gov/search?api_key={DATA_GOV_KEY}", body)
    except Exception as e:
        return {"error": f"Bill search failed: {e}"}
    return {"source": "GovInfo / Congress.gov", "congress": congress,
            "results": group_bill_versions(data.get("results", [])),
            "note": "Use get_bill_status for the latest action, sponsor and summary."}


def get_bill_status(congress: int, bill_type: str, bill_number: int) -> dict:
    """Get the latest status of one bill from Congress.gov: latest action, sponsor,
    cosponsor count, and the official Congressional Research Service summary.

    Args:
        congress: Congress number, e.g. 119.
        bill_type: "hr", "s", "hjres", "sjres", "hres", "sres", "hconres" or "sconres".
        bill_number: The bill number, e.g. 3633.
    """
    congress, bill_type, bill_number = int(congress), bill_type.lower(), int(bill_number)
    base = f"https://api.congress.gov/v3/bill/{congress}/{bill_type}/{bill_number}"
    try:
        bill = http_json(f"{base}?format=json&api_key={DATA_GOV_KEY}").get("bill", {})
    except Exception as e:
        return {"error": f"Congress.gov lookup failed: {e}"}
    summary = ""
    try:
        sums = http_json(f"{base}/summaries?format=json&api_key={DATA_GOV_KEY}").get("summaries", [])
        if sums:
            latest = sorted(sums, key=lambda s: s.get("updateDate") or "")[-1]
            summary = clean(latest.get("text"), 2500)
    except Exception:
        pass
    sponsors = bill.get("sponsors") or []
    latest = bill.get("latestAction") or {}
    return {
        "source": "Congress.gov",
        "bill": f"{BILL_LABEL.get(bill_type, bill_type.upper())} {bill_number}",
        "title": bill.get("title"),
        "introduced": bill.get("introducedDate"),
        "sponsor": sponsors[0].get("fullName") if sponsors else None,
        "cosponsors": (bill.get("cosponsors") or {}).get("count"),
        "policy_area": (bill.get("policyArea") or {}).get("name"),
        "latest_action": {"date": latest.get("actionDate"), "text": latest.get("text")},
        "became_law": bool(bill.get("laws")),
        "crs_summary": summary or "No official summary yet.",
        "link": congress_url(congress, bill_type, bill_number),
    }
