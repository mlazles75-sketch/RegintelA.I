# 📈 RegIntel AI: SEC Regulatory Intelligence for Crypto & Fintech

**Live demo:** _add your Streamlit link here_

RegIntel AI tracks the latest U.S. Securities and Exchange Commission (SEC) press releases, ranks them by relevance to crypto and fintech companies, and lets you **chat with an AI assistant that answers only from the official SEC releases**, with a source link for every answer.

> Built by **Matthew Lazo**, Political Science, Villanova University

---

## Why I built it

Compliance and policy teams at crypto and fintech firms have to keep up with a constant stream of SEC activity: proposed rules, final rules, enforcement actions, and guidance. Most of it is long, technical, and only some of it matters to a given business. RegIntel AI is a first-pass filter. It surfaces what's relevant, explains it in plain English, and always links back to the primary source.

## What it does

| Feature | Description |
|---|---|
| 💬 **Ask the bot** | Chat about recent SEC activity ("What should a crypto exchange pay attention to?"). Answers are grounded in the loaded releases and cite their sources. |
| 📊 **Dashboard** | Every recent SEC press release, scored and ranked for crypto/fintech relevance, filterable by action type. |
| 📄 **Regulatory reports** | Pick a release and get a structured briefing (summary, type of action, relevance, deadlines, open legal questions) written from the **full** release text. |

## How it works

```
SEC press-release RSS feed ──► Parse & clean
                                   │
                                   ▼
                  Rule-based classifier & relevance scoring
        (proposed rule · final rule · enforcement · outreach · …)
                                   │
              ┌────────────────────┼────────────────────┐
              ▼                    ▼                    ▼
         Dashboard        Full-text scraping     Chat knowledge base
                          of each release        (top releases in full)
                                   │                    │
                                   └──────► Gemini ◄────┘
                                (retries + backup models)
```

**Design choices**
- **Grounded answers, not guesses.** The assistant may answer only from the SEC releases it was given, must cite them, and must say when something isn't in the data. It separates *proposed* rules from *final* ones and treats *charges* as allegations, not findings.
- **Transparent scoring.** Relevance scores come from explainable keyword weights, and the dashboard shows *why* each release ranked where it did.
- **Reliability.** If an AI model is overloaded, the app retries with backoff and then falls back to other models. If AI is unavailable altogether, it still produces a rule-based brief.
- **Respectful data use.** Requests identify the app with a contact email and are throttled, following the SEC's fair-access policy.

## Tech stack

Python · Streamlit · Google Gemini API (`google-genai`) · BeautifulSoup · pandas · SEC RSS feed

## Run it locally

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then add your keys
streamlit run app.py
```

Get a free Gemini API key at [Google AI Studio](https://aistudio.google.com/apikey).

## Limitations & next steps

- Covers the SEC's latest ~25 press releases. It doesn't cover company filings (10-K, 10-Q, 8-K) or older history yet.
- Action types and scores are keyword-based screening and should be confirmed against the source.
- **Next:** EDGAR filings search, a daily email digest of new crypto-relevant releases, and coverage of other regulators (CFTC, OCC, Federal Reserve).

---

⚠️ *For research and informational purposes only. Not legal advice.*
