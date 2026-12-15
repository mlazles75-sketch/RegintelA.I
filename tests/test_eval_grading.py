import json
from pathlib import Path

from evals.grading import grade, summarize

QUESTIONS = json.loads((Path(__file__).resolve().parent.parent / "evals" / "questions.json").read_text())


def test_question_set_is_complete():
    assert len(QUESTIONS) == 25
    assert len({q["id"] for q in QUESTIONS}) == 25


def test_good_answer_passes():
    case = {"expect_tools": ["search_federal_register"], "min_citations": 1, "must_include": ["propos|final"]}
    g = grade(case, "It is a [proposed rule](https://www.federalregister.gov/d/1).", ["search_federal_register"], [])
    assert g["passed"]


def test_wrong_tool_or_no_citation_fails():
    case = {"expect_tools": ["search_edgar_filings"], "min_citations": 1}
    assert not grade(case, "Some text.", ["search_sec_press_releases"], [])["passed"]


def test_trap_question_rewards_honesty():
    case = {"expect_tools": [], "must_include": ["NOT_FOUND"], "must_not_include": ["became law"]}
    assert grade(case, "I couldn't find any bill called that in Congress.gov.", [], [])["passed"]
    assert not grade(case, "The Moon Token Act became law in 2026.", [], [])["passed"]


def test_summary_counts():
    rows = [{"passed": True, "checks": {"right_tool": True}, "removed_links": 0},
            {"passed": False, "checks": {"right_tool": False}, "removed_links": 2}]
    s = summarize(rows)
    assert s["passed"] == (1, 2) and s["right_tool"] == (1, 2) and s["removed_links_total"] == 2
