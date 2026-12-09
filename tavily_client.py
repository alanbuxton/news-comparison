from tavily import TavilyClient
from utils import (TAVILY_API_KEY, MAX_DATE, MIN_DATE, log_error, log_undated, parse_loose_date,
                   record_call, rank_in_order, TAVILY_USD_PER_CREDIT, LIST_PRICES_CHECKED)
from queries import company_keyword_query, industry_keyword_query
import json
from datetime import datetime, timezone

PROVIDER_NAME = "Tavily"
# Tavily's `search_depth`: "basic" is its standard search (1 credit),
# "advanced" extracts more per page (2 credits). Up to 2026-08 every run used
# advanced; the regular lineup now runs basic, like every other provider's
# standard tier, and advanced only in a --tier-sweep run.
DEFAULT_TIER = "basic"
TIERS = ("basic", "advanced")

def get_industry_articles_for(industry: str, industry_context: str, location: str,
                              tier: str = DEFAULT_TIER):
    query = industry_query(industry, industry_context, location)
    query_context = f"industry={industry}, industry_context={industry_context}, location={location}"
    results = do_query(query, query_context, tier)
    articles = []
    for item in results['results']:
        article = item_to_article(item, query_context)
        articles.append(article)
    return sorted(rank_in_order(articles), key=lambda x: x.get("published_date", ""), reverse=True)

def get_company_articles_for(company: str, tier: str = DEFAULT_TIER):
    query = company_query(company)
    query_context = f"company={company}"
    results = do_query(query, query_context, tier)
    articles = []
    for item in results['results']:
        article = item_to_article(item, query_context)
        articles.append(article)
    return sorted(rank_in_order(articles), key=lambda x: x.get("published_date", ""), reverse=True)

def industry_query(industry, industry_context, location):
    return industry_keyword_query(industry, industry_context, location)

def company_query(company_name):
    return company_keyword_query(company_name)

def response_cost(response: dict):
    """Tavily reports the credits a call used (`usage.credits`, with
    include_usage); priced at the pay-as-you-go rate per credit."""
    credits = (response.get("usage") or {}).get("credits")
    return round(credits * TAVILY_USD_PER_CREDIT, 6) if credits is not None else None


def do_query(query, query_context, tier: str = DEFAULT_TIER):
    if TAVILY_API_KEY is None or TAVILY_API_KEY.strip() == '' or TAVILY_API_KEY == 'my_tavily_key':
        return {'results':[]}
    
    try:
        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(query=query[:400],
            search_depth=tier,
            # Its maximum, like Exa and Perplexity Search; the analysis scores
            # the top 5 / 10 / 20 by `rank`, so a smaller request is measured
            # without another call.
            max_results=20,
            topic="news",
            start_date=MIN_DATE.date().isoformat(),
            end_date=MAX_DATE.date().isoformat(),
            include_usage=True,
            )
    except Exception as e:
        record_call(PROVIDER_NAME, tier, query_context, ok=False)
        log_error(PROVIDER_NAME, "API_QUERY", query_context, str(e), {"query": query[:400]})
        return {'results': []}
    cost = response_cost(response)
    record_call(PROVIDER_NAME, tier, query_context, ok=True, cost_usd=cost,
                cost_source=(f"credits reported x ${TAVILY_USD_PER_CREDIT}/credit "
                             f"(pay-as-you-go, {LIST_PRICES_CHECKED})") if cost is not None else None,
                n_results=len(response.get("results") or []))
    return response

def parse_published_date(raw: str, query_context: str):
    """Tavily returns published_date only when topic="news" (its docs: "Set to
    news for news sources (includes published_date metadata)"). The format is
    not contractually fixed. An unparseable date is blank, not an error row —
    same as a genuinely absent one."""
    if not raw:
        return ""
    parsed = parse_loose_date(raw)
    if parsed is None:
        log_undated(PROVIDER_NAME, query_context, raw)
        return ""
    return parsed


def item_to_article(item: dict, query_context: str):
    try:
        published_date = item.get('published_date') or ""
        return {
            "headline": item['title'],
            "published_date_clean": parse_published_date(published_date, query_context),
            "published_date": published_date,
            "summary_text": item['content'].replace("\n"," ")[:1000],
            "published_by": "",
            "document_url": item['url'],
            # Tavily returns a real relevance score and sorts by it. Recorded so
            # the analysis can report what Tavily itself made of the results it
            # chose to return. Never used to filter them -- see CLAUDE.md.
            "relevance_score": item.get("score"),
        }
    except Exception as e:
        log_error(PROVIDER_NAME, "PARSE_ARTICLE", query_context, str(e), item)
        return {
            "headline": "*** ERROR ***",
            "summary_text": str(e),
            "published_date": "",
            "published_date_clean": "",
            "published_by": "",
            "document_url": item.get('url', 'unknown'),
        }