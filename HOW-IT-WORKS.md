# How the benchmark works

Details behind the [results summary in the README](README.md#results-history).

## Running the benchmark

### 1. Setup

Copy `.env.sample` to `.env` and fill in your API keys:

```sh
cp .env.sample .env
```

Keys needed:

| Variable | Provider |
|---|---|
| `EXA_API_KEY` | Exa |
| `LINKUP_API_KEY` | Linkup |
| `PERPLEXITY_API_KEY` | Perplexity (both Search and Agent) |
| `SYRACUSE_API_KEY` | Syracuse |
| `TAVILY_API_KEY` | Tavily |
| `TINYFISH_API_KEY` | TinySearch (client exists, commented out in `CLIENTS`) |
| `NEWSAPI_API_KEY` | NewsAPI (client exists but is not run) |
| `ANTHROPIC_API_KEY` | Claude (for the analysis step) |

Which providers run, and at which tier, is set by the `CLIENTS` dict in
`main.py`. Comment a provider out to drop it from a run. Tavily was left out
of runs from 2026-09-06 and is back from 2026-12-09, at `basic`.

Since 2026-12-08 every provider with tiers runs at its standard, single-pass
tier: Exa `auto`, Linkup `standard`, Perplexity Agent `fast` and Tavily
`basic`. Earlier runs
used Linkup `deep` and Perplexity Agent `low`.

### 2. Run the comparison

```sh
uv run python main.py 2026-03-08
```

Each provider is asked for news from the last 90 days, at most 20 results per
query (TinySearch returns one page of up to 10, so its top-20 figures equal its top-10). Alongside the real companies, three made-up companies, with new names each run, are queried as
controls (see [Controls](#made-up-control-companies)). Results are written to
`results/2026-03-08/`:

```
results/2026-03-08/
  companies.csv     # all provider results for company queries
  industries.csv    # all provider results for industry/location queries
  queries.json      # what was queried: company profiles, which names are controls,
                    # each provider's client and tier
  usage.jsonl       # one line per API call: provider, tier, success, cost in USD
  url-checks.json   # each article page's own date, or its earliest archive capture
  errors/           # per-provider error logs
```

After the run every returned article page is fetched once, while it is fresh,
and its own publication date recorded. Pages that cannot be read (bot walls,
dead links) are looked up in the Internet Archive instead. The analysis uses
this to catch dates a provider got wrong (see [Misdated articles](#misdated-articles)).
Pass `--skip-page-checks` to leave this to the analysis step.

Every API call is logged with its cost. Exa and Perplexity Agent report their
own cost in each response, so that figure is used. Linkup and Perplexity Search
don't, so their list prices are taken from `LIST_PRICES_USD` in `utils.py`
(dated; update it when a price changes). Syracuse has no list price set yet.
The analysis reports spend per provider beside the scores, including the cost
per *useful* query: one whose results could be fed into a pipeline unfiltered
(at least one clean row, and at least two-thirds of the rows shown clean).
Spend never affects a score.

How many results to ask for is the caller's choice, and for a ranked search
engine the later results are where the junk is. Every row records its position
in the provider's own list (`rank`), so the analysis also scores each
provider's top 5, 10 and 20 from the same call and prices them (Exa charges per
result above 10; the others charge per call). The *Result count* section and
its `cost-quality-*.svg` chart show cost per query against the share of useful
queries at each count. Providers with no price appear as a line, with the
price per call at which they would match each point. This section is reported,
not scored.

To also see what paying more buys, run a tier sweep:

```sh
uv run python main.py 2026-12-08-sweep --tier-sweep
```

This adds a column for each tiered provider's premium, multi-step tier (Exa
`deep`, Linkup `deep`, Perplexity Agent `medium`, set in `PREMIUM_TIERS`) and
labels every tiered column with its tier, e.g. `Linkup (standard)` and
`Linkup (deep)`. It costs more than a regular run. Analyse it as usual, but
don't add it to `results/history.csv`.

To add company profiles to an older run before re-analysing it:

```sh
uv run python main.py 2026-10-25 --manifest-only
```

To add control companies to an older run as well (this replaces `--manifest-only`, and calls the APIs of the providers already in that run, at the tiers that run used):

```sh
uv run python main.py 2026-10-25 --add-controls
```

Failed calls appear in the CSVs as rows with headline `*** ERROR ***`. They
are counted against the provider's reliability.

### 3. Run the AI analysis

```sh
uv run python analyse.py results/2026-03-08
```

This writes to `results/2026-03-08/AI-analysis/`:

```
claude-companies-{timestamp}.md     # scored analysis for company queries
claude-companies-{timestamp}.json   # machine-readable scorecard
claude-industries-{timestamp}.md    # scored analysis for industry queries
claude-industries-{timestamp}.json
row-labels-{timestamp}.json         # per-row labels behind precision and coverage
decode-key-{timestamp}.json         # maps the anonymised letters back to provider names
```

It also prints a summary for the README's results history.

Other options:

```sh
uv run python analyse.py results/2026-03-02                          # re-analyse an older run
uv run python analyse.py results/2026-03-08 --model claude-sonnet-4-6 # cheaper model for quick iteration
uv run python analyse.py results/2026-03-08 --max-articles 15        # show the judge fewer articles per item
uv run python analyse.py results/2026-03-08 --label-model claude-sonnet-4-6  # cheaper model for the row-labelling pass
uv run python analyse.py results/2026-03-08 --readme-only            # regenerate the README summary from existing analysis files
```

The default judge model is `claude-opus-5-5`, run at `high` effort (pinned in
`analyse.py` so a change of server default cannot move scores). The judge is
shown up to 20 articles per company or topic per provider.

## Anti-bias design

The author of this benchmark is also the author of Syracuse. This creates an obvious risk: any AI with knowledge of Syracuse — and knowledge that it is being evaluated by its author — might soften its criticism or give it undeserved benefit of the doubt.

`analyse.py` addresses this with four measures:

**1. Provider name anonymisation.** Before any data is sent to the AI, the provider names are randomly shuffled and replaced with letters (A, B, C…, one per provider in the run). The mapping is stored locally in `decode-key-{timestamp}.json` but the AI never sees it. The AI cannot defer to "Syracuse" because it does not know which label it is.

**2. Unsparing system prompt.** The model must use the full 0–10 range, may not give everyone the same middling score, and must back every score with concrete evidence that names a queried company or topic and quotes a headline, source or count.

**3. Ground-truth flags computed by the harness.** Dates, duplicates, market-report pages, not-news pages, missing publishers and errors are detected in code, not left to the model's judgement (see [Flags](#flags-computed-by-the-harness)). Everything a provider returns — headline, summary, publisher, any label — is treated as that provider's claim, to be checked against the rest of the row.

**4. The harness does the arithmetic.** The model only scores each axis. The weighted score, the caps and the final ranking are computed in code, so the model cannot quietly reorder providers. Precision and coverage are not scored by the model at all: they are counted from per-row labels (see [How precision and coverage are counted](#how-precision-and-coverage-are-counted)). For the axes the judge does score, it must cite a weak and a strong item wherever a provider is uneven, and story quality is scored against fixed anchors, so the score does not depend on which items it happened to quote.

## What is evaluated

Each provider is scored 0–10 on five axes, separately for company queries and industry queries:

| Axis | Weight | 10 looks like | 0 looks like |
|---|---|---|---|
| Precision | 35% | Every returned article is relevant and on-topic | Wrong-entity, off-topic, not-news or stale content; or no results at all |
| Coverage | 20% | At least one real, relevant article for nearly every queried company or topic | Many queried companies or topics get no results |
| Metadata integrity | 15% | Every article has a date within the 90-day window and a named publisher | Many articles with no date or a stale date (severe); many with no publisher (about half as severe) |
| Story quality | 15% | Summaries let the user decide without clicking | Boilerplate, cookie banners, "subscribe to read" |
| Trust | 15% | No errors, no suspicious URLs | Hallucinated URLs or facts; high error rate |

The scoring prefers avoiding false positives over finding every story: 5 clean on-topic articles beat 30 articles of which half are about the wrong company.

The judge scores metadata integrity, story quality and trust. The harness counts precision and coverage (below).

### How precision and coverage are counted

Before the main judging call, a separate pass labels every row, one company or topic at a time. It sees every provider's rows for that item, shuffled and unlabelled so it cannot tell which provider returned which. For a company it also gets a one-line **profile** of the company that was meant (from `examples.py`; providers never see it). For a topic it gets the industry, the geography and the intended sub-segments. Each row gets one of four labels:

| Label | Company meaning | Topic meaning |
|---|---|---|
| On target | Substantive news about the company, or its parent, subsidiary or brand | Substantive news about the industry in that geography |
| Name-drop | The right company, mentioned only in passing | The segment or region only in passing, e.g. a global wrap |
| Wrong entity / off-topic | A different organisation sharing part of the name, or unrelated content | A different industry or sense of the term, a clearly different region, or unrelated content |
| Not news | About pages, listings, job ads, social posts, report landing pages | The same, except a report page specific to the segment and region |

A row is **clean** if it is on target and not flagged as a duplicate, stale, undated, market report or not news. For topics, the first two market-report pages are allowed, as useful state-of-market context.

- **Precision** = 10 × clean rows ÷ all rows shown.
- **Coverage** = 10 × (items with at least one clean row − items answered *only* with false positives) ÷ items queried.

Returning only junk for a company or topic therefore scores *worse* than returning nothing. The rubric ranks avoiding false positives above finding everything, and a caller acts on junk but knows to look elsewhere after silence.

The labels come from a model too, so they are saved with each run (`row-labels-{timestamp}.json`) and shown inline to the main judge.

### Made-up control companies

Three plausible but non-existent companies are queried alongside the real ones. Any article returned for one is a false positive with no judging needed. Control rows count against precision, each control company answered counts against coverage like a padded company, and the judge never sees them, since that would reveal which names are fake.

The names are invented afresh for every run (`make_control_companies` in `examples.py`) and recorded only in that run's `queries.json`. A fixed list would stop working once published, because the names would then exist on the web. An invented name can still turn out to belong to a real company, so the report flags any control answered by two or more providers that left another control unanswered. Providers that answer every control are just padding, and say nothing about any one name. Check a flagged control's headlines before trusting it.

### How sure is the ranking?

About 40 companies and 20 topics are queried, so some of the gap between providers is just which items happen to be on the list. Because precision and coverage are counted rather than judged, the harness can resample the items 2000 times, using the same resample for every provider, and recount precision, coverage, final score and rank each time. Each report shows:

- a 95% range for each provider's final score, precision and coverage
- how often each provider kept its rank
- how often it stayed ahead of the provider ranked below it

A provider ahead in under 90% of resamples is marked *not separated* from the next one, and the README summary says so rather than calling it a win.

This only measures which items were sampled. The judge's scores and the row labels are held fixed, so the real uncertainty is wider than shown.

### Caps

Some failures cannot be made up for by strength elsewhere. The final score is capped when:

| Condition | Final score capped at |
|---|---|
| Metadata integrity ≤ 3 | 5.0 |
| Metadata integrity ≤ 5 | 7.0 |
| Trust ≤ 4 | 4.0 |
| Precision ≤ 3 | 5.0 |

Providers are ranked by final score. Ties are broken by precision, then metadata integrity.

### Flags computed by the harness

These are marked on each article before the judge sees it, and counted per provider:

| Flag | Meaning |
|---|---|
| No date | The provider gave no publication date |
| Stale | Dated more than 90 days before the run |
| No publisher | The provider gave no publisher name. The article's domain is shown instead, but a domain is not credited as a publisher because any URL yields one |
| Duplicate | Same headline as another article from that provider, whichever outlet carried it |
| Market report | A market-research landing page or SEO announcement, not news |
| Not news | Social posts, forum threads, videos and company About pages |
| No results | The provider returned nothing for that company or topic |
| Misdated | Independent evidence shows the article existed more than a week before the provider's date. See below |

The judge also gets two harness-computed sections when they apply:

- **Provider self-reported relevance.** Where a provider returns its own relevance score (in practice only Tavily), the harness reports items where it returned many articles but scored all of them as weak. Nothing is filtered out on the score.
- **Spelling-variant consistency.** Some companies are queried under two spellings (e.g. "Klöckner Pentaplast" and "Klockner Pentaplast"). For each provider this shows the article count for each spelling and how many URLs the two have in common. Answering only one spelling counts as a missed company.

### Misdated articles

Some providers have a model write each row, including its date. A model can
give an old article a recent date, and nothing in the row would show it: on the
2026-11-28 run one provider dated Economic Times and FreshPlaza articles from
2012–2025 as November 2026. So the harness checks dates against evidence the
provider did not supply:

- the article page's own publication date, fetched once per run;
- for pages that cannot be read (bot walls, dead links), the Internet
  Archive's earliest capture of the URL, which shows the page already existed
  by then (section and company pages are skipped, since they exist for years
  whatever story is attached to them);
- a date written in the URL itself.

A row is *misdated* when any of these shows the article existed more than 7
days before the provider's date. Such a row:

- counts as stale, and so as a false positive, when its real date is outside
  the 90-day window;
- costs twice as much on metadata integrity as an undated row, because a
  confident wrong date misleads where a blank does not;
- caps trust at 10 − 1.5 × the misdated percentage of the provider's rows, so
  about 4% engages the trust cap (final score ≤ 4.0).

A row with no evidence costs nothing, so citing publishers that block automated
requests is not penalised. That also makes each provider's misdated share a
floor. The report lists every misdated row with its evidence.

## Interpreting the output

The analysis files use the anonymised letters throughout. To decode:

1. Open the `decode-key-{timestamp}.json` file alongside the analysis:
   ```json
   { "label_to_provider": { "A": "Syracuse", "B": "Linkup", ... } }
   ```

2. In each analysis `.md`, the **Recomputed scorecard** table is authoritative: the axis scores are the model's, and the weighted score, caps, final score and rank are recomputed by the harness. If numbers in the model's raw output disagree with it, the table wins.

3. In each `.md`, the **Row labels** section gives the counted precision and coverage next to the judge's own view (in brackets), the label counts, each provider's padded companies or topics, and (for companies) any control companies it answered.

4. In each `.md`, **How sure is the ranking?** shows which adjacent providers are within noise of each other. Don't read a gap between two providers marked *not separated* as a real difference.

5. The evidence strings under each axis and the **Notes** section say what each provider got wrong, with examples. That is where the most actionable competitive intelligence lives.

Note: the mapping is re-randomised on every run of `analyse.py`, so Provider A in one run is not necessarily the same as Provider A in another.
