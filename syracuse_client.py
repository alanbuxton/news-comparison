from utils import SYRACUSE_API_KEY, log_error, record_call, rank_in_order
import requests
from typing import Union
from datetime import datetime
import os

PROVIDER_NAME = "Syracuse"
SYRACUSE_ENDPOINT_BASE = os.environ.get("SYRACUSE_ENDPOINT", "https://syracuse.1145.am/api/v1/stories")

def call_syracuse_activities(endpoint: str, params: Union[dict, list, None], query_context: str):
    if SYRACUSE_API_KEY is None or SYRACUSE_API_KEY.strip() == '' or SYRACUSE_API_KEY == 'my_syracuse_key':
        return {'results': []}
    
    try:
        headers = {
            "Authorization": f"Token {SYRACUSE_API_KEY}"
        }
        response = requests.get(f"{SYRACUSE_ENDPOINT_BASE}/{endpoint}", headers=headers, params=params)
        response.raise_for_status()
        body = response.json()
    except Exception as e:
        record_call(PROVIDER_NAME, None, query_context, ok=False)
        log_error(PROVIDER_NAME, "API_QUERY", query_context, str(e), {"params": params})
        return {'results': []}
    record_call(PROVIDER_NAME, None, query_context, ok=True,
                n_results=len(body.get('results') or []) if isinstance(body, dict) else None)
    return body

def get_company_articles_for(company: str):
    query_context = f"company={company}"
    resp = call_syracuse_activities("organization", {"org_name": company}, query_context)
    articles = parse_response(resp, query_context)
    return articles

def get_industry_articles_for(industry: str, industry_context: str, location: str):
    query_context = f"industry={industry}, industry_context={industry_context}, location={location}"
    industry_context_items = [s.strip() for s in industry_context.split(",")]
    params = [("industry", industry)]
    if location:
        params.append(("activity_location", location))
    params += [("industry_context", ctx) for ctx in industry_context_items]
    resp = call_syracuse_activities("industry-location", params, query_context)
    articles = parse_response(resp, query_context)
    return articles

def parse_response(resp_json, query_context: str) -> list[dict]:
    try:
        articles = []
        for item in resp_json['results']:
            article = item_to_article(item, query_context)
            articles.append(article)
        return rank_in_order(articles)
    except Exception as e:
        log_error(PROVIDER_NAME, "PARSE_RESPONSE", query_context, str(e), resp_json)
        return []

def matched_prefix(item: dict) -> str:
    """Why a company-search row is there: the searched company's name and role in it.
    rationale: test_clients.TestSyracuse"""
    matched = item.get('matched_organizations') or []
    if not matched:
        return ""
    return "[" + "; ".join(f"{m['name']}: {m['role']}" for m in matched) + "] "

def item_to_article(item: dict, query_context: str):
    try:
        return {
            "headline": item['headline'],
            "published_date_clean": datetime.fromisoformat(item["published_date"]),
            "published_date": item["published_date"],
            "summary_text": matched_prefix(item) + item['document_extract'],
            "published_by": item['published_by'],
            "document_url": item['document_url'],
            "activity_type": item['activity_class'],
        }
    except Exception as e:
        log_error(PROVIDER_NAME, "PARSE_ARTICLE", query_context, str(e), item)
        return {
            "headline": "*** ERROR ***",
            "summary_text": str(e),
            "published_date": "",
            "published_date_clean": "",
            "published_by": "",
            "document_url": item.get('document_url', 'unknown'),
            "activity_type": ""
        }