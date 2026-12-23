from datetime import datetime, timezone, time, date
import os
import argparse
import csv
import json
import random
from dataclasses import dataclass
from types import ModuleType
import syracuse_client
import perplexity_search_client
import perplexity_agent_client
import linkup_client
import exa_client
import newsapi_client
import tavily_client
import tinysearch_client
from examples import (
    industry_location_examples, company_name_examples, company_profiles, make_control_companies,
)
from utils import MIN_DATE, set_error_log_dir, publisher_domain, provider_scope
import url_checks

@dataclass(frozen=True)
class Provider:
    """One column of the benchmark: a client module at a given tier. The same
    client can appear twice at different tiers under different labels."""
    client: ModuleType
    tier: str | None = None   # None for clients with no tiers

    def kwargs(self) -> dict:
        return {"tier": self.tier} if self.tier is not None else {}

    def company_articles(self, company: str):
        return self.client.get_company_articles_for(company, **self.kwargs())

    def industry_articles(self, industry: str, industry_context: str, location: str):
        return self.client.get_industry_articles_for(industry, industry_context, location, **self.kwargs())


# Excluding NewsAPI because it generates too much noise. Tavily was dropped
# after 2026-08 for poor results and is back from 2026-12-09 at its standard
# tier (basic), under the current rubric.
# Perplexity ships two different APIs with very different result shapes:
#   Search — /search, real indexed pages, no publisher field, 20 results max
#   Agent  — /v1/agent, LLM-synthesised summaries with publisher names
# Comment out whichever is not wanted for a given run. The Agent client replaced
# the Sonar (/chat/completions) one, which Perplexity retires on 2026-09-27.
#
# The regular lineup runs every tiered provider at its standard, single-pass
# tier, so like is compared with like (see CLAUDE.md, "Why the lineup runs
# standard tiers"). Labels stay the bare provider name so results/history.csv
# lines continue.
CLIENTS = {"Exa": Provider(exa_client, "auto"),
           "Linkup": Provider(linkup_client, "standard"),
        #    "NewsAPI": Provider(newsapi_client),
           "Perplexity Search": Provider(perplexity_search_client),
           "Perplexity Agent": Provider(perplexity_agent_client, "fast"),
           "Syracuse": Provider(syracuse_client),
           "Tavily": Provider(tavily_client, "basic"),
        #    "TinySearch": Provider(tinysearch_client),   # needs TINYFISH_API_KEY
        }

# Added by --tier-sweep: each tiered provider's multi-step tier, to see what
# paying more buys. A sweep run is not appended to results/history.csv.
PREMIUM_TIERS = {"Exa": "deep", "Linkup": "deep", "Perplexity Agent": "medium",
                 "Tavily": "advanced"}


def tier_sweep_lineup() -> dict:
    """The regular lineup with every tiered provider labelled by its tier, plus
    one premium column per entry in PREMIUM_TIERS."""
    lineup = {}
    for name, p in CLIENTS.items():
        lineup[f"{name} ({p.tier})" if p.tier else name] = p
        if name in PREMIUM_TIERS:
            lineup[f"{name} ({PREMIUM_TIERS[name]})"] = Provider(p.client, PREMIUM_TIERS[name])
    return lineup


# The tiers every run before 2026-12-08 used. Their queries.json records none.
LEGACY_TIERS = {"Exa": "auto", "Linkup": "deep", "Perplexity Agent": "low",
                "Tavily": "advanced"}


def provider_for_label(label: str, manifest: dict | None = None) -> Provider | None:
    """The Provider a run used for `label`, so a re-query (--add-controls) asks
    at the tier the run had: from its queries.json where that records tiers,
    else LEGACY_TIERS, since only older runs lack them."""
    known = {**CLIENTS, **tier_sweep_lineup()}
    recorded = (manifest or {}).get("providers", {}).get(label)
    if recorded:
        for p in known.values():
            if p.client.PROVIDER_NAME == recorded["client"]:
                return Provider(p.client, recorded["tier"])
    p = known.get(label)
    if p is not None and "providers" not in (manifest or {}) and label in LEGACY_TIERS:
        return Provider(p.client, LEGACY_TIERS[label])
    return p

def compare_company_results(company: str, csv_writer=None, clients=None):
    """Compare company results across providers and write to CSV"""
    results_summary = []
    results_details = {}
    
    for provider, client in (clients or CLIENTS).items():
        start_time = datetime.now(tz=timezone.utc)
        with provider_scope(provider):
            arts = client.company_articles(company)
        end_time = datetime.now(tz=timezone.utc)
        duration = end_time - start_time
        arts = filter_recent_real_articles(arts)
        results_summary.append({
            'provider': provider,
            'count': len(arts),
            'duration': duration.total_seconds()
        })
        results_details[provider] = arts
    
    # Write results to CSV
    if csv_writer:
        write_articles_to_csv(csv_writer, company, None, None, None, results_details)
    
    return results_summary, results_details

def format_comparison(results_summary, results_details):
    output = []
    output.append(f"***** {'; '.join(results_summary)} *****")
    output.append("")
    
    for provider, results in results_details.items():
        output.append("*" * 20)
        output.append(f"*** {provider}")
        output.append("*" * 20)
        output.extend(format_articles(results))
        output.append("")
    
    return output

def print_comparison(results_summary, results_details):
    comparison_output = format_comparison(results_summary, results_details)
    print('\n'.join(comparison_output))

def compare_industry_location_results(industry: str, industry_context: str, location: str, csv_writer=None, clients=None):
    """Compare industry/location results across providers and write to CSV"""
    results_summary = []
    results_details = {}
    
    for provider, client in (clients or CLIENTS).items():
        start_time = datetime.now(tz=timezone.utc)
        with provider_scope(provider):
            arts = client.industry_articles(industry, industry_context, location)
        end_time = datetime.now(tz=timezone.utc)
        duration = end_time - start_time
        arts = filter_recent_real_articles(arts)
        results_summary.append({
            'provider': provider,
            'count': len(arts),
            'duration': duration.total_seconds()
        })
        results_details[provider] = arts
    
    # Write results to CSV
    if csv_writer:
        write_articles_to_csv(csv_writer, None, industry, industry_context, location, results_details)
    
    return results_summary, results_details

def write_articles_to_csv(csv_writer, company=None, industry=None, industry_context=None, 
                          location=None, results_details=None):
    """Write article results to CSV file"""
    if results_details is None:
        raise ValueError(f"No results for company={company}, industry={industry}, industry_context={industry_context}, location={location}")

    for provider, articles in results_details.items():
        for article in articles:
            # Clean all text fields to remove line breaks and normalize whitespace
            def clean_text(text):
                if text and isinstance(text, str):
                    return ' '.join(text.split())
                return text
            
            row = {
                'company': company or '',
                'industry': industry or '',
                'industry_context': industry_context or '',
                'location': location or '',
                'provider': provider,
                'headline': clean_text(article.get('headline', '')),
                'published_by': clean_text(article.get('published_by', '')),
                # Derived centrally rather than per-client: every provider gets
                # the same treatment, and none can forget to populate it.
                'publisher_domain': publisher_domain(article.get('document_url', '')),
                'published_date': article.get('published_date', ''),
                'published_date_clean': article.get('published_date_clean', ''),
                'activity_type': clean_text(article.get('activity_type', '')),
                'document_url': article.get('document_url', ''),
                'summary_text': clean_text(article.get('summary_text', '')),
                # Only Exa and Tavily expose one, and only Tavily's means
                # anything. Blank where the provider supplies none; never used
                # to drop rows, so the analysis can report what a provider
                # thought of results it returned anyway.
                'relevance_score': article.get('relevance_score', '')
                    if article.get('relevance_score') is not None else '',
                # Position in the provider's own list (utils.rank_in_order);
                # the rows above are date-sorted.
                'rank': article.get('rank', ''),
            }
            csv_writer.writerow(row)

def filter_recent_real_articles(articles, min_date=MIN_DATE):
    seen_urls = set()
    min_datetime = datetime.combine(min_date, time.min)
    min_datetime = min_datetime.replace(tzinfo=timezone.utc)
    articles_to_keep = []
    for article in articles:
        # Always keep error rows
        if article.get('headline') == '*** ERROR ***':
            articles_to_keep.append(article)
            continue
            
        if isinstance(article['published_date_clean'], date) and article['published_date_clean'] < min_datetime:
            continue
        if article['document_url'] is None:
            continue
        if not article['document_url'].lower().startswith("http"):
            continue
        if article['document_url'] in seen_urls:
            continue
        articles_to_keep.append(article)
        seen_urls.add(article['document_url'])
    return articles_to_keep

def format_articles(arts):
    output = []
    for art in sorted(arts, key=lambda x: x['published_date'], reverse=True):
        output.append(str(art.get('headline', '')))
        act_class_str = f" - {art['activity_type']}" if art.get('activity_type') else ''
        raw_date_str = f"(raw date: {art['published_date']})" if art.get('published_date') else ""
        published_by = art.get('published_by', '')
        published_date_clean = art.get('published_date_clean', 'No Date')
        output.append(f"{published_by} - {published_date_clean} {raw_date_str} {act_class_str}")
        output.append(str(art.get('document_url', '')))
        output.append(str(art.get('summary_text', '')))
        output.append("")
    return output

def print_articles(arts):
    articles_output = format_articles(arts)
    print('\n'.join(articles_output))

def write_query_manifest(run_dir: str, controls: list[str], backfilled: bool = False,
                         clients: dict | None = None) -> str:
    """Record what was queried and who each company is. analyse.py reads it to
    show the judge company profiles and to score control companies — which,
    answered by nobody, would otherwise leave no trace in the CSV at all."""
    path = os.path.join(run_dir, "queries.json")
    manifest = {
        # A backfilled manifest is today's query list, not necessarily that
        # run's: analyse.py then uses it for profiles only, never to decide
        # which companies were queried.
        "backfilled": backfilled,
        "companies": [
            {"name": name, "profile": company_profiles.get(name, ""), "control": False}
            for name in company_name_examples
        ] + [
            {"name": name, "profile": "", "control": True} for name in controls
        ],
    }
    if clients is not None:
        # Which client and tier each provider label was, so a cost or score can
        # be read against the tier that produced it.
        manifest["providers"] = {
            label: {"client": p.client.PROVIDER_NAME, "tier": p.tier}
            for label, p in clients.items()
        }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    return path

def add_controls_to_run(run_dir: str) -> str:
    """Query fresh control companies for an existing run and append them to its
    companies.csv, so an older run can be re-analysed with controls. Only the
    providers already in that run are asked: one enabled since would otherwise
    appear in the analysis having answered nothing but the made-up names."""
    manifest_path = os.path.join(run_dir, "queries.json")
    manifest = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
        if any(c.get("control") for c in manifest.get("companies", [])):
            raise SystemExit(f"{manifest_path} already lists control companies")
    companies_file = os.path.join(run_dir, "companies.csv")
    with open(companies_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        providers = sorted({row["provider"] for row in reader})
    clients = {p: provider_for_label(p, manifest) for p in providers}
    missing = [p for p, c in clients.items() if c is None]
    if missing:
        raise SystemExit(f"Not in any lineup, so cannot be asked: {missing}")
    if "providers" not in manifest:
        print(f"  queries.json records no tiers for this run: using the pre-2026-12-08 tiers {LEGACY_TIERS}")
    set_error_log_dir(os.path.join(run_dir, "errors"))

    controls = make_control_companies(random.SystemRandom())
    print(f"Adding controls to {run_dir} via {', '.join(providers)}")
    with open(companies_file, "a", newline="", encoding="utf-8") as f:
        csv_writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        for name in controls:
            print(f"  - {name}")
            summary, _ = compare_company_results(name, csv_writer=csv_writer, clients=clients)
            print("    " + "; ".join(f"{s['provider']} got {s['count']}" for s in summary))
    # Still backfilled: the real-company list is that run's CSV, not today's examples.
    return write_query_manifest(run_dir, controls, backfilled=True, clients=clients)

def check_article_pages(run_dir: str) -> str:
    """Fetch every returned article page now, while it is fresh, so analyse.py
    can compare the page's own date with the provider's (url_checks.py)."""
    urls = []
    for name in ("companies.csv", "industries.csv"):
        with open(os.path.join(run_dir, name), newline="", encoding="utf-8") as f:
            urls += [r["document_url"] for r in csv.DictReader(f) if r["headline"] != "*** ERROR ***"]
    url_checks.check_run(run_dir, urls)
    return os.path.join(run_dir, url_checks.CACHE_NAME)


def run_comparison(prefix: str, output_dir: str = 'results', clients: dict | None = None,
                   check_pages: bool = True):
    """Run comparison and output results to CSV files"""
    clients = clients or CLIENTS
    # Create a per-run subdirectory: {output_dir}/{prefix}/
    run_dir = os.path.join(output_dir, prefix)
    os.makedirs(run_dir, exist_ok=True)
    set_error_log_dir(os.path.join(run_dir, "errors"))

    companies_file = os.path.join(run_dir, "companies.csv")
    industries_file = os.path.join(run_dir, "industries.csv")

    print(f"Running comparison with prefix '{prefix}'...")
    print(f"Output directory: {run_dir}")
    print()
    
    # Define CSV headers
    csv_headers = [
        'company', 'industry', 'industry_context', 'location', 'provider', 'headline', 
        'published_by', 'publisher_domain', 'published_date', 'published_date_clean', 
        'activity_type', 'document_url', 'summary_text', 'relevance_score', 'rank'
    ]
    
    # Write companies results
    print("Processing companies...")
    with open(companies_file, 'w', newline='', encoding='utf-8') as f:
        csv_writer = csv.DictWriter(f, fieldnames=csv_headers)
        csv_writer.writeheader()
        
        # Controls are queried exactly like real companies; providers cannot
        # tell them apart. Fresh names every run (see examples.py).
        control_companies = make_control_companies(random.SystemRandom())
        for company_name in company_name_examples + control_companies:
            print(f"  - {company_name}")
            summary, details = compare_company_results(company_name, csv_writer=csv_writer, clients=clients)
            # Print summary to console
            summary_str = '; '.join([f"{s['provider']} got {s['count']} in {s['duration']:.2f}s" for s in summary])
            print(f"    {summary_str}")
    
    # Write industries results
    print("\nProcessing industries/locations...")
    with open(industries_file, 'w', newline='', encoding='utf-8') as f:
        csv_writer = csv.DictWriter(f, fieldnames=csv_headers)
        csv_writer.writeheader()
        
        for industry_location in industry_location_examples:
            industry = industry_location['industry']
            industry_context = industry_location['industry_context']
            location = industry_location['location']
            print(f"  - {industry} - {industry_context} - {location}")
            summary, details = compare_industry_location_results(**industry_location, csv_writer=csv_writer, clients=clients)
            # Print summary to console
            summary_str = '; '.join([f"{s['provider']} got {s['count']} in {s['duration']:.2f}s" for s in summary])
            print(f"    {summary_str}")
    
    manifest_file = write_query_manifest(run_dir, control_companies, clients=clients)

    checks_file = None
    if check_pages:
        print("\nChecking article pages (dates for the misdate check)…")
        checks_file = check_article_pages(run_dir)

    print()
    print("✓ Results written to:")
    print(f"  - {companies_file}")
    print(f"  - {industries_file}")
    print(f"  - {manifest_file}")
    print(f"  - {os.path.join(run_dir, 'usage.jsonl')} (calls and spend)")
    if checks_file:
        print(f"  - {checks_file} (article page dates)")
    print(f"  - {run_dir}/errors/ (if any errors occurred)")

def main():
    parser = argparse.ArgumentParser(
        description='Compare news article results across multiple providers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s test_run
  %(prog)s benchmark --output-dir ./output
  %(prog)s daily_check -o ./daily_results
        """
    )
    
    parser.add_argument(
        'prefix',
        type=str,
        help='Prefix for output filenames (e.g., "test_run" creates test_run-companies.csv)'
    )
    
    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default='results',
        help='Directory to write output files (default: results)'
    )
    
    parser.add_argument(
        '--manifest-only',
        action='store_true',
        help='Only write queries.json for an existing run (no API calls). '
             'Lists no control companies, because that run did not query any.'
    )

    parser.add_argument(
        '--add-controls',
        action='store_true',
        help='Query fresh made-up control companies for an existing run, append '
             'them to its companies.csv and write queries.json. Calls the APIs '
             'of the providers already in that run only.'
    )

    parser.add_argument(
        '--tier-sweep',
        action='store_true',
        help='Also run each tiered provider at its premium tier (PREMIUM_TIERS), '
             'labelled by tier. Costs more; do not add the run to history.csv.'
    )

    parser.add_argument(
        '--skip-page-checks',
        action='store_true',
        help='Do not fetch article pages after the run. analyse.py will fetch them '
             'later instead, when some may have gone.'
    )

    args = parser.parse_args()

    if args.add_controls:
        print(add_controls_to_run(os.path.join(args.output_dir, args.prefix)))
        return

    if args.manifest_only:
        print(write_query_manifest(os.path.join(args.output_dir, args.prefix), controls=[], backfilled=True))
        return

    run_comparison(args.prefix, args.output_dir,
                   clients=tier_sweep_lineup() if args.tier_sweep else CLIENTS,
                   check_pages=not args.skip_page_checks)

if __name__ == '__main__':
    main()