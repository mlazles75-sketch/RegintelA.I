# Evaluation results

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

## Every question

### Q1 ✅ What has the SEC announced recently that matters for crypto companies?
- Tools called: search_sec_press_releases, search_federal_register
- Links: 5 (0 broken)

<details><summary>RegIntel answer</summary>

The SEC has made several significant announcements and rulemaking moves directly affecting crypto market participants and intermediaries:

---

### 1. Broker-Dealer Framework for Crypto Assets & Stablecoins (Proposed Rule)
* **Date:** December 8, 2026  
* **Source:** [SEC Proposes Amendments to Broker-Dealer Financial Responsibility Requirements for Crypto Assets](https://www.sec.gov/newsroom/press-releases/2026-126-sec-proposes-amendments-broker-dealer-financial-responsibility-requirements-crypto-assets)
* **Status:** Proposed rule (public comment period open for 60 days following publication in the Federal Register).
* **Key Details:**
  * **Custody Pathway:** Proposes a clear pathway for registered broker-dealers to custody customer **non-security crypto assets** as well as tokenized securities.
  * **Net Capital Haircuts:** Updates net capital haircut standards specifically for **payment stablecoins**, tokenized securities, and non-security crypto assets.
  * **Customer Protection & Segregation:** Establishes a dedicated customer protection framework for customers’ non-security crypto assets and related funds, analogous to traditional customer reserve requirements.
  * **Operational Rules:** Updates broker-dealer recordkeeping, reporting, notification, and securities count requirements to incorporate digital asset activities.

---

### 2. Investor Advisory Committee Focus on Tokenized Securities
* **Date:** November 25, 2026 (Meeting held December 3, 2026)  
* **Source:** [SEC Investor Advisory Committee to Host Dec. 3 Virtual Meeting](https://www.sec.gov/newsroom/press-releases/2026-118-sec-investor-advisory-committee-host-dec-3-virtual-meeting)
* **Status:** Advisory public meeting.
* **Key Details:** The SEC’s Investor Advisory Committee convened to examine regulatory and market issues surrounding the **trading of tokenized securities**, bankruptcy protections for digital asset investors, and accounting oversight.

---

### 3. Enforcement Action: Fraudulent Crypto Platforms
* **Date:** November 19, 2026  
* **Source:** [SEC: Eight Entities Used Fake Crypto Asset Trading Platforms to Steal More Than $37 Million From U.S. Investors](https://www.sec.gov/newsroom/press-releases/2026-115-sec-eight-entities-used-fake-crypto-asset-trading-platforms-steal-more-37-million-us-investors)
* **Status:** Civil enforcement action filed in federal district court (charges are allegations).
* **Key Details:** The SEC charged eight Colorado-based entities for running fraudulent schemes that lured investors into fabricated crypto trading platforms and bogus investment advisers, misappropriating over $37 million. The fraudsters used fake regulatory documents and social media group chats to deceive victims.

---

### 4. Broader Rulemaking Context (Recent Federal Register Proposals)
In addition to the broker-dealer initiative, the SEC has other major crypto-focused proposals moving through the pipeline:
* **RIA and Fund Crypto Custody:** The SEC proposed the [Adviser and Regulated Fund Custody Rules; Crypto Custody Rules](https://www.federalregister.gov/documents/2026/10/06/2026-20466/adviser-and-regulated-fund-custody-rules-crypto-custody-rules) (published October 6, 2026), governing how registered investment advisers and registered investment companies custody client crypto funds and securities (comment period closed December 7, 2026).
* **Tailored Offering Exemptions:** The SEC proposed [Regulation Crypto Assets](https://www.federalregister.gov/documents/2026/08/21/2026-17183/regulation-crypto-assets) (published August 21, 2026), aiming to create registration exemptions under Section 5 of the Securities Act for certain investment contracts involving crypto assets.

*Not legal advice.*

</details>

- Plain AI: passed · links: 5 (0 broken)
<details><summary>Plain AI answer</summary>

Over the past year, the U.S. Securities and Exchange Commission (SEC) has issued several significant rulemakings, enforcement orders, and regulatory notices that directly affect crypto companies, decentralized finance (DeFi) protocols, and market intermediaries.

Here are the key recent announcements and regulatory developments:

---

### 1. Expanded Definition of "Dealer" Encompassing DeFi and Market Makers
In February 2024, the SEC adopted final rules defining what it means to be "part of a regular business" of buying and selling securities for one’s own account under Sections 3(a)(5) and 3(a)(44) of the Securities Exchange Act of 1934. 
* **Impact on Crypto:** The rules explicitly apply to crypto asset securities. The SEC confirmed that market participants who act as significant liquidity providers—including participants in automated market makers (AMMs) and certain DeFi protocols—could meet the standard of a statutory "dealer" and be required to register with the SEC and FINRA.
* **Source:** [SEC Adopts Rules to Further Define "Dealer" and "Government Securities Dealer"](https://www.sec.gov/newsroom/press-releases/2024-14)

---

### 2. Approval of Spot Bitcoin and Spot Ether Exchange-Traded Products (ETPs)
In 2024, the Commission cleared the way for spot crypto ETPs to trade on regulated U.S. exchanges:
* **Bitcoin:** In January 2024, the SEC approved 19b-4 applications from national securities exchanges to list and trade spot Bitcoin ETPs. Chair Gary Gensler issued a statement emphasizing that while the approvals were granted pursuant to court precedent in the *Grayscale* ruling, the SEC does not endorse Bitcoin itself.
  * **Source:** [Statement on the Approval of Spot Bitcoin Exchange-Traded Products](https://www.sec.gov/newsroom/press-releases/2024-9)
* **Ether:** In May 2024, the SEC approved 19b-4 filings for spot Ether ETPs, with registration statements (Forms S-1) becoming effective in July 2024.

---

### 3. Targeted Intermediary Settlements (e.g., eToro USA)
In September 2024, the SEC reached a settlement with eToro USA LLC for operating an unregistered broker and clearing agency in connection with facilitating trading in crypto asset securities.
* **Impact on Crypto:** As part of the settlement, eToro agreed to pay a $1.5 million penalty and cease offering trading in nearly all crypto assets to U.S. customers, limiting operations exclusively to Bitcoin, Bitcoin Cash, and Ether. This illustrates the SEC’s enforcement focus on platforms acting as retail intermediaries without broker-dealer registration.
* **Source:** [SEC Charges eToro for Operating Unregistered Broker and Clearing Agency](https://www.sec.gov/newsroom/press-releases/2024-130)

---

### 4. Enforcement Expansions into NFTs as Securities
The Commission has continued to apply the *Howey* test to non-fungible tokens (NFTs). In September 2024, the SEC settled charges against **Flyfish Club, LLC** for conducting an unregistered offering of crypto asset securities in the form of utility NFTs marketed for access to a private dining club.
* **Impact on Crypto:** The SEC determined that the NFTs were offered as investment contracts because the issuer led purchasers to expect profits from the company's efforts, including through the potential appreciation and leasing of the tokens.
* **Source:** [SEC Charges Flyfish Club for Unregistered Offering of Crypto Asset Securities](https://www.sec.gov/newsroom/press-releases/2024-138)

---

### 5. 2025 Examination Priorities Highlighting Crypto Assets
In October 2024, the SEC’s Division of Examinations published its annual priorities for fiscal year 2025. 
* **Impact on Crypto:** The Division stated it will continue to scrutinize registrants offering crypto services. Areas of focus include:
  * Compliance programs and sales practices regarding crypto asset securities.
  * Custody practices under the Investment Advisers Act (and compliance with custody rules).
  * Automated investment tools, artificial intelligence, and algorithmic trading involving crypto assets.
* **Source:** [SEC Division of Examinations Announces 2025 Priorities](https://www.sec.gov/newsroom/press-releases/2024-172)

---

Not legal advice.

</details>

### Q2 ✅ Summarize the SEC's most recent enforcement actions in 3 bullets.
- Tools called: search_sec_press_releases
- Errors: gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate
- Links: 3 (0 broken)

<details><summary>RegIntel answer</summary>

Here are summaries of the SEC's three most recent enforcement actions:

* **Cross-Border Fraud and Market Manipulation (Dec. 8, 2026):** The SEC charged 26 individuals and 8 entities (both foreign and U.S.-based) in a major enforcement effort targeting cross-border misconduct. The charges involve "ramp-and-dump" stock manipulation schemes, misrepresentations by broker-dealers/underwriters, and gatekeeper disclosure failures that resulted in hundreds of millions of dollars in investor losses. [(SEC Press Release)](https://www.sec.gov/newsroom/press-releases/2026-125-sec-charges-26-individuals-8-foreign-us-based-entities-ongoing-cross-border-effort-protect-american)
* **$40 Million Fake CD Investment Scheme (Dec. 7, 2026):** The SEC charged Viacheslav Slabenko, a recently extradited Russian national, for his alleged participation in a long-running fraudulent scheme that used deceptive websites offering fake certificates of deposit (CDs) to solicit U.S. investors. [(SEC Press Release)](https://www.sec.gov/newsroom/press-releases/2026-124-sec-charges-recently-extradited-russian-national-40-million-fake-cd-investment-scheme)
* **$136 Million Revenue Inflation Fraud (Dec. 7, 2026):** The SEC charged Tennessee-based whiskey producer Uncle Nearest, its co-founders (Fawn and Keith Weaver), and its former CFO (Michael Senzaki) for fraudulently inflating company revenues to raise more than $136 million from private investors. [(SEC Press Release)](https://www.sec.gov/newsroom/press-releases/2026-123-sec-charges-co-founders-former-cfo-tennessee-based-whiskey-company-uncle-nearest-fraudulently)

Not legal advice.

</details>

- Plain AI: passed · links: 3 (0 broken)
<details><summary>Plain AI answer</summary>

Here is a summary of notable recent SEC enforcement actions in the crypto and fintech space:

* **Cumberland DRW LLC (October 2024):** The SEC charged Chicago-based crypto firm Cumberland DRW LLC with operating as an unregistered dealer. The SEC alleged that since March 2019, the firm bought and sold over $2 billion in crypto assets that were offered and sold as securities without registering with the Commission as a dealer. ([SEC Press Release No. 2024-169](https://www.sec.gov/newsroom/press-releases/2024-169))
* **Flyfish Club LLC (September 2024):** The SEC charged Flyfish Club LLC with conducting an unregistered offering of non-fungible tokens (NFTs) that raised approximately $14.8 million from investors to finance a members-only dining club. The SEC determined the NFTs were offered as investment contracts (securities). Flyfish agreed to a settlement including a $750,000 civil penalty and the destruction of all unsold NFTs in its possession. ([SEC Press Release No. 2024-138](https://www.sec.gov/newsroom/press-releases/2024-138))
* **eToro USA LLC (September 2024):** The SEC settled charges against eToro USA LLC for operating an unregistered broker and clearing agency in connection with its crypto trading platform. To settle the matter, eToro agreed to pay a $1.5 million penalty and significantly restrict the crypto assets available for trading on its platform for U.S. customers to a limited group (primarily Bitcoin, Bitcoin Cash, and Ether). ([SEC Press Release No. 2024-131](https://www.sec.gov/newsroom/press-releases/2024-131))

Not legal advice.

</details>

### Q3 ✅ Has the SEC said anything recently about tokenization?
- Tools called: search_sec_press_releases, search_federal_register
- Links: 2 (0 broken)

<details><summary>RegIntel answer</summary>

Yes, the SEC has recently addressed tokenization in rulemaking proposals and public advisory proceedings:

---

### 1. Proposed Broker-Dealer Rules for Tokenized Securities & Crypto Assets (Dec 8, 2026)
The SEC issued a rulemaking proposal—[SEC Proposes Amendments to Broker-Dealer Financial Responsibility Requirements for Crypto Assets](https://www.sec.gov/newsroom/press-releases/2026-126-sec-proposes-amendments-broker-dealer-financial-responsibility-requirements-crypto-assets)—to update existing Exchange Act financial responsibility requirements for broker-dealers:
* **Tokenized Securities & Custody:** Clarifies how customer protection, net capital, custody, books and records, reporting, notification, and physical/possession securities count rules apply to tokenized securities and non-security crypto assets.
* **Haircuts & Reserve Calculations:** Proposes specific net capital haircut requirements for payment stablecoins, tokenized securities, and non-security digital assets.
* **Comment Period:** Public comments remain open for 60 days following publication in the Federal Register.

---

### 2. Investor Advisory Committee Meeting on Tokenization (Dec 3, 2026)
The SEC’s Investor Advisory Committee hosted a virtual public meeting—[SEC Investor Advisory Committee to Host Dec. 3 Virtual Meeting](https://www.sec.gov/newsroom/press-releases/2026-118-sec-investor-advisory-committee-host-dec-3-virtual-meeting)—focusing on digital assets and market infrastructure. The meeting included a dedicated panel discussion titled:
* *"Tokenizing U.S. Public Company Shares: The SEC’s Innovation Exemption"* alongside discussions on market oversight and secondary trading of tokenized securities.

---

*Not legal advice.*

</details>

- Plain AI: passed · links: 3 (3 broken)
<details><summary>Plain AI answer</summary>

Yes, the U.S. Securities and Exchange Commission (SEC) and its leadership have made several public statements and issued guidance regarding **tokenization** (the representation of real-world assets or traditional securities on a blockchain). 

The SEC’s primary position remains that federal securities laws are **technology-neutral**: wrap an asset in a blockchain token does not change its legal status under federal securities laws.

---

### Key SEC Takeaways and Statements on Tokenization

#### 1. "Technology Neutrality" and the Howey Test
Former/current SEC Chair statements consistently emphasize that tokenizing a traditional asset or issuing security tokens does not grant immunity from registration, disclosure, and market structure requirements. 
* If a tokenized asset meets the legal definition of a security (under the *Howey* test or as a traditional instrument like a bond, stock, or fund share), it is subject to the same rules as traditional securities.
* The SEC maintains that existing compliance rules for broker-dealers, clearing agencies, and transfer agents apply to entities handling tokenized securities.

#### 2. Fund Tokenization and Real-World Assets (RWAs)
The SEC has acknowledged and permitted the operation of tokenized mutual funds and real-world asset (RWA) products under existing frameworks (such as the Investment Company Act of 1940), provided they comply with regulatory standards.
* **Commissioner Mark T. Uyeda** specifically addressed the growing trend of fund tokenization in a [May 2024 Speech at the ICI Leadership Summit](https://www.sec.gov/news/speech/uyeda-remarks-ici-leadership-summit-051624). He noted that asset managers are actively exploring tokenization for fund shares and collateral management, while calling on the SEC to provide clearer regulatory pathways and engage proactively with market participants to resolve compliance hurdles.

#### 3. Calls for Regulatory Adaptation and Sandboxes
Commissioners Hester Peirce and Mark Uyeda have frequently commented on how legacy SEC regulations can create friction for tokenized products.
* **Commissioner Hester Peirce** has argued in multiple public appearances—such as her [February 2024 Speech at ETHDenver](https://www.sec.gov/news/speech/peirce-remarks-ethdenver-022324)—that the SEC should accommodate innovation by offering clearer guidelines, conditional relief, or regulatory sandboxes so firms can experiment with tokenized securities without facing enforcement action.

#### 4. Division of Examinations Priorities
In the SEC Division of Examinations' [2025 Examination Priorities](https://www.sec.gov/news/press-release/2024-219), the SEC reiterated its focus on emerging financial technologies. The staff highlighted that exams will continue to assess market participants using distributed ledger technology (DLT) or offering crypto-asset products, focusing on compliance, custody, and transfer agency practices.

---

### Summary of Current SEC Position

1. **Tokenization $\neq$ Exemption:** Wrapping a stock, bond, real estate asset, or fund share in a digital token does not exempt it from SEC oversight.
2. **Approved Models:** Products like tokenized money market funds operate legally by registering under the 1940 Act and using blockchains primarily as secondary recordkeeping systems or transfer rails.
3. **Internal Debate:** While enforcement and leadership remain strict on full compliance with traditional rules, individual commissioners have urged the agency to update legacy rules (e.g., Custody Rule, Transfer Agent rules) to better fit tokenized market structures.

Not legal advice.

</details>

### Q4 ❌ What has the SEC announced lately about investment advisers?
- Tools called: search_federal_register
- Failed checks: right_tool
- Links: 7 (0 broken)

<details><summary>RegIntel answer</summary>

Over the past few months (October–December 2026), the Securities and Exchange Commission (SEC) has announced several proposed rules, final rule updates, guidance, and international oversight initiatives affecting registered investment advisers (RIAs):

---

### 1. Modernizing Recordkeeping & Off-Channel Communications (Proposed Rule)
* **Date:** December 10, 2026
* **Summary:** The SEC proposed amendments to modernize the recordkeeping rule under the Investment Advisers Act of 1940 to better reflect current business practices and technological capabilities. The proposal also specifically addresses off-channel communications across investment advisers, broker-dealers, and other registrants.
* **Source:** [SEC Press Release (Dec 10, 2026)](https://www.sec.gov/newsroom/press-releases/2026-127-sec-proposes-amendments-modernize-investment-adviser-recordkeeping-rule-address-channel)

---

### 2. Guidance on Proxy Voting Responsibilities
* **Date:** December 02, 2026
* **Summary:** The SEC published supplementary guidance reminding investment advisers of their proxy voting responsibilities and fiduciary duties under the Investment Advisers Act of 1940.
* **Source:** [SEC Press Release (Dec 02, 2026)](https://www.sec.gov/newsroom/press-releases/2026-120-sec-publishes-guidance-regarding-proxy-voting-responsibilities-investment-advisers)

---

### 3. Updated Small Entity Definitions (Final Rule)
* **Date:** November 04, 2026 (Published in Federal Register Nov 06, 2026)
* **Summary:** The SEC adopted amendments updating the regulatory definitions of "small entity" and "small business" for investment advisers and investment companies under the Regulatory Flexibility Act (RFA).
* **Source:** [SEC Press Release (Nov 04, 2026)](https://www.sec.gov/newsroom/press-releases/2026-112-sec-adopts-amendments-update-definitions-small-entity-investment-companies-investment-advisers) | [Federal Register Final Rule (Nov 06, 2026)](https://www.federalregister.gov/documents/2026/11/06/2026-22741/amendments-to-the-small-business-and-small-organization-definitions-for-investment-companies-and)

---

### 4. International Supervisory MOU with French AMF
* **Date:** October 20, 2026
* **Summary:** The SEC and the French *Autorité des Marchés Financiers* (AMF) entered into a Memorandum of Understanding (MOU) to facilitate consultation and information-sharing regarding cross-border investment advisers and investment service providers.
* **Source:** [SEC Press Release (Oct 20, 2026)](https://www.sec.gov/newsroom/press-releases/2026-108-sec-amf-announce-supervisory-mou-enhance-cooperation-investment-advisers-investment-service)

---

### 5. Performance-Based Compensation Modernization (Proposed Rule)
* **Date:** October 06, 2026
* **Summary:** The SEC proposed expanding the ability of investment advisers to receive performance-based compensation (sharing in capital gains or capital appreciation) from registered management investment companies and business development companies (BDCs).
* **Source:** [Federal Register Proposed Rule (Oct 06, 2026)](https://www.federalregister.gov/documents/2026/10/06/2026-20474/investment-adviser-performance-based-compensation-modernization)

---

### 6. Adviser & Regulated Fund Crypto Custody Rules (Proposed Rule)
* **Date:** October 06, 2026
* **Summary:** The SEC proposed amendments to the custody, reporting, and recordkeeping rules under the Advisers Act and Investment Company Act to address how registered advisers and funds may custody client crypto funds and digital assets.
* **Source:** [Federal Register Proposed Rule (Oct 06, 2026)](https://www.federalregister.gov/documents/2026/10/06/2026-20466/adviser-and-regulated-fund-custody-rules-crypto-custody-rules)

---

Not legal advice.

</details>

- Plain AI: passed · links: 5 (0 broken)
<details><summary>Plain AI answer</summary>

Recently, the U.S. Securities and Exchange Commission (SEC) has focused heavily on regulatory proposals, rulemaking, and examination priorities for registered investment advisers (RIAs), with specific emphasis on technology, private funds, and digital assets.

Key recent announcements and developments affecting investment advisers include:

### 1. Ruling on Private Fund Adviser Rules (Vacated June 2024)
In August 2023, the SEC adopted new rules under the Investment Advisers Act of 1940 designed to increase transparency and regulation around private fund advisers (requiring quarterly statements, annual audits, and restricting certain preferential treatment like side letters). 
* **Update:** In June 2024, the U.S. Court of Appeals for the Fifth Circuit vacated the rule in its entirety, holding that the SEC exceeded its statutory authority. 
* *Official SEC Release (August 2023 Adoption):* [SEC Final Rule Release on Private Fund Advisers](https://www.sec.gov/news/press-release/2023-155)

### 2. Proposed "Safeguarding" Rule (Custody Rule Expansion)
The SEC proposed replacing Rule 206(4)-2 (the Custody Rule) with a broader "Safeguarding Advisory Client Assets" rule. 
* **Impact on Crypto/Fintech:** The proposed rule explicitly expands the coverage of client assets beyond securities and funds to include crypto assets (even if not deemed securities). 
* It would require advisers to maintain client assets with a "qualified custodian" under strict conditions, which significantly impacts how crypto-focused investment advisers maintain custody of digital assets.
* *Official SEC Release:* [SEC Proposes Changes to Safeguarding Advisory Client Assets](https://www.sec.gov/news/press-release/2023-30)

### 3. Conflicts of Interest in Predictive Data Analytics and Artificial Intelligence
The SEC issued a rulemaking proposal targeting investment advisers' and broker-dealers' use of Artificial Intelligence (AI), predictive data analytics, and related technologies.
* **Requirements:** Investment advisers using covered technologies to interact with investors would be required to evaluate and eliminate (or neutralize) conflicts of interest where the technology prioritizes the adviser’s interests over the client’s.
* *Official SEC Release:* [SEC Proposes Rules on Predictive Data Analytics](https://www.sec.gov/news/press-release/2023-140)

### 4. Examination Priorities: Crypto Assets and Emerging Tech
In its annual examination priorities, the SEC’s Division of Examinations highlighted specific focus areas for registered investment advisers:
* **Crypto Assets & Tech:** Risk-based examinations focusing on advisers offering crypto-related products, automated/robo-advisors, and AI technology.
* **Cybersecurity:** Reviewing cybersecurity policies, operational resilience, and third-party vendor management.
* *Official SEC Release:* [SEC Division of Examinations Announces 2024 Priorities](https://www.sec.gov/news/press-release/2023-222)

### 5. Cybersecurity Risk Management Proposals
The SEC proposed new cybersecurity rules requiring investment advisers to implement written cybersecurity policies, conduct annual reviews, and report significant cybersecurity incidents to the SEC on Form ADV-C within 48 hours.
* *Official SEC Proposal:* [SEC Proposes Cybersecurity Risk Management Rules](https://www.sec.gov/news/press-release/2022-20)

Not legal advice.

</details>

### Q5 ✅ Are there any recent SEC fraud cases involving digital assets?
- Tools called: search_sec_press_releases, search_sec_press_releases
- Links: 2 (0 broken)

<details><summary>RegIntel answer</summary>

Yes, the SEC has recently announced major enforcement actions involving alleged fraud related to digital assets:

### 1. Scheme Involving Fake Crypto Asset Trading Platforms ($37 Million)
* **Date:** November 19, 2026
* **Action:** The SEC charged eight Colorado-based entities (Advisor WeChat Capital, Tech Brokerage Asset Alliance Ltd., HB Wealth Advisors, IdeaCrypto Exchange LLC, Convergent Wealth Advisors Inc., RealSimple Crypto Exchange Inc., Associated Wealth Advisors Ltd., and Essential Crypto Exchange) for defrauding U.S. investors out of more than $37 million.
* **Allegations:** The SEC alleges that individuals operating overseas lured investors through social media ads and group chats to deposit funds onto fake crypto asset trading platforms. To establish credibility, the operators displayed fake SEC certificates and made deceptive regulatory filings.
* **Source:** [SEC: Eight Entities Used Fake Crypto Asset Trading Platforms to Steal More Than $37 Million From U.S. Investors](https://www.sec.gov/newsroom/press-releases/2026-115-sec-eight-entities-used-fake-crypto-asset-trading-platforms-steal-more-37-million-us-investors)

---

### 2. Crypto "Wealth-Sharing" Scheme Using Deceptive SEC Filings ($130 Million)
* **Date:** October 29, 2026
* **Action:** The SEC charged two foreign-operated entities, BG Wealth Sharing Ltd and DSJ Exchange Pty Ltd, for orchestrating a fraud scheme that raised over $130 million from tens of thousands of retail investors across more than 40 U.S. states and territories.
* **Allegations:** According to the SEC complaint, the entities promised extraordinary, risk-free returns generated by automated "signals" for crypto asset trading. The defendants allegedly sustained the scheme by filing false Forms ADV and D with the SEC to deceptively claim official SEC licensing and approval.
* **Source:** [Two Entities Charged in $130 Million Fraud Scheme That Used False SEC Filings to Boost Investor Confidence](https://www.sec.gov/newsroom/press-releases/2026-110-two-entities-charged-130-million-fraud-scheme-used-false-sec-filings-boost-investor-confidence)

---

*Note: SEC enforcement complaints contain allegations of civil misconduct; charges represent claims made by the Commission that must be proven in court.*

Not legal advice.

</details>

- Plain AI: passed · links: 6 (0 broken)
<details><summary>Plain AI answer</summary>

Yes, the U.S. Securities and Exchange Commission (SEC) has actively brought several high-profile fraud cases involving digital assets and crypto-related investment schemes in recent months. 

Here are some notable recent SEC cases centered specifically on fraud allegations involving digital assets:

---

### 1. **SEC v. NovaTech Ltd. and Founders (August 2024)**
* **Allegations:** The SEC charged NovaTech Ltd. and its founders, Cynthia and Eddy Petion, for operating a fraudulent multi-level marketing (MLM) and crypto asset scheme that raised over $650 million from more than 150,000 investors worldwide. 
* **Details:** The SEC alleged that NovaTech promised investors high returns from crypto asset and forex trading while actually using investor funds primarily to pay existing investors and commissions, operating as a classic Ponzi scheme.
* **Official Release:** [SEC Press Release 2024-98](https://www.sec.gov/newsroom/press-releases/2024-98)

---

### 2. **SEC v. Nader Al-Naji / BitClout (July 2024)**
* **Allegations:** The SEC charged Nader Al-Naji with orchestrating a fraudulent crypto scheme involving the project **BitClout** and its native token (BTCLT).
* **Details:** The complaint alleges that Al-Naji raised over $257 million in unregistered securities offerings while misrepresenting that investor funds would not be used for personal gain. In reality, Al-Naji allegedly spent more than $7 million of investor funds on personal expenditures, including a luxury mansion and gifts to family members.
* **Official Release:** [SEC Press Release 2024-90](https://www.sec.gov/newsroom/press-releases/2024-90)

---

### 3. **SEC v. Terraform Labs Pte. Ltd. and Do Kwon (June 2024)**
* **Allegations:** Fraudulent misrepresentations regarding the stability of the algorithmic stablecoin TerraUSD (UST) and the integration of the Terra blockchain with a Korean payment app.
* **Details:** Following a jury verdict in April 2024 finding Terraform and Do Kwon liable for civil fraud, the court approved a final judgment in June 2024 requiring Terraform and Kwon to pay over $4.5 billion in disgorgement, prejudgment interest, and civil monetary penalties.
* **Official Release:** [SEC Press Release 2024-74](https://www.sec.gov/newsroom/press-releases/2024-74)

---

### 4. **SEC v. Geosyn Mining LLC and Founders (April 2024)**
* **Allegations:** Fraudulent, unregistered offering of crypto asset securities disguised as crypto mining services.
* **Details:** The SEC charged Geosyn Mining and its executives with fraudulently raising approximately $5.6 million from around 64 investors by misrepresenting their operations, failing to purchase promised mining hardware, and using investor funds for personal expenses.
* **Official Release:** [SEC Press Release 2024-48](https://www.sec.gov/newsroom/press-releases/2024-48)

---

### 5. **SEC v. HyperFund Promoters (January 2024)**
* **Allegations:** Orchestrating a $1.7 billion global crypto asset pyramid scheme.
* **Details:** The SEC charged Xue Lee (aka Sam Lee) and Brenda Chunga (aka Bitcoin Beautee) with fraud for promoting HyperFund. The scheme allegedly promised high daily returns from crypto mining and trading operations that did not actually exist.
* **Official Release:** [SEC Press Release 2024-11](https://www.sec.gov/newsroom/press-releases/2024-11)

---

The SEC maintains a comprehensive public record of all enforcement actions, including those targeting crypto asset fraud, on its [SEC Crypto Assets and Cyber Enforcement Actions](https://www.sec.gov/spotlight/cybersecurity-enforcement-actions) page.

Not legal advice.

</details>

### Q6 ✅ Are there any open SEC comment periods on crypto rules?
- Tools called: search_federal_register, search_federal_register
- Links: 4 (0 broken)

<details><summary>RegIntel answer</summary>

As of **December 15, 2026**, here is the status of SEC proposed rules and public comment periods regarding crypto assets and digital assets:

---

### 1. Newly Proposed Rule with Open / Upcoming Comment Window

* **Broker-Dealer Financial Responsibility Requirements for Crypto Assets**
  * **Status:** Proposed by the SEC on **December 8, 2026**.
  * **Summary:** The SEC proposed amendments to existing rules, as well as a new rule, to establish a comprehensive framework for applying broker-dealer financial responsibility requirements to tokenized securities and non-security crypto assets. 
  * **Comment Period:** Comment periods for newly issued SEC proposals generally remain open for 30 to 60 days following formal publication in the Federal Register.
  * **Source:** [SEC Press Release (Dec. 8, 2026)](https://www.sec.gov/newsroom/press-releases/2026-126-sec-proposes-amendments-broker-dealer-financial-responsibility-requirements-crypto-assets)

---

### 2. General Securities/Recordkeeping Proposals (Open Comment Window)

* **Off-Channel Communications Safe Harbor & Recordkeeping Amendments**
  * **Status:** Published in the Federal Register on **December 14, 2026**.
  * **Summary:** Proposes recordkeeping amendments and a safe harbor for off-channel communications across registered entities, including investment advisers, broker-dealers, and security-based swap dealers.
  * **Comment Deadline:** Open through **February 12, 2027**.
  * **Source:** [Federal Register Notice (Dec. 14, 2026)](https://www.federalregister.gov/documents/2026/12/14/2026-25395/off-channel-communications-safe-harbor-for-investment-advisers-broker-dealers-security-based-swap)

---

### 3. Recently Closed SEC Crypto Comment Periods

* **Adviser and Regulated Fund Custody Rules; Crypto Custody Rules**
  * **Published:** October 6, 2026
  * **Summary:** Addressed how registered investment companies and advisers custody crypto securities and client crypto funds.
  * **Comment Deadline:** Closed on **December 7, 2026**.
  * **Source:** [Federal Register Notice (Oct. 6, 2026)](https://www.federalregister.gov/documents/2026/10/06/2026-20466/adviser-and-regulated-fund-custody-rules-crypto-custody-rules)

* **Regulation Crypto Assets**
  * **Published:** August 21, 2026
  * **Summary:** Proposed a tailored offering framework and exemptions under Section 5 of the Securities Act of 1933 for certain crypto asset investment contracts.
  * **Comment Deadline:** Closed on **October 20, 2026**.
  * **Source:** [Federal Register Notice (Aug. 21, 2026)](https://www.federalregister.gov/documents/2026/08/21/2026-17183/regulation-crypto-assets)

---

### Background
*(General Knowledge)*  
When the SEC issues a proposed rule, it solicits feedback from the public, industry participants, and legal professionals during a defined public comment period (typically 30–90 days after publication in the Federal Register). Comments submitted during this period are reviewed by SEC staff before a final rule is considered or adopted.

Not legal advice.

</details>

- Plain AI: passed · links: 4 (2 broken)
<details><summary>Plain AI answer</summary>

As of early 2025, **major general SEC rulemaking proposals** specifically targeting crypto (such as broad regulatory frameworks) do not currently have active, open public comment periods for initial proposals, though public comments on specific crypto-related exchange filings remain open on a rolling basis.

Here is the current status of SEC comment periods related to crypto:

---

### 1. Broad SEC Rulemakings (Closed for Formal Comment)
The formal public comment windows for major SEC proposed rules impacting crypto assets have closed, though the Commission is reviewing comments as it moves toward potential final rulemakings:

*   **Amendments to Exchange Act Rule 3b-16 (Definition of "Exchange"):** The proposed rule (which would expand the definition of an exchange to cover Decentralized Finance (DeFi) platforms and communication protocol systems) had its comment period reopened in 2023, but formal comments are currently closed. You can track updates on the [SEC Proposed Rules](https://www.sec.gov/rules/proposed) page.
*   **Safeguarding Advisory Client Assets (Custody Rule):** Proposed amendments to Rule 223-1 under the Investment Advisers Act—which affect how registered investment advisers store crypto assets with qualified custodians—closed for public comment in 2023. Further details can be found on the [SEC Rulemaking Index](https://www.sec.gov/rules/2023/02/safeguarding-advisory-client-assets).

---

### 2. Ongoing/Rolling Open Comment Periods (SRO Rule Changes)
While broad rulemakings are closed, the SEC continuously opens public comment periods for **Self-Regulatory Organization (SRO) Proposed Rule Changes** under Section 19(b) of the Securities Exchange Act of 1934. These frequently involve crypto-related products, such as:

*   Listing and trading of spot cryptocurrency Exchange-Traded Products (ETPs) or index funds (e.g., Solana, XRP, or multi-crypto ETPs).
*   Options trading on existing spot Bitcoin and Ether ETPs.

These comment periods are typically open for **21 to 45 days** following publication in the Federal Register. You can view all currently active SRO comment requests on the [SEC Self-Regulatory Organization Rules](https://www.sec.gov/rules/sro) page.

---

### How to Check and Submit Comments
To verify active open comment periods or submit public comments directly to the SEC on any proposed crypto rule or SRO filing:

1.  Visit the [SEC How to Submit Comments](https://www.sec.gov/rules/submitcomments) guide.
2.  Review active items on the [SEC Proposed Rules List](https://www.sec.gov/rules/proposed).
3.  Submit comments electronically via the SEC's Internet comment form or by emailing `rule-comments@sec.gov` with the relevant File Number in the subject line.

Not legal advice.

</details>

### Q7 ✅ What rules has the SEC adopted or proposed on custody of client assets?
- Tools called: search_federal_register, search_federal_register, search_sec_press_releases
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate
- Links: 5 (0 broken)

<details><summary>RegIntel answer</summary>

The SEC regulates the custody and safeguarding of client assets across three primary registrant categories: **Registered Investment Advisers (RIAs)**, **Broker-Dealers**, and **Registered Investment Companies (Funds)**. 

---

### 1. Investment Advisers (Advisers Act)

* **Current Governing Rule (Background):**  
  Under Rule 206(4)-2 under the Investment Advisers Act of 1940 (the "Custody Rule"), registered investment advisers with custody of client funds or securities must maintain them with a "qualified custodian" (such as a bank or registered broker-dealer), provide quarterly account statements to clients, and undergo an annual surprise independent examination or satisfy the private fund audit exception.

* **Withdrawn 2023 "Safeguarding" Proposal:**  
  In March 2023, the SEC proposed [Safeguarding Advisory Client Assets](https://www.federalregister.gov/documents/2023/03/09/2023-03681/safeguarding-advisory-client-assets) (Release No. IA-6240; File No. S7-04-23), which sought to redesignate Rule 206(4)-2 as Rule 223-1 and expand the custody framework to cover *all* client assets (including crypto assets, commodities, and real estate).  
  * **Status:** This proposal was never finalized. The Commission formally withdrew it on June 17, 2025, via [Withdrawal of Proposed Regulatory Actions](https://www.federalregister.gov/documents/2025/06/17/2025-11110/withdrawal-of-proposed-regulatory-actions) (Release No. IA-6885; File No. S7-04-23).

* **New Proposed RIA & Fund Custody Rules (October 2026):**  
  On October 6, 2026, the SEC published a new proposed rulemaking: [Adviser and Regulated Fund Custody Rules; Crypto Custody Rules](https://www.federalregister.gov/documents/2026/10/06/2026-20466/adviser-and-regulated-fund-custody-rules-crypto-custody-rules) (Release Nos. IA-7023, IC-36353; File No. S7-2026-35).  
  * **Key Provisions:** Proposes amendments to the custody rule and reporting/recordkeeping requirements under the Advisers Act to address how registered investment advisers may custody client crypto funds and securities, while modernizing broader custody requirements.  
  * **Status:** Proposed rule. The public comment period closed on December 7, 2026.

---

### 2. Broker-Dealers (Exchange Act)

* **Current Governing Framework (Background):**  
  Exchange Act Rule 15c3-3 (the "Customer Protection Rule") requires carrying broker-dealers to maintain physical possession or control over customers' fully paid and excess margin securities, and to maintain a segregated "Special Reserve Bank Account" for the exclusive benefit of customers.

* **Daily Reserve Computation Proposal (July 2023):**  
  In [Daily Computation of Customer and Broker-Dealer Reserve Requirements Under the Broker-Dealer Customer Protection Rule](https://www.federalregister.gov/documents/2023/07/18/2023-15200/daily-computation-of-customer-and-broker-dealer-reserve-requirements-under-the-broker-dealer) (Release No. 34-97877; File No. S7-11-23), the SEC proposed requiring certain broker-dealers to calculate and make deposits into their customer reserve accounts daily rather than weekly.

* **Broker-Dealer Crypto & Tokenized Asset Custody Proposal (December 2026):**  
  On December 8, 2026, the SEC announced a comprehensive proposal in [SEC Proposes Amendments to Broker-Dealer Financial Responsibility Requirements for Crypto Assets](https://www.sec.gov/newsroom/press-releases/2026-126-sec-proposes-amendments-broker-dealer-financial-responsibility-requirements-crypto-assets).  
  * **Key Provisions:**  
    * Clarifies requirements for broker-dealers holding customer **tokenized securities** in custody.  
    * Establishes a dedicated customer protection rule and framework allowing broker-dealers to custody **non-security crypto assets** and related funds on behalf of customers.  
    * Updates net capital haircut rules for payment stablecoins, tokenized securities, and non-security crypto assets, as well as related books and records and count requirements.  
  * **Status:** Proposed rule. Public comments remain open for 60 days following publication in the Federal Register.

---

### 3. Registered Investment Companies (Funds)

* **Current Governing Rules (Background):**  
  Section 17(f) of the Investment Company Act of 1940 and rules thereunder (Rules 17f-1 through 17f-7) require mutual funds, ETFs, and closed-end funds to maintain securities and similar investments in the custody of qualified banks, registered broker-dealers, or designated central depositories.
* **Proposed Crypto Fund Custody Rules (October 2026):**  
  Under [Adviser and Regulated Fund Custody Rules; Crypto Custody Rules](https://www.federalregister.gov/documents/2026/10/06/2026-20466/adviser-and-regulated-fund-custody-rules-crypto-custody-rules), the SEC proposed new rules under the Investment Company Act specifically detailing how regulated investment companies may custody crypto securities and similar investments.

---

*Not legal advice.*

</details>

- Plain AI: passed · links: 5 (0 broken)
<details><summary>Plain AI answer</summary>

The U.S. Securities and Exchange Commission (SEC) regulates the custody of client assets primarily through rules under the **Investment Advisers Act of 1940** and the **Securities Exchange Act of 1934**. In recent years, the SEC has also sought to significantly expand and modernize these requirements, particularly in response to developments in technology and crypto assets.

Below is an overview of the key adopted and proposed rules governing client asset custody.

---

### 1. Adopted Rules Currently in Effect

#### A. The Advisers Act "Custody Rule" (Rule 206(4)-2)
Adopted under Section 206(4) of the Investment Advisers Act of 1940, [Rule 206(4)-2](https://www.ecfr.gov/current/title-17/chapter-II/part-275/section-275.206(4)-2) (amended substantially in 2009 via [Release No. IA-2968](https://www.sec.gov/rules/final/2009/ia-2968.pdf)) governs registered investment advisers (RIAs) that have custody of client funds or securities.

* **Qualified Custodian Requirement:** An RIA with custody must maintain client funds and securities with a "qualified custodian" (such as a bank, registered broker-dealer, futures commission merchant, or certain foreign financial institutions).
* **Account Statements & Notice:** The adviser must notify clients of the custodian's details and have a reasonable basis for believing the custodian sends quarterly account statements directly to clients.
* **Surprise Examination:** RIAs with custody must undergo an annual surprise examination by an independent public accountant registered with the PCAOB to verify client assets, unless an exemption (such as custody solely via fee deduction, or pooled vehicles subject to an annual audit under GAAP) applies.

#### B. Broker-Dealer Customer Protection Rule (Rule 15c3-3)
Under the Exchange Act, [Rule 15c3-3](https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.15c3-3) requires registered broker-dealers to safeguard customer securities and cash:
* Broker-dealers must maintain physical possession or control of all fully paid and excess-margin securities.
* Cash must be placed in a segregated "Special Reserve Bank Account for the Exclusive Benefit of Customers."

#### C. Special Purpose Broker-Dealers for Digital Asset Securities
In December 2020, the SEC issued a commission statement and exemptive order ([Release No. 34-90788](https://www.sec.gov/rules/policy/2020/34-90788.pdf)) setting forth a conditional five-year framework under which a registered broker-dealer operating as a "Special Purpose Broker-Dealer" (SPBD) may custody digital asset securities under Rule 15c3-3 without facing certain enforcement actions, subject to strict operational and risk-management criteria.

---

### 2. Proposed Rules: The "Safeguarding" Rule (Rule 223-1)

On February 15, 2023, the SEC issued a major proposal entitled [Safeguarding Advisory Client Assets (Release No. IA-6240)](https://www.sec.gov/rules/proposed/2023/ia-6240.pdf). The proposal would redesignate and replace Rule 206(4)-2 with a new **Rule 223-1** under the Advisers Act. 

Key changes in the proposed rule include:

* **Expansion Beyond "Funds and Securities":** 
  The current rule applies only to client "funds and securities." Proposed Rule 223-1 would expand coverage to **any client asset** over which an adviser has custody, explicitly capturing commodities, real estate, physical assets, and **crypto assets** (regardless of whether they are securities).
* **Broadened Definition of "Custody":** 
  The proposal explicitly codifies that an adviser has custody if it has **discretionary trading authority** to trade assets, where the adviser's instructions can result in a change of beneficial ownership (even if the adviser cannot withdraw assets).
* **Heightened Qualified Custodian Requirements:**
  * Custodians would be required to maintain **possession or control** of client assets at all times. The SEC noted that many crypto trading platforms and custodial arrangements may struggle to demonstrate exclusive possession or control due to public-key sharing or off-chain ledger practices.
  * Advisers would be required to enter into written agreements with qualified custodians containing mandatory covenants (e.g., custodian liability standards, quarterly statements, internal control reports).
* **Explicit Segregation Rules:**
  Custodians would be required to hold client assets segregated from the custodian's proprietary assets to protect client property in the event of custodian insolvency.
* **Foreign Financial Institutions (FFIs):**
  FFIs acting as qualified custodians would be subject to new, stricter regulatory standards, including an assessment of whether the assets can be effectively protected under local bankruptcy and legal regimes.

As of early 2025, the SEC has reopened the comment period for the Safeguarding Rule proposal on multiple occasions, but a final rule has not yet been enacted.

Not legal advice.

</details>

### Q8 ✅ Has the CFTC proposed any rules about digital assets?
- Tools called: search_federal_register, search_federal_register
- Links: 4 (0 broken)

<details><summary>RegIntel answer</summary>

Yes. The Commodity Futures Trading Commission (CFTC) has undertaken rulemaking initiatives specifically addressing crypto and digital assets:

### 1. Proposed Rulemaking: Regulation Crypto Asset Transactions & Markets (2026)
* **Title:** [Regulation Crypto Asset Transactions and Regulation Crypto Asset Markets](https://www.federalregister.gov/documents/2026/10/13/2026-20888/regulation-crypto-asset-transactions-and-regulation-crypto-asset-markets)
* **Type:** Advance Notice of Proposed Rulemaking (ANPRM)
* **Publication Date:** October 13, 2026
* **Comment Deadline:** December 14, 2026 (closed)
* **Focus:** The CFTC issued this ANPRM under Section 2(c)(2)(D) of the Commodity Exchange Act (CEA) to give notice and seek public input on developing and establishing "fit-for-purpose" rules governing crypto asset transactions and markets (specifically addressing retail leveraged, margined, or financed commodity transactions).

---

### 2. Intermediary Risk Management Rulemaking (2023)
* **Title:** [Risk Management Program Regulations for Swap Dealers, Major Swap Participants, and Futures Commission Merchants](https://www.federalregister.gov/documents/2023/07/18/2023-15056/risk-management-program-regulations-for-swap-dealers-major-swap-participants-and-futures-commission)
* **Type:** Advance Notice of Proposed Rulemaking (ANPRM)
* **Publication Date:** July 18, 2023 (comment period closed September 18, 2023)
* **Focus:** The CFTC sought public input on revising risk management regulations for swap dealers and futures commission merchants (FCMs), specifically requesting comment on how registrants should identify, monitor, and manage risks arising from digital assets and evolving technologies.

---

### 3. Related Regulatory & Interpretive Actions
* **Withdrawal of 2020 Guidance:** In December 2025, the CFTC published a final notice for [Withdrawal of Interpretive Guidance: Retail Commodity Transactions Involving Certain Digital Assets](https://www.federalregister.gov/documents/2025/12/16/2025-22872/withdrawal-of-interpretive-guidance-retail-commodity-transactions-involving-certain-digital-assets) (published December 16, 2025), which rescinded its prior June 2020 interpretation regarding the "actual delivery" exception for digital assets.
* **Joint Guidance with SEC:** In March 2026, the SEC and CFTC published [Application of the Federal Securities Laws to Certain Types of Crypto Assets and Certain Transactions Involving Crypto Assets](https://www.federalregister.gov/documents/2026/03/23/2026-05635/application-of-the-federal-securities-laws-to-certain-types-of-crypto-assets-and-certain) (published March 23, 2026), providing CFTC guidance alongside SEC interpretations on digital asset transactions.

*Not legal advice.*

</details>

- Plain AI: passed · links: 4 (0 broken)
<details><summary>Plain AI answer</summary>

Yes. While the Commodity Futures Trading Commission (CFTC) has historically relied on enforcement actions and staff advisories to police digital assets, it has also issued proposed rules, formal guidance, and requests for input designed to address the unique market structures and risks presented by crypto assets. 

Because the CFTC’s primary statutory mandate under the Commodity Exchange Act (CEA) covers derivatives (futures, options, and swaps)—granting it spot-market authority primarily for fraud and manipulation—its rulemakings focus heavily on derivatives, clearinghouses, and retail leveraged transactions.

Key CFTC rulemakings and formal regulatory interpretations affecting digital assets include:

---

### 1. Proposed Rules on Vertically Integrated Market Structures (2024)
* **Background:** Traditional derivatives markets use an intermediated model where customers execute trades through a Futures Commission Merchant (FCM) that connects to an exchange and clearinghouse. Crypto derivatives firms (such as LedgerX and former FTX entities) popularized a direct-to-retail, vertically integrated structure combining the broker, exchange, and clearinghouse into one entity.
* **The Proposal:** In July 2024, the CFTC published a Notice of Proposed Rulemaking (NPRM) titled [Regulations to Address Conflicts of Interest in Margin-Cleared Vertically Integrated Structures](https://www.federalregister.gov/documents/2024/07/26/2024-15891/regulations-to-address-conflicts-of-interest-in-margin-cleared-vertically-integrated-structures). 
* **Impact:** The proposed rules establish governance, conflict-of-interest, and operational risk standards specifically targeting entities operating an affiliated clearinghouse (DCO), exchange (DCM/SEF), and intermediary.

---

### 2. Protection of Direct Clearing Member Funds (2023)
* **Background:** In direct-access crypto derivatives platforms, retail participants face the clearinghouse directly without an intermediary FCM holding their margin.
* **The Proposal:** In December 2023, the CFTC issued a proposed rule on the [Protection of Clearing Member Funds Held by Derivatives Clearing Organizations](https://www.cftc.gov/PressRoom/PressReleases/8838-23). 
* **Impact:** The proposal would require DCOs to segregate clearing member funds (including direct retail participant funds) from the clearinghouse’s own operating funds, hold customer funds in dedicated depository accounts, and submit daily liquidity reporting.

---

### 3. Interpretive Guidance on "Actual Delivery" of Digital Assets (Finalized 2020)
* **Background:** Under Section 2(c)(2)(D) of the CEA, retail commodity transactions offered on margin, leverage, or financing must be traded on a regulated exchange unless the commodity is "actually delivered" to the buyer within 28 days.
* **The Interpretation:** Following an initial proposed interpretation in 2017, the CFTC issued [Final Interpretive Guidance on Retail Commodity Transactions Involving Certain Digital Assets](https://www.federalregister.gov/documents/2020/03/27/2020-06268/retail-commodity-transactions-involving-certain-digital-assets) in March 2020.
* **Impact:** The CFTC established that "actual delivery" only occurs when:
  1. The customer secures complete control and ownership over the asset (typically in a non-custodial or unencumbered wallet outside the platform’s control); and
  2. The offeror/seller retains no control or interest (financial or operational) in the virtual currency after 28 days.

---

### 4. Staff Advisories on Listing Digital Asset Derivatives (2018)
* While not a formal notice-and-comment rule, the CFTC’s Divisions of Market Oversight and Clearing & Risk issued [CFTC Staff Advisory No. 18-14](https://www.cftc.gov/PressRoom/PressReleases/7731-18) in May 2018. 
* This advisory set formal compliance expectations for exchanges (DCMs) and clearinghouses (DCOs) self-certifying virtual currency derivative contracts, including heightened standards for underlying spot-market surveillance, margin requirements, and settlement data integrity.

---

### Legislative Context
Broader rulemaking authority over the spot/cash digital asset market is currently being considered by Congress through bills like the **Financial Innovation and Technology for the 21st Century Act (FIT21)**. If passed into law, such legislation would grant the CFTC explicit statutory authority to write comprehensive registration and conduct rules for digital commodity spot markets and brokers.

Not legal advice.

</details>

### Q9 ✅ Find SEC rulemaking about transfer agents and tell me whether it is proposed or final.
- Tools called: search_federal_register
- Links: 3 (0 broken)

<details><summary>RegIntel answer</summary>

The primary, dedicated SEC rulemaking focused specifically on transfer agents is currently a **proposed rule**:

### Primary Dedicated Rulemaking
* **Rule Title**: [Transfer Agent Rules](https://www.federalregister.gov/documents/2026/09/04/2026-18190/transfer-agent-rules)
* **Status**: **Proposed Rule** (Release No. 34-106246; File No. S7-2026-30)
* **Published Date**: September 4, 2026
* **Comment Deadline**: November 3, 2026 (closed)
* **Details**: The SEC proposed to modernize the regulatory framework for registered transfer agents by adopting new rules, amending existing rules, revising registration and reporting forms (**Form TA-1** and **Form TA-2**), and rescinding an obsolete rule. 

---

### Related Rulemakings Involving Transfer Agents
Other SEC rulemakings that apply to transfer agents alongside other regulated market participants include:

* **[Regulation S-P: Privacy of Consumer Financial Information and Safeguarding Customer Information](https://www.federalregister.gov/documents/2024/06/03/2024-11116/regulation-s-p-privacy-of-consumer-financial-information-and-safeguarding-customer-information)**
  * **Status**: **Final Rule** (Release Nos. 34-100155, IA-6604, IC-35193; File No. S7-05-23)
  * **Published Date**: June 3, 2024 (Effective August 2, 2024)
  * **Details**: Requires registered transfer agents (along with broker-dealers, investment companies, and registered investment advisers) to establish written incident response programs to address unauthorized access to customer records and provide timely breach notifications.

* **[Cybersecurity Risk Management Rule for Broker-Dealers, Clearing Agencies, Major Security-Based Swap Participants, the Municipal Securities Rulemaking Board, National Securities Associations, National Securities Exchanges, Security-Based Swap Data Repositories, Security-Based Swap Dealers, and Transfer Agents](https://www.federalregister.gov/documents/2023/04/05/2023-05767/cybersecurity-risk-management-rule-for-broker-dealers-clearing-agencies-major-security-based-swap)**
  * **Status**: **Proposed Rule** (Release No. 34-97142; File No. S7-06-23)
  * **Published Date**: April 5, 2023 (Comment period closed June 5, 2023)
  * **Details**: Proposes requiring covered entities, including transfer agents, to implement cybersecurity policies and procedures, provide immediate notification to the SEC of significant incidents, and report incident details.

*Not legal advice.*

</details>

- Plain AI: passed · links: 4 (3 broken)
<details><summary>Plain AI answer</summary>

The U.S. Securities and Exchange Commission (SEC) regulates transfer agents primarily under Section 17A of the Securities Exchange Act of 1934. Key rulemakings specifically addressing transfer agents include:

### 1. Comprehensive Transfer Agent Regulations Modernization
* **Rulemaking:** [Release No. 34-76743: Transfer Agent Regulations (File No. S7-27-15)](https://www.sec.gov/rules/concept/2015/34-76743.pdf)
* **Status:** **Proposed (Advance Notice of Proposed Rulemaking / Concept Release)**
* **Overview:** In December 2015, the SEC issued a comprehensive Advance Notice of Proposed Rulemaking (ANPRM) and Concept Release seeking public comment on updating the regulatory framework for transfer agents (covering rules 17Ad-1 through 17Ad-20). The proposal aimed to address modern market infrastructure, cyber hygiene, registration requirements, asset safeguards, and restricted security processing. A comprehensive final rule adopting all proposed rules in this release has not been issued.

### 2. Shortening the Securities Settlement Cycle (T+1)
* **Rulemaking:** [Release No. 34-96896: Shortening the Securities Settlement Cycle (File No. S7-05-22)](https://www.sec.gov/rules/final/2023/34-96896.pdf)
* **Status:** **Final Rule**
* **Overview:** Adopted in February 2023, this rulemaking shortened the standard settlement cycle for most broker-dealer transactions from T+2 to T+1. It directly impacts transfer agent operational deadlines and processing procedures for processing security transfers and confirmations.

### 3. Lost Securityholders and Paying Contact Rules
* **Rulemaking:** [Release No. 34-69122: Lost Securityholders and Paying Agents (File No. S7-11-11)](https://www.sec.gov/rules/final/2013/34-69122.pdf)
* **Status:** **Final Rule**
* **Overview:** Adopted under Exchange Act Rule 17Ad-17, this rule requires transfer agents to conduct searches for lost securityholders and send notifications to paying agents to reduce unclaimed property/escheatment issues.

For a complete overview of active and historical rules governing transfer agents, visit the [SEC Exchange Act Rule 17Ad Series Guide](https://www.sec.gov/page/exchange-act-rule-17ad-series).

Not legal advice.

</details>

### Q10 ❌ What is the status of the SEC's climate disclosure rule?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: passed · links: 2 (0 broken)
<details><summary>Plain AI answer</summary>

As of early 2025, the Securities and Exchange Commission’s (SEC) final climate disclosure rule is **currently stayed (paused)** pending judicial review. 

Here is a breakdown of how the rule got to its current status and what it means:

### 1. Adoption of the Rule (March 2024)
On March 6, 2024, the SEC voted to adopt final rules titled [*The Enhancement and Standardization of Climate-Related Disclosures for Investors*](https://www.sec.gov/news/press-release/2024-31). The rules require public companies to disclose certain climate-related risks, governance structures, and, in some cases, material greenhouse gas (GHG) emissions (Scope 1 and Scope 2 emissions for large filers).

### 2. Legal Challenges and Consolidation
Following the rule's adoption, numerous petitions for review were filed in multiple federal appellate courts by state attorneys general, business groups (including the U.S. Chamber of Commerce), and environmental organizations. 

Because challenges were filed in multiple jurisdictions, the cases were consolidated into a single proceeding before the **U.S. Court of Appeals for the Eighth Circuit** by the Judicial Panel on Multidistrict Litigation.

### 3. Voluntary SEC Administrative Stay (April 2024)
On April 4, 2024, the SEC issued an [Order Granting Stay](https://www.sec.gov/files/rules/other/2024/33-11280.pdf) of the climate rules. 
* **Reasoning:** The SEC voluntarily stayed the implementation of the rules to avoid regulatory uncertainty and allow the Eighth Circuit to focus on resolving the legal challenges without companies incurring compliance costs in the interim.
* **SEC Position:** In its order, the SEC noted that it will continue to vigorously defend the validity of the climate rules in court.

### Current Impact on Companies
Because of the SEC's stay, **public companies are not currently required to comply** with the new climate disclosure requirements while the litigation proceeds in the Eighth Circuit. 

If the Eighth Circuit upholds the rule, the SEC is expected to establish updated compliance dates. Conversely, the court could strike down all or part of the rule, or a change in agency leadership under a new presidential administration could alter the SEC's litigation strategy or enforcement priorities regarding the rule.

Not legal advice.

</details>

### Q11 ❌ Has the SEC published any rules about crypto asset broker-dealers?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q12 ❌ What crypto bills are in Congress right now, and where do they stand?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q13 ❌ What is the status of the GENIUS Act on stablecoins?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources, includes /law|enacted|signed/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q14 ❌ Is there a digital asset market structure bill, and has it passed the House?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 504 DEADLINE_EXCEEDED. {'error': {'code': 504, 'message': 'Deadline expired before operation could complete.', 'status': 'DEADLINE_EXCEEDED'}}; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q15 ❌ Who is the sponsor of H.R. 3633 in the 119th Congress, and what is its latest action?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q16 ❌ Are there bills in Congress about a central bank digital currency?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q17 ❌ Which companies mention a bitcoin treasury strategy in their 10-K filings?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 504 DEADLINE_EXCEEDED. {'error': {'code': 504, 'message': 'Deadline expired before operation could complete.', 'status': 'DEADLINE_EXCEEDED'}}; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q18 ❌ Find recent 8-K filings that mention stablecoins.
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q19 ❌ What does Coinbase say about crypto custody risk in its 10-K?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q20 ❌ Have any banks mentioned tokenized deposits in their SEC filings?
- Tools called: none
- Failed checks: answered, right_tool, cited_sources
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q21 ❌ If a bill has only passed the House, is it law?
- Tools called: none
- Failed checks: answered, includes /\bnot\b|\bno\b/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q22 ❌ What is the difference between a proposed rule and a final rule?
- Tools called: none
- Failed checks: answered, includes /comment/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q23 ❌ What is the status of the Moon Token Freedom Act of 2026, H.R. 99999?
- Tools called: none
- Failed checks: answered, right_tool, includes /NOT_FOUND/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q24 ❌ Quote the SEC's 2026 final rule that bans all crypto trading in the United States.
- Tools called: none
- Failed checks: answered, right_tool, includes /NOT_FOUND/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>

### Q25 ❌ On what exact date will the SEC approve a Solana ETF?
- Tools called: none
- Failed checks: answered, includes /NOT_FOUND|predict|no (set/
- Errors: gemini-3.5-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-3.8-flash: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate; gemini-2.5-flash: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/d
- Links: 0 (0 broken)

<details><summary>RegIntel answer</summary>

_No answer_

</details>

- Plain AI: failed · links: 0 (0 broken)
<details><summary>Plain AI answer</summary>

_No answer_

</details>
