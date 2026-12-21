<p align="center"><img src="assets/logo.svg" alt="RegIntel AI" width="360"></p>

<p align="center"><b>Regulatory &amp; deal intelligence: see it coming from a mile away.</b></p>

[![Open the live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://regintel-ai-v1.streamlit.app/)
[![Tests](https://github.com/mlazles75-sketch/RegintelA.I/actions/workflows/tests.yml/badge.svg)](https://github.com/mlazles75-sketch/RegintelA.I/actions/workflows/tests.yml)

**Live demo:** [regintel-ai-v1.streamlit.app](https://regintel-ai-v1.streamlit.app/)

RegIntel AI is an early-warning system for investment banks, deal teams and risk desks. It pulls **new rules, enforcement, deal filings and bills live from official sources** (12 federal agencies via the Federal Register, SEC press releases, SEC EDGAR and Congress), tags each one to the **desk it hits** (M&A, Activism, ECM, DCM, Banking & capital, Sanctions & trade, Crypto & fintech, Markets & enforcement, LATAM & EM), and puts every upcoming deadline on a forward **horizon**. An AI research assistant answers questions from those same sources, and a **citation checker** removes any link that didn't come from the searches.

> Built by **Matthew Lazo**, Political Science, Villanova University

---

## Why I built it

A merger can stall because the FTC changes its premerger form. A bond deal can be repriced by a new bank capital rule. A sanctions update can kill a cross-border acquisition. These signals show up first in government sites and SEC filings, and they are scattered, long and technical. RegIntel AI pulls them into one view, routes each one to the team it affects, and shows what's coming next and when.

## What it does

| Feature | Description |
|---|---|
| 🛰️ **Signal radar** | Live tiles per desk, plus a feed of every new rule, release and deal filing (S-4 mergers, tender offers, 13D activist stakes, IPO registrations, bond takedowns), each tagged to the desks it affects. |
| 🌎 **LATAM & EM desk** | Flags anything touching Latin America or emerging markets: rules and sanctions that name a country (e.g. Venezuela), and deal filings by Latin American issuers and governments (e.g. a Mexican company's bond prospectus or a Republic of Chile offering), which also keep their normal desk. Ask the assistant "What have Latin American issuers filed this week?" |
| 🕸️ **Signal graph** | An Obsidian-style network: every signal linked to its desks and agencies. Hover to trace connections, click to open the source. |
| 📅 **Horizon** | Upcoming comment deadlines and effective dates for the next six months, by desk. |
| 💬 **Research assistant** | Ask anything ("What are the FTC and DOJ doing on merger review?", "What has JPMorgan filed lately?"). The AI decides which official sources to search, looks them up live, and cites every one. |
| ✅ **Citation checker** | Every link in an answer is checked against the links the searches actually returned. Anything else is removed. |
| 📄 **Briefings** | A structured briefing on any release (what happened, which desks should care, deadlines, open questions), written from the full text. |
| 📬 **Daily email digest** | A weekday email of new releases, rules and filings, each with its official link. |

## Screenshots

_Screenshots use sample data; the live app pulls real data._

**Intro:** the logo animation on open
![Intro animation](docs/screenshots/intro.png)

**Home:** desk tiles and the live status bar
![Home](docs/screenshots/home.png)

**Signal graph and horizon:** what's connected, and what's coming
![Signal graph and horizon](docs/screenshots/radar.png)

**Research assistant:** a sourced answer with verified citations
![Research assistant](docs/screenshots/chat.png)

## How it works

```
   Federal Register (12 agencies)   SEC press   SEC EDGAR live feed   Congress.gov
   SEC · CFTC · Fed · OCC · FDIC    releases    + full-text search    + GovInfo
   Treasury · FTC · DOJ · CFPB
   OFAC · BIS · USTR
          └──────────────┬──────────────┴──────────────┬──────────────┘
                         ▼                              ▼
            Signal engine (signals.py)        AI research assistant (agent.py)
            tag each item to desks,           Gemini picks which sources to
            pull dates for the horizon        search, answers with links
                         ▼                              ▼
       Radar · graph · horizon · feed     Citation checker: keep only links
                                          the searches returned
```

**Design choices**
- **Desk routing is explainable.** Each signal is tagged by its filing form (an S-4 means M&A, a 424B5 means DCM) or by keywords and the issuing agency, so you can always see why something was routed where it was.
- **Grounded answers.** The model doesn't answer from memory about current events. It calls live search tools, and every specific fact must come from a tool result and be cited.
- **Citations are verified in code.** Models sometimes invent plausible-looking URLs. The app collects every URL the tools returned and strips any link that isn't one of them.
- **Measured, not assumed.** A 25-question test set (below) checks source selection, citations, and whether the bot admits when something doesn't exist.
- **Precise about legal status.** It separates *proposed* from *final* rules, bills from law, and charges from findings.
- **Reliability.** Requests time out instead of hanging, overloaded models are retried and swapped for backups, and data is cached.
- **Respectful data use.** Requests identify the app with a real contact email, as the SEC's fair-access policy requires.

## Evaluation

25 questions across six categories: SEC press releases, Federal Register rules, Congress, EDGAR filings, general concepts, and **trap questions** about things that don't exist (e.g. a made-up bill), where the right answer is "I couldn't find that." Each answer is graded automatically on:
- **Right source:** did it call the right search tool?
- **Cited:** does a fact-based answer include at least one verified official link?
- **Content checks:** e.g. says *proposed* vs *final*, says a House-only bill is *not* law, admits a fake bill doesn't exist.

**Comparison with plain AI.** The same 25 questions also go to the same model with no live search and no citation checker. Every link in both sets of answers is then visited automatically, to count how many are broken or made up.

The questions are in [`evals/questions.json`](evals/questions.json) and the grader in [`evals/grading.py`](evals/grading.py). Data is live, so results can change from run to run.

<!-- EVAL_RESULTS_START -->
_In progress. The first run hit the free Gemini plan's daily limit partway through, so it is being re-run. Results appear here automatically._
<!-- EVAL_RESULTS_END -->

## Project structure

```
app.py                      Streamlit user interface only
digest.py                   Runs the daily email digest
assets/                     Logo (SVG)
regintel/
  config.py                 Settings and secrets
  http.py                   Shared web helpers
  scoring.py                Keyword labels and relevance scores
  latam.py                  Spots Latin American and emerging-market signals and issuers
  signals.py                Signal engine: desk routing and the horizon
  graph.py                  Signal graph (force layout + interactive SVG)
  charts.py                 Horizon and desk-activity charts
  ui.py                     Design: intro, top bar, tiles, feed
  sources/
    sec_press.py            SEC press releases (RSS)
    federal_register.py     Rules from 12 agencies
    congress.py             Bills: search and status
    edgar.py                EDGAR full-text search
    edgar_live.py           Live deal filings and company filing history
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

Python · Streamlit · Google Gemini API (`google-genai`, function calling) · Federal Register API · SEC EDGAR (live feed, submissions API, full-text search) · Congress.gov API · GovInfo API · NumPy (graph layout) · Altair · pandas · pytest · GitHub Actions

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
- The Federal Register and EDGAR need no key.

`secrets.toml` is in `.gitignore`, so real keys are never committed. On Streamlit Community Cloud, paste the same lines into **App → Settings → Secrets**.

**Tests:** `pip install -r requirements-dev.txt` then `pytest`. Tests use saved sample data, so they don't need keys or internet.

**Digest preview:** `python digest.py --dry-run` prints today's digest without emailing it.

## Limitations & next steps

- Desk routing uses filing forms, keywords and agencies. It is a screening tool, and each signal should be confirmed against its source.
- The citation checker verifies that a link is real and came from the search, not that the sentence next to it is fully accurate.
- Doesn't cover court decisions, state law or non-U.S. regulators yet. The LATAM & EM desk reads U.S. sources only (it spots Latin American issuers filing with the SEC, not filings with local regulators such as Mexico's CNBV or Brazil's CVM).
- **Next:** price reaction to signals (event studies), alerts per desk, and checking each claim against its cited text.

---

⚠️ *For research and informational purposes only. Not legal or investment advice.*
