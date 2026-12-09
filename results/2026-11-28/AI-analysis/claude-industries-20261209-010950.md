# Industries Analysis — 20261209-010950

*Model: claude-opus-5-5 (effort high) | Max articles per topic per provider: 20*

*Provider labels were anonymised. See `decode-key-20261209-010950.json` to decode.*

---

```json
{
  "query_type": "industries",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 4, "evidence": [
          "LIQUIDS | Southern Africa: all 9 rows are Sasol corporate news labelled OFF-TOPIC, e.g. 'Sasol Seeks Cheaper Debt With US$750m Bond' and 'Sasol pollution linked to premature deaths'; none cover adhesives, inks or solvents",
          "HR SERVICES | Mid Atlantic: 18 of 20 rows OFF-TOPIC, e.g. 'Humana Investigation Notice: SueWallSt Notifies Investors' and 'Historic $25 Million Gift Propels AHN Cancer Center'",
          "PE Resins | US: 17 of 20 OFF-TOPIC, including 10 Aptar Pharma drug-delivery releases such as 'Aptar Pharma Acquires Pulmotree'",
          "Strongest item, IT & TELECOM | Northern Africa: 15 of 19 on-topic, e.g. 'Telecom Egypt Q3 2026 slides show strong growth' and 'Maroc Telecom Sales Up 5%, Profit Down 30%'; overall roughly 42% of 266 rows are on-topic"
        ]},
        "coverage": {"score": 6, "evidence": [
          "Header answered: 16/20; CONSTRUCTION | Europe, Converter Foil | Northern America, Film | CN and LABORATORY | Africa all [NO RESULTS RETURNED]",
          "Molasses | Oceania: its only row is a NAME-DROP ('Final cane payment for 2025 - farmers to receive $6.06 per tonne')",
          "LIQUIDS | Southern Africa returned 9 rows but 0 relevant, so effectively about 14/20 topics have real coverage"
        ]},
        "metadata_integrity": {"score": 10, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), partial-date 0, no-publisher 0 (0%), misdated 0",
          "PAPER | Northern Europe rows name the outlet on every row, e.g. 'Paper Advance', 'EUWID Paper', 'Pulp & Paper News'"
        ]},
        "story_quality": {"score": 6, "evidence": [
          "Good, Cheese US: 'Cheese exports in September rose 12.4 % year over year to 59,367 metric tons' (Dairy Herd)",
          "Thin, CONVERTING Southern Asia: 'Jyoti CNC Automation Q2FY27 Results: Standalone net profit up 46 % YoY.' only repeats the headline; the same holds for 'Polymechplast Machines reschedules 39th AGM'",
          "Boilerplate, Cheese US Lifeway rows: 'Our analysts just identified a stock with the potential to be the next Nvidia' (app.moby.co) and Whey Glanbia 'Here are five stocks we like better' (marketbeat.com)"
        ]},
        "trust": {"score": 9, "evidence": [
          "Header: errors 0, misdated 0",
          "URLs resolve to specific articles on recognisable outlets, e.g. Telecom Egypt on investing.com and Opal on packagingnews.com.au; no index-page URLs were flagged",
          "Minor: PACKAGING Oceania includes a LABELLED NOT-NEWS stock quote page, 'The Calmer Co (ASX:CCO) Stock Price, News & Quote'"
        ]}
      },
      "verdict": "Clean metadata and verifiable URLs, but keyword-to-company drift (Sasol, Aptar, Lifeway, health insurers) makes more than half its rows off-topic, and it misses four topics outright."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Header no-date 49 (43%) and stale 9 (8%), e.g. PAPER Northern Europe 'Ahlstrom completes the divestment of Aspa pulp mill' [2024 STALE] and 'Demolition project of Metsä Fibre's old Kemi pulp mill' [2024 STALE]",
          "PE Resins | US: 4 of 5 rows are LABELLED NOT-NEWS market reports, e.g. 'Polyolefin Elastomers Market Size, Share Forecast 2026–2035 | SNS Insider'",
          "Film | CN: 5 of 6 rows NOT-NEWS, e.g. 'BOPET Price Trend 2027, Forecast, News, Chart & Analysis | Expert Market Research'",
          "Strongest, Road Freight | Europe: 8 of 9 on-topic, e.g. 'Trans Polonia ma wyłączność negocjacyjną' (tanker haulier M&A) and 'Record rates mask dire situation for hauliers'"
        ]},
        "coverage": {"score": 5, "evidence": [
          "Header answered: 15/20; Cheese US, Molasses Oceania, PROFESSIONAL SERVICES LATAM, SOLVENTS and Whey Northern Europe are [NO RESULTS RETURNED]",
          "LABORATORY | Africa: all 4 rows are FP, e.g. a ProTenders tender notice and 'Competition Commission publishes new Right to Repair rules'"
        ]},
        "metadata_integrity": {"score": 2, "evidence": [
          "Header: no-date 49 (43%), stale 9 (8%), partial-date 18 (16%)",
          "Converter Foil | Northern America: 6 of 7 rows [NO DATE ⚠]; Packaging Boxes IN: 8 of 14 PARTIAL DATE, e.g. 'September 2026 (exact date not provided)'"
        ]},
        "story_quality": {"score": 7, "evidence": [
          "Specific, Packaging Boxes IN: 'Kraft-paper prices reportedly rose 22%–25% in three months, adding Rs 7–10 per kg' (Economic Times)",
          "Specific, IT Northern Africa: 'Telecom Egypt reported nine-month revenue of EGP 93.6 billion, up 19%... net profit of EGP 24.4 billion, up 44%'",
          "Hedging meta-text weakens some rows, e.g. CONSTRUCTION 'Bekaert... ' and Converter Foil 'The supplied excerpt does not provide the tran…'"
        ]},
        "trust": {"score": 5, "evidence": [
          "Header misdated 2 (2%), e.g. CONVERTING 'Sunita Tools Expands CNC Machining Capacity' MISDATED: page 2026-09-01",
          "EXTERNAL MANUFACTURING: the headline 'The supplied sources do not establish a publication date for the following market-overview items | Thomasnet' is generated text, not a real headline",
          "PAPER: the summary 'SCA announced a €? No: a $50-per-tonne increase' exposes a generation artifact, which suggests summaries are synthesised rather than extracted"
        ]}
      },
      "verdict": "Well-written, fact-dense summaries cannot rescue a result set that is 43% undated, heavy on market-report pages, missing five topics and showing visible signs of generated headlines."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 6, "evidence": [
          "LABORATORY | Africa: all 3 rows OFF-TOPIC, e.g. 'Uganda launches state-of-the-art laboratory to test dairy exports'",
          "Packaging Boxes | IN: 4 misdated rows, 3 of them old stories passed off as recent, e.g. 'Warburg Pincus buys folding carton manufacturer Parksons Packaging' MISDATED: page 2021-04-26",
          "PROFESSIONAL SERVICES | LATAM: 6 of 8 rows are [BAD URL] category pages, e.g. latinfinance.com/category/fintech/ for 'Clara raises funds'",
          "Strongest, SOLVENTS and IT Northern Africa: all on-topic, e.g. 'China acetone run rate hits October low of 72%' (OilChem) and 'Mattel launches 5G network in Mauritania' (DCD); about 63% of 139 rows are on-topic overall"
        ]},
        "coverage": {"score": 8, "evidence": [
          "Header answered: 20/20",
          "Weak items: LABORATORY Africa has 0 relevant rows; Converter Foil has only 1 clean row ('Digital Boom Props Up Aluminum'); PROFESSIONAL SERVICES LATAM has 1 clean row ('LatAm saw decline in banking and finance deals')"
        ]},
        "metadata_integrity": {"score": 8, "evidence": [
          "Header: no-date 0, partial-date 0, no-publisher 0, stale 5 (4%)",
          "Road Freight Europe: stale C.H. Robinson/sennder sale story dated 2026-11-20 but MISDATED: page 2024-08-05"
        ]},
        "story_quality": {"score": 8, "evidence": [
          "Specific, Film CN: 'China exported 716,000 tonnes of BOPET film in January–September 2026, up 17.9%' (CCFGroup)",
          "Specific, Whey Northern Europe: 'Tirlán announced a €126 million investment in a new whey-processing facility at Ballyragget'",
          "Some rows pad with generic relevance claims, e.g. PE Resins 'The update is a market signal for buyers tracking export parity'"
        ]},
        "trust": {"score": 5, "evidence": [
          "Header misdated 5 (4%); Packaging Boxes IN 'Corrugated box makers face severe raw material shortage' dated 2026-11-23, MISDATED: page 2021-03-14",
          "About 18 [BAD URL] rows attach a specific story summary to an index URL, e.g. PAPER 'Essity expands capacity at Lilla Edet' → euwid-paper.com/archive/ (6 of 8 PAPER rows are like this)",
          "Header errors 0"
        ]}
      },
      "verdict": "The tightest topical focus and best summaries in the run, undermined by index-page URLs that cannot verify the summarised story and by several years-old ET articles re-dated into the window."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 5, "evidence": [
          "EXTERNAL MANUFACTURING | Northern America: 17 of 20 OFF-TOPIC, e.g. 'Oklo, U.S. Forged Rings Partner' and 'Martinrea International Inc. Reports Third Quarter Results'",
          "LIQUIDS | Southern Africa: 14 of 20 OFF-TOPIC lubricants and chlor-alkali stories, e.g. 'FUCHS expands presence in Africa' and 'África do Sul amplia projeto de Soda Cáustica'",
          "Film | CN: about 12 of 20 rows are Chinese-language, e.g. '[BOPET]：11月26日山东市场BOPET价格行情_我的钢铁网', which fails the English requirement; PROFESSIONAL SERVICES LATAM has about 8 Spanish rows",
          "Strongest, PAPER Northern Europe and Road Freight Europe: on-topic, e.g. 'Plans for UK's largest loo roll factory in Goole unravel' (bbc.co.uk) and 'sennder raises €228 million' (trans.info)"
        ]},
        "coverage": {"score": 9, "evidence": [
          "Header answered: 20/20 with 400 articles",
          "Thinnest items still have something real: Molasses Oceania 'Cane crush falls from projected 1.49M tonnes to 1.12M'; EXTERNAL MANUFACTURING 'Assemblies Unlimited Expands in Southern U.S.'"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header: no-publisher 400 (100%), no-date 0, stale 1 (0%)",
          "Every row shows only a domain, e.g. Converter Foil '| NO PUBLISHER ⚠ (federalregister.gov)'"
        ]},
        "story_quality": {"score": 5, "evidence": [
          "Fragmentary snippets, CONVERTING Southern Asia: 'TFO) machines. The company reports that its TFO production is operating at full capacity...'",
          "Raw table and markdown dumps, Cheese US IndexBox row: '| # | Company | Headquarters | Focus | Scale | Note |'",
          "Good rows exist, e.g. PE Resins 'Formosa Plastics USA declared force majeure on selected polyethylene grades effective October 29'"
        ]},
        "trust": {"score": 8, "evidence": [
          "Header: errors 0, misdated 1 (0%); Molasses 'PHL imposes temporary ban on molasses imports' MISDATED: url 2025-10-01",
          "Header dup 6 (2%), e.g. Converter Foil 'Kibar Americas Celebrates Grand Opening' returned twice under different PR Newswire IDs",
          "URLs mostly lead to primary sources (upm.com, sennder.com, federalregister.gov)"
        ]}
      },
      "verdict": "Broad, well-dated coverage of every topic from primary sources, but it never names a publisher, ships raw scraped snippets, and lets non-English pages and off-segment industrial news into several topics."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 2, "evidence": [
          "Header mkt-report 111 (32%) and not-news 32 (9%); LABORATORY Africa has 13 of 15 market-report pages such as 'Izod Impact Testers Market in Africa: Size, Trends and Forecast to 2035 | IndexBox'",
          "HR SERVICES | Mid Atlantic: 0 news articles, only tag and category pages, e.g. 'Voluntary Benefits | hrbriefing.com/tags/voluntary-benefits' and 'HRTech Edge page 428'",
          "Packaging Boxes | IN: Justdial directory listings, e.g. 'Packaging Box in Hyderabad - Durable, Customizable & Eco-Friendly Options - Justdial Verified'",
          "Strongest, Whey Northern Europe: real news, e.g. 'Arla backs Welsh whey plant with £80m' (grocerygazette.co.uk); overall only about a quarter of 348 rows are on-topic"
        ]},
        "coverage": {"score": 5, "evidence": [
          "Header answered: 20/20, but CONVERTING Southern Asia, Converter Foil Northern America and HR SERVICES Mid Atlantic contain no real relevant article",
          "Film | CN is effectively covered only by market-report rows such as 'Polyplex says China BOPET additions may be delayed by oversupply'"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header: no-publisher 348 (100%), no-date 0, stale 3 (1%)",
          "Rows show only domains, e.g. SOLVENTS '| NO PUBLISHER ⚠ (openpr.com)'"
        ]},
        "story_quality": {"score": 3, "evidence": [
          "Navigation text, Road Freight Europe 'Blog on road freight across Europe - RUSH': 'Practical guides for manufacturing companies, transport to individual countries...'",
          "Index-page teaser lists, IT Northern Africa 'Telecoms Archives - Page 2 of 2 - DNE Africa': '### MTN Telkom talks... ### Nigeria weighs 15-year spectrum licences'",
          "Market-report boilerplate, SOLVENTS: 'The global solvent market is estimated at $40.4 billion in 2026' (Gaugius, Sigmadax, Worldmetrics near-identical rows)"
        ]},
        "trust": {"score": 4, "evidence": [
          "Header misdated 4 (1%), e.g. Cheese US 'Americans Are Consuming More Dairy...' (smb.panews.com) MISDATED: page 2017-08-31; LABORATORY Africa 'Analytical Reporter Africa' MISDATED: page 2020-03-05",
          "Dozens of [BAD URL] archive and tag pages carry fresh dates despite stale contents, e.g. HR 'hrtechedge.com/page/428' dated 2026-11-24 but showing a March 2026 story",
          "Promotional pseudo-rankings, e.g. EXTERNAL MANUFACTURING 'Top 10 Pouch Making Machine Manufacturers: A Ranked 2026 Comparison' (cincinnati.com press-release)"
        ]}
      },
      "verdict": "Answers every topic in name only; its result sets are dominated by market-report SEO pages, tag and archive indexes and directory listings, with unreliable dates on index pages."
    }
  ]
}
```

## Notes

**Patterns across the run**
- **Opposite failure modes.** Some providers return sparse, accurate rows (C; B before its dating problems). Others return large volumes from loose keyword matching:
  - A drifts to companies named in passing: Sasol for "Liquids", Aptar for "PE Resins", health insurers for "HR Services".
  - D drifts to adjacent industrial segments and non-English pages.
  - E drifts into market-report and index-page spam.
- **Summarised stories attached to index URLs.** This shows up in both C and E. The summary describes a real article, but the URL is a category or archive page, so the caller cannot verify it. In E this is pervasive and paired with apparently refreshed dates. In C it is concentrated in PAPER (6 of 8 rows) and PROFESSIONAL SERVICES LATAM (6 of 8).
- **One shared stale cluster.** Re-dated Economic Times print articles on Indian corrugated boxes appear in both C and E, carrying 2021 page dates.

**Honest weaknesses of the stronger providers**
- **C:** its summaries are the most decision-ready in the run. However:
  - roughly one in eight rows has a bad URL;
  - about 4% of rows are misdated;
  - LABORATORY Africa is entirely off-topic.
- **D:**
  - it never names a publisher;
  - its snippets often read as scraped fragments;
  - its relevance collapses on EXTERNAL MANUFACTURING (3 of 20 rows) and LIQUIDS Southern Africa (4 of 20 rows).
- **A:** it has perfect metadata and verifiable URLs, but well under half its rows are on-topic and it misses four topics outright.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | C | 6.4 | 9.0 | 8.8 | 8 | 4.6 | 7.25 | 7.25 | — |
| 2 | D | 6.3 | 10.0 | 5.9 | 5 | 8 | 7.04 | 7.04 | — |
| 3 | A | 4.1 | 6.0 | 10.0 | 6 | 9 | 6.38 | 6.38 | — |
| 4 | B | 3.3 | 4.5 | 0.4 | 7 | 5 | 3.92 | 3.92 | metadata_hard |
| 5 | E | 2.3 | 5.0 | 5.6 | 3 | 4 | 3.69 | 3.69 | trust, precision |

---

## Row labels (harness — authoritative)

Every shown row was labelled in separate per-topic passes (3, majority kept; *split votes* counts rows the passes disagreed on, which are never counted clean without a majority); precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated or not-news, or as a market report beyond the first 2 for its topic.
*Padded* topics were answered only with false positives; each padded topic cancels 1 answered topic in coverage.

| Provider | precision | coverage | clean rows | off-topic | name-drop | not-news | bad URL | flagged | answered | padded | unlabelled | split votes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 6.3 (5) | 10.0 (9) | 251/400 | 96 | 38 | 8 | 1 | 6 | 20/20 | 0 | 0 | 71 |
| Linkup | 3.3 (3) | 4.5 (5) | 38/115 | 10 | 13 | 22 | 0 | 32 | 12/20 | 3 | 0 | 15 |
| Perplexity Agent | 6.4 (6) | 9.0 (8) | 89/139 | 16 | 11 | 1 | 17 | 5 | 19/20 | 1 | 0 | 17 |
| Perplexity Search | 2.3 (2) | 5.0 (5) | 79/348 | 16 | 27 | 111 | 79 | 36 | 15/20 | 5 | 0 | 36 |
| Syracuse | 4.1 (4) | 6.0 (6) | 108/266 | 145 | 11 | 2 | 0 | 0 | 14/20 | 2 | 0 | 20 |

metadata_integrity is computed from every returned row: 10 minus 17 × the undated-or-stale share, 4 × the no-publisher share and 3 × the partial-date share (a month-level date inside the window) and 34 × the misdated share. The judge's score is in brackets.

*Misdated* rows carry a date that independent evidence contradicts: the page's own date, the Internet Archive's first capture or a date in the URL shows the article existed more than 7 days earlier. *Checked* counts the rows that had such evidence; the rest are unknown and cost nothing. A misdated row whose real date is outside the window is stale for precision, and every misdated row caps trust at 10 − 1.5 × its percentage of rows.

| Provider | metadata_integrity | rows | no-date | stale | partial-date | no-publisher | misdated (of which stale) | checked | trust ceiling |
|---|---|---|---|---|---|---|---|---|---|
| Exa | 5.9 (6) | 400 | 0 | 0 | 0 | 400 | 1 (1) | 223 | 9.6 |
| Linkup | 0.4 (2) | 115 | 49 | 9 | 18 | 0 | 2 (0) | 39 | 7.4 |
| Perplexity Agent | 8.8 (8) | 139 | 0 | 0 | 0 | 0 | 5 (5) | 73 | 4.6 |
| Perplexity Search | 5.6 (6) | 348 | 0 | 0 | 0 | 348 | 4 (3) | 182 | 8.3 |
| Syracuse | 10.0 (10) | 266 | 0 | 0 | 0 | 0 | 0 (0) | 151 | – |

**Exa: confirmed misdated rows**

- Molasses | Oceania: "PHL imposes temporary ban on molasses imports | Ada Pelonia" dated 2026-11-12T12:01:59.000Z, but url 2025-10-01 (stale) — https://businessmirror.com.ph/2025/10/01/phl-imposes-temporary-ban-on-molasses-imports/

**Linkup: confirmed misdated rows**

- Packaging Boxes | IN: "Paper Packaging - Market Share Analysis, Industry Trends & Statistics, Growth Forecasts (2" dated November 2026 (exact date, but page 2026-10-23 — https://www.giiresearch.com/report/moi2187243-paper-packaging-market-share-analysis-industry.html
- CONVERTING AND FINISHING MACHINES | Southern Asia: "Sunita Tools Expands CNC Machining Capacity as Order Book Strengthens!" dated October 2026 (exact date , but page 2026-09-01 — https://mtdcnc.com/news/mtdcnc/sunita-tools-expands-cnc-machining-capacity-as-order-book-strengthens/

**Perplexity Agent: confirmed misdated rows**

- Packaging Boxes | IN: "GST 'disparity' poses threat to survival of corrugated box makers: Industry association" dated 2026-11-25, but page 2025-09-20 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/packaging/gst-disparity-poses-threat-to-survival-of-corruga
- Packaging Boxes | IN: "Corrugated box makers face severe raw material shortage, user industries voice concern ove" dated 2026-11-23, but page 2021-03-14 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/packaging/corrugated-box-makers-face-severe-raw-material-sh
- Packaging Boxes | IN: "Warburg Pincus buys folding carton manufacturer Parksons Packaging" dated 2026-11-21, but page 2021-04-26 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/packaging/warburg-pincus-buys-folding-carton-manufacturer-p
- Packaging Boxes | IN: "Corrugated box manufacturers warn of severe cost surge, call for price revision and policy" dated 2026-11-20, but page 2026-04-16 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/packaging/corrugated-box-manufacturers-warn-of-severe-cost-
- Road Freight | Europe: "C.H. Robinson announces agreement to sell its European surface transportation business to " dated 2026-11-20, but page 2024-08-05 (stale) — https://www.freshplaza.com/north-america/article/9646769/c-h-robinson-announces-agreement-to-sell-its-european-surface-t

**Perplexity Search: confirmed misdated rows**

- Packaging Boxes | IN: "Corrugated box makers face severe raw material shortage, user industries voice concern ove" dated 2026-11-23, but page 2021-03-14 (stale) — https://economictimes.indiatimes.com/industry/indl-goods/svs/packaging/corrugated-box-makers-face-severe-raw-material-sh
- LABORATORY | Africa: "Analytical Reporter Africa | Premier Laboratory Equipment Journal" dated 2026-09-10, but page 2020-03-05 (stale) — https://www.b2bcentral.co.za/channel/analytical-reporter/?section=tag&id=14107
- PACKAGING | Oceania: ""Custom-printed paper products enable attractive and functional product presentation"" dated 2026-11-20, but page 2026-11-03 — https://www.freshplaza.com/oceania/article/9888650/custom-printed-paper-products-enable-attractive-and-functional-produc
- Cheese, Cultures, Milk Powders | US: "Americans Are Consuming More Dairy as Demand for Nutrient-Dense Foods and High-Quality Pro" dated 2026-11-23, but page 2017-08-31 (stale) — https://smb.panews.com/article/Americans-Are-Consuming-More-Dairy-as-Demand-for-Nutrient-Dense-Foods-and-High-Quality-Pr

**Linkup**

- Converter Foil | Northern America (intent: Aluminium): 7 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 4 rows, none clean — South Africa general right-to-repair rules; South Africa medical diagnostics lab sector
- PAPER | Northern Europe: 7 rows, none clean

**Perplexity Agent**

- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 3 rows, none clean — South Africa environmental dioxin testing lab; Uganda dairy export testing lab; green lab sustainability certification

**Perplexity Search**

- Converter Foil | Northern America (intent: Aluminium): 18 rows, none clean — China aluminum plate/sheet/foil processing fees
- Film | CN (intent: BOPP Film, BOPET, PE Film): 17 rows, none clean — India BOPP/BOPET packaging film market; promotional ranking of Chinese stand-up pouch converters
- HR SERVICES | Mid Atlantic (intent: CORPORATE SOCIAL RESPONSIBILITY (CSR), EMPLOYEE HEALTH INSURANCE, FLEET MANAGEMENT): 18 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 15 rows, none clean — global explosion-proof equipment market release
- SOLVENTS |  (intent: Ethyl Acetate, Acetone, MEK): 19 rows, none clean

**Syracuse**

- LIQUIDS | Southern Africa (intent: Adhesives, Inks, Solvents): 9 rows, none clean — Sasol Secunda pollution health study; Sasol closure of PVC/VCM units; Sasol convertible bond offering; Sasol convertible bond refinancing
- Molasses | Oceania (intent: Sugar & Sweeteners): 1 rows, none clean

---

## How sure is the ranking? (harness)

The queried topics were resampled 2000 times and
precision, coverage, final score and rank recounted each time. Ranges are
95%. This covers only which items were queried — the judge's axes and
the row labels are held fixed — so the real uncertainty is wider.
Providers ahead of the next in under 90% of
resamples are not clearly separated from it.

| Rank | Provider | final | precision | coverage | held rank | ahead of next |
|---|---|---|---|---|---|---|
| 1 | Perplexity Agent | 7.25 (6.6–7.8) | 5.3–7.4 | 7.0–10.0 | 76% | 77% (not separated) |
| 2 | Exa | 7.04 (6.6–7.4) | 5.0–7.4 | 10.0–10.0 | 76% | 98% |
| 3 | Syracuse | 6.38 (5.0–7.1) | 3.0–5.1 | 3.0–8.5 | 96% | 100% |
| 4 | Linkup | 3.92 (2.9–4.8) | 2.1–4.5 | 1.0–7.5 | 74% | 74% (not separated) |
| 5 | Perplexity Search | 3.69 (2.6–4.0) | 1.4–3.3 | 1.0–8.0 | 74% | — |
