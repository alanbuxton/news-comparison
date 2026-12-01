# Industries Analysis — 20261201-003131

*Model: claude-opus-5-5 (effort high) | Max articles per topic per provider: 20*

*Provider labels were anonymised. See `decode-key-20261201-003131.json` to decode.*

---

```json
{
  "query_type": "industries",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 5, "evidence": ["IT & TELECOM | Northern Africa: all 8 on-topic, e.g. 'Telecom Egypt Reports EGP 24.4 Billion Net Profit' and 'Vodafone, Elsewedy and Cassava plan $1 billion data center expansion in Egypt'", "Film | CN: 5 of 6 rows labelled NOT-NEWS, including two Expert Market Research price-trend pages and 'How Does BOPP Achieve a Fivefold Increase in Tensile Strength?'", "PE Resins | US: 4 of 5 rows are labelled market-report/not-news pages (SNS Insider, Mordor, PW Consulting, Business Research Co); only PlasInsight pricing brief is news", "EXTERNAL MANUFACTURING | Northern America: 6 of 7 rows off-topic or not-news, e.g. SNS Insider 'North America Advanced Packaging Market' (semiconductor packaging)"]},
        "coverage": {"score": 5, "evidence": ["header answered: 15/20", "NO RESULTS for Cheese, Cultures, Milk Powders | US; Molasses | Oceania; PROFESSIONAL SERVICES | LATAM; SOLVENTS; Whey Ingredients | Northern Europe", "LOGISTICS | Western Africa answered with 10 relevant items (Drewry 5.5% decline, APM Terminals Badagry MoU)"]},
        "metadata_integrity": {"score": 2, "evidence": ["header no-date: 50 (43%) — severe", "header stale: 9 (8%), e.g. PAPER | Northern Europe 'SCA plans price increase for NBSK pulp' (January 2025) and 'Ahlstrom completes the divestment of Aspa' (2024)", "Converter Foil | Northern America: 6 of 7 rows no-date, 1 stale", "partial-date: 17 (15%), e.g. 8 partial-date rows in Packaging Boxes | IN"]},
        "story_quality": {"score": 8, "evidence": ["Road Freight | Europe: 'Trans Polonia secured exclusive negotiations to potentially acquire a Western European dangerous-goods haulier with annual revenue of €200–300 million'", "Packaging Boxes | IN: 'Kraft-paper prices reportedly rose 22%–25% in three months, adding Rs 7–10 per kg'", "Weak spot: PAPER | Northern Europe SCA row summary garbled 'announced a €? No: a $50-per-tonne increase'"]},
        "trust": {"score": 6, "evidence": ["header errors: 0", "EXTERNAL MANUFACTURING | Northern America row 7 headline is generated text: 'The supplied sources do not establish a publication date for the following market-overview items' attributed to Thomasnet", "PAPER | Northern Europe SCA summary contains self-correcting model text '€? No:' — signs of synthesised summaries", "Converter Foil row cites 'casrai.org' for a US Commerce anti-circumvention item — odd source for trade news"]}
      },
      "verdict": "Rich, specific summaries and strong regional news where it hits, but 43% undated rows, five unanswered topics and visible synthetic-text artefacts undercut it."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 7, "evidence": ["Whey Ingredients | Northern Europe: Arla €95M Felinfach, Tirlán €126M Ballyragget, Vesper WPC 80 price outlook — clean", "Packaging Boxes | IN: Ball $300M Meerut can plant, Warburg Pincus–Parksons, GST disparity for corrugated makers — on-topic", "LABORATORY | Africa: all 3 rows off-topic (Uganda dairy lab, UCT green lab, dioxin lab)", "EXTERNAL MANUFACTURING | Northern America: 4 of 7 off-topic (Nongfu Spring plant lease, three Packaging Dive expansion/M&A roundups); header not-news: 6"]},
        "coverage": {"score": 9, "evidence": ["header answered: 20/20", "Molasses | Oceania answered with 8 items (Fiji 1.12M tonne crush, Isis Central mill bailout) where A and E were empty/thin", "LABORATORY | Africa effectively unanswered — all 3 rows off-topic"]},
        "metadata_integrity": {"score": 10, "evidence": ["header no-date: 0, stale: 0, partial-date: 0", "header no-publisher: 0 (0%) — e.g. 'Maryland Insurance Administration' and 'EUWID Pulp and Paper' named", "dup: 0"]},
        "story_quality": {"score": 9, "evidence": ["Film | CN: 'China exported 716,000 tonnes of BOPET film in January–September 2026, up 17.9% year on year'", "HR SERVICES | Mid Atlantic: Ryder–Efficiency Enterprises adds 'six locations in Florida, New York, Maryland and Delaware, around 50 technicians, and approximately 1,200 units'", "Thin minority: PE Resins | US Polymerupdate HDPE export row offers only a generic 'market signal for buyers'"]},
        "trust": {"score": 6, "evidence": ["header errors: 0", "PAPER | Northern Europe: 6 of 8 rows BAD URL pointing to EUWID topic/archive pages (e.g. Heinzel price hike -> /topic/price-reporting/)", "PROFESSIONAL SERVICES | LATAM: 5 of 8 rows BAD URL to LatinFinance/Latin Lawyer category pages", "About 17 BAD URL rows overall (~12%), though stories corroborate across providers (UPM–Sappi JV, Essity Lilla Edet)"]}
      },
      "verdict": "The cleanest, most current and most specific result set, held back by a cluster of index-page URLs in Paper and LatAm Professional Services and a fully off-topic Laboratory answer."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 5, "evidence": ["EXTERNAL MANUFACTURING | Northern America: 18 of 20 off-topic (BWXT nuclear components, Oklo forged rings, Martinrea–Raytheon, AkzoNobel powder coatings)", "LABORATORY | Africa: ~16 of 20 off-topic (Kenya LabWare dispute, Ghana DNA equipment, gold assay labs) plus LinkedIn NOT-NEWS post", "LIQUIDS | Southern Africa: ~14 of 20 off-topic (Sasol PVC closures, FUCHS lubricants, Omnia takeover)", "Strong: PAPER | Northern Europe UPM–Sappi JV coverage and PE Resins | US (Dow 12¢ hike, Formosa force majeure, Shell Monaca) almost all on-topic"]},
        "coverage": {"score": 9, "evidence": ["header answered: 20/20", "PROFESSIONAL SERVICES | LATAM: 20 relevant legal/finance items (Latin Lawyer DCM, Nubank licence) where A returned nothing", "EXTERNAL MANUFACTURING | Northern America reduced to ~2 genuine hits (Assemblies Unlimited, Benchmark Electronics)"]},
        "metadata_integrity": {"score": 6, "evidence": ["header no-publisher: 400 (100%) — domain only, e.g. 'NO PUBLISHER ⚠ (fijisun.com.fj)'", "header no-date: 0, stale: 0", "dup: 6 (2%), e.g. Converter Foil Kibar Americas PR Newswire duplicate"]},
        "story_quality": {"score": 5, "evidence": ["CONSTRUCTION | Europe Cenergy row starts mid-sentence '420 million. - Order backlog [1] at a record EUR 5.2 billion ...'", "Film | CN: ~12 of 20 rows are raw Chinese page text (e.g. mysteel.com BOPET price rows) — not English", "Good rows exist: Road Freight | Europe IRU Q3 rates '148.9 and 147.6 index points'"]},
        "trust": {"score": 7, "evidence": ["header errors: 0", "Molasses | Oceania: businessmirror row dated 2026-11-12 but URL and text show 'October 1, 2025' — date misreported", "Cheese, Cultures, Milk Powders | US: thedairysite BAD URL (URL is a beef export story)"]}
      },
      "verdict": "Broad 20/20 coverage with excellent hits on Paper, PE Resins and LatAm services, but whole topics collapse into off-topic noise, snippets are raw scrapes, many rows are non-English, and no publisher is ever named."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 2, "evidence": ["header mkt-report: 111 (32%), not-news: 32 (9%)", "LABORATORY | Africa: 13 of 15 rows are market-report pages, e.g. IndexBox 'Izod Impact Testers Market in Africa'", "SOLVENTS: essentially all 19 rows market reports/stat pages (Gaugius, Sigmadax, LinkedIn 'Top 7 Ethyl Acetate Market share')", "HR SERVICES | Mid Atlantic: 10 NOT-NEWS hrbriefing.com tag pages plus HRTech Edge archive pages"]},
        "coverage": {"score": 6, "evidence": ["header answered: 20/20", "HR SERVICES | Mid Atlantic and LABORATORY | Africa have no genuine regional news row", "Whey Ingredients | Northern Europe genuinely answered (Arla €95M Felinfach via just-food, FoodNavigator)"]},
        "metadata_integrity": {"score": 6, "evidence": ["header no-publisher: 348 (100%)", "header no-date: 0, stale: 0", "dup: 3, e.g. HR SERVICES 'HR Technology' hrbriefing duplicate"]},
        "story_quality": {"score": 3, "evidence": ["IT & TELECOM | Northern Africa: summaries are nav listings, e.g. 'African technology news and analysis: start-ups and funding...'", "Molasses | Oceania FNB News rows have summary equal to headline only", "CONVERTING AND FINISHING MACHINES | Southern Asia ETMachineTools row: 'See what's happening in India's machine tools, CNC & precision manufacturing industry right now'"]},
        "trust": {"score": 3, "evidence": ["header errors: 0", "IT & TELECOM | Northern Africa: 13 of 18 rows BAD URL (DNE Africa category pages, itvoicemea.com homepage) stamped with fresh dates", "Packaging Boxes | IN: three Justdial directory pages and Economic Times topic pages", "EXTERNAL MANUFACTURING: EINPresswire 'Top 10 ... Ranked Comparison' SEO releases on newspaper domains"]}
      },
      "verdict": "Answers every topic in name only — a third market-report spam, index/tag pages with invented-looking recency, and scraped navigation text instead of summaries."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 3, "evidence": ["HR SERVICES | Mid Atlantic: 17 of 20 off-topic (Humana tender offer, UnitedHealth board, securities-fraud notices)", "PE Resins | US: 17 of 20 off-topic (nine Aptar Pharma releases, Valero refinery, Savannah apartments)", "LIQUIDS | Southern Africa: 9 of 9 off-topic Sasol corporate items (bond, diesel, nitrates sale)", "Strong: IT & TELECOM | Northern Africa (Telecom Egypt Q3, Maroc Telecom nine-month results, O3 Libya data centre) mostly on-topic"]},
        "coverage": {"score": 5, "evidence": ["header answered: 16/20", "NO RESULTS for CONSTRUCTION | Europe, Converter Foil | Northern America, Film | CN, LABORATORY | Africa", "Molasses | Oceania answered with 1 item; LIQUIDS | Southern Africa answered with no on-topic row"]},
        "metadata_integrity": {"score": 10, "evidence": ["header no-date: 0, stale: 0, partial-date: 0", "header no-publisher: 0 — publishers named, e.g. 'Business Wire', 'Packaging Gateway'", "dup: 0"]},
        "story_quality": {"score": 5, "evidence": ["Many summaries repeat the headline: CONVERTING AND FINISHING MACHINES 'Jyoti CNC Automation Q2FY27 Results: Standalone net profit up 46% YoY.'", "LOGISTICS | Western Africa: 'UAC completes sale of 43% stake in DP World Logistics to TGI Group.' — headline only", "Better rows: Packaging | Oceania Visy 'A$30 million in a 2.8-metre-wide corrugator'; Telecom Egypt Q3 slides"]},
        "trust": {"score": 8, "evidence": ["header errors: 0", "No BAD URL rows; URLs resolve to the described stories (e.g. businesswire.com Holman fleet leadership)", "Packaging | Oceania 'The Calmer Co (ASX:CCO) Stock Price, News & Quote' quote page is the only not-news slip"]}
      },
      "verdict": "Clean, verifiable metadata and URLs, but precision collapses into company-ticker noise on half its topics and four topics return nothing."
    }
  ]
}
```

## Notes

The sharpest split in this run is between keyword-company matching and industry understanding. E and D both attach to the industry term rather than the segment. E finds tickers loosely tied to it, such as Aptar for PE Resins, Sasol for Liquids and Humana for HR Services. D finds market-report SEO pages and site index pages. C is uneven: it is excellent on commodity topics with clear trade press (Film CN, Paper, PE Resins, Whey) and noisy on abstract service topics (External Manufacturing, Laboratory, Liquids). Laboratory | Africa defeated every provider, which suggests the query itself is close to unanswerable as posed. A shows clear signs of LLM-synthesised summaries leaking into output, including an invented headline and a self-correcting "€? No:" summary.

B is the strongest on most axes, but it has real weaknesses. About one in eight rows (Paper, LatAm Professional Services) points to EUWID or LatinFinance category pages rather than the article, so the caller cannot verify those stories directly. Its External Manufacturing and Laboratory answers are mostly off-intent. Its strength comes from fewer, well-chosen rows (139 versus C's 400), so its coverage depth on any single topic is thinner. C's breadth is real, but it comes with a heavy non-English and raw-snippet cost.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | B | 7.1 | 9.0 | 10.0 | 9 | 6 | 8.04 | 8.04 | — |
| 2 | C | 6.6 | 10.0 | 6.0 | 5 | 7 | 7.01 | 7.01 | — |
| 3 | E | 4.2 | 7.0 | 10.0 | 5 | 8 | 6.32 | 6.32 | — |
| 4 | A | 3.2 | 4.5 | 0.8 | 8 | 6 | 4.24 | 4.24 | metadata_hard |
| 5 | D | 2.3 | 5.0 | 6.0 | 3 | 3 | 3.6 | 3.6 | trust, precision |

---

## Row labels (harness — authoritative)

Every shown row was labelled in separate per-topic passes (3, majority kept; *split votes* counts rows the passes disagreed on, which are never counted clean without a majority); precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated or not-news, or as a market report beyond the first 2 for its topic.
*Padded* topics were answered only with false positives; each padded topic cancels 1 answered topic in coverage.

| Provider | precision | coverage | clean rows | off-topic | name-drop | not-news | bad URL | flagged | answered | padded | unlabelled | split votes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 6.6 (5) | 10.0 (9) | 264/400 | 85 | 34 | 10 | 1 | 6 | 20/20 | 0 | 0 | 65 |
| Linkup | 3.2 (5) | 4.5 (5) | 37/115 | 8 | 14 | 23 | 0 | 33 | 12/20 | 3 | 0 | 17 |
| Perplexity Agent | 7.1 (7) | 9.0 (9) | 98/139 | 13 | 10 | 1 | 17 | 0 | 19/20 | 1 | 0 | 12 |
| Perplexity Search | 2.3 (2) | 5.0 (6) | 79/348 | 13 | 27 | 115 | 80 | 34 | 15/20 | 5 | 0 | 36 |
| Syracuse | 4.2 (3) | 7.0 (5) | 111/266 | 144 | 10 | 1 | 0 | 0 | 15/20 | 1 | 0 | 26 |

metadata_integrity is computed from every returned row: 10 minus 17 × the undated-or-stale share, 4 × the no-publisher share and 3 × the partial-date share (a month-level date inside the window). The judge's score is in brackets.

| Provider | metadata_integrity | rows | no-date | stale | partial-date | no-publisher |
|---|---|---|---|---|---|---|
| Exa | 6.0 (6) | 400 | 0 | 0 | 0 | 400 |
| Linkup | 0.8 (2) | 115 | 50 | 9 | 17 | 0 |
| Perplexity Agent | 10.0 (10) | 139 | 0 | 0 | 0 | 0 |
| Perplexity Search | 6.0 (6) | 348 | 0 | 0 | 0 | 348 |
| Syracuse | 10.0 (10) | 266 | 0 | 0 | 0 | 0 |

**Linkup**

- Converter Foil | Northern America (intent: Aluminium): 7 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 4 rows, none clean — clinical laboratory medicine expansion; general right-to-repair competition rules
- PAPER | Northern Europe: 7 rows, none clean

**Perplexity Agent**

- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 3 rows, none clean — Uganda dairy export testing lab; environmental dioxin testing lab accreditation; lab sustainability certification

**Perplexity Search**

- Converter Foil | Northern America (intent: Aluminium): 18 rows, none clean — China aluminum plate/strip/foil processing fees outlook
- Film | CN (intent: BOPP Film, BOPET, PE Film): 17 rows, none clean — India packaging film market, different region
- HR SERVICES | Mid Atlantic (intent: CORPORATE SOCIAL RESPONSIBILITY (CSR), EMPLOYEE HEALTH INSURANCE, FLEET MANAGEMENT): 18 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 15 rows, none clean
- SOLVENTS |  (intent: Ethyl Acetate, Acetone, MEK): 19 rows, none clean

**Syracuse**

- LIQUIDS | Southern Africa (intent: Adhesives, Inks, Solvents): 9 rows, none clean — Sasol PVC/VCM plant closures; Sasol bond refinancing; Sasol debt and financial results; Sasol diesel fuel retail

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
| 1 | Perplexity Agent | 8.04 (7.3–8.6) | 5.9–8.1 | 7.0–10.0 | 100% | 100% |
| 2 | Exa | 7.01 (6.6–7.4) | 5.3–7.7 | 10.0–10.0 | 99% | 99% |
| 3 | Syracuse | 6.32 (5.3–6.9) | 3.1–5.3 | 4.5–9.0 | 99% | 100% |
| 4 | Linkup | 4.24 (3.2–5.0) | 2.0–4.4 | 1.0–7.5 | 92% | 92% |
| 5 | Perplexity Search | 3.6 (2.5–4.0) | 1.4–3.2 | 1.0–8.0 | 92% | — |
