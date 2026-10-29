# Industries Analysis — 20261029-033328

*Model: claude-opus-5-5 (effort high) | Max articles per topic per provider: 20*

*Provider labels were anonymised. See `decode-key-20261029-033328.json` to decode.*

---

```json
{
  "query_type": "industries",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision": {"score": 8, "evidence": [
          "Whey Ingredients | Northern Europe: all 11 rows on-topic, e.g. 'WPC80 keeps sliding as buyers refuse to step in' (Vesper) and 'FrieslandCampina completes milk and whey upgrades at Gerkesklooster'",
          "Packaging Boxes | IN: 7 of 8 clean kraft-paper and corrugated stories, e.g. 'Corrugated box makers face cost surge as Kraft paper prices climb' (PrintWeek)",
          "EXTERNAL MANUFACTURING | Northern America is the weakest item: 4 of 6 OFF-TOPIC, including 'Fujifilm announces partnership with ePac Flexible Packaging' and 'CHEER PACK North America to showcase EPR-focused packaging at PACK EXPO'",
          "Header not-news: 3 and mkt-report: 2 of 148; Molasses | Oceania has 2 of 5 OFF-TOPIC sweetener stories ('Samyang... allulose', 'sucralose... thaumatin')"
        ]},
        "coverage": {"score": 10, "evidence": [
          "Header answered: 20/20, and every item has at least one real story",
          "LABORATORY | Africa, a thin topic, still yields 'Zambia upgrades Livingstone lab to speed up phytosanitary testing' (FreshPlaza)",
          "Converter Foil | Northern America has only 3 rows but includes the on-topic 'Aluminum Foil From Armenia, Brazil, Oman, Russia, and Turkey; Institution of Five-Year Reviews' (Federal Register)"
        ]},
        "metadata_integrity": {"score": 9, "evidence": [
          "Header: no-date 0 (0%), stale 0 (0%), no-publisher 0 (0%), dup 0",
          "Publishers are named on every row, e.g. Reuters, Mysteel and Federal News Network",
          "LABORATORY | Africa '“Life science industry in South Africa will have faster access...”' (BioSpectrum) is dated 2026-10-24, but its own summary says it is a March 2024 interview"
        ]},
        "story_quality": {"score": 9, "evidence": [
          "PE Resins | US: 'Dow CEO sees upside to Q4 guidance...' gives the 7¢/lb October and 5¢/lb November increases",
          "PROFESSIONAL SERVICES | LATAM: 'CNP expands in Brazil, enters Mexico with Prudential acquisition' states a US$4bn deal value",
          "Film | CN: 'China BOPP prices hit new high in “Golden September”, yet industry losses deepen' explains the cost and demand drivers",
          "Almost no rows simply repeat the headline, and none are boilerplate"
        ]},
        "trust": {"score": 7, "evidence": [
          "Header errors: 0",
          "About 10 of 148 rows are BAD URL pointing to index pages, e.g. PROFESSIONAL SERVICES | LATAM Reuters story at 'https://www.reuters.com/' and SOLVENTS MEK story at 'mysteel.net/commodities/phenol-and-acetone-derivatives/'",
          "Road Freight | Europe has 2 BAD URL rows: IRU 'newsroom' and Logistics Manager '/road-freight/'",
          "LABORATORY | Africa Eppendorf interview carries a re-stamped date that its own content contradicts"
        ]}
      },
      "verdict": "Compact, precise and richly summarised across all 20 topics; the flaws are a run of index-page URLs, one re-dated 2024 interview and a weak External Manufacturing item."
    },
    {
      "label": "B",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Header no-date: 84 (81%) and mkt-report: 29 (28%); undated rows fail the date requirement for a TP",
          "Film | CN: 7 rows, all undated, 5 of them MKT-REPORT, e.g. 'China BOPP Film Market Size & Share Outlook to 2031' (Mordor Intelligence)",
          "LABORATORY | Africa: all 3 rows LABELLED NOT-NEWS ('Calibration and Maintenance of Laboratory Instruments' tender, Amotech Africa blog, MDPI paper)",
          "Best item is CONSTRUCTION | Europe, with real deals such as 'Vinci to buy German HVAC specialist', though 7 of its 8 rows are undated"
        ]},
        "coverage": {"score": 6, "evidence": [
          "Header answered: 20/20",
          "LABORATORY | Africa has no real news article at all",
          "PROFESSIONAL SERVICES | LATAM returns a single row, 'LatAm’s largest markets lag behind in female partnership figures', which is BAD URL",
          "PE Resins | US is dominated by LABELLED NOT-NEWS market-report pages (pmarketresearch.com, grandviewresearch.com)"
        ]},
        "metadata_integrity": {"score": 2, "evidence": [
          "Header no-date: 84 (81%), the severe flag",
          "Every row is undated in Film | CN (7 of 7), PE Resins | US (7 of 7) and SOLVENTS (6 of 6)",
          "No-publisher is 0, but that cannot offset an 81% missing-date share"
        ]},
        "story_quality": {"score": 6, "evidence": [
          "LOGISTICS | Western Africa: 'Africa’s Shipping Map Is Changing' cites a 34.4% Asia–West Africa capacity rise",
          "Road Freight | Europe: 'Logistics giants’ Q1 results expose weak road freight recovery' gives specifics on DSV and K+N",
          "Many summaries describe market-report pages rather than news, e.g. SOLVENTS 'Acetone Market Size, Share and Trends Report' (Grand View Research)"
        ]},
        "trust": {"score": 5, "evidence": [
          "Header errors: 0",
          "Converter Foil | Northern America: the 'Novelis $1.7B Fire Impact' row links to indexbox '/costcos-100-inch-tvs-surge-in-popularity...' (BAD URL)",
          "EXTERNAL MANUFACTURING: 'North America Flexible Packaging Market' links to mordorintelligence '/clove-oil-market'",
          "Molasses | Oceania: the 'Australian Sugar Manufacturers' row is a LinkedIn company page (NOT-NEWS, BAD URL)"
        ]}
      },
      "verdict": "Summaries are readable, but 81% of rows lack dates and the set leans heavily on market-report pages, with several URLs that point to unrelated pages."
    },
    {
      "label": "C",
      "axes": {
        "precision": {"score": 3, "evidence": [
          "Header mkt-report: 98 (24%) and not-news: 38 (10%) across 400 rows",
          "Molasses | Oceania: 14 MKT-REPORT rows and no Oceania news, e.g. 'Top 10 Companies in the Southeast Asia Carob Molasses Market' and several LinkedIn pulse posts",
          "Packaging Boxes | IN: 9 Justdial directory listings, e.g. 'Packaging Box in Hyderabad - Durable, Customizable & Eco-Friendly Options - Justdial Verified'",
          "Strongest items are Whey Ingredients | Northern Europe ('Whey protein prices more than double as demand surges') and PE Resins | US ('US/Canada September PE contracts settle up 5¢/lb')"
        ]},
        "coverage": {"score": 7, "evidence": [
          "Header answered: 20/20",
          "Molasses | Oceania has no real Oceania sugar or molasses story among its 20 rows",
          "Film | CN offers little beyond Chinese-language pages such as '塑料薄膜：国内供应过剩' (sci99) amid factory pages and GII reports"
        ]},
        "metadata_integrity": {"score": 5, "evidence": [
          "Header no-publisher: 400 (100%), but no-date 0 and stale 0",
          "Header dup: 3, e.g. PROFESSIONAL SERVICES | LATAM 'Andersen Global透過與MHR合作...' flagged DUP of #1",
          "Film | CN: an old Economic Times 'Jindal Poly Films in talks to acquire European operations of DuPont Teijin Films' (printarticle/58918150) is stamped 2026-10-25"
        ]},
        "story_quality": {"score": 3, "evidence": [
          "CONVERTING AND FINISHING MACHINES: the summary for 'CNC Turning Centers Market Size & Share' is the fragment '- collectively accounted for approximately 26.1% of market revenue.'",
          "PE Resins | US: the 'Table of Content - PE Resin Market' summary is just 'Dow LyondellBasell SABIC INEOS'",
          "Many summaries are non-English, e.g. Converter Foil '핫푸드용 호일 포장재 시장 보고서' and Film | CN 'BOPP 필름 시장'",
          "A minority are substantive, e.g. Road Freight | Europe Eurostat '13.29 billion tonnes... increase of 1.8%'"
        ]},
        "trust": {"score": 4, "evidence": [
          "Header errors: 0, but roughly 55 rows are BAD URL archive or category pages, e.g. IT & TELECOM | Northern Africa 'TechTarget News' page/32 and 'North Africa tech - tech dot africa'",
          "PE Resins | US: rows headlined 'Federal court backs Oregon EPR program' and 'Thank you for registering!' carry an unrelated 'Houston, 9 October (Argus) — September contracts...' summary; the row contradicts itself",
          "Film | CN: 4 guofengfilms.com language landing pages (Turkish, French, Italian, Japanese) are presented as news"
        ]}
      },
      "verdict": "High volume and no dates missing, but results are swamped by market-report spam, directory listings, archive pages and mismatched summaries, with no publishers named."
    },
    {
      "label": "D",
      "axes": {
        "precision": {"score": 4, "evidence": [
          "LABORATORY | Africa: 4 of 4 OFF-TOPIC, e.g. 'Transnet and Wabtec sign R6.6bn locomotive support deal' and 'Cyprus to supply natural gas to Europe by 2028'",
          "PROFESSIONAL SERVICES | LATAM: 11 of 20 rows are the US Meta privacy ruling, e.g. 'Meta ordered to pay $25 billion penalty to New Mexico'",
          "LIQUIDS | Southern Africa: 7 Sasol stories off-topic for inks and adhesives, e.g. 'Sasol signs fuel supply deal with White Desert for polar flights'",
          "Strongest items are PAPER | Northern Europe ('Norske Skog Approves Saugbrugs PM6 Rebuild') and CONSTRUCTION | Europe ('German construction orders surge by record 23% in August')"
        ]},
        "coverage": {"score": 5, "evidence": [
          "Header answered: 18/20; Converter Foil | Northern America and Molasses | Oceania are NO RESULTS RETURNED",
          "Film | CN returns only one row, the LABELLED NOT-NEWS 'Five Trusted BOPP Thermal Lamination Film Manufacturers in China 2026'",
          "LABORATORY | Africa has no relevant row, so effectively 4 of 20 entities are uncovered"
        ]},
        "metadata_integrity": {"score": 9, "evidence": [
          "Header: no-date 0 (0%), stale 0, no-publisher 0, dup 1",
          "Rows carry precise timestamps and named outlets, e.g. '2026-10-23 11:36:18' Bloomberg 'London Developer Halts Major Project...'",
          "HR SERVICES | Mid Atlantic: AM Best Aetna release flagged DUP of #17"
        ]},
        "story_quality": {"score": 5, "evidence": [
          "Many summaries only repeat the headline, e.g. CONVERTING 'Jyoti CNC Automation consolidated net profit declines 19.99% in the June 2026 quarter.' and PE Resins 'Dow Reports Strong Q2 Earnings Growth.'",
          "HR SERVICES | Mid Atlantic: 'Oscar Health, Inc. 2026 Third Quarter Earnings Conference Call.' adds nothing beyond the title",
          "Some rows are informative, e.g. LOGISTICS | Western Africa 'CMA CGM announces new congestion charges for Tema, Freetown and Monrovia'"
        ]},
        "trust": {"score": 7, "evidence": [
          "Header errors: 1 (SOLVENTS)",
          "SOLVENTS: Bloomberg 'Indian Drugmaker Taps Private Credit for Japanese Acquisition' is BAD URL, and its summary describes Chandra Asri buying Esso stations",
          "LABORATORY | Africa: Cyprus gas summary splices in unrelated text ('Reliance Industries ramps up diesel exports')"
        ]}
      },
      "verdict": "Clean, well-dated metadata from reputable outlets, but heavy entity drift (Meta, Sasol, Wabtec), two empty topics and many headline-only summaries."
    },
    {
      "label": "E",
      "axes": {
        "precision": {"score": 6, "evidence": [
          "Cheese, Cultures, Milk Powders | US: all 20 rows on-topic, e.g. 'US dairy processors invest $15 billion in manufacturing expansion across 23 states' (New Food)",
          "IT & TELECOM | Northern Africa: 19 of 20 on-topic, e.g. 'Libya’s O3 Group Unveils Digital Infrastructure Plans After Medusa Cable Landing'",
          "Converter Foil | Northern America is the weakest item: about 11 OFF-TOPIC rows, including copper-foil stories such as 'Lotte Energy Materials to Bring Malaysian Copper Foil Operations...' and German foil exports",
          "Molasses | Oceania: about 13 of 20 OFF-TOPIC (Philippines, Mauritius, Tanzania sugar); LIQUIDS | Southern Africa about 12 OFF-TOPIC (lubricants, Kenya paints)"
        ]},
        "coverage": {"score": 9, "evidence": [
          "Header answered: 20/20",
          "Molasses | Oceania still yields Fiji sugar stories, e.g. 'Labasa FSC Mill tops mills in sugar productivity' (Fiji Sun)",
          "LABORATORY | Africa has relevant rows such as 'Ghana Standards Authority Seeks Replacement of Aging Lab Equipment'"
        ]},
        "metadata_integrity": {"score": 6, "evidence": [
          "Header no-publisher: 400 (100%), but no-date 0 and stale 0; domains are shown on every row",
          "Header dup: 5, e.g. PE Resins | US 'Dow bullish on PE pricing into 2027' DUP of #1 and four in Film | CN",
          "LIQUIDS 'Adhesive shortage reaction' (svmag) is stamped 2026-08-22 but its body says 'Published: 7th Nov 2022'; PAPER Norske Skog Golbey release is dated 22.05.2025 inside the row"
        ]},
        "story_quality": {"score": 6, "evidence": [
          "PAPER | Northern Europe: 'Billerud Q3 2026: sales grow...' gives net sales of SEK 10,166m and adjusted EBITDA of SEK 1,032m",
          "Packaging Boxes | IN: 'Corrugated box makers face a rough ride...' quantifies a 25–35% kraft-paper rise",
          "Some extracts carry page cruft, e.g. Converter Foil Reuters 'Subscribe # Cutting Canada tariffs... Text * Small Text * Medium Text' and ChemOrbis contact-number boilerplate",
          "Film | CN summaries are almost entirely Chinese, e.g. '[隆众聚焦]：地缘政治反复扰动心态'"
        ]},
        "trust": {"score": 7, "evidence": [
          "Header errors: 0",
          "Converter Foil | Northern America: 'German Aluminium Foil Exports...' is hosted on the typosquat-looking domain 'brewersassocation.org'",
          "About 4 BAD URL rows, e.g. CONSTRUCTION 'news.cision.com/assemblin-caverion/ListItems' and LIQUIDS 'engineeringnews.co.za/topic/adhesives'"
        ]}
      },
      "verdict": "Broad, mostly real industry news with solid coverage, held back by off-topic drift in foil, molasses and liquids, missing publisher names, some mis-dated rows and heavy non-English content."
    }
  ]
}
```

## Notes

Providers C and E both hit the 20-per-topic cap with 100% missing publishers, but their content differs sharply. E's rows are mostly genuine trade-press and company news. C's rows are dominated by market-report landing pages, LinkedIn pulse posts, Justdial directory listings and archive pages, and some C rows (for example the Argus EPR items) pair a headline with an unrelated summary.

D shows a different failure mode: clean, timestamped metadata from reputable outlets, but persistent drift to the wrong entity. Examples are the Meta privacy ruling for LATAM professional services, Sasol fuel deals for Southern African inks and adhesives, and Wabtec locomotives for African laboratories. B's 81% no-date share makes its otherwise readable summaries hard to act on.

A looks strongest on most axes but still has real weaknesses. About 7% of its rows (10 of 148) carry URLs pointing to section or index pages rather than the story, such as reuters.com/, Mysteel and ICIS category pages, and the IRU newsroom. One LABORATORY row presents a 2024 interview under an October 2026 date. Its External Manufacturing item is mostly flexible-packaging converter news rather than tolling or contract services. Its smaller volume (148 rows) also means thinner coverage on some topics, such as Converter Foil with 3 rows and Laboratory with 4.

---

## Recomputed scorecard (harness — authoritative)

Axis scores are the model's; `weighted`, `final`, caps and the ranking
are recomputed by the harness. If numbers in the raw output above
disagree, this table wins.

| Rank | Provider | precision | coverage | metadata_integrity | story_quality | trust | weighted | final | caps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 7.4 | 10.0 | 9 | 9 | 7 | 8.34 | 8.34 | — |
| 2 | E | 5.8 | 10.0 | 6 | 6 | 7 | 6.88 | 6.88 | — |
| 3 | D | 3.9 | 6.0 | 9 | 5 | 7 | 5.71 | 5.71 | — |
| 4 | C | 2.6 | 7.0 | 5 | 3 | 4 | 4.11 | 4.0 | metadata_soft, trust, precision |
| 5 | B | 1.6 | 2.0 | 2 | 6 | 5 | 2.91 | 2.91 | metadata_hard, precision |

---

## Row labels (harness — authoritative)

Every shown row was labelled in a separate per-topic pass; precision
and coverage are counted from those labels and replace the judge's
scores (shown in brackets). A row is clean if on-target and not flagged as duplicate, stale, undated or not-news, or as a market report beyond the first 2 for its topic.
*Padded* topics were answered only with false positives; each padded topic cancels 1 answered topic in coverage.

| Provider | precision | coverage | clean rows | off-topic | name-drop | not-news | bad URL | flagged | answered | padded | unlabelled |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Exa | 5.8 (6) | 10.0 (9) | 232/400 | 98 | 52 | 9 | 4 | 5 | 20/20 | 0 | 0 |
| Linkup | 1.6 (3) | 2.0 (6) | 17/104 | 3 | 6 | 20 | 6 | 52 | 12/20 | 8 | 0 |
| Perplexity Agent | 7.4 (8) | 10.0 (10) | 110/148 | 18 | 10 | 0 | 10 | 0 | 20/20 | 0 | 0 |
| Perplexity Search | 2.6 (3) | 7.0 (7) | 104/400 | 32 | 41 | 146 | 58 | 19 | 17/20 | 3 | 0 |
| Syracuse | 3.9 (4) | 6.0 (5) | 108/276 | 138 | 25 | 3 | 1 | 1 | 15/20 | 3 | 0 |

**Linkup**

- Converter Foil | Northern America (intent: Aluminium): 2 rows, none clean
- EXTERNAL MANUFACTURING / TOLLING | Northern America (intent: ASSEMBLY SERVICES, METALIZATION SERVICES, POUCHING/BAGGING SERVICES): 3 rows, none clean — paper bag converter acquisition
- Film | CN (intent: BOPP Film, BOPET, PE Film): 7 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 3 rows, none clean
- Molasses | Oceania (intent: Sugar & Sweeteners): 5 rows, none clean
- PE Resins | US (intent: Elastomer, HDPE Bio, LDPE C4): 7 rows, none clean
- PROFESSIONAL SERVICES | LATAM (intent: CONSULTING, FINANCIAL SERVICES, LEGAL SERVICES): 1 rows, none clean
- SOLVENTS |  (intent: Ethyl Acetate, Acetone, MEK): 6 rows, none clean

**Perplexity Search**

- Converter Foil | Northern America (intent: Aluminium): 20 rows, none clean — Chinese aluminium JV production target; Novelis Alabama can-sheet rolling plant first coil; Quebec aluminium rolling mill project; Rio Tinto low-carbon billet partnership
- HR SERVICES | Mid Atlantic (intent: CORPORATE SOCIAL RESPONSIBILITY (CSR), EMPLOYEE HEALTH INSURANCE, FLEET MANAGEMENT): 20 rows, none clean — HR strategy in the Midwest
- Molasses | Oceania (intent: Sugar & Sweeteners): 20 rows, none clean — Indian sugar companies' margins and regulation; Thailand sugar industry blog

**Syracuse**

- Film | CN (intent: BOPP Film, BOPET, PE Film): 1 rows, none clean
- LABORATORY | Africa (intent: LAB EQUIPMENT MAINTENANCE AND REPAIR, POLYMER CHARACTERIZATION, THERMAL ANALYSIS): 4 rows, none clean — Cyprus natural gas exports to Europe; Transnet-Wabtec locomotive support deal; UFlex aseptic packaging plant in Egypt; Wabtec locomotive services deal in Guinea
- LIQUIDS | Southern Africa (intent: Adhesives, Inks, Solvents): 8 rows, none clean — Sasol green hydrogen collaboration; Sasol green hydrogen study; Sasol pollution health study; Sasol sells nitrates/explosives business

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
| 1 | Perplexity Agent | 8.34 (8.1–8.6) | 6.6–8.1 | 10.0–10.0 | 100% | 100% |
| 2 | Exa | 6.88 (6.5–7.2) | 4.7–6.8 | 10.0–10.0 | 100% | 100% |
| 3 | Syracuse | 5.71 (4.9–6.4) | 2.9–5.0 | 2.5–9.0 | 100% | 100% |
| 4 | Perplexity Search | 4.0 (3.2–4.0) | 1.6–3.6 | 4.0–10.0 | 96% | 96% |
| 5 | Linkup | 2.91 (2.3–3.9) | 1.0–2.3 | 0.0–6.0 | 96% | — |
