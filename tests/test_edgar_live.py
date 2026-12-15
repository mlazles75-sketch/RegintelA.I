from regintel.sources import edgar_live

FEED = b"""<?xml version="1.0" encoding="ISO-8859-1" ?>
<feed xmlns="http://www.w3.org/2005/Atom">
<title>Latest Filings</title>
<entry>
  <title>S-4 - Acme Holdings Inc. (0001234567) (Filer)</title>
  <link rel="alternate" type="text/html" href="https://www.sec.gov/Archives/edgar/data/1234567/000123456726000001/0001234567-26-000001-index.htm"/>
  <summary type="html">&lt;b&gt;Filed:&lt;/b&gt; 2026-12-15</summary>
  <updated>2026-12-15T16:05:12-05:00</updated>
  <category scheme="https://www.sec.gov/" label="form type" term="S-4"/>
</entry>
<entry>
  <title>S-4 - Jane Investor (0007654321) (Reporting)</title>
  <link rel="alternate" type="text/html" href="https://www.sec.gov/x-index.htm"/>
  <updated>2026-12-15T16:05:12-05:00</updated>
</entry>
</feed>"""


def test_parse_current_feed():
    rows = edgar_live.parse_current_feed(FEED, "S-4")
    assert len(rows) == 1   # the "Reporting" duplicate is dropped
    r = rows[0]
    assert r["company"] == "Acme Holdings Inc." and r["desk"] == "M&A" and r["filed"] == "2026-12-15"
    assert r["link"].endswith("-index.htm")


def test_parse_submissions_filters_forms():
    data = {"filings": {"recent": {
        "form": ["8-K", "10-Q", "8-K"], "filingDate": ["2026-12-10", "2026-11-01", "2026-10-01"],
        "accessionNumber": ["0000019617-26-000100", "0000019617-26-000090", "0000019617-26-000080"],
        "primaryDocument": ["a.htm", "b.htm", "c.htm"], "primaryDocDescription": ["8-K", "", "8-K"]}}}
    rows = edgar_live.parse_submissions(data, 19617, ["8-K"])
    assert [r["filed"] for r in rows] == ["2026-12-10", "2026-10-01"]
    assert rows[0]["link"] == "https://www.sec.gov/Archives/edgar/data/19617/000001961726000100/a.htm"


def test_unknown_ticker(monkeypatch):
    monkeypatch.setattr(edgar_live, "_ticker_map", lambda: {"JPM": (19617, "JPMORGAN CHASE & CO")})
    assert "error" in edgar_live.get_company_filings("ZZZZ")
