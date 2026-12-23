# CLAUDE.md — Notes for Claude Code

## Running commands

Always use `uv run python` — never `python` directly or `pip`.

```sh
uv run python main.py 2026-03-08          # run benchmark, saves to results/2026-03-08/
uv run python main.py 2026-03-08-sweep --tier-sweep   # also run premium tiers; not for history.csv
uv run python analyse.py results/2026-03-08   # run AI analysis on those results (checks article dates first)
uv run python analyse.py results/2026-03-02   # re-analyse an older run
```

Installing packages:

```sh
uv add <package>       # add dependency
uv add --dev <package> # add dev dependency
```

## Git

Commit directly to `main`. Do not create a branch unless asked to.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Runs all providers at their lineup tiers, writes companies.csv + industries.csv + queries.json |
| `analyse.py` | Calls Claude API with anonymised data, writes analysis markdown |
| `url_checks.py` | Fetches every article URL once per run (cached in `{run}/url-checks.json`) and gives independent date evidence per URL: page date, Wayback Machine first capture, date in the URL |
| `audit_urls.py` | One-off audit: checks a run's rows against their pages (date, title, site) with corroboration and archive fallbacks; writes `{run}/url-audit/` |
| `history.py` | Regenerates `docs/rank-history-{companies,industries}.svg` and the README's results-history tables from `results/history.csv`; append each new run's ranks there, and add an entry to `ERAS` when the scoring method changes |
| `examples.py` | Company names, company profiles, made-up control companies and industry/location combos |
| `utils.py` | Shared config: API key loading, 90-day date window, error logging, `publisher_domain`, usage/spend logging and `LIST_PRICES_USD` |
| `queries.py` | Canonical query text shared by all providers |
| `exa_client.py` | Exa provider wrapper |
| `linkup_client.py` | Linkup provider wrapper |
| `perplexity_search_client.py` | Perplexity Search API wrapper (`/search`) |
| `perplexity_agent_client.py` | Perplexity Agent API wrapper (`/v1/agent`) |
| `syracuse_client.py` | Syracuse provider wrapper |
| `tavily_client.py` | Tavily provider wrapper |
| `tinysearch_client.py` | TinySearch wrapper (commented out in CLIENTS in main.py until a key is set). One request per query: TinySearch has no result-count parameter, so it returns its first page (the docs' example holds 10) where the others are asked for 20. Location is left at the API default (US) |
| `newsapi_client.py` | NewsAPI wrapper (currently excluded from CLIENTS in main.py) |

Results go to `results/{prefix}/` (companies.csv, industries.csv, queries.json, errors/, AI-analysis/).

## Key design decisions

**Why provider names are anonymised in analyse.py:** The author of this repo is also the author of Syracuse. Any AI model that knows this may unconsciously soften criticism of Syracuse. The anonymisation (random shuffle to letters A, B, C… — one per provider, currently six) ensures the model evaluates on data alone. The decode key is saved locally. Do not remove this feature.

**Why there are two Perplexity clients:** Perplexity ships two APIs that behave
so differently they cannot fairly share one row in the comparison.
`perplexity_search_client.py` calls `/search`, which returns real indexed pages
— no model name, no publisher field, and a hard cap of 20 results per query.
`perplexity_agent_client.py` calls `/v1/agent`, which synthesises an article
list with publisher names and written summaries. Both are listed in `CLIENTS`;
comment either out for a given run. `make_anonymization` scales past five
providers automatically, and the prompt text takes its provider count and label
range from the run via `fill_provider_counts`, so running both is safe.

**Why the Agent client replaced the Sonar one:** Perplexity retires
`/chat/completions` on 2026-09-27, so benchmarking it is not useful to anyone
choosing a provider now. Sonar tiers map onto Agent presets (`sonar` → `fast`,
`sonar-pro` → `low`, `sonar-reasoning-pro` → `medium`, `sonar-deep-research` →
`high`). Runs up to 2026-11-28 used `low`, the old `sonar-pro` equivalent; the
regular lineup now uses `fast` (see "Why the lineup runs standard tiers").
The old client is recoverable with `git show 5380b36:perplexity_client.py`.

**Why the Agent client puts the date window in the prompt:** `/v1/agent` rejects
`search_after_date_filter` / `search_before_date_filter` with `unknown field`,
unlike both Sonar and the Search API. The window is therefore requested in the
prompt and genuinely enforced by `filter_recent_real_articles` in `main.py`.

**Why the Agent client ignores the `search_results` blocks:** the response
carries the raw retrieved pages alongside the synthesised answer, and it would
be easy to cross-check returned URLs against them. Doing so would hide
fabricated URLs — a defect this benchmark exists to detect, and Sonar's historic
failure mode (see the 2026-05-11 and 2026-03-31 runs). The synthesis path is
read as-is, on purpose. Reading the raw pages instead would also just duplicate
what `perplexity_search_client.py` already measures.

**Why `examples.py` queries some names twice:** "Klöckner Pentaplast" and
"Klockner Pentaplast" are one company under two spellings. `analyse.py` folds
queried names on accent/case/punctuation (`_variant_key`), and where two names
collapse to the same key it emits a `SPELLING-VARIANT CONSISTENCY` section:
per provider, the article count for each spelling and the share of returned
URLs common to both. Previously the judge saw the two as unrelated companies
and the robustness question — does the provider still find the company when
the caller omits the umlaut? — never reached the report. The section is
harness-computed ground truth, feeds `coverage` (answering one spelling only is
a missed entity) and `precision` (junk under one spelling), and is also written
into the saved `.md` and the JSON scorecard as `spelling_variants`, so the
finding lands whether or not the model cites it. Pairs are detected from names
present in the CSV, never from the current `examples.py` — re-analysing an old
run must not be reinterpreted through today's query list.

**Why some `examples.py` rows are commented out:** rows tagged `# CUT:` put
every provider in the same bucket across the 2026-05-28, 2026-07-05 and
2026-08-09 runs (all junk, all good, or a duplicate of another row), so they
burned API calls and prompt budget without separating anyone. Cut on
2026-08-19. Worth re-testing occasionally — a provider improving could make one
discriminating again.

**Why Tavily's dates changed in 2026-08:** `tavily_client.py` requested
`topic="news"` — which per Tavily's docs "includes `published_date` metadata" —
but `item_to_article` hardcoded `published_date` to `""`, so every Tavily row
landed dateless. That is the origin of the "100% no-date" verdicts in every run
up to and including 2026-08-09 (4,406 undated articles in 2026-07-05 alone) and
the recency caps those triggered. It was a bug in this repo, not a Tavily
defect. Results from before this fix understate Tavily and are not comparable
with later runs on the date axis.

**Why `published_by` and `publisher_domain` are separate:** only some APIs
return a publisher name (Linkup, Syracuse, Perplexity Agent, and TinySearch
for `domain_type=news` results). Exa, Tavily and
Perplexity Search return none. Exa's client used to synthesise one from
`netloc` plus `item.author`, which made it look better than Perplexity Search on
identical underlying data — and `item.author` is unreliable anyway, sometimes a
journalist and sometimes a publication. Now `published_by` holds only what the
provider actually gave, and `publisher_domain` is derived from the URL centrally
in `main.py` so every provider gets it identically. Scoring runs on
`published_by`; the domain is shown to the judge alongside, which is why a
missing publisher is weighted at roughly half the severity of a missing date
rather than equally. Do not credit the domain as a publisher — it is derivable
from any URL, so it would score every provider the same and measure nothing.
`classify_publisher` sets the flag, the provider header carries a
`no-publisher: N (X%)` count, and the axis that scores it was renamed from
`recency_integrity` to `metadata_integrity` when publishers joined dates on it.

**Why duplicate detection keys on the headline stem alone:** it used to key on
`(published_by, headline_stem)`. Once `published_by` became genuinely blank for
three providers, that key collapsed unrelated stories together for them while
letting providers that do return a name escape cross-outlet syndication
detection. A matching 60-char stem is the same story whoever carried it, and the
stem is available for every provider.

**Why query wording lives in `queries.py`:** the per-client prompts had drifted.
Some providers were told to prefer "credible business, trade, specialized or
regional news sources" and others were not, which quietly advantaged the ones
that got the steer. The substance is defined once now, in two forms — `keyword`
for retrieval engines (Exa, Tavily, Perplexity Search) and `prose` for
LLM-driven ones (Linkup, Perplexity Agent). Clients append only output-format
wording, which is an API constraint rather than part of the question. Syracuse
takes structured parameters and uses none of it.

**Why company and industry topic lists are separate:** normalising both onto one
company-shaped list ("financial performance", "supplier risk") made Linkup
return 0 articles for `BOPET | CN`, a topic that returns ~10 under the industry
list — verified by bisecting the query. Company news and industry news are
different questions; what is normalised is that every provider gets the *same*
list for a given query type, not that both query types share one list.
`test_clients.py` pins the two apart.

**Why the lineup runs standard tiers:** Linkup was moved to `depth="deep"`
because Tavily ran at `search_depth="advanced"`, to avoid comparing Linkup's
basic tier with Tavily's premium one. But Tavily's `advanced` is still one
search pass (it extracts more per page), while Linkup's `deep` searches, reads
and searches again, so the move put Linkup a level above its peers rather than
level with them. With Tavily dropped, Linkup `deep` was being compared with Exa
`auto` (single pass) and the Perplexity Agent at `low` (up to five steps). Since
2026-12-08 the regular lineup in `main.py` runs every tiered provider at its
standard, single-pass tier: Exa `auto`, Linkup `standard`, Perplexity Agent
`fast` (one search step, no reasoning). The premium tiers (`PREMIUM_TIERS`: Exa
`deep`, Linkup `deep`, Agent `medium`) run only in a `--tier-sweep` run, which
labels every tiered column by tier and is not appended to `results/history.csv`.
The first regular run after this change starts a new era in `history.py`
`ERAS`: Linkup and Perplexity Agent scores from earlier runs are on different
tiers. `--add-controls` re-queries an old run at the tiers it used, from its
`queries.json` or, for runs that predate tiers there, `LEGACY_TIERS`.

**Why spend is tracked but never scored:** what a provider costs is a buyer's
question, not a quality one, and readers weigh it differently. Every API call
is logged to `{run_dir}/usage.jsonl` by `utils.record_call`, under the provider
*label* (`provider_scope` in `main.py`, so `Linkup (deep)` and `Linkup
(standard)` in one run stay apart, error logs too). Cost is the API's own figure
where it reports one (Exa `costDollars.total`; Perplexity Agent
`usage.cost.total_cost`, which Perplexity calls an estimate) and the dated
`LIST_PRICES_USD` otherwise (Linkup, Perplexity Search). Failed calls carry no
cost, as none of these APIs documents billing for them. Linkup's docs table
($0.006 standard, $0.055 deep for structured output) disagrees with its pricing
page, which shows only "$0.005 - $0.006"; the docs are used. Syracuse's price
is deliberately unset until it has a published list price: a figure the author
of Syracuse chose for this table would not be credible. `analyse.py` writes a
Spend section after the row-label table (total, per query, per useful query)
and a `spend` block in the JSON scorecard, both keyed by real provider name,
after the judge has run. The judge never sees spend. The unit is the *useful
query* (`USEFUL_CLEAN_SHARE`: at least one clean row and two-thirds of the
shown rows clean), not the clean row: a buyer pays per call and acts on the
whole result set, so a cheap per-row price earned by padding 20 rows with a few
good ones is not cheap. On 2026-11-28 per clean row put Perplexity Search
cheapest; per useful query it costs 2x (companies) to 8x (industries) the
Perplexity Agent.

**Why Linkup's error rates fell in 2026-10:** almost all of them were a bug in
this repo, like Tavily's dates. Linkup's schema asks for a date-time, but it
writes dates as its model reads them ("October 7, 2026") or as prose when it
has none ("Not stated in the supplied source"), and `linkup_client.py` parsed
with `datetime.fromisoformat`, turning every such article into an `*** ERROR
***` row. Every run from 2026-02-10 to 2026-10-25 was affected (319 rows in
2026-10-25, 251 in 2026-07-05), driving Linkup's trust caps and low coverage.
`utils.parse_loose_date` now reads ISO, RFC 2822 and written-out dates, and
Linkup, Perplexity Agent and Tavily all keep an article with an unreadable date
as undated, scored on `metadata_integrity`, never as an error. The 2026-10-25
CSVs were repaired from `errors/Linkup.log`, which holds every failed item's
raw JSON. Earlier runs were not, and understate Linkup on trust and coverage.

**Why Syracuse gets no date window:** its API supports only "last 7 / 30 / 90
days" rather than explicit bounds, so the 90-day window is left to
`filter_recent_real_articles` in `main.py`.

**Why Syracuse summaries can open with a `[Name: role]` note:** every other
provider's summary is chosen for the query — an LLM-written summary (Perplexity
Agent, Linkup) or the passage the engine matched (Exa highlights, Perplexity
Search snippets). Syracuse's `document_extract` is the article's lead whatever
the query, so on a funding round it never reaches the investor list, and the
judge read Bloomberg Beta's investments as name-drops (2026-09-27 run). The
Syracuse API names the searched company and its role in each row
(`matched_organizations`, part of its default simple output since 2026-10),
and `syracuse_client.py` puts it at the head of `summary_text`, the field every
provider fills. It is mapped from what the API returns to any caller, never
built in p-v-s. A confident label could make a wrong-entity row look relevant,
but so could an LLM summary that invents facts, so the judge rule is general
and names no format: only the harness's flags are ground truth, and every
provider field — headline, summary, publisher, any label — is that provider's
claim, judged by what the whole row supports. Runs before and after this change
are not comparable on Syracuse company precision.

**Why Exa and Tavily are capped at 20 results:** `num_results` / `max_results`
is the caller's request, not a measure of the provider, and asking Exa for 50
and Tavily for 100 while others are structurally limited to provide only 
relevant results without padding with lower-value results didn't make for a fair
like-for-like comparison. It also interacted badly with `DEFAULT_MAX_ARTICLES`:
every client sorts by date, so the 15 articles the judge sees were the 15 most
*recent* of the 50, which for a relevance-ranked list is close to a random
sample. Measured on 12 companies, that put Exa's shown articles at 34%
on-target; asking for 20 instead raises it to 47% and asking for 10 to 61%,
while the number of genuinely on-target articles reaching the judge goes *up*.
20 is the settled figure because it keeps Exa above the 15-article display cap
so it is not handicapped on `coverage`. Exa's own ranking is worth respecting —
70% on-target at ranks 1-5 decaying to 23% at 41-50 — and at 50 you also pay
Exa for every result past the tenth.

**Why rows carry the provider's rank, and the report scores top 5 / 10 / 20:**
asking every provider for 20 penalised the ranked engines twice. Their tail is
where the wrong-entity padding sits (Exa's own ranking: 70% on-target at ranks
1–5), so precision and the useful-query rate fall, and Exa charges $1 / 1k per
result above 10, so 20 results cost $0.017 against $0.007 at 10, its default.
Every client used to sort by date, which threw the provider's order away, so a
smaller request could not be simulated from saved data. Since 2026-12-09
`utils.rank_in_order` numbers each result in the provider's order before the
client sorts, the CSV has a `rank` column, `row_metrics(top_k=…)` keeps only a
provider's first *k*, and `cost_at_k` reprices from
`utils.RESULT_COUNT_PRICING` (Exa only; the others charge per request). The
report's *Result count* section and `cost-quality-{kind}-{ts}.svg` show cost
per query against useful-query share for each provider at 5, 10 and 20, and,
for a provider with no price (Syracuse), the per-call price at which it would
match each point. The scores stay at the full list: this is a buyer's view,
not a rescoring. It assumes asking for *k* returns the provider's top *k* of a
20-result call. That is plausible for a ranked index, but untested.

**Why Tavily is back at `basic`:** it was dropped after the 2026-09-06 run
for poor results, which an earlier bug in this repo (dates dropped) and the
older rubric partly explain. It rejoins from 2026-12-09 at `search_depth=basic`
(1 credit), like every other provider's standard tier, with `advanced`
(2 credits, what every earlier run used) in `PREMIUM_TIERS` and
`LEGACY_TIERS`. Cost is the response's `usage.credits` (`include_usage=True`)
× Tavily's pay-as-you-go $0.008 per credit (`TAVILY_USD_PER_CREDIT`).

**Why `relevance_score` is recorded but never filtered on:** Tavily returns a
real relevance score and sorts by it, and it separates cleanly — in a
12-company probe, none of the 414 results scoring below 0.1 were on-target,
against ~72% above 0.3. Dropping those rows would raise Tavily's measured
precision from 8% to 72%, which is exactly why the harness must not do it:
returning 79 articles for "Klöckner Pentaplast" whose best score was 0.115 is a
precision failure, and filtering it out would perform the quality work the
provider declined to do and then hide that it was needed. Same reasoning as the
Perplexity Agent client ignoring `search_results`. The score is instead reported
as ground truth by `score_diagnostics` / `score_block` / `score_table_md`, which
flag items a provider answered while scoring *every* returned article below
`WEAK_SCORE` (0.2, empirically derived from Tavily and not calibrated across
providers). Exa is the other half of the finding: it returns no score under
`type="auto"` and, under `type="neural"`, `1 - i/(n-1)` — a rank ramp identical
for a company with 45 good hits and one with none. That absence is reported as a
usability limitation, not scored as a precision failure.

**Why `DEFAULT_MAX_ARTICLES` = 20:** every provider returns at most 20 per
query, so 20 shows the judge everything. It was 15 from the first version
(2026-03-08), set for context-window headroom and never tuned. At 15 the cap hid
rows only from the high-volume providers — Exa and Perplexity Search on every
item, Syracuse on some — and rows 16–20 are where wrong-entity padding sits, so
their precision was judged on their best rows while the low-volume providers
were judged on everything. Going to 20 costs roughly a quarter more input
tokens per judge call (estimated ~230k → ~290k for companies on the 2026-09-27
data). Lower it only if a prompt stops fitting, and then prefer sampling across
the list to truncating its tail.

**Why there is a `[NOT-NEWS ⚠]` flag:** the rubric always counted social posts,
forum threads, videos and About pages as FP-not-news, but nothing detected them,
so whether they cost precision depended on the judge noticing a domain. The
harness now flags them like market reports (`_is_not_news`: social/forum/video
domains, plus About-page path segments unless a newsroom segment such as
`/news-and-deals/` or `/press-room/` is present — those are press releases),
counts them over every row, and the prompt makes each flagged row an FP. On the
2026-09-27 data it flags 135 Perplexity Search and 14 Exa rows (almost all
LinkedIn posts and Pulse articles) and none from the other providers. The flag
is a floor: catalogues, registry listings and blogs still rely on the judge.

**Why index pages and bad URLs cost precision:** a caller acting on a row
opens the URL. In the 2026-10-25 run Perplexity Agent cited "Brazil mid-month
inflation undershoots forecasts" at the bare `reuters.com/` and Linkup put a
North America flexible-packaging headline on a clove-oil market report; the
labeller saw only the domain and passed both as on-topic, and the judge noted
the problem in prose without it moving a score. Two checks now catch it. The
harness flags front pages and tag/topic/category/section index pages
(`_is_index_page`) as `[NOT-NEWS ⚠]` — 100 Perplexity Search company rows in
that run, a handful for everyone else. Matching is on whole segments and only
where the taxonomy segment ends the path or is followed by one term, so
`/category/news/2026/acme-buys-rival` and `/?p=123` are left alone; a pure
URL-shape rule was tried and rejected because short slugs (`/pack-it-in/`) and
query-string IDs (`?docid=256074`) are real articles. The labeller is now shown
the full URL and has a fifth label, `bad_url`, for a row whose URL cannot be the
story it describes; it is decided before relevance and is never clean. Row
labels from runs analysed before 2026-10-28 have no `bad_url`, so precision is
not comparable with later ones.

**Why company precision and coverage are counted, not judged:** in the
2026-10-25 run the single big judge call skipped Perplexity Agent's six Zeta
Global rows for "ZETA TECHNICAL SERVICES" entirely (precision 9, company counted
as answered), and on a re-run of identical data moved coverage by two points. An
interim fix that asked the same judge for a per-company checklist found the rows
but changed no score. Now `label_rows` makes one small call per company
showing every provider's rows for it — shuffled under opaque ids, so the
labeller cannot see which provider a row came from — and labels each row
`on_target` / `name_drop` / `wrong_entity` / `not_news`. `row_metrics`
counts: precision = 10 × clean share of shown rows (clean = on-target and not
flagged dup/stale/undated/market-report/not-news); coverage = 10 × (companies
with a clean row − `PADDED_ITEM_PENALTY` × (padded companies + control companies
answered)) / companies. `apply_row_metrics` overwrites the judge's two
scores (kept as `judge_score`) before caps and ranking. The labels are still a
model's reading, so they are saved per run as `row-labels-{timestamp}.json` and
shown to the big judge inline. Company precision/coverage from runs analysed
before 2026-10-26 are not comparable with later ones.

**Why the company labeller counts a company's own partnerships as on-target:**
in the 2026-11-28 run Syracuse's CBS News rows about CBS News New York's Check
Out Hunger campaign with Wegmans were labelled `name_drop` — the text is mostly
about Wegmans and food banks — while the Komen partnership row of the same
shape, with CBS in the headline, was `on_target`. The prompt now says a story
reporting the company's own partnership, campaign, sponsorship or initiative is
on-target whatever the headline says, and that being the publishing outlet is
not itself a mention (a news organisation's name appears on all its own
content). Company precision from runs labelled before 2026-11-30 is not
strictly comparable with later ones.

**Why a parent's deals with other companies are not news about its
subsidiary:** profiles say parent news counts (Brambles for CHEP, Asteria for
Berkshire Labels), and in the 2026-11-28 run every provider was credited for
"Asteria acquires Abbey Labels" under BERKSHIRE LABELS, where Berkshire appears
only in a list of Asteria's past acquisitions. Parent news now counts only when
it is about the group as a whole (results, financing, leadership, ownership) or
about the queried company; a parent buying, investing in or partnering with
another business, or a sister company's news, is name-drop or wrong entity.

**Why each article is labelled once, with every provider's description:**
the labeller used to see each provider's copy of a URL as a separate row. A
provider that writes a query-focused LLM summary (Perplexity Agent, Linkup) got
`on_target` for the same article that was `name_drop` or `wrong_entity` for a
provider that returns the article's own lead text (Exa, Perplexity Search,
Syracuse) — Alpek's PET-safeguard story and Nectar360's IAB certification in
the 2026-11-28 run. `build_label_request` now groups rows by normalised URL and
shows the article once with each provider's headline and summary under "Also
described as", and the label applies to every provider that returned it. Rows
at different URLs still carry only their own provider's summary, so the bias
is reduced, not removed.

**Why rows are labelled three times (`LABEL_PASSES`):** two single-pass runs on
identical 2026-11-28 data disagreed on 6% of industry rows and 2% of company
rows, enough to flip a borderline row such as Powerfleet under HR SERVICES |
Mid Atlantic. Each item is now labelled `LABEL_PASSES` times with a different
shuffle and the majority kept; with no majority the row is never counted
clean, as false positives matter more than false negatives. Each entry keeps
its `votes`, and the report's *split votes* column counts disagreements. This
triples labelling cost; the judge calls are unchanged.

**Why month-level dates are not "undated":** `parse_loose_date` returns None
for partial dates by design, and the analysis used to treat every such row as
`no_date` — a false positive on precision, the severe weight on metadata and,
for Linkup, the `metadata_hard` cap. In the 2026-11-28 run 28 Linkup company
rows dated "October 2026 (exact date not provided)" and the like were inside
the window. `classify_date` now reads a partial date at the *start* of the raw
string (`partial_date_range`): a month that could fall in the window is
`partial` — clean for precision, a small metadata cost, flagged `PARTIAL DATE
⚠`; any partial date wholly before the window is `stale` ("November 2021" was
previously "undated"); a bare year straddling the window stays `no_date`. Only
the start of the string counts, so a date merely mentioned in prose is not read
as the publication date. `published_date_clean` is unchanged.
Since 2026-12-06 it also reads a leading full date with commentary ("19
October 2026 (listed as last updated)") and a magazine issue range
("September 14–21, 2026"), both to the month only, since the commentary
usually says it is not the publication date. Asking Linkup for a cleaner date
format was tried and rejected: one wording halved its exact dates, the other
made it invent months (see the comment above `OUTPUT_INSTRUCTION` in
`linkup_client.py`). Undated articles are noted one line each in
`errors/{Provider}-undated.log`, not in `{Provider}.log`, which now holds only
real failures.

**Why metadata_integrity is computed, not judged:** every input is a harness
count, yet the judge scored identical counts (100% no-publisher, nothing else)
6 on one run and 5 on the next, and 5 engages `metadata_soft`. `metadata_score`
gives 10 minus `METADATA_DATE_WEIGHT` (17) × the undated-or-stale share,
`METADATA_PUBLISHER_WEIGHT` (4) × the no-publisher share and
`METADATA_PARTIAL_WEIGHT` (3) × the partial-date share, over every returned
row. 17 keeps the rubric's existing rule that ~40% undated holds the axis at 3;
4 puts a provider that never names a publisher at 6, clear of the caps, which
were built for date failures (the axis was `recency_integrity` before
publishers joined it). The judge's score is kept as `judge_score`. A
publisher name that contradicts the URL (Syracuse's "Yahoo Finance" on
pcmag.com) is a trust issue, not a metadata count. Metadata scores from runs
analysed before 2026-12-01 are not comparable with later ones.

**Why industry precision and coverage are counted too:** they were left to the
judge on the view that wrong segment / region is too fuzzy for a row label.
Then swapping Opus 4.7 for Opus 5.5 on identical 2026-10-25 data moved
Syracuse's industry precision from 7 to 3 and its rank from 2nd to 3rd: 4.7
quoted its best topic (Construction | Europe), 5.5 its worst (Cyprus gas for
"LABORATORY | Africa", Meta's $25B privacy ruling for "PROFESSIONAL SERVICES |
LATAM"). Both were accurate; the score depended on where the judge looked.
Most off-topic rows are not borderline, so the same pipeline now runs per topic
with a topic prompt (`LABEL_PROMPTS["industries"]`): `wrong_entity` means
off-topic (wrong segment, wrong sense of the term, wrong region) and is shown
to the judge as `[OFF-TOPIC: …]`; `name_drop` means the segment or region only
in passing. The prompt judges against the `(intent: …)` clause and counts a
supplier's or customer's story when it reports on the segment's demand there.
The rubric's allowance of a few market-report pages per topic is kept as
`INDUSTRY_MKT_REPORT_ALLOWANCE` (2): the first two flagged rows per topic can
still be clean. There are no industry controls. The borderline cases are
company results in an adjacent sector (Holcim, Rexel for Construction |
Europe), which label as name-drop. Industry precision/coverage from runs
analysed before 2026-10-27 are not comparable with later ones.

**Why the judge must cite weak and strong items, with story-quality
anchors:** the same model swap moved story_quality by 3 points for three
providers. The rubric now says to score a provider's typical row across all
items, to cite one weak and one strong item where it is uneven, and gives
anchors for story_quality by share of rows (specific facts beyond the
headline / mostly headline repeats / boilerplate). Metadata_integrity and trust
already rest on harness counts.

**Why effort is pinned (`EFFORT`):** Opus 5.5 cannot turn thinking off and
defaults to `medium` effort, where 4.7 (as called here) did not think at all.
Every call passes `output_config={"effort": EFFORT}` (`high`) so a change of
server default cannot move scores on identical data. Thinking counts against
`max_tokens`; the 1024-token README call was being truncated silently, so
`_response_text` raises on `stop_reason == "max_tokens"` and the judge call
streams with a 64k budget.

**Why padding scores below silence:** the rubric always said false positives
matter more than false negatives, but a company answered only with wrong-entity
rows scored the same as one left unanswered. A caller acts on padding, while
silence tells them to look elsewhere. With `PADDED_ITEM_PENALTY` = 1.0 each
padded company cancels one genuinely answered company.

**Why `examples.py` has `company_profiles`:** without them the judge guessed who
an obscure company was — it called ZETA TECHNICAL SERVICES "a Dubai firm" and
Tricon Dry Chemicals "Indian", and so labelled Tricon Energy, the actual parent,
as a wrong entity. Profiles go to the labeller and judge only, never to
providers, which get the bare name as a real caller would. Companies that could
not be identified are deliberately left without one: a wrong profile turns
correct rows into "wrong entity", which is worse than no profile.

**Why there are made-up control companies, invented fresh each run:** every
article returned for a company that does not exist is a false positive by
construction — the one precision measure that needs no judge. They are queried
like any other company, kept out of the judge's and labeller's data (showing
them would reveal which names are fake), and counted against precision and
coverage. The first version used three fixed names in `examples.py`, but this
repo is public: once pushed, those names exist on the web and a provider
returning the GitHub page would be "right". `make_control_companies` now
invents names per run (invented syllables plus a sector suffix, no
English-word parts) and they are recorded only in that run's `queries.json`. A
generated name can still collide with a real firm, so the companies report
flags any control answered by two or more *selective* providers — ones that
left at least one other control unanswered — for a human to check; it is still
counted. Providers that answer every control are ignored for this: in the
2026-10-25 run Exa and Perplexity Search returned 20 rows for each of the
three, so a "half the providers" rule flagged "Mariel Labels" on their padding
plus a single Syracuse hit.

**Why there is a "How sure is the ranking?" section:** with ~40 companies, a
0.5-point gap between providers can be nothing more than which companies
happen to be in `examples.py`. Since precision and coverage are counted,
`bootstrap_row_metrics` can resample the companies — and, separately, the ~20
topics — (paired: all providers on the same resample) 2000 times at no API cost and recount
precision, coverage, final score and rank. It reports 95% ranges, how often
each provider held its rank, and how often it stayed ahead of the next one;
under `SEPARATION_THRESHOLD` (90%) the README summary is told to call the pair
not clearly separated. Only item sampling is covered — the judge's axes and
the row labels are held fixed — so it understates the true uncertainty.

**Why `main.py` writes `queries.json`:** a control company answered by nobody
leaves no rows in the CSV, so the analysis could not tell it was queried. The
manifest records every queried company, its profile and whether it is a
control. `main.py PREFIX --manifest-only` backfills one onto an older run for
its profiles; it is marked `backfilled` and lists no controls, and the analysis
then takes the queried-company list from the CSV, not from today's examples.
`main.py PREFIX --add-controls` does the same but also queries fresh controls
and appends them to that run's `companies.csv`. It asks only the providers
already in the CSV, so a provider enabled since cannot enter the analysis having
answered nothing but made-up names, and it refuses a run that already has
controls. The controls are queried a day or more after the real companies,
which matters little for names that should return nothing.

**Why `audit_urls.py` exists:** every check in the analysis works on what a
provider *says* about a row; nothing opens the page. For Exa and Perplexity
Search that is close to the page (title and snippet come from it); for Linkup
and the Perplexity Agent a model writes the headline, date, publisher and
summary, so a re-dated or dead article passes as clean. `audit_urls.py` fetches
rows' URLs and compares the page's own date (meta tags / JSON-LD), title and
site name. On the 2026-11-28 run (all Agent and Linkup rows, 40 sampled from
each other provider; fetched 2026-12-08):
- The Perplexity Agent dated 10 articles from outside the 90-day window as
  November 2026: Economic Times pieces from 2021 and 2025, FreshPlaza from 2012
  and 2024. That is 10 of the 221 Agent rows whose page carries a date (~5%);
  5 company rows (HPCL Mittal Energy, CHEP, Klöckner Pentaplast) and 5 industry
  rows (Packaging Boxes | IN, Road Freight | Europe). Linkup did it once (a June
  2024 Observer Voice article dated November 2026, 1 of 140), and Perplexity
  Search once across two 40-row samples (a 2017 PANews article dated
  2026-11-23, consistent with the judge's earlier "re-stamped as current"
  finding). None in the Exa or Syracuse samples. Exa and Syracuse take their
  dates from the page or their own pipeline.
- About 10 Agent rows put a specific headline on a section or index page
  (euwid-paper.com `/archive/`, `/topic/statistics/`, constructionbriefing.com
  `/news/europe`), the class the `bad_url` label exists for.
- Dead URLs are rare: Linkup 5 of 343, Agent 2 of 349 (a 404 and a redirect to
  the front page), none in the other samples. No sign of wholesale fabricated
  URLs, Sonar's old failure mode.
- 14–28% of URLs per provider cannot be fetched (403s, timeouts, bot walls) and
  ~60 Agent pages carry no machine-readable date, so these are floors.
- For pages that cannot be fetched, three checks need no page: another
  provider returned the same URL; a date written in the URL; and the Wayback
  Machine's earliest capture (proof the URL existed, and an upper bound on its
  publication date). They resolve about half of the blocked URLs (Agent 30 of
  67, Linkup 23 of 49), and every one they resolve is real. One more Agent
  re-date surfaced: a 2024 Packaging Gateway project page dated as recent. The
  archive's earliest capture predates the provider's date on 6 more Agent
  rows, all section pages (latinfinance.com `/category/…`, reuters.com company
  pages), which are bad URLs, not re-dated articles. No row's URL date
  contradicts its provider date. The rest are at the archive's limits and stay
  unknown, which is not evidence of fabrication. The 7 dead URLs with no
  archive trace (Linkup 5, Agent 2) could be removed pages or mangled slugs;
  they cannot be told apart from here.
"Provider earlier than page" is not a finding: it is nearly always a page whose
date tags hold its last-modified time or today's date. The check is now part of
the analysis; see the next entry.

**Why confirmed misdates are penalised hard:** a stale article dated as recent
is invisible to a caller, who acts on it as news; it is the hallucination this
benchmark most needs to catch. `url_checks.py` fetches every returned URL once
per run (`main.py` does it straight after the run, while pages are fresh;
`analyse.py` does it if `url-checks.json` is missing) and, for pages it cannot
read, asks the Wayback Machine for the earliest capture. `annotate_misdates`
then marks a row *misdated* when the page's own date, that capture (section
and company pages excluded) or a date in the URL shows the article existed
more than `MISDATE_TOLERANCE_DAYS` (7) before the provider's date. Only rows the
provider dates as recent or month-level are checked; undated and admitted-stale
rows are already penalised. Penalties, all harness-computed:
- precision: a misdated row whose real date is outside the window classifies
  as stale, so it is never clean;
- metadata: each misdated row costs `METADATA_MISDATED_WEIGHT` (34), twice an
  undated row, since a confident wrong date misleads where a blank does not;
- trust: capped at 10 − 1.5 × the misdated percentage of the provider's rows
  (`TRUST_MISDATED_WEIGHT`), so about 4% engages the trust cap (final ≤ 4.0).
  The judge's trust score is kept as `judge_score`.
A row with no evidence (bot wall, no date on the page, not archived) costs
nothing, so citing Reuters or other bot-walled publishers is not penalised; the
misdated share is a floor for every provider. The judge sees `MISDATED: page
2021-03-14 ⚠` on the row and a `misdated:` header count. Use `analyse.py
--url-checks no-archive` to skip the slow archive step, `off` to skip the check
and its penalties. Scores from runs analysed before 2026-12-08 carry no misdate
penalty and are not comparable with later ones.

**Why `analyse.py` checkpoints:** a full analysis is several hundred labelling
calls plus two ~200k-token judge calls, and until 2026-12-14 nothing was
written until all of them had finished, so running out of API credit on the
industries judge call (2026-12-13 run) lost every label and the companies
judgement. `Checkpoint` now saves the anonymisation mapping and each call's
result to `{output_dir}/analysis-checkpoint.json` as it lands; rerunning the
same command resumes. The mapping must be reused because labels and judge text
are only valid under the letters they were produced with. Each entry carries
the hash of its exact prompt and is reused only if the rerun builds the same
prompt; a different model, label model, effort, row cap, label-pass count,
`--url-checks` mode or input file (CSVs, `queries.json`) discards the file.
It is deleted once the analysis files are written (the README summary after
that is recoverable with `--readme-only`); `--fresh` ignores it.

**Why the system prompt forbids hedging:** The point of this tool is to get honest competitive intelligence about where Syracuse falls short. A model that hedges or refuses to rank defeats the purpose.

## The article schema

Both CSVs share the same columns:

| Column | Notes |
|---|---|
| `company` | Populated for company queries |
| `industry` | Populated for industry queries |
| `location` | Populated for industry queries |
| `provider` | One of: Exa, Linkup, Perplexity Search, Perplexity Agent, Syracuse, Tavily |
| `headline` | Article title; `*** ERROR ***` for failed calls |
| `published_by` | Publisher name **as supplied by the provider**; blank if its API returns none |
| `publisher_domain` | Hostname of `document_url`, derived centrally in `main.py` for every provider |
| `published_date` | Raw date string from provider |
| `published_date_clean` | Parsed datetime with timezone |
| `activity_type` | Optional classification from provider (e.g. M&A, Earnings) |
| `document_url` | URL of the article |
| `summary_text` | Provider-supplied summary or scraped text |
| `relevance_score` | Provider's own relevance score; blank where it supplies none (only Tavily's is meaningful). Reported, never used to filter |
| `rank` | Position in the provider's own result list (1 = first), before the client re-sorts by date. Since 2026-12-09; blank in earlier runs |

Error rows have `headline = "*** ERROR ***"` and are counted separately in the analysis — they are a signal of provider reliability.

## Adding a new provider

1. Create `{name}_client.py` implementing `get_company_articles_for(company: str)` and `get_industry_articles_for(industry: str, industry_context: str, location: str)`. Each returns a list of article dicts matching the schema above. If the API has tiers, take a `tier` keyword and list them in `TIERS`.
2. Call `utils.record_call` once per API call, passing the response's own cost if it reports one, and add a `LIST_PRICES_USD` entry if it doesn't.
3. Add it to the `CLIENTS` dict in `main.py` as `Provider(module, tier)`, at its standard tier.
4. No changes needed to `analyse.py` — it discovers providers from the CSV data.

## Environment variables

All in `.env` (loaded via python-dotenv):

```
EXA_API_KEY
LINKUP_API_KEY
PERPLEXITY_API_KEY
SYRACUSE_API_KEY
TAVILY_API_KEY
TINYFISH_API_KEY
NEWSAPI_API_KEY
ANTHROPIC_API_KEY     # required for analyse.py
```
