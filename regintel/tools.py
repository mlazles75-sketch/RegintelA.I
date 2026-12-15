"""The research tools the AI is allowed to call."""

from regintel.sources.congress import get_bill_status, search_congress_bills
from regintel.sources.edgar import search_edgar_filings
from regintel.sources.edgar_live import get_company_filings, search_recent_deal_filings
from regintel.sources.federal_register import search_federal_register
from regintel.sources.sec_press import search_sec_press_releases

TOOLS = {f.__name__: f for f in [search_sec_press_releases, search_federal_register,
                                 search_congress_bills, get_bill_status, search_edgar_filings,
                                 search_recent_deal_filings, get_company_filings]}

TOOL_LABELS = {
    "search_sec_press_releases": "Searching SEC press releases",
    "search_federal_register": "Searching the Federal Register for rules",
    "search_congress_bills": "Searching bills in Congress",
    "get_bill_status": "Checking bill status on Congress.gov",
    "search_edgar_filings": "Searching company filings on EDGAR",
    "search_recent_deal_filings": "Scanning the newest deal filings on EDGAR",
    "get_company_filings": "Pulling a company's recent SEC filings",
}
