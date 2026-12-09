from linkup import LinkupClient
from utils import LINKUP_API_KEY, MAX_DATE, MIN_DATE, log_error, log_undated, parse_loose_date, record_call, rank_in_order
from queries import company_prose_query, industry_prose_query
import json
from datetime import datetime, timezone

PROVIDER_NAME = "Linkup"
# Linkup's `depth`: "standard" is one retrieval pass, "deep" searches, reads
# and searches again. Its API returns no cost, so utils.LIST_PRICES_USD is used.
DEFAULT_TIER = "standard"
TIERS = ("standard", "deep")

def get_industry_articles_for(industry: str, industry_str: str, location: str, tier: str = DEFAULT_TIER):
    query = industry_query(industry, industry_str, location)
    query_context = f"industry={industry}, industry_str={industry_str}, location={location}"
    results = do_query(query, query_context, tier)
    articles = []
    for item in results['articles']:
        article = item_to_article(item, query_context)
        articles.append(article)
    return sorted(rank_in_order(articles), key=lambda x: x.get("published_date", ""), reverse=True)

def get_company_articles_for(company: str, tier: str = DEFAULT_TIER):
    query = company_query(company)
    query_context = f"company={company}"
    results = do_query(query, query_context, tier)
    articles = []
    for item in results['articles']:
        article = item_to_article(item, query_context)
        articles.append(article)
    return sorted(rank_in_order(articles), key=lambda x: x.get("published_date", ""), reverse=True)

def output_schema():
    schema = {
        "type": "object",
        "properties": {
            "articles": {
                "type": "array",
                "description": "List of news articles related to the specified company or industry.",
                "items": {
                    "type": "object",
                    "properties": {
                        "headline": {
                            "type": "string",
                            "description": "Title of the news article"
                        },
                        "publication_date": {
                            "type": "string",
                            "description": "Date when the article was published",
                            "format": "date-time"
                        },
                        "summary": {
                            "type": "string",
                            "description": "Brief summary of the article (max 3 lines)"
                        },
                        "source": {
                            "type": "string",
                            "description": "News source or publication name"
                        },
                        "url": {
                            "type": "string",
                            "description": "Link to the original article"
                        }
                    },
                    "required": ["headline", "publication_date", "source", "url"]
                }
            }
        },
        "required": ["articles"]
    }
    return json.dumps(schema)

# Do not add date-format wording here. Tried on 2026-12-06 against the full
# query list (Linkup only):
# - "YYYY-MM-DD, YYYY-MM if only the month is known, empty if the source does
#   not show it": exact dates fell from 56% of rows to 33%. Linkup took
#   "empty" as leave to drop dates it otherwise gives.
# - the same without the "empty" clause, "with no explanatory text": undated
#   rows fell from 109 to 26, but by invention. Where the baseline had an
#   exact date and this gave only a month, the month was wrong in 10 of 19;
#   "未注明" / "Not stated" came back as "2026-02" / "2026-06", "2025/2026" as
#   "2035". A month-level date is clean for precision, so this would reward
#   made-up metadata.
# Linkup's own prose ("Not specified in the provided source") is the honest
# answer; the analysis reads what can be read (analyse.partial_date_range).
OUTPUT_INSTRUCTION = (
    "Return the source title, publication date, publication name and URL for "
    "each news item, with a summary of 2-3 sentences."
)

def industry_query(industry, industry_context, location):
    return f"{industry_prose_query(industry, industry_context, location)}\n{OUTPUT_INSTRUCTION}"

def company_query(company_name):
    return f"{company_prose_query(company_name)}\n{OUTPUT_INSTRUCTION}"

def do_query(query, query_context: str, tier: str = DEFAULT_TIER):
    if LINKUP_API_KEY is None or LINKUP_API_KEY.strip() == '' or LINKUP_API_KEY == 'my_linkup_key':
        return {'articles': []}
    
    try:
        client = LinkupClient(api_key=LINKUP_API_KEY)
        response = client.search(query=query,
            depth=tier,
            output_type="structured",
            structured_output_schema=output_schema(),
            include_images=False,
            from_date=MIN_DATE,
            to_date=MAX_DATE,
        )
    except Exception as e:
        record_call(PROVIDER_NAME, tier, query_context, ok=False)
        log_error(PROVIDER_NAME, "API_QUERY", query_context, str(e), {"query": query[:400]})
        return {'articles': []}
    record_call(PROVIDER_NAME, tier, query_context, ok=True,
                n_results=len(response.get('articles', [])) if isinstance(response, dict) else None)
    return response

def item_to_article(item: dict, query_context: str):
    try:
        # The schema asks for date-time, but Linkup writes dates the way its
        # model reads them ("October 7, 2026") or as prose when it has none
        # ("Not stated in the supplied source"). Either way the article is kept;
        # an unreadable date is left blank and scored as undated.
        pub_date = parse_loose_date(item.get('publication_date', ''))
        if pub_date is None:
            log_undated(PROVIDER_NAME, query_context,
                        item.get('publication_date', ''), item.get('url', ''))
        return {
            "headline": item['headline'],
            "published_date_clean": pub_date or "",
            "published_date": item.get("publication_date", ""),
            "summary_text": item.get('summary', ''),
            "published_by": item['source'],
            "document_url": item['url'],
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