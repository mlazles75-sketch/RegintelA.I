# 📈 RegIntel AI: SEC Regulatory Intelligence for Crypto & Fintech

[![Open the live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://regintel-ai-v1.streamlit.app/)

**Live demo:** [regintel-ai-v1.streamlit.app](https://regintel-ai-v1.streamlit.app/)

RegIntel AI is an AI research assistant for U.S. financial regulation and legislation affecting crypto and fintech. Ask it anything, and it **searches official government sources live** (SEC press releases, the Federal Register, and Congress.gov) and answers with a source link for every fact.

> Built by **Matthew Lazo**, Political Science, Villanova University

---

## Why I built it

Compliance and policy teams at crypto and fintech firms have to track two moving targets: **regulators** (SEC and CFTC proposals, final rules, enforcement) and **Congress** (market-structure and stablecoin bills). The information is spread across several government sites, long, and technical. RegIntel AI is a first-pass research tool. It finds what's relevant, explains it in plain English, and always links back to the primary source.

## What it does

| Feature | Description |
|---|---|
| 💬 **Ask the bot** | Ask anything ("What crypto bills are in Congress and where do they stand?", "Any open SEC comment periods on crypto?"). The AI decides which official sources to search, looks them up live, and cites every one. |
| 📊 **Dashboard** | Every recent SEC press release, scored and ranked for crypto/fintech relevance, filterable by action type. |
| 📄 **Regulatory reports** | Pick a release and get a structured briefing (summary, type of action, relevance, deadlines, open legal questions) written from the **full** release text. |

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
     ┌──────────────────┬──────────────────┬──────────────────┐
     ▼                  ▼                  ▼                  ▼
 SEC press         Federal Register    GovInfo bill      Congress.gov
 releases (RSS)    API: SEC & CFTC     search: bills     API: status,
 + full text       proposed & final    by keyword        sponsor, CRS
                   rules, deadlines                      summary
     └──────────────────┴─────────┬────────┴──────────────────┘
                                  ▼
               Answer with a source link for every fact
```

**Design choices**
- **Tool-calling agent, grounded answers.** The model doesn't answer from memory about current events. It calls live search tools, and every specific fact (rule, bill, date, deadline, status) must come from a tool result and be cited. General background concepts are labeled as such.
- **Precise about legal status.** It separates *proposed* from *final* rules, *introduced or passed one chamber* from *law*, and *charges* (allegations) from findings, and it flags open comment deadlines against today's date.
- **Transparent scoring.** The dashboard ranks SEC releases with explainable keyword weights and shows *why* each one ranked.
- **Reliability.** Requests time out instead of hanging, overloaded models are retried and then swapped for backups, API responses are cached, and a rule-based brief is the fallback if AI is down.
- **Respectful data use.** Requests identify the app with a contact email and stay within each source's fair-access limits.

## Tech stack

Python · Streamlit · Google Gemini API (`google-genai`, function calling) · Federal Register API · GovInfo API · Congress.gov API · BeautifulSoup · pandas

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
- The Federal Register API needs no key.

`secrets.toml` is in `.gitignore`, so real keys are never committed. On Streamlit Community Cloud, paste the same lines into **App → Settings → Secrets**.

## Limitations & next steps

- Covers SEC press releases (latest ~25), SEC & CFTC rules in the Federal Register, and bills in Congress. It doesn't cover company filings (10-K, 10-Q, 8-K), court decisions, or state law yet.
- Dashboard types and scores are keyword-based screening and should be confirmed against the source.
- **Next:** EDGAR filings search, a daily email digest of new crypto-relevant actions, and more regulators (OCC, Federal Reserve, Treasury).

---

⚠️ *For research and informational purposes only. Not legal advice.*
