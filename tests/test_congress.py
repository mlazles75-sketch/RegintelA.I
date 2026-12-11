from datetime import datetime

from regintel.sources import congress


def test_current_congress():
    assert congress.current_congress(datetime(2026, 12, 11)) == 119
    assert congress.current_congress(datetime(2027, 1, 5)) == 120


def test_congress_url_suffixes():
    assert congress.congress_url(119, "hr", 3633) == "https://www.congress.gov/bill/119th-congress/house-bill/3633"
    assert congress.congress_url(121, "s", 5).startswith("https://www.congress.gov/bill/121st-congress/senate-bill/")
    assert "112th" in congress.congress_url(112, "s", 1)


def test_bill_versions_are_grouped(monkeypatch):
    fake = {"results": [
        {"packageId": "BILLS-119hr3633ih", "title": "CLARITY Act", "dateIssued": "2025-05-29"},
        {"packageId": "BILLS-119hr3633eh", "title": "CLARITY Act", "dateIssued": "2025-07-17"},
        {"packageId": "BILLS-119s1582enr", "title": "GENIUS Act", "dateIssued": "2025-07-18"},
        {"packageId": "not-a-bill"},
    ]}
    monkeypatch.setattr(congress, "http_json", lambda *a, **k: fake)
    out = congress.search_congress_bills("stablecoin", 119)
    bills = {b["bill"]: b for b in out["results"]}
    assert set(bills) == {"H.R. 3633", "S. 1582"}
    assert bills["H.R. 3633"]["latest_text_version"]["stage"] == "Passed House"


def test_api_failure_returns_error_not_crash(monkeypatch):
    def boom(*a, **k):
        raise TimeoutError("timed out")
    monkeypatch.setattr(congress, "http_json", boom)
    assert "error" in congress.search_congress_bills("crypto")
