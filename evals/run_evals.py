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
from regintel.prompts import build_knowledge, chat_system_prompt
from regintel.sources.sec_press import load_announcements

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- EVAL_RESULTS_START -->", "<!-- EVAL_RESULTS_END -->"


def pct(pair):
    n, d = pair
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "n/a"


def run(limit: int | None, pause: float) -> tuple[list[dict], dict]:
    cases = json.loads((ROOT / "evals" / "questions.json").read_text())[:limit]
    try:
        announcements, _ = load_announcements()
    except Exception:
        announcements = []
    system = chat_system_prompt(build_knowledge(announcements))
    trusted = {a["link"] for a in announcements}

    rows = []
    for case in cases:
        result = ask_gemini(case["question"], system_instruction=system, use_tools=True, trusted_urls=trusted)
        tools = [name for name, _ in result.tool_calls]
        g = grade(case, result.text, tools, result.removed_links)
        rows.append({**case, **g, "tools_called": tools, "model": result.model,
                     "errors": result.errors, "answer": result.text or ""})
        print(f"[{'PASS' if g['passed'] else 'FAIL'}] Q{case['id']}: {case['question']}  tools={tools}")
        time.sleep(pause)   # stay under the free Gemini rate limit
    return rows, summarize(rows)


def results_markdown(rows, summary) -> str:
    when = datetime.now().strftime("%B %d, %Y")
    models = sorted({r["model"] for r in rows if r["model"]})
    lines = [
        f"_Last run: {when} · model: {', '.join(models) or 'n/a'} · {len(rows)} questions_",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| **Overall pass rate** (every check passed) | **{pct(summary['passed'])}** |",
        f"| Picked the right source (tool routing) | {pct(summary['right_tool'])} |",
        f"| Cited at least one official source when facts were needed | {pct(summary['cited_sources'])} |",
        f"| Answers where the citation checker removed a made-up link | {pct(summary['answers_with_removed_links'])} |",
        "",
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


def write_report(rows, summary, update_readme: bool):
    table = results_markdown(rows, summary)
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
        detail.append("")
        detail.append("<details><summary>Answer</summary>\n\n" + (r["answer"] or "_No answer_") + "\n\n</details>\n")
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
    args = p.parse_args()
    rows, summary = run(args.limit, args.pause)
    write_report(rows, summary, args.update_readme)
    print("\n" + results_markdown(rows, summary))


if __name__ == "__main__":
    main()
