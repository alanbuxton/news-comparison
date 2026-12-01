# Companies Analysis — 20261201-003131

*Model: claude-opus-5-5 (effort high) | Max articles per company per provider: 20*

*Provider labels were anonymised. See `decode-key-20261201-003131.json` to decode.*

---

```json
{
  "query_type": "companies",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 6, "evidence": [
          "Sigma Chemtrade: all 4 rows are WRONG ENTITY Chemtrade Logistics, e.g. 'Chemtrade prices US$146.7M note reopening'",
          "NUBIZ PLASTIC: all 3 rows are the InterTabac nicotine fair; Little Island Productions: only row is the New York park ('Little Island to Close Season With ALLEN GINSBERG AT 100')",
          "GREEN BAY PACKAGING: 3 Black Belt Safety OSHA records and an AssetWatch case study labelled not-news; RAINFOCUS: 3 of 6 rows are vendor profiles (Saaskart, Geo SIG AI MKT-REPORT, Walls.io)",
          "Strong items clean: Borouge 6/6 on-target ('Borouge reports 3 percent revenue increase to $1.4 billion'), ExxonMobil 7/7, Dominion Energy 8/8"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 39/42; no results for Dine Cartonnages, Fritz Foss, ZETA TECHNICAL SERVICES",
          "Answers for Sigma Chemtrade, NUBIZ PLASTIC and Little Island Productions contain only wrong-entity rows; ICOF EUROPE and BERKSHIRE LABELS only name-drops",
          "Found real items others missed: SEERTECH SOLUTIONS 'Department of Education awards Seertech A$5.8 million', TRICON DRY CHEMICALS Foreign Policy Journal RICO piece",
          "Klockner Pentaplast vs Klöckner Pentaplast overlap only 8% but both spellings returned on-target kp news"
        ]},
        "metadata_integrity": {"score": 3, "evidence": [
          "Header: no-date 60 (26%), stale 9 (4%), partial-date 27 (12%)",
          "BERKSHIRE LABELS: 3/3 rows [NO DATE]; GREEN BAY PACKAGING: 6 no-date and 4 stale of 11",
          "LUSHA SYSTEMS: 'Lusha Reaches $1.5 Billion Valuation' STALE>90d (November 2021)",
          "no-publisher: 0 (0%) — every row names an outlet"
        ]},
        "story_quality": {"score": 8, "evidence": [
          "GANDHAR OIL REFINERY: 'Q2 FY27 consolidated revenue of ₹1,847 crore and PAT of ₹186 crore, alongside a ₹21 crore exceptional charge'",
          "Dominion Energy: 'Coastal Virginia Offshore Wind was 85% complete, with 44 of 176 turbines installed'",
          "Weaker: HPCL Mittal Energy summaries hedge ('The supplied excerpt gives no further explanation'), Banca y Negocios row admits 'does not include the article text'"
        ]},
        "trust": {"score": 7, "evidence": [
          "Header errors: 0",
          "CHEP: BAD URL — 'Brambles Prices 850 Million Euros in Green Bonds' points to a MarketScreener shareholder-call transcript URL",
          "GREEN BAY PACKAGING: openPR market-report URL presented as 'Green Bay Packaging acquired SMC Packaging Group' (BAD URL)",
          "Malformed/self-contradicting date strings, e.g. International Paper '[2026-11-2026 PARTIAL DATE]', Deloitte 'July 2026 (article also describes a November 2026 launch)'"
        ]}
      },
      "verdict": "Rich, fact-dense summaries and mostly on-target hits for well-known companies, undermined by a 26% no-date share and confident answers built entirely from wrong-entity rows for obscure names."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 8, "evidence": [
          "FLINT GROUP: 3 of 8 rows are the US residential HVAC Flint Group ('Permira agrees to buy residential services platform Flint Group')",
          "Westrock: 2 of 8 rows are WRONG ENTITY Westrock Coffee ('Westrock Coffee shrinks third quarter loss')",
          "Clean sets: COLES 10 of 11 on-target (AFR, ABC, SMH), Snowflake 16/16, Deloitte 10/10 ('Deloitte banned from WA government work over AI-tarnished report')",
          "Name-drops limited: ExxonMobil 'Oil set for fourth monthly gain as Hormuz tanker attack', HPCL Mittal Energy 'Sanctioned oil tanker nears Adani Port'"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 33/42",
          "Missed entities with findable news: SEERTECH SOLUTIONS (A/C found the A$5.8m GovMarket award), TRICON DRY CHEMICALS",
          "Declined rather than guessing on Sigma Chemtrade, NUBIZ PLASTIC, Little Island Productions, ICOF EUROPE, ZETA TECHNICAL SERVICES",
          "Klockner Pentaplast vs Klöckner Pentaplast: 13 vs 3 articles, overlap 14%, both spellings answered with kp news"
        ]},
        "metadata_integrity": {"score": 10, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), partial-date 0 (0%)",
          "no-publisher 0 (0%): every row named, e.g. Dominion Energy 'Reuters', Coles 'Australian Financial Review'",
          "dup 0 across 210 articles"
        ]},
        "story_quality": {"score": 9, "evidence": [
          "COLES: 'Coles outlined a new strategy that includes opening 45 stores, refurbishing existing locations, expanding private-label'",
          "Snowflake: '$3.5 billion in zero-coupon convertible senior notes: $1.3 billion due in 2029 and $2.2 billion due in 2031'",
          "Thinner minority: Klöckner Pentaplast PIE 'This is a reported financial-risk …' and 'The item signals continued development'"
        ]},
        "trust": {"score": 8, "evidence": [
          "Header errors: 0",
          "DOMINION ENERGY: BAD URL — NextEra earnings story points to 'reuters.com/markets/companies/D.N/' company page",
          "International Paper: BAD URL — spinoff story points to 'reuters.com/company/international-paper-co/'",
          "GREEN BAY PACKAGING: Packaging Gateway project page for a project 'completed in July 2025' carries a 2026-10-09 date"
        ]}
      },
      "verdict": "The cleanest set in the run — strong outlets, complete metadata and specific summaries — at the cost of skipping nine entities, two of which had real news."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Fritz Foss, ICOF EUROPE, IMPACT RETAIL, NUBIZ PLASTIC, ZETA TECHNICAL SERVICES, Sigma Chemtrade: 20/20 wrong-entity each (e.g. 'Zeta Global Reports 21st Consecutive Beat and Raise Quarter')",
          "Bloomberg: 15 of 20 are unrelated Bloomberg-authored stories ('GE to Buy Castings Supplier CPP for $11.75 Billion')",
          "CHARTER NEX FILMS: 13 of 20 are Charter Communications, incl. Korean-language 'zerowiz' and tradingkey rows",
          "Good end: Dominion Energy 20/20 and Gandhar Oil Refinery 20/20 on-target"
        ]},
        "coverage": {"score": 6, "evidence": [
          "Header answered: 42/42, but roughly 10 entities answered only with noise (Dine Cartonnages, Little Island Productions, NECTAR 360 SERVICES all wrong-entity)",
          "Real hits for hard names: SEERTECH SOLUTIONS GovMarket A$5.8m deal, Universal McCann 'Health awards Universal McCann A$25.6m'",
          "Klockner Pentaplast vs Klöckner Pentaplast overlap 48% — largely different results"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header: no-publisher 840 (100%), domain only, e.g. Borouge 'NO PUBLISHER ⚠ (thenationalnews.com)'",
          "no-date 0 (0%), stale 0 (0%), partial-date 0",
          "dup 18 (2%), e.g. RAINFOCUS 4 dups of the Anthropic Connector release (not counted as metadata)"
        ]},
        "story_quality": {"score": 4, "evidence": [
          "Husky Technologies: Fitch row summary is boilerplate 'Skip to main content [Skip to main content](#main-content) **'",
          "Most summaries are mid-sentence scrape fragments, e.g. Borouge 'and AD Ports Group signed an agreement to study the concept … ,where shi…'",
          "Some usable: ALPEK POLYESTER Investing.com 'Comparable EBITDA rose 100% year over year to $276 million'"
        ]},
        "trust": {"score": 5, "evidence": [
          "Header errors: 0",
          "Old content stamped current: REGUS 'Regus sees office space boost' dated 2026-09-17 but text says 'Published September 2011'; ICOF EUROPE MPOB item dated 2026-11-28 with text '24-08-2015'",
          "BAD URL index pages: COLES 'Media releases | Coles Group', Klockner Pentaplast 'Press releases 2026'",
          "HPCL Mittal Energy row with empty title (hindustanpetroleum.com) and SEC exhibits titled 'Document', 'EX-99.1'"
        ]}
      },
      "verdict": "Answers every name with exactly 20 rows, which buries genuinely good results for large companies under fuzzy-name noise, scraped-fragment summaries and no publisher names."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Header: not-news 25 (4%), mkt-report 6, plus many labelled profiles — LUSHA SYSTEMS 13 of 15 are docs.lusha.com, alion.io or product pages",
          "BERKSHIRE LABELS: 18/18 wrong entity or bad URL (Berkshire Hathaway 8-K, 'Inside Berkshires portfolio'); IMPACT RETAIL 19 of 20 retail roundups",
          "Bloomberg: 17 of 18 are Bloomberg-authored deals, videos or index pages ('CrowdStrike Reaches $44 Billion Cyber Deal for Zscaler')",
          "Good end: Constellium 18 of 19 on-target, Dominion Energy 17 of 18"
        ]},
        "coverage": {"score": 6, "evidence": [
          "Header answered: 42/42, but ~11 entities have no relevant row (Little Island Productions, Sigma Chemtrade, ZETA TECHNICAL SERVICES, TRICON DRY CHEMICALS profiles only)",
          "SEERTECH SOLUTIONS answered only via a labelled-not-news GovMarket contract page and OTC 'Seertech Corp' quotes",
          "Klockner Pentaplast vs Klöckner Pentaplast overlap 71% — partially overlapping"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header: no-publisher 657 (100%), e.g. Westrock 'NO PUBLISHER ⚠ (rte.ie)'",
          "no-date 0, stale 0, partial-date 0",
          "dup 18 (3%), e.g. Klöckner Pentaplast elevenflo chapter 11 item duplicated"
        ]},
        "story_quality": {"score": 3, "evidence": [
          "Universal McCann: Seeking Alpha row summary is 'Breaking Stock Market & Investing News | Seeking Alpha # Breaking Stock Market News'",
          "Bloomberg index rows repeat site tagline 'Connecting decision makers to a dynamic network of information'",
          "Better: Constellium stocktitan 'Q3 2026 revenue of $2.639 billion, up 22% year over year … net income of $119 million'"
        ]},
        "trust": {"score": 3, "evidence": [
          "Header errors: 0, but well over 100 BAD URL rows; HPCL Mittal Energy 13 of 18 are Economic Times topic/tag pages",
          "Old items re-dated as current: Borouge 'Q3 2024 Net Profit Jumps 16% YoY' dated 2026-09-11; Jindal Films 'in talks to acquire European operations of DuPont Teijin Films' dated 2026-10-25",
          "Jindal Films JPFL row dated 2026-10-31 whose text says 'New Delhi, 21st August 2024'"
        ]}
      },
      "verdict": "Covers every name but fills results with index pages, company profiles and old articles re-stamped with recent dates, so neither its relevance nor its dates can be relied on."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 7, "evidence": [
          "International Paper: 7 of 20 rows are WRONG ENTITY Sylvamo ('Sylvamo Announces Plans to Sell Europe Business')",
          "Westrock: 6 of 20 rows are Westrock Coffee ('Westrock Coffee Company Reports Third Quarter 2026 Results')",
          "Bloomberg: 5 name-drops (Bloomberg Beta investor lists) and an einpresswire MKT-REPORT row",
          "Clean sets: ExxonMobil 19 of 20, Constellium 20/20, Linklaters 18 of 20 deal announcements"
        ]},
        "coverage": {"score": 4, "evidence": [
          "Header answered: 26/42",
          "Missed entities with clear news: ALPEK POLYESTER, CHARTER NEX FILMS, LUSHA SYSTEMS, REGUS BUSINESS CENTERS, Universal McCann",
          "Thin answers: CHEP, GREEN BAY PACKAGING, RAINFOCUS one row each; NECTAR 360 SERVICES only a name-drop",
          "Klockner Pentaplast vs Klöckner Pentaplast: 6 vs 6, overlap 100% — spelling-insensitive"
        ]},
        "metadata_integrity": {"score": 10, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), partial-date 0",
          "no-publisher 0 (0%): named outlets, e.g. Dominion Energy 'CBS 6 News Richmond WTVR'",
          "dup 0 across 327 articles"
        ]},
        "story_quality": {"score": 5, "evidence": [
          "Many summaries only restate the headline: Borouge 'Borouge posts sharp drop in profit as costs increase.'; Klöckner Pentaplast 'Klöckner Pentaplast Launches Expanded Polypropylene Pizza Packaging.'",
          "Every row carries a role tag such as '[Borouge International: location_added_by]' that adds no information",
          "Better minority: Dominion Energy UPI 'closed its antitrust investigation into NextEra Energy's $66.8 billion acquisition'"
        ]},
        "trust": {"score": 8, "evidence": [
          "Header errors: 0; no BAD URL labels",
          "Role labels contradicted by rows: Mistral AI tagged 'vendor' on 'French Tech Prowess Mints Billionaires'; Linklaters tagged 'target' on its Hg advisory deal",
          "HAIER: Slovak headline 'Haier oznamuje globálne partnerstvo s UEFA' paired with an IFA 2026 summary",
          "Some low-grade aggregator sources (Head Topics, UA.NEWS) for Coles and Mistral AI"
        ]}
      },
      "verdict": "Clean metadata, real URLs and spelling-robust results, but it silently misses 16 of 42 companies and many summaries simply repeat the headline."
    }
  ]
}
```

## Notes

The clearest pattern is volume versus discipline. C and D answered all 42 names, but for obscure or ambiguous queries they fuzzy-matched to whatever shared a token: Berkshire Hathaway for Berkshire Labels, Zeta Global for Zeta Technical Services, Charter Communications for Charter Nex Films, and Sigma Healthcare or Chemtrade for Sigma Chemtrade. "Bloomberg" pulled in stories written by Bloomberg rather than stories about it. D is the more worrying of the two. Its uniform midnight timestamps hide crawl dates: Borouge 2024 results and a years-old DuPont Teijin story both pass as recent, so the absence of date flags in its header overstates how trustworthy its dates are. The flat-Westrock / Westrock Coffee and residential-HVAC Flint Group collisions hit every provider, including the best ones.

B looks strongest on these axes, but it skipped nine entities, including Seertech and Tricon, which other providers showed had real news. Several of its Plastics Information Europe and Packaging Gateway rows also carry recent dates on what look like older pages. A has the best fact-density for mid-size industrials, but its 26% no-date share and its wrong-entity-only answers for Sigma, NUBIZ and Little Island are real liabilities for an agent consumer. E is the most robust provider across spelling variants, but coverage of 26/42 is a hard ceiling.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | B | 9.1 | 7.4 | 10.0 | 9 | 8 | 8.71 | 8.71 | — |
| 2 | E | 8.5 | 5.2 | 10.0 | 5 | 8 | 7.46 | 7.46 | — |
| 3 | A | 5.8 | 6.4 | 4.5 | 8 | 7 | 6.24 | 6.24 | metadata_soft |
| 4 | C | 4.9 | 4.0 | 6.0 | 4 | 5 | 4.76 | 4.76 | — |
| 5 | D | 3.5 | 3.6 | 6.0 | 3 | 3 | 3.74 | 3.74 | trust |

---

## Row labels and controls (harness — authoritative)

Every shown row was labelled in separate per-company passes (3, majority kept; *split votes* counts rows the passes disagreed on, which are never counted clean without a majority); precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated, market report or not-news.
*Padded* companies were answered only with false positives; padded companies and answered control companies each cancel 1 answered company in coverage.

| Provider | precision | coverage | clean rows | wrong-entity | name-drop | not-news | bad URL | flagged | answered | padded | controls hit | unlabelled | split votes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 4.9 (3) | 4.0 (6) | 445/900 | 351 | 15 | 13 | 6 | 10 | 31/42 | 11 | 3 | 0 | 20 |
| Linkup | 5.8 (6) | 6.4 (7) | 132/228 | 11 | 15 | 16 | 2 | 52 | 33/42 | 6 | 0 | 0 | 10 |
| Perplexity Agent | 9.1 (8) | 7.4 (7) | 192/210 | 6 | 10 | 0 | 2 | 0 | 32/42 | 1 | 0 | 0 | 3 |
| Perplexity Search | 3.5 (3) | 3.6 (6) | 242/698 | 193 | 9 | 77 | 131 | 5 | 30/42 | 12 | 3 | 0 | 33 |
| Syracuse | 8.5 (7) | 5.2 (4) | 277/327 | 17 | 27 | 1 | 0 | 5 | 24/42 | 2 | 0 | 0 | 7 |

metadata_integrity is computed from every returned row: 10 minus 17 × the undated-or-stale share, 4 × the no-publisher share and 3 × the partial-date share (a month-level date inside the window). The judge's score is in brackets.

| Provider | metadata_integrity | rows | no-date | stale | partial-date | no-publisher |
|---|---|---|---|---|---|---|
| Exa | 6.0 (6) | 840 | 0 | 0 | 0 | 840 |
| Linkup | 4.5 (3) | 228 | 60 | 9 | 27 | 0 |
| Perplexity Agent | 10.0 (10) | 210 | 0 | 0 | 0 | 0 |
| Perplexity Search | 6.0 (6) | 657 | 0 | 0 | 0 | 657 |
| Syracuse | 10.0 (10) | 327 | 0 | 0 | 0 | 0 |

**Exa**

- BERKSHIRE LABELS: 20 rows, none clean — Abbey Labels joins Asteria Group; Baker Labels Durst install; Berkshire Engineering, Massachusetts water services; Berkshire Grey robotics
- Dine Cartonnages: 20 rows, none clean — Cartiere Carrara buys RDM Blendecques mill; Cartiere Carrara tissue plant at Blendecques; Cartonnage de Vaucanson playing cards diversification; Cartonnage sector wage agreement extension notice
- Fritz Foss: 20 rows, none clean — Danfoss divesting Appliance Controls; Danish Foss family fortune (Peter Foss); FLSmidth strategy; FM Mattsson Group interim report
- ICOF EUROPE: 20 rows, none clean — COFCO International buying Brazilian sugar mills; COFIDES investment in Europastry; Carrefour acquiring Codifrance; Coface acquiring Baker Ing
- IMPACT RETAIL: 20 rows, none clean — ABFRL acquisition of Imperial Online Services; African retail group operational update; Canadian grocery Q3 report; Central Retail Corporation Q3 results
- Little Island Productions: 20 rows, none clean — Baltic film studio boom; Banijay Kids & Family 'Little Princess' sale to Sky; Chinese AI anime company layoffs; Great Island Productions (Irish producer) YA option
- NECTAR 360 SERVICES: 20 rows, none clean — Avenir Global PR agency acquisition; Avenir Global acquiring Marker Collective (Nectar Communications PR); Avenir Global acquiring Marker Collective (Nectar PR agency); Avenir buying Nectar PR agency
- NUBIZ PLASTIC: 20 rows, none clean — Americhem acquires Noble Biomaterials; Circulate Capital invests in Bumi Baru Plastik; Gwangmu acquires Ubiz Solution; Lubrizol medical TPU production in China
- Sigma Chemtrade: 20 rows, none clean — Australian pharmacy chains and GLP-1 sales; CSL, Sigma Healthcare and Tetratherix outlook; Chemist Warehouse London store; Chemist Warehouse NZ expansion (Sigma Healthcare)
- TRICON DRY CHEMICALS: 20 rows, none clean — Chemours quarterly results; Chinese construction chemicals company finances; Chinese soda ash imports hurting Wyoming trona industry; Clorox quarterly results
- ZETA TECHNICAL SERVICES: 20 rows, none clean — Austrian ZETA joins Körber partner ecosystem; Austrian bioprocess engineer ZETA visits BeneMeat; ZETA Inc (Japan) earnings; ZETA Inc (Japan) recommend engine at Bookoff
- CONTROL Bralora Labels (made-up): 20 rows — Reflex Labels & Packaging Asia Pacific acquires Adelaide-based Studio ; Inside the New La Perla | Vogue; How Orora Limited (ASX:ORA) is trying to rebuild its ASX 200 packaging
- CONTROL Bralvessa Paperboard (made-up): 20 rows — Graphic Packaging URB and Market Demand Factors - Fastmarkets; BIR – Paper Division: urges EU to postpone DIWASS scheme - PITA - Pape; Cartiere Carrara Buys RDM’s Blendecques Mill in France
- CONTROL Vorvessa Industrial Coatings (made-up): 20 rows — Global Bake Hardenable Steel Market Size, Trends, and; Global Bake Hardenable Steel Market Size, Trends, and; Progressive Pipeline Management Partners with Vortex Companies to Brin

**Linkup**

- BERKSHIRE LABELS: 3 rows, none clean
- FLINT GROUP: 6 rows, none clean — Permira buying US residential HVAC Flint Group; Permira stake in residential services Flint Group; Sale process of home-services roll-up Flint Group
- ICOF EUROPE: 2 rows, none clean
- Little Island Productions: 1 rows, none clean — Little Island park in New York, performance season
- NUBIZ PLASTIC: 3 rows, none clean — NUBIZ nicotine trade fair at InterTabac
- Sigma Chemtrade: 4 rows, none clean — Chemtrade Logistics Q3 earnings call; Chemtrade Logistics Q3 slides; Chemtrade Logistics note reopening; Chemtrade lawsuit over North Vancouver rezoning

**Perplexity Agent**

- BERKSHIRE LABELS: 3 rows, none clean — Abbey Labels joins Asteria Group

**Perplexity Search**

- BERKSHIRE LABELS: 18 rows, none clean — Asteria Group acquires Abbey Labels; Berkshire Hathaway 10-Q filing; Berkshire Hathaway 8-K filing; Berkshire Hathaway Q3 earnings
- Bloomberg: 18 rows, none clean — Alphabet earnings; Chinese robotics suppliers and Tesla Optimus; CrowdStrike in talks to buy Zscaler; CrowdStrike's $44B deal for Zscaler
- Dine Cartonnages: 10 rows, none clean — C.E. Cartonnages (Chaleins) directory listing; Cartonnages D'Auch financials profile; Dine Brands (DIN) Q3 analysis; Dine Brands Global earnings call
- Fritz Foss: 20 rows, none clean — AstraZeneca Q3 results; Digi International acquisition; FORT Robotics listing; Fiserv stock
- ICOF EUROPE: 13 rows, none clean — ACTICO and Axe Finance merger; Cadeler Q3 results; Coface acquiring Baker Ing; European food & flavor industry news roundup
- Little Island Productions: 10 rows, none clean — Launch Two Acquisition Corp SEC merger filing; Planet 13 / Vireo Growth SEC filing; Pop Culture Group 20-F filing; Realbotix AI hospitality expansion
- NECTAR 360 SERVICES: 16 rows, none clean — Nectar Amazon advertising partner Customer Atlas; Nectar Group Bitcoin yield startup; Nectar Social startup funding; Nectar agentic growth OS startup (influencer marketing)
- NUBIZ PLASTIC: 15 rows, none clean — NUBIZ nicotine trade fair at InterTabac; OPmobility acquires Hyundai Mobis lighting; PULPEX paper bottle funding; SMX digital plastic passport
- SEERTECH SOLUTIONS: 15 rows, none clean — Fluence Energy financial results; Seer, Inc. (proteomics, Redwood City) Q3 results; Seer, Inc. 10-Q filing; Seertech Corp (OTC: STCRQ) financials page
- Sigma Chemtrade: 14 rows, none clean — Chemtrade Logistics Q3 MD&A; Chemtrade Logistics Q3 call highlights; Chemtrade Logistics Q3 earnings call; Chemtrade Logistics Q3 results release
- TRICON DRY CHEMICALS: 10 rows, none clean — Graham Corp acquires Hauschild Group; Trican Well Service quarterly results
- ZETA TECHNICAL SERVICES: 18 rows, none clean — Zeta Global 10-Q; Zeta Global Athena adoption; Zeta Global AthenaOS launch; Zeta Global London hub
- CONTROL Bralora Labels (made-up): 12 rows — Brief notices; Reflex Labels Acquires Adelaide’s Studio Labels to Expand Premium Wine; Retail Around The World: 25 November 2026
- CONTROL Bralvessa Paperboard (made-up): 18 rows — Duplex Paperboard Market To 2035: Sustainable Packaging Demand Drives ; Latest movements; Friday, 27 November 2026
- CONTROL Vorvessa Industrial Coatings (made-up): 11 rows — Mid-Sized Coatings Deals: Dörken, Protech and Natoco Expand Through Ac; Paints and Coatings Market to Reach USD 293.54 Billion by 2035 as Wate; Mergers and acquisitions - Articles | PCI Magazine

**Syracuse**

- Jindal Films: 1 rows, none clean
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
| 1 | Perplexity Agent | 8.71 (8.3–9.1) | 8.7–9.5 | 6.0–8.8 | 100% | 100% |
| 2 | Syracuse | 7.46 (7.0–7.9) | 7.9–9.1 | 3.6–6.9 | 100% | 100% |
| 3 | Linkup | 6.24 (5.5–6.8) | 4.7–6.8 | 4.3–8.3 | 100% | 100% |
| 4 | Exa | 4.76 (3.9–5.6) | 3.8–6.1 | 1.2–6.4 | 100% | 100% |
| 5 | Perplexity Search | 3.74 (2.9–4.0) | 2.5–4.5 | 0.7–6.4 | 100% | — |

---

## Spelling-variant consistency (harness — authoritative)

Entities queried under two spellings that differ only by accent, case or
punctuation. Overlap is the share of returned URLs common to both.

**Klockner Pentaplast vs Klöckner Pentaplast**

| Provider | articles for “Klockner Pentaplast” | articles for “Klöckner Pentaplast” | shared URLs | overlap | read |
|---|---|---|---|---|---|
| Linkup | 8 | 6 | 1/13 | 8% | largely different results for the two spellings ⚠ |
| Perplexity Agent | 13 | 3 | 2/14 | 14% | largely different results for the two spellings ⚠ |
| Exa | 20 | 20 | 13/27 | 48% | largely different results for the two spellings ⚠ |
| Perplexity Search | 12 | 12 | 10/14 | 71% | partially overlapping results |
| Syracuse | 6 | 6 | 6/6 | 100% | identical results — spelling-insensitive |
