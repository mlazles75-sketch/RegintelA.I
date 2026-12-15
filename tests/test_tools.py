import inspect

from regintel.tools import TOOL_LABELS, TOOLS


def test_every_tool_has_label_and_docs():
    assert set(TOOLS) == set(TOOL_LABELS)
    for name, fn in TOOLS.items():
        # Gemini reads each tool's docstring to decide when to use it, so it must exist.
        assert fn.__doc__ and "Args:" in fn.__doc__, name
        assert inspect.signature(fn).parameters, name


def test_describe_sources_for_source_cards():
    from regintel.agent import describe_sources
    edgar = {"results": [{"company": "Coinbase Global, Inc. (COIN)", "form": "10-K", "filed": "2026-02-13",
                          "link": "https://www.sec.gov/Archives/x.htm", "filing_index": ""}]}
    info = describe_sources("search_edgar_filings", edgar)
    card = next(iter(info.values()))
    assert card["kind"] == "EDGAR" and card["title"] == "Coinbase Global, Inc. (COIN) · 10-K"
    bill = {"bill": "H.R. 3633", "title": "CLARITY Act", "introduced": "2025-05-29",
            "link": "https://www.congress.gov/bill/119th-congress/house-bill/3633"}
    card = next(iter(describe_sources("get_bill_status", bill).values()))
    assert card["kind"] == "Congress" and card["title"] == "H.R. 3633: CLARITY Act"
