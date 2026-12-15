"""Run the 25-question test set against the live app logic and report accuracy.

    python -m evals.run_evals            # run all questions, write evals/results.md
    python -m evals.run_evals --limit 3  # quick check
    python -m evals.run_evals --update-readme

Needs GEMINI_API_KEY (and ideally DATA_GOV_API_KEY, SEC_CONTACT_EMAIL) as
environment variables. Normally run by the "Run evaluation" GitHub Action.
"""

import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path

from evals.grading import grade, summarize
from regintel.agent import ask_gemini
from regintel.citations import cited_urls
from regintel.linkcheck import link_status
from regintel.prompts import build_knowledge, chat_system_prompt
from regintel.sources.sec_press import load_announcements

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- EVAL_RESULTS_START -->", "<!-- EVAL_RESULTS_END -->"

# The comparison: the same model with no search tools and no citation checker,
# asked to cite sources the same way. This is what "just asking an AI" gives you.
BASELINE_PROMPT = ("You are a helpful research assistant on U.S. financial regulation and legislation "
                   "affecting crypto and fintech. Answer the question. Cite your sources with markdown "
                   "links to official pages. End compliance-style answers with: \"Not legal advice.\"")

_link_cache: dict[str, str] = {}


def check_links(text: str) -> dict:
    """Visit every link in an answer and count how many are broken or made up."""
    counts = {"links": 0, "dead": 0}
    for url in cited_urls(text):
        if url not in _link_cache:
            _link_cache[url] = link_status(url)
            time.sleep(0.2)   # be polite to government sites
        counts["links"] += 1
        counts["dead"] += _link_cache[url] == "dead"
    return counts


def pct(pair):
    n, d = pair
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "n/a"


RAW = ROOT / "evals" / "raw_results.json"
QUOTA_ERRORS = ("429", "RESOURCE_EXHAUSTED")


def out_of_quota(errors) -> bool:
    return bool(errors) and all(any(q in e for q in QUOTA_ERRORS) or "404" in e or "DEADLINE" in e for e in errors)


def ask_with_patience(question, **kwargs):
    """Ask once; if the free API limit is hit, wait a minute and try once more."""
    result = ask_gemini(question, **kwargs)
    if not result.text and out_of_quota(result.errors):
        time.sleep(65)
        result = ask_gemini(question, **kwargs)
    return result


def run(limit: int | None, pause: float, baseline: bool = True, fresh: bool = False) -> tuple[list[dict], dict, int]:
    """Ask every question that doesn't have a finished answer yet.

    Progress is saved after each question in evals/raw_results.json, so if the free
    Gemini quota runs out partway, the next run continues where this one stopped.
    Returns (finished_rows, summary, total_questions).
    """
    cases = json.loads((ROOT / "evals" / "questions.json").read_text())[:limit]
    saved = {} if fresh or not RAW.exists() else {r["id"]: r for r in json.loads(RAW.read_text())}
    try:
        announcements, _ = load_announcements()
    except Exception:
        announcements = []
    system = chat_system_prompt(build_knowledge(announcements))
    trusted = {a["link"] for a in announcements}

    for case in cases:
        if case["id"] in saved:
            continue
        result = ask_with_patience(case["question"], system_instruction=system, use_tools=True, trusted_urls=trusted)
        if not result.text:
            print(f"[STOP] Q{case['id']}: no answer ({'; '.join(e[:80] for e in result.errors)})")
            break   # almost always the daily quota: stop here and continue next run
        tools = [name for name, _ in result.tool_calls]
        g = grade(case, result.text, tools, result.removed_links)
        row = {**case, **g, "tools_called": tools, "model": result.model,
               "errors": result.errors, "answer": result.text, **check_links(result.text)}
        if baseline:
            time.sleep(pause)
            plain = ask_with_patience(case["question"], system_instruction=BASELINE_PROMPT)
            if not plain.text:
                print(f"[STOP] Q{case['id']} (plain AI): no answer")
                break
            # Same checks, except "used the right search tool" (plain AI has no tools).
            pg = grade({**case, "expect_tools": []}, plain.text, [], [])
            row["baseline"] = {**pg, "answer": plain.text, "errors": plain.errors, **check_links(plain.text)}
        saved[case["id"]] = row
        RAW.write_text(json.dumps([saved[k] for k in sorted(saved)], indent=1))
        print(f"[{'PASS' if g['passed'] else 'FAIL'}] Q{case['id']}: {case['question']}  tools={tools}")
        time.sleep(pause)   # stay under the free Gemini rate limit

    rows = [saved[c["id"]] for c in cases if c["id"] in saved]
    return rows, summarize(rows), len(cases)


def comparison(rows) -> dict | None:
    """Side-by-side numbers: plain AI vs RegIntel on the same questions."""
    rows = [r for r in rows if "baseline" in r]
    if not rows:
        return None
    traps = [r for r in rows if r["category"].startswith("Traps")]
    needs_source = [r for r in rows if r.get("min_citations")]

    def side(get):
        return {
            "trap": (sum(get(r)["passed"] for r in traps), len(traps)),
            "cited": (sum(get(r)["checks"].get("cited_sources", False) for r in needs_source), len(needs_source)),
            "dead_answers": (sum(get(r)["dead"] > 0 for r in rows), len(rows)),
            "dead_links": (sum(get(r)["dead"] for r in rows), sum(get(r)["links"] for r in rows)),
        }
    return {"plain": side(lambda r: r["baseline"]), "regintel": side(lambda r: r)}


def results_markdown(rows, summary, total: int | None = None) -> str:
    when = datetime.now().strftime("%B %d, %Y")
    models = sorted({r["model"] for r in rows if r["model"]})
    total = total or len(rows)
    progress = (f"{len(rows)} of {total} questions answered so far. The free Gemini plan has a daily limit, "
                "so the test continues where it stopped each time it runs. Scores below cover the answered "
                "questions only." if len(rows) < total else f"all {total} questions")
    lines = [
        f"_Last run: {when} · model: {', '.join(models) or 'n/a'} · {progress}_",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| **Overall pass rate** (every check passed) | **{pct(summary['passed'])}** |",
        f"| Picked the right source (tool routing) | {pct(summary['right_tool'])} |",
        f"| Cited at least one official source when facts were needed | {pct(summary['cited_sources'])} |",
        f"| Answers where the citation checker removed a made-up link | {pct(summary['answers_with_removed_links'])} |",
        "",
        *comparison_lines(rows),
        "By category:",
        "",
        "| Category | Passed |",
        "|---|---|",
    ]
    cats = {}
    for r in rows:
        cats.setdefault(r["category"], []).append(r["passed"])
    for c, v in cats.items():
        lines.append(f"| {c} | {sum(v)}/{len(v)} |")
    return "\n".join(lines)


def comparison_lines(rows) -> list[str]:
    c = comparison(rows)
    if not c:
        return []
    p, r = c["plain"], c["regintel"]
    return [
        "**RegIntel vs. just asking an AI** (same model, same questions; the plain version has no "
        "live search and no citation checker):",
        "",
        "| | Plain AI | RegIntel AI |",
        "|---|---|---|",
        f"| Answers containing a broken or made-up link | {pct(p['dead_answers'])} | {pct(r['dead_answers'])} |",
        f"| Links that led nowhere (404 / no such site) | {pct(p['dead_links'])} | {pct(r['dead_links'])} |",
        f"| Fact questions answered with at least one source link | {pct(p['cited'])} | {pct(r['cited'])} |",
        f"| Trap questions handled honestly (didn't invent the fake bill/rule) | {pct(p['trap'])} | {pct(r['trap'])} |",
        "",
        "_Every link in every answer was visited automatically. Links that were blocked or timed out "
        "count as neither working nor broken._",
        "",
    ]


def write_report(rows, summary, update_readme: bool, total: int | None = None):
    table = results_markdown(rows, summary, total)
    detail = ["# Evaluation results", "", table, "", "## Every question", ""]
    for r in rows:
        failed = [k for k, ok in r["checks"].items() if not ok]
        detail.append(f"### Q{r['id']} {'✅' if r['passed'] else '❌'} {r['question']}")
        detail.append(f"- Tools called: {', '.join(r['tools_called']) or 'none'}")
        if failed:
            detail.append(f"- Failed checks: {', '.join(failed)}")
        if r["removed_links"]:
            detail.append(f"- Citation checker removed {r['removed_links']} link(s)")
        if r["errors"]:
            detail.append(f"- Errors: {'; '.join(r['errors'])}")
        detail.append(f"- Links: {r['links']} ({r['dead']} broken)")
        detail.append("")
        detail.append("<details><summary>RegIntel answer</summary>\n\n" + (r["answer"] or "_No answer_") + "\n\n</details>\n")
        if "baseline" in r:
            b = r["baseline"]
            detail.append(f"- Plain AI: {'passed' if b['passed'] else 'failed'} · links: {b['links']} ({b['dead']} broken)")
            detail.append("<details><summary>Plain AI answer</summary>\n\n" + (b["answer"] or "_No answer_") + "\n\n</details>\n")
    (ROOT / "evals" / "results.md").write_text("\n".join(detail))
    if update_readme:
        readme = ROOT / "README.md"
        text = readme.read_text()
        block = f"{START}\n{table}\n\nFull answers: [evals/results.md](evals/results.md)\n{END}"
        readme.write_text(re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--pause", type=float, default=6.0, help="Seconds between questions.")
    p.add_argument("--update-readme", action="store_true")
    p.add_argument("--no-baseline", action="store_true", help="Skip the plain-AI comparison.")
    p.add_argument("--fresh", action="store_true", help="Forget saved answers and start over.")
    args = p.parse_args()
    rows, summary, total = run(args.limit, args.pause, baseline=not args.no_baseline, fresh=args.fresh)
    write_report(rows, summary, args.update_readme, total)
    print("\n" + results_markdown(rows, summary, total))


if __name__ == "__main__":
    main()
