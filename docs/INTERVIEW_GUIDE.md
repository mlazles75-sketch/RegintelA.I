# RegIntel AI: Interview Guide

Plain-English explanations of every part of the project, plus likely questions with good answers.

---

## The 30-second pitch

> "RegIntel AI is an early-warning system for banks and deal teams. It pulls new rules from 12 federal agencies, SEC deal filings like merger registrations and activist stakes, and bills in Congress, all live from official sources. Then it routes each one to the desk it affects, like M&A, DCM or sanctions, and puts every upcoming deadline on a timeline. There's also an AI research assistant that answers questions from those same sources, and a citation checker that deletes any link the searches didn't actually return. I measure it with a 25-question test set, including trick questions about things that don't exist."

---

## 1. Secrets and the SEC contact email

**What it is:** API keys (passwords that let the app use Gemini and the government APIs) live in a private settings file, never in the public code. Every request to the SEC carries a real contact email, because the SEC's fair-access rules require it.

**Q: Why not put the API key directly in the code?**
> The repo is public. Anyone could copy the key and run up charges on it. Even if I deleted it later, it would stay in the Git history. So keys go in `secrets.toml`, which `.gitignore` keeps out of GitHub. The repo includes a template with fake values so others know what to fill in.

**Q: Why does your app send an email address to the SEC?**
> The SEC requires automated tools to identify themselves in the "User-Agent" header and to stay under about 10 requests per second. It's the data-use agreement for the source. Finance firms care a lot about following data-licensing rules.

---

## 2. The citation checker (`regintel/citations.py`)

**What it is:** After the AI writes its answer, the code collects every URL the search tools actually returned. Then it scans the answer for links. A link on that list stays. A link that isn't gets removed, and a note tells the reader how many were removed.

**Q: Why not just tell the AI "don't make up links" in the prompt?**
> I do, but a prompt is a request, not a guarantee. Models still produce plausible-looking URLs sometimes. The checker enforces the rule in code, so a fake link can never reach the user. It's the same idea as a four-eyes control in finance: you don't rely on one party behaving.

**Q: What are its limits?**
> It proves a link is real and came from the search. It doesn't prove the sentence next to the link accurately describes the source. The next step would be checking each claim against the source's text.

**Q: How do you match links that are written slightly differently?**
> I "normalize" them first: ignore `http` vs `https`, `www.`, a trailing slash, and `#anchors`. Otherwise a real link could get removed over a cosmetic difference.

---

## 3. The 25-question evaluation (`evals/`)

**What it is:** A fixed list of 25 questions in six categories. A script asks the real AI each one and grades it automatically: Did it use the right source? Did it cite a link? Did it say "proposed" vs "final"? On trap questions (a fake bill, a rule that doesn't exist), did it admit it couldn't find anything?

**Q: How do you know your chatbot is accurate?**
> I measure it. The scores in the README come from a 25-question test set. It checks source selection, citations, and honesty on trick questions. When I change the prompt, I rerun it to see whether things got better or worse, instead of guessing.

**Q: Why include questions about things that don't exist?**
> The most dangerous failure for a compliance tool is confidently inventing a rule or bill. Trap questions test whether it says "I couldn't find that" instead of making something up.

**Q: Why don't you grade the exact answer text?**
> The data is live: new releases and bills appear every day, so a "correct answer" written today would be wrong next month. I grade behavior that should always hold: the right source, real citations, correct legal-status language.

---

## 4. EDGAR company filings (`regintel/sources/edgar.py`)

**What it is:** EDGAR is the SEC's database of every filing companies make: annual reports (10-K), quarterly reports (10-Q), major-event reports (8-K), IPO filings (S-1). Full-text search finds filings containing certain words, e.g. which companies mention "stablecoin."

**Q: Why add company filings?**
> Regulation tells you what the rules are. Filings tell you how companies are actually affected: what they disclose about crypto holdings, custody risk, or stablecoin plans. An analyst needs both views.

**Q: What's the difference between a 10-K and an 8-K?**
> A 10-K is the audited annual report: business, risks, financials. An 8-K is filed within four business days of a major event, like an acquisition, an executive leaving, or a material agreement. For the daily digest I watch 8-Ks because they're the timely ones.

**Q: A filing mentions "bitcoin." Does that mean the company holds bitcoin?**
> No. It's a word match. The company might list bitcoin as a risk factor or a competitor. That's why the tool says matches mean the words appear, and the AI should read and cite the filing before claiming more.

---

## 5. The daily email digest (`regintel/digest.py`)

**What it is:** Every weekday morning, GitHub runs a script on its own computers (GitHub Actions). The script checks what's new since yesterday: crypto-relevant SEC press releases, SEC/CFTC rules in the Federal Register, and company 8-Ks mentioning digital assets. Then it emails you the list with links.

**Q: Why doesn't the digest use AI?**
> On purpose. A morning alert should be fast, cheap, and impossible to hallucinate. Every line comes straight from an official source with its link. AI is for answering questions, where it adds value.

**Q: Where does it run?**
> On GitHub Actions, a free scheduler built into GitHub. It runs on a "cron" schedule (weekdays at 7:17 am Eastern). Email passwords are stored as encrypted GitHub secrets, not in the code.

**Q: What happens if a government site is down?**
> The digest says "Couldn't check this source" for that section instead of saying "Nothing new." A silent failure would be misleading: you'd think nothing happened.

---

## 6. Splitting app.py into modules and adding tests

**What it is:** `app.py` used to be one 785-line file. Now it's just the screen layout. The logic is in the `regintel/` folder, one file per job (each data source, the AI agent, the citation checker). The `tests/` folder holds 28 automated tests that run on every change.

**Q: Why split the file?**
> Three reasons. You can find things: Congress logic is in `congress.py`. You can reuse things: the digest and the evaluation use the same data code as the app without loading the website. And you can test things: small pieces with clear inputs and outputs are easy to check.

**Q: What do your tests check, and how do they work without internet?**
> They check the logic I control: relevance scoring, the citation checker removing fake links, grouping bill versions, building EDGAR links, digest filtering, and the eval grader. They use saved sample data instead of calling live APIs, so they're fast and don't break when a government site is slow. GitHub runs them automatically on every push. The green "Tests" badge in the README shows they pass.

**Q: What would you improve next?**
> More regulators (OCC, Federal Reserve, Treasury). Checking each claim against the text of its cited source, not just the link. And running the evaluation automatically every week to catch regressions.

---

## Key terms

| Term | Plain meaning |
|---|---|
| API | A way for one program to ask another for data (here: government databases) |
| Function / tool calling | The AI decides which search to run; my code runs it and hands back the results |
| Hallucination | The AI stating something false with confidence, like a made-up link |
| Proposed vs. final rule | A proposal is open for public comment and isn't binding; a final rule is |
| Comment period | The window when the public can send feedback on a proposed rule |
| Cron | A schedule format for "run this every weekday at 7:17" |
| Unit test | A small automatic check that one piece of code gives the expected output |

---

## 7. The design (`regintel/ui.py`, `.streamlit/config.toml`)

**What it is:** The app is laid out like a research report, not a chat window. Each answer shows the question as a heading, a line saying how many official searches ran and how many verified sources were cited, the answer in a framed panel, color-coded source cards (SEC, Federal Register, Congress, EDGAR), and a "search trail" listing every search the AI ran.

**Q: Why not just use a normal chat layout?**
> My users are analysts and compliance teams. They care less about the conversation and more about where every claim came from. So the sources and the audit trail are the most visible things on the page. It also makes clear this isn't a general chatbot: it only answers from official records.

**Q: What's the "search trail" for?**
> Auditability. A reviewer can see exactly which databases were searched and with what keywords. That's how you'd check the work of a junior analyst too.

---

## 8. Plain AI vs. RegIntel (`evals/run_evals.py`, `regintel/linkcheck.py`)

**What it is:** The test asks the same 25 questions twice: once to RegIntel, and once to the same AI with no searches and no link checking ("plain AI"). A script then visits every link in every answer to see whether it works. The README shows both side by side.

**Q: How do you know your tool is better than just using ChatGPT?**
> I measured it. Same model, same questions, one version with live search and the citation checker, one without. Then I automatically visited every link. The table in my README shows how often each version produced links that led nowhere, and how each handled trap questions about bills that don't exist. (Quote your real numbers here once the test has run.)

**Q: Why use the same model for both?**
> So the only difference is my design (live search plus the citation checker). If I compared against a different AI company's model, you couldn't tell whether the difference came from my work or from the model.

**Q: What if a government site blocks the link checker?**
> Then I count that link as "unknown," not as broken. Only a 404 page or a website that doesn't exist counts as broken. Otherwise I'd be overstating the problem with plain AI.

---

## 9. The charts and the intro

**What it is:** The Release monitor tab has two charts. One counts recent SEC releases by type (enforcement, proposed rules and so on). The other shows releases per week, shaded by how directly they touch crypto. The site opens with an intro banner explaining the three steps: ask, search official records, verify every link.

**Q: Why are the weekly bars shades of one blue instead of different colors?**
> Because Direct, Indirect and Background are an order, not separate categories. Darker means more directly about crypto, so you read the order from the color. I also checked the shades with a color-accessibility tool, so they stay distinguishable for colorblind readers.

_Note: sections 7 and 9 describe the earlier light design. Section 10 describes the current version._

---

## 10. The "think bigger" upgrade: signal radar for Wall Street

**What it is:** The app went from a crypto research bot to a tool a bank could use.
- **Logo and intro.** A radar-scope logo that I designed as an SVG (a vector image, so it stays crisp at any size). When the app opens, the logo animates in, the radar sweeps, and a blip lights up, then it fades into the app.
- **More sources.** Rules now come from 12 agencies, not just the SEC and CFTC: the Fed, OCC, FDIC, Treasury, FTC, DOJ Antitrust, CFPB, OFAC (sanctions), BIS (export controls) and USTR (trade). EDGAR's live feed adds deal filings as they are filed.
- **Desks.** Every signal is routed to the teams it affects: M&A, Activism, ECM, DCM, Banking & capital, Sanctions & trade, Crypto & fintech, Markets & enforcement.
- **Signal graph.** An Obsidian-style network. Big dots are desks, outlined dots are agencies, small dots are individual signals. Hovering shows what's connected.
- **Horizon.** A timeline of upcoming comment deadlines and effective dates, so a team sees what's coming before it hits.
- **New AI tools.** The assistant can now pull recent deal filings by type and look up any company's recent filings by ticker.

**Key filing forms (know these):**
| Form | What it means | Desk |
|---|---|---|
| S-4 | Registering shares for a merger | M&A |
| DEFM14A / PREM14A | Merger proxy: shareholders vote on a deal | M&A |
| SC TO-T | Someone launched a tender offer for a company | M&A |
| SC 14D9 | The target's response to a tender offer | M&A |
| SC 13D | Investor owns 5%+ and may push for change | Activism |
| S-1 / F-1 | IPO registration (U.S. / foreign company) | ECM |
| 424B5 | Prospectus for a shelf offering, often bonds | DCM |

**Q: How does it decide which desk a signal belongs to?**
> Three layers, all explainable. Filings are routed by form type, because an S-4 is always merger-related. Rules are routed by keywords in the title, like "capital" or "sanctions". If nothing matches, the agency decides: an OFAC rule goes to Sanctions & trade. I chose rules over an AI classifier so that every routing decision can be explained and tested.

**Q: Why would a bank care about a regulatory feed?**
> Regulation moves deals. The FTC changing its merger filing form adds weeks to every deal timeline. A new bank capital rule changes how much banks can lend or how they issue debt. A new sanctions rule can block a cross-border acquisition. Coverage bankers want to call clients about these before competitors do, and risk teams want to see deadlines before they hit.

**Q: How does the graph work?**
> It's a force-directed layout, the same idea Obsidian uses. Every connection acts like a spring and every dot pushes the others away. I run that simulation a few hundred times with NumPy until it settles, so related signals cluster around their desks. The result is drawn as an SVG with a bit of JavaScript for hovering.

**Q: What's the difference between a comment deadline and an effective date?**
> When an agency proposes a rule, the public has a window to comment, and that's when firms can still shape it. The effective date is when a final rule starts to apply, so firms must comply by then. The horizon shows both, so a team sees where it can still influence a rule and where it just has to be ready.
