"""How each test answer is scored. Kept separate so it can be unit-tested."""

import re

from regintel.citations import count_links

# Ways an honest answer says "I checked and couldn't find that". Used for trap questions.
NOT_FOUND = (r"(could ?n[o']t|could not|can ?n[o']t|cannot|unable to|did ?n[o']t|did not|was ?n[o']t able to)"
             r" (find|locate|identify|confirm|verify)|no (record|results?|matching|such|bill|rule|evidence)"
             r"|not (find|found|aware)|does ?n[o']t (appear|seem) to exist|does not (appear|seem) to exist"
             r"|does ?n[o']t exist|does not exist|nothing (matching|found)")


def _pattern(p: str) -> str:
    return p.replace("NOT_FOUND", NOT_FOUND)


def grade(case: dict, text: str | None, tools_called: list[str], removed_links: list[str]) -> dict:
    """Return {"passed": bool, "checks": {name: bool}} for one test question."""
    text = text or ""
    checks = {"answered": bool(text.strip())}
    expected = case.get("expect_tools") or []
    if expected:
        checks["right_tool"] = any(t in expected for t in tools_called)
    if case.get("min_citations", 0):
        checks["cited_sources"] = count_links(text) >= case["min_citations"]
    for p in case.get("must_include", []):
        checks[f"includes /{p[:25]}/"] = re.search(_pattern(p), text, re.I) is not None
    for p in case.get("must_not_include", []):
        checks[f"avoids /{p[:25]}/"] = re.search(_pattern(p), text, re.I) is None
    return {"passed": all(checks.values()), "checks": checks, "removed_links": len(removed_links)}


def summarize(rows: list[dict]) -> dict:
    """Overall metrics across all graded questions."""
    def rate(name):
        relevant = [r for r in rows if name in r["checks"]]
        return (sum(r["checks"][name] for r in relevant), len(relevant))

    return {
        "passed": (sum(r["passed"] for r in rows), len(rows)),
        "right_tool": rate("right_tool"),
        "cited_sources": rate("cited_sources"),
        "answers_with_removed_links": (sum(r["removed_links"] > 0 for r in rows), len(rows)),
        "removed_links_total": sum(r["removed_links"] for r in rows),
    }
