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


def test_comparison_table(monkeypatch):
    from evals import run_evals
    monkeypatch.setattr(run_evals, "link_status", lambda url: "dead" if "fake" in url else "live")
    regintel = "Real [rule](https://www.federalregister.gov/d/1)."
    plain = "See [rule](https://www.sec.gov/fake-rule)."
    base = {"category": "Federal Register rules", "min_citations": 1, "question": "q", "id": 1,
            "checks": {"cited_sources": True}, "passed": True, "removed_links": 0, "tools_called": [],
            "model": "m", "errors": [], "answer": regintel, **run_evals.check_links(regintel)}
    base["baseline"] = {"passed": True, "checks": {"cited_sources": True}, "answer": plain, "errors": [],
                        **run_evals.check_links(plain)}
    c = run_evals.comparison([base])
    assert c["plain"]["dead_answers"] == (1, 1)
    assert c["regintel"]["dead_answers"] == (0, 1)
    table = "\n".join(run_evals.comparison_lines([base]))
    assert "| Answers containing a broken or made-up link | 1/1 (100%) | 0/1 (0%) |" in table


def test_run_stops_at_quota_and_resumes(monkeypatch, tmp_path):
    from evals import run_evals
    from regintel.agent import Answer
    monkeypatch.setattr(run_evals, "RAW", tmp_path / "raw.json")
    monkeypatch.setattr(run_evals, "load_announcements", lambda: ([], ""))
    monkeypatch.setattr(run_evals, "link_status", lambda url: "live")
    monkeypatch.setattr(run_evals.time, "sleep", lambda s: None)
    budget = {"calls": 4}   # enough for 2 questions (RegIntel + plain AI each)

    def fake_ask(q, **kwargs):
        if budget["calls"] <= 0:
            return Answer(errors=["gemini: 429 RESOURCE_EXHAUSTED"])
        budget["calls"] -= 1
        a = Answer(text="I couldn't find that. [src](https://www.sec.gov/x)", model="m")
        a.tool_calls = [("search_sec_press_releases", {})]
        return a
    monkeypatch.setattr(run_evals, "ask_gemini", fake_ask)

    rows, _, total = run_evals.run(None, 0)
    assert total == 25 and len(rows) == 2          # stopped at the quota, kept what it had
    assert "2 of 25 questions answered so far" in run_evals.results_markdown(rows, run_evals.summarize(rows), total)

    budget["calls"] = 100                            # next day: quota is back
    rows, _, _ = run_evals.run(None, 0)
    assert len(rows) == 25                           # resumed and finished
