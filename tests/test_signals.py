from datetime import date, datetime, timezone

from regintel import signals as sig


def test_desks_from_keywords():
    assert sig.desks_for("FTC challenges merger of two hospital systems") == ["M&A"]
    assert "Banking & capital" in sig.desks_for("Agencies propose changes to Basel capital requirements")
    assert sig.desks_for("Commission meeting notice") == ["Markets & enforcement"]
    assert sig.desks_for("Notice", default="Sanctions & trade") == ["Sanctions & trade"]


def test_rule_gets_agency_default_desk_and_horizon():
    doc = {"title": "Regulation XX: Amendments", "type": "Proposed Rule", "abstract": "Technical changes.",
           "publication_date": "2026-12-01", "comments_close_on": "2027-01-30", "effective_on": None,
           "html_url": "https://www.federalregister.gov/d/2026-1", "agency_names": ["Federal Reserve System"],
           "agencies_slugs": ["federal-reserve-system"]}
    s = sig.from_rules([doc])[0]
    assert s["agency"] == "FED" and s["desks"] == ["Banking & capital"] and s["kind"] == "Proposed rule"
    ev = sig.horizon_events([s], today=date(2026, 12, 16))
    assert ev[0]["event"] == "Comment deadline" and ev[0]["days_away"] == 45


def test_past_dates_are_not_on_horizon():
    s = {"title": "x", "desks": ["DCM"], "agency": "TREASURY", "link": "", "horizon": [("Takes effect", "2026-01-01")]}
    assert sig.horizon_events([s], today=date(2026, 12, 16)) == []


def test_build_signals_offline_and_counts():
    ann = [{"title": "SEC Charges Crypto Exchange", "description": "fraud", "link": "https://www.sec.gov/1",
            "date": datetime(2026, 12, 10, tzinfo=timezone.utc), "action_type": "Enforcement"}]
    signals, problems = sig.build_signals(ann, include_live=False)
    assert problems == [] and signals[0]["desks"] == ["Crypto & fintech"]
    counts = sig.desk_counts(signals)
    assert list(counts) == sig.DESKS and counts["Crypto & fintech"] == 1


def test_filings_become_signals():
    rows = [{"company": "Acme", "form": "SC 13D", "filed": "2026-12-15", "desk": "Activism",
             "meaning": "activist stake", "link": "https://www.sec.gov/x"}]
    s = sig.from_filings(rows)[0]
    assert s["desks"] == ["Activism"] and s["date"] == date(2026, 12, 15)
