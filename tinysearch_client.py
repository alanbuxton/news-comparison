import requests
from utils import TINYFISH_API_KEY, MIN_DATE, MAX_DATE, log_error, log_undated, parse_loose_date, record_call, rank_in_order
from queries import company_keyword_query, industry_keyword_query

PROVIDER_NAME = "TinySearch"
# Docs: https://docs.tinyfish.ai/tinysearch/api/search
TINYSEARCH_ENDPOINT = "https://api.search.tinyfish.ai"
# One call per query: TinySearch has no count parameter and the docs'
# example page holds 10, so it gets its first page where others get 20.

def get_industry_articles_for(industry: str, industry_context: str, location: str):
    query_context = f"industry={industry}, industry_context={industry_context}, location={location}"
    results = get_news(industry_query(industry, industry_context, location), query_context)
    return results_to_articles(results, query_context)

def get_company_articles_for(company: str):
    query_context = f"company={company}"
    results = get_news(company_query(company), query_context)
    return results_to_articles(results, query_context)

def industry_query(industry, industry_context, location):
    return industry_keyword_query(industry, industry_context, location)

def company_query(company_name):
    return company_keyword_query(company_name)

def results_to_articles(results: list, query_context: str):
    articles = [item_to_article(item, query_context) for item in results]
    return sorted(rank_in_order(articles), key=lambda x: x.get("published_date", ""), reverse=True)

def parse_published_date(raw: str, query_context: str):
    """News results carry `date`; its format is not documented. An unparseable
    date is blank, not an error row, as for Tavily."""
    if not raw:
        return ""
    parsed = parse_loose_date(raw)
    if parsed is None:
        log_undated(PROVIDER_NAME, query_context, raw)
        return ""
    return parsed

def item_to_article(item: dict, query_context: str):
    try:
        published_date = item.get("date") or ""
        return {
            "headline": item["title"],
            "published_date_clean": parse_published_date(published_date, query_context),
            "published_date": published_date,
            "summary_text": (item.get("snippet") or "").replace("\n", " ")[:1000],
            # `publisher` is documented for domain_type=news results.
            "published_by": item.get("publisher") or "",
            "document_url": item["url"],
        }
    except Exception as e:
        log_error(PROVIDER_NAME, "PARSE_ARTICLE", query_context, str(e), item)
        return {
            "headline": "*** ERROR ***",
            "summary_text": str(e),
            "published_date": "",
            "published_date_clean": "",
            "published_by": "",
            "document_url": item.get("url", "unknown"),
        }

def build_params(query: str):
    return {
        "query": query,
        "domain_type": "news",
        "after_date": MIN_DATE.date().isoformat(),
        "before_date": MAX_DATE.date().isoformat(),
    }

def _key_is_sendable(key: str) -> bool:
    # A control character in the key would put it in requests' error text.
    return key.isprintable()

def get_news(query: str, query_context: str) -> list:
    key = (TINYFISH_API_KEY or "").strip()
    if key == '' or key == 'my_tinyfish_key':
        return []
    if not _key_is_sendable(key):
        log_error(PROVIDER_NAME, "API_KEY", query_context, "TINYFISH_API_KEY contains a control character", {})
        return []
    headers = {"X-API-Key": key}
    params = build_params(query)
    response = None
    try:
        response = requests.get(TINYSEARCH_ENDPOINT, headers=headers, params=params, timeout=60)
        response.raise_for_status()
        results = response.json().get("results") or []
    except Exception as e:
        status = response.status_code if response is not None else None
        record_call(PROVIDER_NAME, None, query_context, ok=False)
        log_error(PROVIDER_NAME, "API_QUERY", query_context, f"{type(e).__name__} (HTTP {status})", {"params": params})
        return []
    results = [item for item in results if isinstance(item, dict)]
    record_call(PROVIDER_NAME, None, query_context, ok=True, n_results=len(results))
    return results
