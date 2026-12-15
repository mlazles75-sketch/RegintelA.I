from regintel.citations import check_citations, collect_urls, count_links, normalize

REAL = "https://www.sec.gov/newsroom/press-releases/2026-10"


def test_normalize_ignores_cosmetic_differences():
    assert normalize("http://sec.gov/newsroom/press-releases/2026-10/") == normalize(REAL)
    assert normalize(REAL + "#section") == normalize(REAL)


def test_collect_urls_finds_nested_links():
    result = {"results": [{"link": REAL}, {"abstract": "see https://www.federalregister.gov/d/2026-1."}]}
    assert collect_urls(result) == {REAL, "https://www.federalregister.gov/d/2026-1"}


def test_real_links_are_kept():
    answer = f"The SEC acted ([source]({REAL}))."
    cleaned, removed = check_citations(answer, {REAL})
    assert cleaned == answer and removed == []


def test_made_up_markdown_link_loses_url_but_keeps_text():
    fake = "https://www.sec.gov/rules/made-up-rule"
    cleaned, removed = check_citations(f"See [the rule]({fake}).", {REAL})
    assert removed == [fake]
    assert "the rule" in cleaned and fake not in cleaned
    assert "removed 1 link" in cleaned


def test_made_up_bare_url_is_removed():
    cleaned, removed = check_citations("Read https://fake.example.com/x, then decide.", {REAL})
    assert removed == ["https://fake.example.com/x"]
    assert "[link removed], then decide." in cleaned


def test_mixed_answer():
    fake = "https://congress.gov/bill/999"
    answer = f"[Real]({REAL}) and [fake]({fake})"
    cleaned, removed = check_citations(answer, {REAL})
    assert removed == [fake]
    assert count_links(cleaned) == 1


def test_no_links_no_note():
    cleaned, removed = check_citations("A proposed rule is not final.", set())
    assert cleaned == "A proposed rule is not final." and removed == []


def test_cited_urls_in_order_without_repeats():
    from regintel.citations import cited_urls
    answer = f"[a]({REAL}) then [b](https://www.federalregister.gov/d/1) and [a again]({REAL}/)"
    assert cited_urls(answer) == [REAL, "https://www.federalregister.gov/d/1"]
