# Companies Analysis — 20261029-033328

*Model: claude-opus-5-5 (effort high) | Max articles per company per provider: 20*

*Provider labels were anonymised. See `decode-key-20261029-033328.json` to decode.*

---

```json
{
  "query_type": "companies",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 8, "evidence": [
          "ZETA TECHNICAL SERVICES: all 6 rows are Zeta Global (e.g. 'Why Zeta Global Keeps Buying Companies'), labelled WRONG ENTITY",
          "Westrock: 4 of 8 rows are Westrock Coffee (e.g. 'Westrock Coffee Closes Upsized $600MM Credit Facility Refinancing')",
          "Little Island Productions: its only row is the BBC 'Onwards and Sideways' trailer, labelled WRONG ENTITY",
          "ExxonMobil: 11 clean on-target rows, mostly Reuters (e.g. 'ExxonMobil awards $1.1 billion in contracts for Mozambique's Rovuma LNG project')"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 35/42; NO RESULTS for BERKSHIRE LABELS, Dine Cartonnages, NUBIZ PLASTIC, SEERTECH SOLUTIONS, TRICON DRY CHEMICALS, Sigma Chemtrade, Fritz Foss",
          "IMPACT RETAIL answered with a real story: 'Management buyout completed at Impact Retail Group' (Lancashire Business View)",
          "Klockner/Klöckner Pentaplast: both spellings answered, but only 29% URL overlap"
        ]},
        "metadata_integrity": {"score": 10, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), no-publisher 0 (0%), dup 0",
          "Borouge: every row carries a date and named outlet, e.g. 'Oil & Gas News (OGN)', 'Hydrocarbon Processing'"
        ]},
        "story_quality": {"score": 9, "evidence": [
          "Alpek Polyester: 'comparable EBITDA of $276 million, up 101%' with revenue of $2.179bn, specific beyond the headline",
          "Deloitte: the FRC fine summary names the £6.05m penalty and the 2016–2020 Go-Ahead audits",
          "ICOF EUROPE: even a thin hit describes ICOF Europe as 'a Musim Mas Group member responsible for marketing…'"
        ]},
        "trust": {"score": 8, "evidence": [
          "Header errors: 0",
          "CHEP: 'CHEP Wins Lower Court Ruling…' links to a palletprofile articlelist.asp index page, labelled BAD URL",
          "GANDHAR OIL REFINERY: acquittal story points to scanx.trade/stock-news/gandhar-oil-refinery-ltd, a stock page, labelled BAD URL; COLES and FLINT GROUP each have one more BAD URL"
        ]}
      },
      "verdict": "Clean, fully dated and attributed rows with rich summaries; the weak spots are ambiguous names (Zeta, Westrock, Little Island), where it confidently returns the wrong company, plus 7 unanswered small firms."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 5, "evidence": [
          "ZETA TECHNICAL SERVICES: all 6 rows wrong entity or not-news, e.g. 'Zeta Global to buy Senso' and a ZETA Group pharma contractor profile",
          "FLINT GROUP: 2 of 3 rows are the US HVAC platform ('Flint Group launches sale process', HomePros News)",
          "Linklaters: undated old items such as 'Linklaters points to US growth as turnover climbs 11% to exceed £2.3bn' (FY25) and Legal Cheek's 2025/11 'AI lawyer' piece",
          "COLES: 4 clean FY26 rows (e.g. ABC 'Coles reports $1.1b annual profit')"
        ]},
        "coverage": {"score": 6, "evidence": [
          "Header answered: 36/42, but International Paper, GANDHAR OIL REFINERY and GREEN BAY PACKAGING returned nothing",
          "IMPACT RETAIL and Dine Cartonnages answered only with wrong-entity or not-news rows (Impact International, SEPEM exhibitor profile)",
          "Klockner/Klöckner Pentaplast: 0% URL overlap between the two spellings"
        ]},
        "metadata_integrity": {"score": 2, "evidence": [
          "Header: no-date 91 (59%), the severe failure mode",
          "HAIER: 7 of 7 rows NO DATE, including 'Haier's Remarkable Overseas Advancements in 2024'",
          "HPCL Mittal Energy: 5 of 5 NO DATE; Linklaters: 9 of 10 NO DATE"
        ]},
        "story_quality": {"score": 7, "evidence": [
          "Linklaters: 'revenue rose 7% to £2.47 billion and pre-tax profit increased 12% to £1.2 billion'",
          "NECTAR 360 SERVICES: summary concedes the source 'does not include the article's content or publication date'",
          "ExxonMobil: H&P FlexRobotics row says the listing 'does not provide further details'"
        ]},
        "trust": {"score": 6, "evidence": [
          "Header errors: 0",
          "Universal McCann: 'UM lands global Mark Anthony Brands media account' links to mediaweek.com.au/tag/um, flagged NOT-NEWS and BAD URL",
          "IMPACT RETAIL: impactcommerce.com/type/news-en archive row, labelled BAD URL",
          "CBS News: undated rows such as 'FCC approves Paramount-Skydance merger' resurface old stories, and the missing dates hide that from the caller"
        ]}
      },
      "verdict": "Summaries are informative, but 59% undated rows conceal stale content, and the provider still falls into wrong-entity traps (Flint, Zeta, Westrock) while missing major names like International Paper."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 2, "evidence": [
          "Header: not-news 89 (11%), dup 43, mkt-report 4",
          "BERKSHIRE LABELS: 20 of 20 rows are Berkshire Hathaway or Berkshire Residential, or BAD URL MarketScreener lists",
          "Dine Cartonnages / Fritz Foss / NUBIZ PLASTIC: almost entirely index pages such as 'Business News Today: Funding, M&A, Launches | News for…' (newsforagent.com) and PR Newswire list pages",
          "Klöckner Pentaplast: by contrast, largely on-target Avantium PEF coverage (e.g. packaginginsights.com)"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 42/42",
          "Entities like SEERTECH SOLUTIONS, ICOF EUROPE and Sigma Chemtrade are answered only with junk (Law360 M&A index pages, Icon Facilitators, Chemtrade/Sigma Healthcare)",
          "Klockner/Klöckner Pentaplast: 60% URL overlap"
        ]},
        "metadata_integrity": {"score": 5, "evidence": [
          "Header: no-date 0, stale 0, no-publisher 840 (100%)",
          "Domains are present but no outlet name on any row, e.g. ALPEK 'NO PUBLISHER ⚠ (riotimesonline.com)'"
        ]},
        "story_quality": {"score": 3, "evidence": [
          "ExxonMobil: MarketScreener table dumps like '|Jul. 31|ExxonMobil Announces Second-Quarter 2026 Results|BU|'",
          "CHARTER NEX FILMS: TradingView row reads 'Get unlimited access to articles from Reuters…'",
          "Bloomberg: 'The article you requested is only available for Bloomberg Professional Service subscribers.'",
          "DOMINION ENERGY: decent ledes on Investing.com rows ('operating earnings of $0.79 a share, ahead of Wall Street's $0.75')"
        ]},
        "trust": {"score": 3, "evidence": [
          "Header errors: 0, but dozens of BAD URL index/tag pages (e.g. CBS News: cbs.dk Copenhagen Business School news pages)",
          "HPCL Mittal Energy: decades-old ET printarticles ('HPCL-Mittal JV plans Rs 2000 crore IPO') stamped 2026-10-24",
          "Jindal Films: 'in talks to acquire European operations of DuPont Teijin Films' stamped 2026-10-25",
          "Deloitte: malformed URL 'global-revenue-announcement.html.%20Accessed%2015%20July%202026..html'"
        ]}
      },
      "verdict": "Returns 20 rows for every entity no matter what, so good coverage of large companies is buried under index pages, wrong entities, scraped tables and misdated old articles."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 7, "evidence": [
          "Bloomberg: 7 of 20 are NAME-DROP, e.g. Bloomberg Beta as investor in 'Clay Raises $115M…'",
          "COLES: Buc-ee's vs Coles IP Holdings (2 rows) and 'Elite Gymnast Ali Coles…' are WRONG ENTITY, plus the 'COLES K-BEAUTY HAMPER GIVEAWAY' not-news row",
          "Westrock: 4 Westrock Coffee rows among 20",
          "DOMINION ENERGY: 20 on-target merger and regulatory rows (e.g. 'Commission staff urges rejection of Dominion merger as proposed')"
        ]},
        "coverage": {"score": 4, "evidence": [
          "Header answered: 26/42",
          "NO RESULTS for real, newsworthy firms: ALPEK POLYESTER, CHEP, HPCL Mittal Energy, CHARTER NEX FILMS, Universal McCann",
          "Klockner/Klöckner Pentaplast: 100% URL overlap, spelling-insensitive"
        ]},
        "metadata_integrity": {"score": 9, "evidence": [
          "Header: no-date 0, stale 0, no-publisher 0, dup 5",
          "Publisher names sometimes mismatch the domain, e.g. 'Yahoo Finance (qz.com)', 'Yahoo Finance (thehill.com)', 'PerthNow (news.com.au)'"
        ]},
        "story_quality": {"score": 5, "evidence": [
          "Borouge: 'Borouge International Appoints Roland Janssen as Chief Commercial Officer.' summary just repeats the headline",
          "GANDHAR OIL REFINERY: 'Gandhar Oil Refinery schedules 34th AGM for September 11, 2026.' also repeats the headline",
          "SNOWFLAKE: INN rows carry boilerplate 'Four VMS Deposits Defined from Surface with Mineral Resources…'",
          "International Paper: substantive lede, 'evaluating unsolicited offers for its EMEA Packaging…'"
        ]},
        "trust": {"score": 7, "evidence": [
          "Header errors: 0",
          "GANDHAR OIL REFINERY: 'posts record ₹206 crore Q1FY27 profit' links to a '…releases-q1fy27-earnings-call-audio' slug, labelled BAD URL (2 such rows)",
          "Entity-role prefixes like '[Bloomberg Beta: investor]' expose why name-drops were matched, which is transparent rather than invented"
        ]}
      },
      "verdict": "Well-dated, attributed and spelling-robust, with decent precision, but it skips 16 of 42 companies (including Alpek, CHEP and HMEL) and its summaries are often bare ledes or headline repeats."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Fritz Foss / SEERTECH SOLUTIONS / Sigma Chemtrade / TRICON DRY CHEMICALS: 20 of 20 WRONG ENTITY each (FRITZ! routers, SEERS Technology, Sigma Healthcare, Triton Partners)",
          "Bloomberg: 14 of 20 are deals where Bloomberg is only the publisher (e.g. 'EQT Agrees €9.6 Billion Takeover of Testing Firm Qiagen')",
          "CBS News: 13 of 20 are generic CBS MoneyWatch stories (e.g. 'Starbucks denies plan to buy Chipotle')",
          "LUSHA SYSTEMS: strong, 19 of 20 on the €2m Garante fine and the CRO promotion"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 42/42",
          "Little Island Productions, ICOF EUROPE and IMPACT RETAIL are answered only with wrong entities (Banijay 'Little Princess', ICOP/COFICAB, IMPACT Developer & Contractor)",
          "Klockner/Klöckner Pentaplast: 60% URL overlap"
        ]},
        "metadata_integrity": {"score": 5, "evidence": [
          "Header: no-date 0, stale 0, no-publisher 840 (100%)",
          "REGUS BUSINESS CENTERS: every row domain-only, e.g. 'NO PUBLISHER ⚠ (estatesgazette.co.uk)'"
        ]},
        "story_quality": {"score": 5, "evidence": [
          "DOMINION ENERGY: 'more than 39 gigawatts of new power generation over the next 20 years', a substantive lede",
          "FLINT GROUP: garbled extract 'Fl ... Pep ... Din ... Americas 20 ...' (propack.pro)",
          "GANDHAR OIL REFINERY: 'June ... 0 ... Net Sales ... Rs ... ,73 ...' (moneycontrol)",
          "LUSHA SYSTEMS: many rows in Italian (e.g. 'Garante privacy, multa da 2 milioni a Lusha')"
        ]},
        "trust": {"score": 5, "evidence": [
          "Header errors: 0",
          "CHEP: 'CHEP Workers Win New Agreement…' body says '9 March 2022' but is stamped 2026-08-30",
          "Klockner Pentaplast: a 2017 blogspot acquisition post stamped 2026-08-26; CHARTER NEX FILMS: 2015 'Huron Sells Plastic Film Biz' stamped 2026-08-25",
          "COLES: colesgroup.com.au '?page=k-beauty…' row labelled BAD URL"
        ]}
      },
      "verdict": "Excellent depth for prominent companies, but it fills every quota with lookalike entities and publisher-name matches, and it stamps current dates onto years-old pages."
    }
  ]
}
```

## Notes

The clearest pattern in this run is that the providers returning 20 rows per entity (C and E) never decline to answer. For obscure firms like Fritz Foss, Seertech, Nubiz and Sigma Chemtrade they return a full quota of wrong-entity or index-page noise. That inflates their answered counts to 42/42 while their real coverage is closer to ~31. Both also show date-integrity problems the flags do not catch: old articles (HMEL printarticles in C; 2015–2022 pieces in E) carry 2026 crawl dates. That is why both score low on trust despite zero errors. B has the opposite problem: 59% of its rows are undated, and that hides plainly stale items (FY25 Linklaters results, 2024 Haier recaps).

Among the stronger profiles, A is not flawless. It treats Zeta Technical Services as Zeta Global, half its Westrock rows are Westrock Coffee, and it misses seven entities outright. Its spelling variants overlap only 29%. D is the most spelling-robust (100% overlap) and well-dated. However, it simply skips 16 companies, including well-covered ones like Alpek, CHEP and HMEL, and its summaries are frequently bare ledes or headline repeats with tagging artefacts. That limits it for an agent that needs to decide without clicking.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 8.9 | 7.4 | 10 | 9 | 8 | 8.64 | 8.64 | — |
| 2 | D | 8.1 | 5.0 | 9 | 5 | 7 | 6.98 | 6.98 | — |
| 3 | E | 4.9 | 4.0 | 5 | 5 | 5 | 4.77 | 4.77 | metadata_soft |
| 4 | B | 3.5 | 2.4 | 2 | 7 | 6 | 3.95 | 3.95 | metadata_hard |
| 5 | C | 3.6 | 4.5 | 5 | 3 | 3 | 3.81 | 3.81 | metadata_soft, trust |

---

## Row labels and controls (harness — authoritative)

Every shown row was labelled in a separate per-company pass; precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated, market report or not-news.
*Padded* companies were answered only with false positives; padded companies and answered control companies each cancel 1 answered company in coverage.

| Provider | precision | coverage | clean rows | wrong-entity | name-drop | not-news | bad URL | flagged | answered | padded | controls hit | unlabelled |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 4.9 (3) | 4.0 (7) | 438/900 | 347 | 28 | 15 | 6 | 6 | 31/42 | 11 | 3 | 0 |
| Linkup | 3.5 (5) | 2.4 (6) | 54/154 | 11 | 5 | 5 | 2 | 77 | 23/42 | 13 | 0 | 0 |
| Perplexity Agent | 8.9 (8) | 7.4 (7) | 167/188 | 11 | 5 | 0 | 4 | 1 | 33/42 | 2 | 0 | 0 |
| Perplexity Search | 3.6 (2) | 4.5 (7) | 325/900 | 143 | 14 | 81 | 263 | 14 | 32/42 | 10 | 3 | 0 |
| Syracuse | 8.1 (7) | 5.0 (4) | 259/318 | 10 | 37 | 1 | 2 | 7 | 24/42 | 2 | 1 | 0 |

**Exa**

- BERKSHIRE LABELS: 20 rows, none clean — Baker Labels Durst press install; Berkshire Financial Services MCA relief programs; Berkshire Grey warehouse robotics; Berkshire Hathaway stock buying under Greg Abel
- Dine Cartonnages: 20 rows, none clean — Alma Pack / Le Carton Morocco deal; Cartonnage de Vaucanson playing cards; Cartonnages d'Auch press investment; Dine Brands (Applebee's/IHOP)
- Fritz Foss: 20 rows, none clean — EU Cyber Resilience Act SBOM deadline; FOSS Group Indonesia fire suppression; FRITZ! (German router maker) FRITZ!OS update; FRITZ! Lab Matter bridge
- ICOF EUROPE: 20 rows, none clean — COFICAB STEP project in Portugal; COFICAB Tunisian cable group; ICOP Euronext debut video; ICOP Italian engineering firm listing
- IMPACT RETAIL: 20 rows, none clean — Alta Group acquiring Serbian retail chains; Empire Co. (Sobeys/Safeway) Q1 results; Empire Company (Sobeys) e-commerce strategy; European grocery retail roundup (Lidl, Zabka, Normal)
- Little Island Productions: 20 rows, none clean — Banijay Kids & Family Little Princess sale to Sky; Banijay Little Princess sale to Sky; Chinese short drama platforms in Korea; Chorokbaem Media short-form drama deal
- NUBIZ PLASTIC: 20 rows, none clean — CB Expo cannabis fair alongside NUBIZ trade fair; Circulate Capital investment in Bumi Baru Plastik (Indonesia); Gwangmu acquiring Ubiz Solution (Korean smart factory firm); Kwangmoo acquiring Ubiz Solution (Korean smart factory firm)
- SEERTECH SOLUTIONS: 20 rows, none clean — SEER TECH (06106.HK) Hong Kong-listed company; SEERS Technology 'Think' platform; SEERS Technology (Korean medical AI); SEERS Technology (Korean medical AI) US expansion
- Sigma Chemtrade: 20 rows, none clean — Chemist Warehouse NZ expansion (Sigma Healthcare); Chemtrade Logistics (Canadian chemicals) Q2 results; Chemtrade Logistics Q2 2026 results; Chemtrade Logistics Q2 results
- TRICON DRY CHEMICALS: 20 rows, none clean — ALSOK consolidating Nippon Dry-Chemical; Hovione spray drying facility; Intercon Chemical, St. Louis; Monument Chemical bio-based solvents
- ZETA TECHNICAL SERVICES: 20 rows, none clean — FST Technical Services acquisition; Zeta (Indian banking tech) passkey payments; Zeta (Indian banking tech) profitability; Zeta Global AthenaOS launch
- CONTROL Mariel Labels (made-up): 20 rows — LabelVie breaks 10bn dirhams in half-year sales - 7news Morocco; Pavilion and GovSpend Are Partnering to Bring Suppliers Earlier, Warme; EXCLUSIVE: How firms linked to sanctioned Chinese cotton giant sell cl
- CONTROL Ostumbra Corrugated (made-up): 20 rows — Ostrea : après une année de rodage industriel, le spécialiste des coqu; Cirkla, Belmark and Ossid launch resealable fibre trays for food — Pac; Orora expects lower Group EBIT as Saverglass pressures persist
- CONTROL Veliel Packaging (made-up): 20 rows — Weil Advises OTPP and Trivium Packaging in $3.4B Acquisition by Silgan; Silgan, private equity acquiring Trivium to create $7.3B packaging gia; Sidley Represents Strategic Partnership Between Silgan and AIP in US$7

**Linkup**

- BERKSHIRE LABELS: 2 rows, none clean
- Borouge: 5 rows, none clean
- Dine Cartonnages: 2 rows, none clean — French cardboard packaging sector outlook
- Entertainment Partners: 2 rows, none clean
- HAIER: 7 rows, none clean
- HPCL Mittal Energy: 5 rows, none clean
- ICOF EUROPE: 1 rows, none clean
- IMPACT RETAIL: 2 rows, none clean — Impact (formerly Impact International), Dutch retail marketing firm
- Little Island Productions: 2 rows, none clean
- SEERTECH SOLUTIONS: 1 rows, none clean
- TRICON DRY CHEMICALS: 3 rows, none clean
- Universal McCann: 5 rows, none clean
- ZETA TECHNICAL SERVICES: 6 rows, none clean — Zeta Global Digital Audience deal; Zeta Global Marigold acquisition; Zeta Global Q2 analysis; Zeta Global Senso acquisition

**Perplexity Agent**

- Little Island Productions: 1 rows, none clean — BBC drama Onwards and Sideways trailer
- ZETA TECHNICAL SERVICES: 6 rows, none clean — Zeta Global AthenaOS launch; Zeta Global Digital Audience deal; Zeta Global Q2 presentation; Zeta Global Q2 slides

**Perplexity Search**

- BERKSHIRE LABELS: 20 rows, none clean — Berkshire Hathaway 10-K; Berkshire Hathaway H1 2026 results; Berkshire Hathaway Q2 2026 results; Berkshire Hathaway Q2 earnings
- Dine Cartonnages: 20 rows, none clean — Dine Brands foodservice news
- Fritz Foss: 20 rows, none clean — European fusion start-up supply chain; FOSSA and Nohau Solutions partnership; Foss (Danish) Russian business buyout; MaxLinear Puma 9 chip launch
- ICOF EUROPE: 20 rows, none clean — Cleversoft acquires FS Assist; Copla GRC software launch; Finastra supply chain finance launch; Icon Facilitators Ltd, Indian listed company
- IMPACT RETAIL: 20 rows, none clean — Impact Holdings (Japan) subsidiary restructuring; weekly retail technology deals roundup
- Little Island Productions: 20 rows, none clean — Island security startup funding; unrelated LSE RNS disclosure table
- NUBIZ PLASTIC: 20 rows, none clean — InterTabac 2026 tobacco trade fair; InterTabac press event invitation; NUBIZ tobacco/nicotine trade fair in Dortmund
- SEERTECH SOLUTIONS: 20 rows, none clean — Seer, Inc. (proteomics) earnings summary; Seertech Corporation (defunct OTC stock STCRQ)
- Sigma Chemtrade: 20 rows, none clean — Chemtrade Logistics Q2 results; Chemtrade Logistics ultrapure acid; Sigma Healthcare (Australian pharmacy, Chemist Warehouse); Sigma Healthcare / Chemist Warehouse
- ZETA TECHNICAL SERVICES: 20 rows, none clean — Zeta Global (ad-tech) investor conference; Zeta Global AthenaOS launch; Zeta Global London hub; Zeta Global Q2 results
- CONTROL Mariel Labels (made-up): 20 rows — Category: Magazine Production and Print; The Packaging Week; Le fabriquant d'étiquettes Sopano passe à l'offensive avec trois acqui
- CONTROL Ostumbra Corrugated (made-up): 20 rows — Regulatory & Legal; The Packaging Week; Capital & Financial Markets - Packaging News Daily
- CONTROL Veliel Packaging (made-up): 20 rows — The Packaging Week; Operations & Footprint - Packaging News Daily; Latest Non-Food Packaging Industry News Insights & Updates - Part 28

**Syracuse**

- Jindal Films: 1 rows, none clean
- NECTAR 360 SERVICES: 1 rows, none clean
- CONTROL Mariel Labels (made-up): 2 rows — LEADERSHIP EXPERTS WHO STUDIED AI AT OXFORD AND MIT: HUMANITY FIRST, L; From the Front Lines of Catastrophes to the Future of Technology: EFFE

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
| 1 | Perplexity Agent | 8.64 (8.1–9.1) | 8.0–9.6 | 5.7–8.8 | 100% | 100% |
| 2 | Syracuse | 6.98 (6.6–7.4) | 7.6–8.6 | 3.3–6.7 | 100% | 100% |
| 3 | Exa | 4.77 (3.9–5.6) | 3.8–5.9 | 1.2–6.4 | 97% | 97% |
| 4 | Linkup | 3.95 (3.2–4.8) | 2.5–4.7 | 0.0–5.0 | 68% | 71% (not separated) |
| 5 | Perplexity Search | 3.81 (3.1–4.0) | 2.7–4.5 | 2.1–6.9 | 71% | — |

---

## Spelling-variant consistency (harness — authoritative)

Entities queried under two spellings that differ only by accent, case or
punctuation. Overlap is the share of returned URLs common to both.

**Klockner Pentaplast vs Klöckner Pentaplast**

| Provider | articles for “Klockner Pentaplast” | articles for “Klöckner Pentaplast” | shared URLs | overlap | read |
|---|---|---|---|---|---|
| Perplexity Agent | 10 | 8 | 4/14 | 29% | largely different results for the two spellings ⚠ |
| Linkup | 5 | 3 | 0/8 | 0% | largely different results for the two spellings ⚠ |
| Perplexity Search | 20 | 20 | 15/25 | 60% | partially overlapping results |
| Syracuse | 3 | 3 | 3/3 | 100% | identical results — spelling-insensitive |
| Exa | 20 | 20 | 15/25 | 60% | partially overlapping results |
