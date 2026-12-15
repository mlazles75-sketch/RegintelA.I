# 📈 RegIntel AI: SEC Regulatory Intelligence for Crypto & Fintech

[![Open the live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://regintel-ai-v1.streamlit.app/)
[![Tests](https://github.com/mlazles75-sketch/RegintelA.I/actions/workflows/tests.yml/badge.svg)](https://github.com/mlazles75-sketch/RegintelA.I/actions/workflows/tests.yml)

**Live demo:** [regintel-ai-v1.streamlit.app](https://regintel-ai-v1.streamlit.app/)

RegIntel AI is an AI research assistant for U.S. financial regulation and legislation affecting crypto and fintech. Ask it anything, and it **searches official government sources live** (SEC press releases, the Federal Register, Congress.gov and SEC EDGAR company filings) and answers with a source link for every fact. A **citation checker** removes any link that didn't come from those searches.

> Built by **Matthew Lazo**, Political Science, Villanova University

---

## Why I built it

Compliance and policy teams at crypto and fintech firms have to track two moving targets: **regulators** (SEC and CFTC proposals, final rules, enforcement) and **Congress** (market-structure and stablecoin bills). The information is spread across several government sites, long, and technical. RegIntel AI is a first-pass research tool. It finds what's relevant, explains it in plain English, and always links back to the primary source.

## What it does

| Feature | Description |
|---|---|
| 💬 **Ask the bot** | Ask anything ("What crypto bills are in Congress and where do they stand?", "Which companies mention stablecoins in their 10-Ks?"). The AI decides which official sources to search, looks them up live, and cites every one. |
| ✅ **Citation checker** | Every link in an answer is checked against the links the searches actually returned. Anything else is removed, and the reader is told. |
| 🏢 **Company filings** | Full-text search of SEC EDGAR (10-K, 10-Q, 8-K, S-1…) for what companies themselves disclose. |
| 📊 **Release monitor** | Charts of what the SEC is doing and how much of it touches crypto, plus every recent SEC press release scored and ranked for crypto/fintech relevance. |
| 📄 **Regulatory reports** | Pick a release and get a structured briefing (summary, type of action, relevance, deadlines, open legal questions) written from the **full** release text. |
| 📬 **Daily email digest** | Every weekday morning, an email listing new crypto-relevant SEC releases, SEC/CFTC rules and company 8-Ks, each with its official link. |

## Screenshots

**Ask the bot:** a live answer with a source link for every fact
![Chat answer with cited sources](docs/screenshots/chat.png)

**Dashboard:** SEC releases ranked by crypto/fintech relevance, with the reason each one ranked
![Relevance dashboard](docs/screenshots/dashboard.png)

**Regulatory report:** a structured briefing written from the full SEC release
![Regulatory report](docs/screenshots/report.png)

## How it works

```
                                Your question
                                      │
                                      ▼
                        Gemini (with function calling)
                   decides which official sources to search
   ┌───────────────┬───────────────┬───────────────┬───────────────┐
   ▼               ▼               ▼               ▼               ▼
 SEC press     Federal          GovInfo bill    Congress.gov    SEC EDGAR
 releases      Register API:    search          API: status,    full-text
 (RSS) + full  SEC & CFTC       by keyword      sponsor, CRS    search of
 text          rules, deadlines                 summary         filings
   └───────────────┴───────────────┴───────┬───────┴───────────────┘
                                           ▼
                                Draft answer with links
                                           ▼
                Citation checker: keep only links the tools returned
                                           ▼
                                      Final answer
```

**Design choices**
- **Tool-calling agent, grounded answers.** The model doesn't answer from memory about current events. It calls live search tools, and every specific fact (rule, bill, filing, date, deadline, status) must come from a tool result and be cited. General background concepts are labeled as such.
- **Citations are verified in code, not just requested in the prompt.** Models sometimes invent plausible-looking URLs. After the model answers, the app collects every URL the tools returned and strips any link that isn't one of them.
- **Measured, not assumed.** A 25-question test set (below) checks source selection, citations, and whether the bot admits when something doesn't exist.
- **Precise about legal status.** It separates *proposed* from *final* rules, *introduced or passed one chamber* from *law*, and *charges* (allegations) from findings, and it flags open comment deadlines against today's date.
- **Transparent scoring.** The dashboard ranks SEC releases with explainable keyword weights and shows *why* each one ranked.
- **Reliability.** Requests time out instead of hanging, overloaded models are retried and then swapped for backups, API responses are cached, and a rule-based brief is the fallback if AI is down.
- **Respectful data use.** Requests identify the app with a real contact email, as the SEC's fair-access policy requires, and stay within each source's limits.

## Evaluation

25 questions across six categories: SEC press releases, Federal Register rules, Congress, EDGAR filings, general concepts, and **trap questions** about things that don't exist (e.g. a made-up bill), where the right answer is "I couldn't find that." Each answer is graded automatically on:
- **Right source:** did it call the right search tool?
- **Cited:** does a fact-based answer include at least one verified official link?
- **Content checks:** e.g. says *proposed* vs *final*, says a House-only bill is *not* law, admits a fake bill doesn't exist.

**Comparison with plain AI.** The same 25 questions also go to the same model with no live search and no citation checker. Every link in both sets of answers is then visited automatically, to count how many are broken or made up.

The questions are in [`evals/questions.json`](evals/questions.json) and the grader in [`evals/grading.py`](evals/grading.py). Data is live, so results can change from run to run.

<!-- EVAL_RESULTS_START -->
_Last run: December 15, 2026 · model: gemini-3.5-flash, gemini-3.8-flash · 25 questions_

| Metric | Result |
|---|---|
| **Overall pass rate** (every check passed) | **8/25 (32%)** |
| Picked the right source (tool routing) | 8/22 (36%) |
| Cited at least one official source when facts were needed | 9/20 (45%) |
| Answers where the citation checker removed a made-up link | 0/25 (0%) |

**RegIntel vs. just asking an AI** (same model, same questions; the plain version has no live search and no citation checker):

| | Plain AI | RegIntel AI |
|---|---|---|
| Answers containing a broken or made-up link | 3/25 (12%) | 0/25 (0%) |
| Links that led nowhere (404 / no such site) | 8/41 (20%) | 0/35 (0%) |
| Fact questions answered with at least one source link | 10/20 (50%) | 9/20 (45%) |
| Trap questions handled honestly (didn't invent the fake bill/rule) | 0/3 (0%) | 0/3 (0%) |

_Every link in every answer was visited automatically. Links that were blocked or timed out count as neither working nor broken._

By category:

| Category | Passed |
|---|---|
| SEC press releases | 4/5 |
| Federal Register rules | 4/6 |
| Congress | 0/5 |
| EDGAR filings | 0/4 |
| Concepts | 0/2 |
| Traps (should not make things up) | 0/3 |

Full answers: [evals/results.md](evals/results.md)
<!-- EVAL_RESULTS_END -->

## Project structure

```
app.py                      Streamlit user interface only
digest.py                   Runs the daily email digest
regintel/
  config.py                 Settings and secrets
  http.py                   Shared web helpers (JSON APIs, page text)
  scoring.py                Keyword labels and relevance scores
  sources/
    sec_press.py            SEC press releases (RSS)
    federal_register.py     SEC & CFTC rules
    congress.py             Bills: search and status
    edgar.py                EDGAR company filings
  tools.py                  The list of tools the AI may call
  agent.py                  Gemini: tool calling, retries, backup models
  citations.py              The citation checker
  prompts.py                Instructions given to the AI
  digest.py                 Builds and emails the digest
evals/                      25-question test set, grader, and runner
tests/                      Automated tests (run on every push)
.github/workflows/          Tests, daily digest, evaluation
```

## Tech stack

Python · Streamlit · Google Gemini API (`google-genai`, function calling) · Federal Register API · GovInfo API · Congress.gov API · SEC EDGAR full-text search · BeautifulSoup · pandas · pytest · GitHub Actions

## Run it locally

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then add your keys
streamlit run app.py
```

Settings (the keys are free). The template [`.streamlit/secrets.toml.example`](.streamlit/secrets.toml.example) lists them all:
- `GEMINI_API_KEY`: [Google AI Studio](https://aistudio.google.com/apikey)
- `DATA_GOV_API_KEY`: [api.data.gov](https://api.data.gov/signup/), used for bill search and status (falls back to the low-limit `DEMO_KEY` if omitted)
- `SEC_CONTACT_EMAIL`: a real email address. The SEC's [fair-access policy](https://www.sec.gov/os/accessing-edgar-data) requires automated tools to identify themselves.
- The Federal Register and EDGAR search need no key.

`secrets.toml` is in `.gitignore`, so real keys are never committed. On Streamlit Community Cloud, paste the same lines into **App → Settings → Secrets**.

**Tests:** `pip install -r requirements-dev.txt` then `pytest`. Tests use saved sample data, so they don't need keys or internet.

**Digest preview:** `python digest.py --dry-run` prints today's digest without emailing it.

## Limitations & next steps

- Covers SEC press releases (latest ~25), SEC & CFTC rules in the Federal Register, bills in Congress, and EDGAR filings. It doesn't cover court decisions or state law yet.
- Dashboard types and scores are keyword-based screening and should be confirmed against the source.
- The citation checker verifies that a link is real and came from the search, not that the sentence next to it is fully accurate.
- **Next:** more regulators (OCC, Federal Reserve, Treasury), and checking each claim against the text of its cited source.

---

⚠️ *For research and informational purposes only. Not legal advice.*
