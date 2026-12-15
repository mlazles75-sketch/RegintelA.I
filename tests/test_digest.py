from datetime import datetime, timedelta, timezone

from regintel import digest

NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)


def release(title, hours_ago, relevance):
    return {"title": title, "date": NOW - timedelta(hours=hours_ago), "date_text": "Dec 11, 2026",
            "action_type": "Enforcement", "keywords": ["crypto"], "crypto_relevance": relevance,
            "link": f"https://www.sec.gov/{title.replace(' ', '-')}"}


def test_only_new_and_relevant_press_releases():
    items = [release("new crypto case", 3, "Direct"),
             release("old crypto case", 72, "Direct"),
             release("new meeting notice", 3, "Background")]
    out = digest.new_press_releases(items, NOW - timedelta(days=1))
    assert [i["title"] for i in out] == ["new crypto case"]


def test_rules_are_deduplicated_across_search_terms():
    doc = {"title": "Custody Rule", "type": "Proposed Rule", "published": "2026-12-10",
           "comments_close_on": "2027-02-01", "link": "https://www.federalregister.gov/d/1"}
    out = digest.new_rules("2026-12-10", search=lambda *a, **k: {"results": [doc]})
    assert len(out) == 1 and "comments close 2027-02-01" in out[0]["why"]


def test_render_includes_links_and_disclaimer():
    d = {"since": "2026-12-10", "today": "2026-12-11",
         "sections": {"SEC press releases": digest.new_press_releases([release("x", 1, "Direct")], NOW - timedelta(days=1)),
                      "Company filings (EDGAR)": []}}
    text, html = digest.render_text(d), digest.render_html(d)
    assert "https://www.sec.gov/x" in text and "Nothing new." in text
    assert '<a href="https://www.sec.gov/x">' in html and "Not legal advice" in html
    assert digest.item_count(d) == 1


def test_unreachable_source_is_reported_not_hidden():
    out = digest.new_rules("2026-12-10", search=lambda *a, **k: {"error": "timed out"})
    assert out == [{"error": "timed out"}]
    assert "Couldn't check this source" in digest.render_text(
        {"since": "x", "today": "y", "sections": {"Rules": out}})
