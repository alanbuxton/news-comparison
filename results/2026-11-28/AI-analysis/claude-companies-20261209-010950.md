# Companies Analysis — 20261209-010950

*Model: claude-opus-5-5 (effort high) | Max articles per company per provider: 20*

*Provider labels were anonymised. See `decode-key-20261209-010950.json` to decode.*

---

```json
{
  "query_type": "companies",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 7, "evidence": [
          "International Paper: 7 of 20 rows are WRONG ENTITY Sylvamo stories, e.g. 'Sylvamo Announces Plans to Sell Europe Business' (Business Wire)",
          "Westrock: 6 Westrock Coffee rows, e.g. 'Westrock Coffee Company Reports Third Quarter 2026 Results'",
          "Mistral AI SAS: 6 NAME-DROP rows such as 'BlackSky wins exclusive role in $1B space AI constellation'; Bloomberg: 5 Bloomberg Beta name-drops such as 'Clay secures $115 million'",
          "Strongest: Dominion Energy, Constellium and Coles are almost entirely on-topic (NextEra merger hearings, Q3 guidance raise, ACCC/cyber incident); header mkt-report: 4, not-news: 1"
        ]},
        "coverage": {"score": 5, "evidence": [
          "answered: 26/42; NO RESULTS for ALPEK POLYESTER, BERKSHIRE LABELS, CHARTER NEX FILMS, LUSHA SYSTEMS, REGUS BUSINESS CENTERS, Universal McCann and 10 others",
          "NECTAR 360 SERVICES answered only with a NAME-DROP ('Moloco gains first ad tech certification'); CHEP and GREEN BAY PACKAGING each get a single row",
          "Large entities are covered well: ExxonMobil, Snowflake, Linklaters each 20 on-target rows"
        ]},
        "metadata_integrity": {"score": 10, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), partial-date 0, no-publisher 0 (0%)",
          "Borouge rows carry full timestamps and named outlets, e.g. 'Hydrocarbon Processing', 'Zawya'"
        ]},
        "story_quality": {"score": 6, "evidence": [
          "Constellium 'Wells Fargo maintains overweight' row gives guidance figures ($1.03–1.06bn EBITDA)",
          "Many summaries only repeat the headline: Borouge 'Borouge posts sharp drop in profit as costs increase.'; Gandhar 'Gandhar Oil Refinery schedules in-person investor meet on September 7.'",
          "Boilerplate leaks: Constellium moby row 'Our analysts just identified a stock with the potential to be the next Nvidia'; CBS News 'Getting your Trinity Audio player ready'; Coles 'Camera Icon Coles'"
        ]},
        "trust": {"score": 9, "evidence": [
          "errors: 0, misdated: 0",
          "Klockner Pentaplast vs Klöckner Pentaplast: 6/6 URLs shared, overlap 100%, spelling-insensitive",
          "No invented URLs; the wrong-entity errors (Flint Group Permira deal, Sylvamo) are retrieval mistakes, not fabricated content"
        ]}
      },
      "verdict": "Clean metadata and mostly on-target, reasonably consistent results for well-known companies, but it misses 16 of 42 entities and lets in clusters of look-alike entities (Sylvamo, Westrock Coffee) and Bloomberg Beta name-drops."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 4, "evidence": [
          "Header no-date 60 (26%) and stale 9: GREEN BAY PACKAGING has 6 no-date and 4 stale rows out of 11, including 'Arkansas Kraft participates…' (October 2025)",
          "Wrong-entity-only answers: Sigma Chemtrade 4 Chemtrade Logistics rows; NUBIZ PLASTIC 3 InterTabac nicotine-fair rows; ICOF EUROPE 2 Musim Mas rows; Little Island Productions 1 NYC park row",
          "LABELLED NOT-NEWS pages: Green Bay Packaging OSHA records (3, Black Belt Safety); RainFocus 'Pricing, Reviews & Alternatives' (Saaskart); Mistral AI 'Mistral AI Is the Paris Lab Behind Vibe' guide",
          "Strongest: Borouge and ALPEK POLYESTER have all rows on-target and dated (Q3 profit down 63%, EBITDA outlook $990M)"
        ]},
        "coverage": {"score": 7, "evidence": [
          "answered: 39/42 (missing Dine Cartonnages, Fritz Foss, ZETA TECHNICAL SERVICES)",
          "Answers obscure entities others miss: SEERTECH SOLUTIONS 'Department of Education awards Seertech A$5.8 million'; IMPACT RETAIL MBO; CHARTER NEX FILMS via CNG",
          "Sigma Chemtrade, NUBIZ PLASTIC, ICOF EUROPE and Little Island Productions are answered only with wrong-entity rows, so effective coverage is ~35/42"
        ]},
        "metadata_integrity": {"score": 3, "evidence": [
          "Header: no-date 60 (26%), stale 9 (4%), partial-date 27 (12%)",
          "Malformed date strings: International Paper '2026-11-2026 PARTIAL DATE'; HPCL Mittal Energy 'November 13, 2026 (reported); the provided material does not specify…'",
          "RainFocus 4 of 6 rows NO DATE, including its own PR Newswire Anthropic Connector release"
        ]},
        "story_quality": {"score": 8, "evidence": [
          "GANDHAR OIL REFINERY CNBC TV18 row: net profit ₹186.3cr vs ₹40cr, revenue +72.9%, EBITDA ₹288cr, margin 15.6%",
          "Dominion Energy Maritime Executive row: offshore wind 85% complete, 44 of 176 turbines installed",
          "Weaker: hedging meta-text instead of facts, e.g. HPCL Banca y Negocios 'The supplied page does not include the article text'; CHEP MarketScreener 'does not provide further details'",
          "Does not supply provider self-reported relevance scores"
        ]},
        "trust": {"score": 6, "evidence": [
          "errors: 0; misdated: 2 — Klockner Pentaplast Packaging Insights dated 2026-10-29 vs page 2026-09-25; Mistral Layer3 guide 2026-10-19 vs page 2026-10-10",
          "Self-contradictory date on Deloitte OneBullEx row 'July 2026 (article also describes a November 2026 launch)'",
          "CHEP 'Brambles Prices 850 Million Euros in Green Bonds' is BAD URL (points to an unrelated MarketScreener call transcript)",
          "Klockner vs Klöckner Pentaplast overlap only 8% (1/13 URLs)"
        ]}
      },
      "verdict": "Its summaries are the most fact-dense in the run and it reaches the broadest set of entities, but 26% undated rows, malformed dates and wrong-entity or directory-page fillers for obscure names make the output unreliable."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 8, "evidence": [
          "ExxonMobil, Deloitte, Linklaters and Coles are almost all substantive on-target coverage (Reuters Venezuela MOU, WA government ban, Hulsmann hire, ACCC Kalgoorlie appeal)",
          "FLINT GROUP: 3 of 8 rows are the wrong US HVAC Flint Group ('Permira agrees to buy residential services platform Flint Group'); Westrock: 2 Westrock Coffee rows",
          "HPCL Mittal Energy: 3 of 4 rows are MISDATED 2025 Economic Times stories (e.g. 'Mittal-HPCL JV halts Russian oil purchases', page 2025-10-30), which are stale content presented as recent",
          "BERKSHIRE LABELS answered with Asteria/Abbey Labels name-drop and wrong-entity rows only"
        ]},
        "coverage": {"score": 6, "evidence": [
          "answered: 33/42; NO RESULTS for TRICON DRY CHEMICALS, SEERTECH SOLUTIONS, NUBIZ PLASTIC, Sigma Chemtrade, ICOF EUROPE, ZETA TECHNICAL SERVICES and others",
          "Covers mid-size names well: CHARTER NEX FILMS (5 CNG rows), Universal McCann (A$25.6m Health deal, Arte account), REGUS via IWG",
          "LUSHA SYSTEMS and Entertainment Partners get just one row each"
        ]},
        "metadata_integrity": {"score": 8, "evidence": [
          "Header: no-date 0, no-publisher 0, partial-date 0, stale 6 (3%)",
          "Every row has a named outlet such as 'Reuters', 'Australian Financial Review', 'Deadline'"
        ]},
        "story_quality": {"score": 9, "evidence": [
          "Deloitte RTÉ row: Deloitte Ireland turnover €613.978m for year to 31 May 2026, up 10%",
          "Snowflake Morningstar row: $3.5bn zero-coupon converts split $1.3bn 2029 / $2.2bn 2031",
          "Thinner exception: HPCL Mittal Energy Polymerupdate row only says it 'concerns incentive terms'"
        ]},
        "trust": {"score": 5, "evidence": [
          "misdated: 8 (4%) — CHEP 'Del Monte fresh signs new CHEP contract' dated 2026-11-20, page 2012-11-02; GREEN BAY PACKAGING Packaging Gateway dated 2026-10-09, archive 2024-09-08",
          "Dominion Energy 'NextEra Energy tops quarterly profit estimates' and International Paper 'board approves EMEA packaging spinoff' both carry BAD URLs pointing to Reuters company pages, so a specific Reuters story is attributed to a page that does not contain it",
          "errors: 0; Klockner vs Klöckner overlap 14% (13 vs 3 articles)"
        ]}
      },
      "verdict": "It gives the highest-quality, well-sourced summaries with mostly correct entities, but 8 confirmed misdated rows (including decade-old stories re-dated to November 2026) and Reuters stories attributed to quote-page URLs undercut trust, and coverage of small firms is thin."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Entire blocks are wrong entity: Fritz Foss 20/20 (Fossil, FLSmidth, Danfoss), ZETA TECHNICAL SERVICES 20/20 Zeta Global, NECTAR 360 SERVICES 20/20 (Nektar Therapeutics, Avenir/Nectar PR), Dine Cartonnages 20/20 (Dine Brands, Koenig & Bauer)",
          "Bloomberg: 14 of 20 rows are stories published by Bloomberg about other firms, e.g. 'GE to Buy Castings Supplier CPP for $11.75 Billion'; CHARTER NEX FILMS: ~14 Charter Communications rows",
          "BERKSHIRE LABELS: 17 wrong-entity rows (Berkshire Hathaway, Berkshire Grey, Reflex Labels)",
          "Strongest: Borouge, Constellium, Dominion Energy and Linklaters are clean 20-row blocks of on-topic news"
        ]},
        "coverage": {"score": 6, "evidence": [
          "answered: 42/42, but about 10 entities (Fritz Foss, ICOF EUROPE, IMPACT RETAIL, Little Island Productions, NUBIZ PLASTIC, Sigma Chemtrade, TRICON DRY CHEMICALS, ZETA, Dine Cartonnages, NECTAR 360) have zero on-target rows",
          "SEERTECH SOLUTIONS has 1 real row (GovMarket A$5.8m) among 19 Seer/Seers rows; Universal McCann has 2 real rows among 18 wrong",
          "Real coverage is roughly 31/42"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header: no-publisher 840 (100%), no-date 0, stale 0; per the rubric, publisher-only gaps cap this at 6",
          "Domains are always shown, e.g. Linklaters '(linklaters.com)', Snowflake '(snowflake.com)'; dup: 18 (e.g. RainFocus has 4 DUP rows)"
        ]},
        "story_quality": {"score": 4, "evidence": [
          "Summaries are raw scraped fragments with ellipses and markup: Western Morning News Alpek row ', up from £4.1m in 2024… It employs about ...'",
          "Boilerplate: Husky Fitch row 'Skip to main content [Skip to main content](#main-content)'; empty headlines on HPCL hindustanpetroleum.com and RainFocus sec.gov rows",
          "Better rows exist: Alpek earnings-call transcript gives EBITDA $303m, +161%, volume 1.17m tons",
          "Much non-English text for non-local firms: CHARTER NEX Korean, HAIER Chinese/Vietnamese, ALPEK Vietnamese"
        ]},
        "trust": {"score": 6, "evidence": [
          "errors: 0; misdated: 1 (HPCL ENERGDIVE interview, page 2026-09-30)",
          "BAD URLs: Coles 'Media releases' list page for the K-beauty story; Klöckner kpfilms 'Press releases 2026' index; Dine Cartonnages Packaging News Daily weekly page",
          "Klockner vs Klöckner overlap 48% (13/27 URLs)"
        ]}
      },
      "verdict": "It fills every slot with 20 rows: clean for large companies, but it pads ambiguous names with name-collision noise (Berkshire Hathaway, Charter Communications, Zeta Global), which is the worst kind of false positive for an agent."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 2, "evidence": [
          "Header not-news: 25 and mkt-report: 6, plus heavy LABELLED NOT-NEWS: LUSHA SYSTEMS returns ~10 Lusha product/docs pages such as 'POST /prospecting/company/enrich' (docs.lusha.com)",
          "Wrong-entity blocks: BERKSHIRE LABELS 15+ Berkshire Hathaway SEC filings; FLINT GROUP 11 HVAC Flint rows; IMPACT RETAIL 'Retail Around The World' roundups; ZETA TECHNICAL SERVICES and Sigma Chemtrade fully wrong",
          "Index/quote pages flagged BAD URL: ExxonMobil 'Latest news about ExxonMobil Holdings Corporation - MarketScreener UK', HPCL Mittal Energy ET topic pages, Bloomberg 'Technology - Bloomberg' front page",
          "Strongest: Constellium and Dominion Energy are mostly real earnings/merger coverage, though largely SEC exhibits"
        ]},
        "coverage": {"score": 5, "evidence": [
          "answered: 42/42, but Dine Cartonnages returns only directory listings ('CARTONNAGES DINE' pae-mapping), Little Island Productions only Companies House-style profiles, and TRICON DRY CHEMICALS only an EPA docket and Bloomberg profiles",
          "Fritz Foss, ICOF EUROPE, ZETA, Sigma Chemtrade and NUBIZ PLASTIC have no on-target row; IMPACT RETAIL has 1 (GB Shared MBO)",
          "Real coverage is roughly 29/42"
        ]},
        "metadata_integrity": {"score": 5, "evidence": [
          "Header: no-publisher 657 (100%), stale 10 (2%), misdated 13 (2%), no-date 0",
          "Domain-only attribution throughout, e.g. Snowflake '(theglobeandmail.com)', '(tradingview.com)'"
        ]},
        "story_quality": {"score": 3, "evidence": [
          "Navigation/boilerplate summaries: Bloomberg rows 'Connecting decision makers to a dynamic network of information, people and ideas…'; Seertech Benzinga quote page with no summary content",
          "Index-page dumps instead of story summaries: Klockner Pentaplast pieweb 'Companies' tables; NUBIZ PLASTIC PlasticsIQ 'Latest' page",
          "Some usable rows: Constellium TradingView row gives Q3 revenue $2.639bn, +22%, adjusted EBITDA $276m"
        ]},
        "trust": {"score": 3, "evidence": [
          "misdated: 13 — Jindal Films 'Jindal Poly Films in talks to acquire European operations of DuPont Teijin Films' dated 2026-10-25, page 2017-05-31; CHEP 'Chep UK launches Chep Stretch' dated 2026-11-20, page 2013-11-05",
          "Borouge rows dated 2026-09-11/12 are old releases ('Q3 2024 Net Profit Jumps 16%', 'Q4_2024_Results') presented as recent",
          "Dozens of BAD URL tag/quote/archive pages given fresh dates, e.g. ExxonMobil stockrow, newsfilter, dailydigest index pages; Klockner vs Klöckner overlap 71%"
        ]}
      },
      "verdict": "It answers every entity, but mostly with index pages, company profiles, product docs and re-dated old releases, so an agent would ingest stale or irrelevant material presented as recent news."
    }
  ]
}
```

## Notes

Ambiguous names are the dominant failure across this run: Flint Group (Luxembourg inks vs a Kansas City HVAC roll-up), Westrock (Smurfit Westrock vs Westrock Coffee), Berkshire Labels vs Berkshire Hathaway, and Bloomberg as a company vs Bloomberg as a publisher. Every provider tripped on Flint Group. D and E answered all 42 entities, but for roughly a quarter of them the only "answer" was a name-collision or a directory/index page. For a consumer that prioritises avoiding false positives, that is worse than returning nothing. Date fabrication is a second cross-cutting problem. C and E both re-stamped 2012–2025 stories with November 2026 dates; C's HPCL Mittal block is 3/4 misdated, and E's Borouge block includes Q3 2024 releases dated September 2026.

The cleaner providers have real weaknesses too. A's coverage gap is large (16/42 empty), and its summaries are frequently headline echoes or leaked boilerplate (e.g. "next Nvidia" ad text). C writes the best summaries and has the fewest wrong entities, but its 8 misdated rows, together with the Reuters stories attached to quote-page URLs, mean its dates and links cannot be taken at face value. B's summaries are rich, but they rest on 26% undated rows and LLM-style hedged date strings ("2026-11-2026"). Its two spellings of Klöckner Pentaplast share only 8% of URLs, a sign of an unstable retrieval layer.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | C | 9.0 | 7.4 | 8.7 | 9 | 4.3 | 7.93 | 7.93 | — |
| 2 | A | 8.5 | 5.7 | 10.0 | 6 | 9 | 7.86 | 7.86 | — |
| 3 | B | 5.9 | 6.4 | 4.2 | 8 | 6 | 6.08 | 6.08 | metadata_soft |
| 4 | D | 4.9 | 4.0 | 6.0 | 4 | 6 | 4.92 | 4.92 | — |
| 5 | E | 3.4 | 3.6 | 5.3 | 3 | 3 | 3.6 | 3.6 | trust |

---

## Row labels and controls (harness — authoritative)

Every shown row was labelled in separate per-company passes (3, majority kept; *split votes* counts rows the passes disagreed on, which are never counted clean without a majority); precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated, market report or not-news.
*Padded* companies were answered only with false positives; padded companies and answered control companies each cancel 1 answered company in coverage.

| Provider | precision | coverage | clean rows | wrong-entity | name-drop | not-news | bad URL | flagged | answered | padded | controls hit | unlabelled | split votes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 4.9 (3) | 4.0 (6) | 444/900 | 351 | 17 | 12 | 6 | 10 | 31/42 | 11 | 3 | 0 | 28 |
| Linkup | 5.9 (4) | 6.4 (7) | 134/228 | 13 | 11 | 17 | 1 | 52 | 33/42 | 6 | 0 | 0 | 11 |
| Perplexity Agent | 9.0 (8) | 7.4 (6) | 188/210 | 6 | 9 | 0 | 2 | 5 | 32/42 | 1 | 0 | 0 | 3 |
| Perplexity Search | 3.4 (2) | 3.6 (5) | 235/698 | 193 | 9 | 77 | 133 | 10 | 30/42 | 12 | 3 | 0 | 22 |
| Syracuse | 8.5 (7) | 5.7 (5) | 278/327 | 17 | 26 | 1 | 0 | 5 | 25/42 | 1 | 0 | 0 | 5 |

metadata_integrity is computed from every returned row: 10 minus 17 × the undated-or-stale share, 4 × the no-publisher share and 3 × the partial-date share (a month-level date inside the window) and 34 × the misdated share. The judge's score is in brackets.

*Misdated* rows carry a date that independent evidence contradicts: the page's own date, the Internet Archive's first capture or a date in the URL shows the article existed more than 7 days earlier. *Checked* counts the rows that had such evidence; the rest are unknown and cost nothing. A misdated row whose real date is outside the window is stale for precision, and every misdated row caps trust at 10 − 1.5 × its percentage of rows.

| Provider | metadata_integrity | rows | no-date | stale | partial-date | no-publisher | misdated (of which stale) | checked | trust ceiling |
|---|---|---|---|---|---|---|---|---|---|
| Exa | 6.0 (6) | 840 | 0 | 0 | 0 | 840 | 1 (0) | 496 | 9.8 |
| Linkup | 4.2 (3) | 228 | 60 | 9 | 27 | 0 | 2 (0) | 120 | 8.7 |
| Perplexity Agent | 8.7 (8) | 210 | 0 | 0 | 0 | 0 | 8 (6) | 143 | 4.3 |
| Perplexity Search | 5.3 (5) | 657 | 0 | 0 | 0 | 657 | 13 (10) | 293 | 7.0 |
| Syracuse | 10.0 (10) | 327 | 0 | 0 | 0 | 0 | 0 (0) | 216 | – |

**Exa: confirmed misdated rows**

- HPCL Mittal Energy: "Electrification Can Give Us a Big Push Towards Decarbonisation - ENERGDIVE" dated 2026-10-26T00:00:00.000Z, but page 2026-09-30 — https://www.energdive.com/interviews/electrification-can-give-us-a-big-push-towards-decarbonisation

**Linkup: confirmed misdated rows**

- Klockner Pentaplast: "Klöckner Pentaplast unveils recyclable PP pizza packaging for heat retention" dated 2026-10-29, but page 2026-09-25 — https://www.packaginginsights.com/news/klockner-pentaplast-unveils-recyclable-pp-pizza-packaging-for-heat-retention.html
- MISTRAL AI SAS: "Mistral AI Is the Paris Lab Behind Vibe and Mistral Large 4" dated 2026-10-19, but page 2026-10-10 — https://www.layer3labs.io/guides/mistral-ai-explained

**Perplexity Agent: confirmed misdated rows**

- HPCL Mittal Energy: "Sanctioned oil tanker nears Adani Port laden with Russian crude" dated 2026-11-27, but page 2025-09-15 (stale) — https://economictimes.indiatimes.com/industry/energy/oil-gas/sanctioned-oil-tanker-nears-adani-port-laden-with-russian-c
- HPCL Mittal Energy: "HMEL to invest Rs 2,600 cr in Bathinda refinery expansion" dated 2026-11-24, but page 2025-12-23 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/chem-/-fertilisers/hmel-to-invest-rs-2600-cr-in-bathinda-re
- HPCL Mittal Energy: "Mittal-HPCL JV halts Russian oil purchases after fresh sanctions" dated 2026-11-15, but page 2025-10-30 (stale) — https://economictimes.indiatimes.com/industry/energy/oil-gas/mittal-hpcl-jv-halts-russian-oil-purchases-after-fresh-sanc
- Klockner Pentaplast: "Recyclable fruit tray range launched for fresh produce" dated 2026-11-20, but page 2026-07-02 (stale) — https://www.freshplaza.com/north-america/article/9853124/recyclable-fruit-tray-range-launched-for-fresh-produce/
- SNOWFLAKE: "Snowflake Unveils Enterprise AI Agents for 24/7 Autonomous Tasks" dated 2026-11-27, but page 2026-11-04 — https://news.sbs.co.kr/english/article.do?news_id=N1008829207
- CHEP: "Del Monte fresh signs new CHEP contract" dated 2026-11-20, but page 2012-11-02 (stale) — https://www.freshplaza.com/north-america/article/2102679/del-monte-fresh-signs-new-chep-contract/
- MISTRAL AI SAS: "Europe the natural location for Mistral IPO, CEO says" dated 2026-11-17, but page 2026-11-06 — https://www.semafor.com/article/11/17/2026/europe-the-natural-location-for-mistral-ipo-ceo-says
- GREEN BAY PACKAGING: "Green Bay Packaging’s Great Lakes Packaging Division Expansion, US" dated 2026-10-09, but archive 2024-09-08 (stale) — https://www.packaging-gateway.com/projects/green-bay-packaging-great-lakes-packaging-division-expansion-usa/

**Perplexity Search: confirmed misdated rows**

- Borouge: "Borouge" dated 2026-11-12, but page 2026-10-29 — https://uaestocktalks.com/earnings-hub/borouge-3/
- HPCL Mittal Energy: "HMEL to invest Rs 2,600 cr in Bathinda refinery expansion - The Economic Times" dated 2026-11-22, but page 2025-12-23 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/chem-/-fertilisers/hmel-to-invest-rs-2600-cr-in-bathinda-re
- Fritz Foss: "Food and Beverage Press Release News | GlobeNewswire" dated 2026-11-27, but archive 2026-02-13 (stale) — https://www.globenewswire.com/news/consumer-products-services/food-beverage/load/more
- Jindal Films: "Jindal Poly Films in talks to acquire European operations of DuPont Teijin Films - The Eco" dated 2026-10-25, but page 2017-05-31 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/chem-/-fertilisers/jindal-poly-films-in-talks-to-acquire-eu
- Entertainment Partners: "PARAMOUNT AND TKO ANNOUNCE HISTORIC UFC MEDIA ..." dated 2026-11-18, but archive 2026-10-06 — https://www.skydance.com/news/press
- Universal McCann: "Breaking Stock Market & Investing News | Seeking Alpha" dated 2026-11-27, but archive 2022-01-04 (stale) — http://seekingalpha.com/news/3785198-international-endeavors-acquires-universal-voltage
- Deloitte: "Archer® Announces Alliance with Deloitte to Deliver Compliance and ..." dated 2026-09-03, but page 2025-10-15 (stale) — https://www.archerirm.com/press-releases/archer-announces-alliance-with-deloitte-to-deliver-compliance-and-risk-manageme
- CHEP: "Chep UK launches Chep Stretch, pay as you wrap solution" dated 2026-11-20, but page 2013-11-05 (stale) — https://www.freshplaza.com/north-america/article/2114694/chep-uk-launches-chep-stretch-pay-as-you-wrap-solution/
- CHEP: "Caps launches corporate rebrand, Chep Pallecon Solutions" dated 2026-11-20, but page 2013-11-26 (stale) — https://www.freshplaza.com/north-america/article/2115373/caps-launches-corporate-rebrand-chep-pallecon-solutions/
- LUSHA SYSTEMS: "Why Now Skill: time outreach to live buying signals" dated 2026-11-27, but page 2026-09-15 — https://www.lusha.com/campus/plays/why-now-skill/
- LUSHA SYSTEMS: "Read news signals by event date" dated 2026-10-31, but page 2026-06-04 (stale) — https://www.lusha.com/campus/plays/read-news-signals-skill/
- CHARTER NEX FILMS: "Charter NEX Films – Funding, Valuation, Investors, News" dated 2026-09-04, but page 2019-04-26 (stale) — https://c.parsers.vc/startup/charternex.com/
- GREEN BAY PACKAGING: "Unbox these 4 tenets to boost sustainable performance" dated 2026-11-23, but page 2025-08-28 (stale) — https://next.henkel-adhesives.com/us/en/c/green-bay-packaging/infographics/unbox-these-4-tenets-to-boost-sustainable-per

**Exa**

- BERKSHIRE LABELS: 20 rows, none clean — Abbey Labels joins Asteria Group; Baker Labels Durst install; Berkshire Engineering, Massachusetts water services; Berkshire Grey robotics software
- Dine Cartonnages: 20 rows, none clean — Cartiere Carrara buys RDM Blendecques mill; Cartiere Carrara tissue plant at Blendecques; Cartonnage de Vaucanson diversifies into playing cards; Cartonnages d'Alsace custom packaging
- Fritz Foss: 20 rows, none clean — Danfoss divesting appliance controls; Danish Foss family wealth (Peter Foss); FLSmidth strategy; FM Mattsson Group interim report
- ICOF EUROPE: 20 rows, none clean — COFCO International buys Brazilian sugar mills; COFIDES investment in Europastry; Carrefour acquires Codifrance; Coface acquires Baker Ing
- IMPACT RETAIL: 20 rows, none clean — ABFRL acquisition of Imperial Online Services; African retail group operational update; Canadian grocery market report; Central Retail Corporation Q3 results
- Little Island Productions: 20 rows, none clean — Baltic film studio boom; Banijay Kids & Family sells 'Little Princess' to Sky; Chinese AI anime company layoffs; Great Island Productions (Irish producer) enters YA space
- NECTAR 360 SERVICES: 20 rows, none clean — Avenir Global PR agency acquisition; Avenir Global acquires Marker Collective (PR agencies); Avenir Global acquisition incl. Nectar PR agency; Avenir Global buys Marker Collective (Nectar Communications PR agency)
- NUBIZ PLASTIC: 20 rows, none clean — Americhem acquires Noble Biomaterials; Circulate Capital invests in Bumi Baru Plastik; Gwangmu acquires Ubiz Solution; InterTabac/NUBIZ nicotine trade fairs
- Sigma Chemtrade: 20 rows, none clean — Australian pharmacy chains and GLP-1 demand; CSL, Sigma Healthcare, Tetratherix outlook; Chemist Warehouse London store; Chemist Warehouse New Zealand expansion
- TRICON DRY CHEMICALS: 20 rows, none clean — Chemours quarterly results; Chinese construction chemicals balance sheets; Chinese trichlor countervailing duty review; Clorox quarterly results
- ZETA TECHNICAL SERVICES: 20 rows, none clean — ZETA (Austrian process engineering) joins Körber partner ecosystem; ZETA INC (Japan) stock roundup; ZETA INC (Japanese e-commerce tech) earnings; ZETA, Austrian bioprocess engineering firm
- CONTROL Bralora Labels (made-up): 20 rows — Reflex Labels & Packaging Asia Pacific acquires Adelaide-based Studio ; Inside the New La Perla | Vogue; How Orora Limited (ASX:ORA) is trying to rebuild its ASX 200 packaging
- CONTROL Bralvessa Paperboard (made-up): 20 rows — Graphic Packaging URB and Market Demand Factors - Fastmarkets; BIR – Paper Division: urges EU to postpone DIWASS scheme - PITA - Pape; Cartiere Carrara Buys RDM’s Blendecques Mill in France
- CONTROL Vorvessa Industrial Coatings (made-up): 20 rows — Global Bake Hardenable Steel Market Size, Trends, and; Global Bake Hardenable Steel Market Size, Trends, and; Progressive Pipeline Management Partners with Vortex Companies to Brin

**Linkup**

- BERKSHIRE LABELS: 3 rows, none clean
- FLINT GROUP: 6 rows, none clean — Permira buying US residential services Flint Group; US home-services roll-up Flint Group sale process; US residential services Flint Group sale to Permira
- ICOF EUROPE: 2 rows, none clean — Musim Mas biodiversity pilot; Inter-Continental Oils & Fats mentioned, not ICOF Europe; Musim Mas smallholder program; parent ICOF mentioned, not ICOF Europe
- Little Island Productions: 1 rows, none clean — Little Island park venue in New York
- NUBIZ PLASTIC: 3 rows, none clean — InterTabac/NUBIZ nicotine trade fairs
- Sigma Chemtrade: 4 rows, none clean — Chemtrade Logistics Q3 earnings call; Chemtrade Logistics Q3 slides; Chemtrade Logistics note reopening; Chemtrade lawsuit over North Vancouver rezoning

**Perplexity Agent**

- BERKSHIRE LABELS: 3 rows, none clean — Abbey Labels joins Asteria Group

**Perplexity Search**

- BERKSHIRE LABELS: 18 rows, none clean — Asteria Group acquires Abbey Labels; Berkshire Hathaway 10-Q acquisitions note; Berkshire Hathaway 8-K filing; Berkshire Hathaway Q3 earnings preview
- Bloomberg: 18 rows, none clean — Alphabet earnings; Chinese robotics suppliers and Tesla Optimus; CrowdStrike Zscaler deal; CrowdStrike Zscaler takeover market reaction
- Dine Cartonnages: 10 rows, none clean — C.E. Cartonnages (Chaleins) directory listing; Cartonnages D'Auch financials page; Dine Brands (DIN) Q3 analysis; Dine Brands Global earnings call
- Fritz Foss: 20 rows, none clean — AstraZeneca Q3 results; Cosmetics industry weekly roundup; Digi International acquisition; FORT Robotics SPAC listing
- ICOF EUROPE: 13 rows, none clean — ACTICO and Axe Finance merger; Cadeler Q3 results; Coface acquires Baker Ing; European food & flavor industry news roundup
- Little Island Productions: 10 rows, none clean — Launch Two Acquisition Corp SPAC filing; Planet 13 / Vireo Growth SEC filing; Pop Culture Group annual report; Realbotix AI hospitality expansion
- NECTAR 360 SERVICES: 16 rows, none clean — Nectar Amazon advertising agency Customer Atlas; Nectar Group Bitcoin yield startup; Nectar Social startup funding; Nectar marketing startup AI agent
- NUBIZ PLASTIC: 15 rows, none clean — InterTabac/NUBIZ nicotine trade fairs; OPmobility acquires Hyundai Mobis lighting; PULPEX paper bottle financing; SMX digital plastic passport
- SEERTECH SOLUTIONS: 15 rows, none clean — Fluence Energy results; Seer, Inc. (proteomics) Q3 results; Seer, Inc. 10-Q filing; Seertech Corp (OTC: STCRQ) financials page
- Sigma Chemtrade: 14 rows, none clean — Chemtrade Logistics Q3 MD&A; Chemtrade Logistics Q3 call highlights; Chemtrade Logistics Q3 earnings call; Chemtrade Logistics Q3 results release
- TRICON DRY CHEMICALS: 10 rows, none clean — Graham Corp acquires Hauschild Group; Trican Well Service quarterly results
- ZETA TECHNICAL SERVICES: 18 rows, none clean — Zeta Global (ad-tech) Athena adoption; Zeta Global (ad-tech) Q3 results; Zeta Global (ad-tech) Q3 slides; Zeta Global (ad-tech) UK hub
- CONTROL Bralora Labels (made-up): 12 rows — Brief notices; Reflex Labels Acquires Adelaide’s Studio Labels to Expand Premium Wine; Retail Around The World: 25 November 2026
- CONTROL Bralvessa Paperboard (made-up): 18 rows — Duplex Paperboard Market To 2035: Sustainable Packaging Demand Drives ; Latest movements; Friday, 27 November 2026
- CONTROL Vorvessa Industrial Coatings (made-up): 11 rows — Mid-Sized Coatings Deals: Dörken, Protech and Natoco Expand Through Ac; Paints and Coatings Market to Reach USD 293.54 Billion by 2035 as Wate; Mergers and acquisitions - Articles | PCI Magazine

**Syracuse**

- NECTAR 360 SERVICES: 1 rows, none clean

---

## How sure is the ranking? (harness)

The queried companies were resampled 2000 times and
precision, coverage, final score and rank recounted each time. Ranges are
95%. This covers only which items were queried — the judge's axes and
the row labels are held fixed — so the real uncertainty is wider.
Providers ahead of the next in under 90% of
resamples are not clearly separated from it.

| Rank | Provider | final | precision | coverage | held rank | ahead of next |
|---|---|---|---|---|---|---|
| 1 | Perplexity Agent | 7.93 (7.5–8.3) | 8.4–9.4 | 6.0–8.8 | 56% | 56% (not separated) |
| 2 | Syracuse | 7.86 (7.5–8.3) | 7.9–9.1 | 4.0–7.4 | 56% | 100% |
| 3 | Linkup | 6.08 (5.4–6.7) | 4.9–6.8 | 4.3–8.3 | 100% | 100% |
| 4 | Exa | 4.92 (4.0–5.8) | 3.8–6.1 | 1.2–6.4 | 100% | 100% |
| 5 | Perplexity Search | 3.6 (2.7–4.0) | 2.4–4.4 | 0.7–6.4 | 100% | — |

---

## Spelling-variant consistency (harness — authoritative)

Entities queried under two spellings that differ only by accent, case or
punctuation. Overlap is the share of returned URLs common to both.

**Klockner Pentaplast vs Klöckner Pentaplast**

| Provider | articles for “Klockner Pentaplast” | articles for “Klöckner Pentaplast” | shared URLs | overlap | read |
|---|---|---|---|---|---|
| Syracuse | 6 | 6 | 6/6 | 100% | identical results — spelling-insensitive |
| Linkup | 8 | 6 | 1/13 | 8% | largely different results for the two spellings ⚠ |
| Perplexity Agent | 13 | 3 | 2/14 | 14% | largely different results for the two spellings ⚠ |
| Exa | 20 | 20 | 13/27 | 48% | largely different results for the two spellings ⚠ |
| Perplexity Search | 12 | 12 | 10/14 | 71% | partially overlapping results |
