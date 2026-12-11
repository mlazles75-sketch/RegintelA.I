from urllib.parse import parse_qs, urlsplit

from regintel.sources import edgar

SAMPLE = {"hits": {"total": {"value": 2}, "hits": [
    {"_id": "0001679788-26-000010:coin-20251231.htm",
     "_source": {"ciks": ["0001679788"], "display_names": ["Coinbase Global, Inc.  (COIN)  (CIK 0001679788)"],
                 "form": "10-K", "file_date": "2026-02-13", "period_ending": "2025-12-31",
                 "file_description": "10-K"}},
    {"_id": "0001679788-26-000010:ex21.htm",   # same filing, second document: should be merged
     "_source": {"ciks": ["0001679788"], "display_names": ["Coinbase Global, Inc.  (COIN)  (CIK 0001679788)"],
                 "form": "10-K", "file_date": "2026-02-13"}},
]}}


def test_parse_hits_builds_working_links():
    rows = edgar.parse_hits(SAMPLE)
    assert len(rows) == 1
    r = rows[0]
    assert r["company"] == "Coinbase Global, Inc. (COIN)"
    assert r["link"] == "https://www.sec.gov/Archives/edgar/data/1679788/000167978826000010/coin-20251231.htm"
    assert r["filing_index"].endswith("/000167978826000010/0001679788-26-000010-index.htm")


def test_build_url_with_forms_and_dates():
    q = parse_qs(urlsplit(edgar.build_url('"stablecoin"', "10-k, 8-k", "2026-01-01", "2026-06-30")).query)
    assert q["q"] == ['"stablecoin"']
    assert q["forms"] == ["10-K,8-K"]
    assert q["startdt"] == ["2026-01-01"] and q["enddt"] == ["2026-06-30"]


def test_search_uses_parser(monkeypatch):
    monkeypatch.setattr(edgar, "http_json", lambda url: SAMPLE)
    out = edgar.search_edgar_filings("custody", forms="10-K")
    assert out["total_matches"] == 2 and len(out["results"]) == 1
