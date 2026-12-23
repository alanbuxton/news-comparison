import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
import json

load_dotenv()

PERPLEXITY_API_KEY = os.environ.get('PERPLEXITY_API_KEY')
SYRACUSE_API_KEY = os.environ.get('SYRACUSE_API_KEY')
LINKUP_API_KEY = os.environ.get('LINKUP_API_KEY')
EXA_API_KEY = os.environ.get('EXA_API_KEY')
NEWSAPI_API_KEY = os.environ.get('NEWSAPI_API_KEY')
TAVILY_API_KEY = os.environ.get('TAVILY_API_KEY')
TINYFISH_API_KEY = os.environ.get('TINYFISH_API_KEY')
MAX_DATE = datetime.now(tz=timezone.utc)
MIN_DATE = MAX_DATE - timedelta(days=90)
ERROR_LOG_DIR = "results/errors"

def publisher_domain(url: str) -> str:
    """Hostname of an article URL, minus any leading "www.".

    Derived centrally for every provider so no provider is credited or
    penalised for a publisher name its API never actually returned. Scoring
    runs on the provider-supplied `published_by`; this is the weaker fallback
    shown alongside it, since a domain is usually enough to judge credibility.
    """
    if not url:
        return ""
    try:
        netloc = urlparse(url).netloc.lower()
    except Exception:
        return ""
    return netloc[4:] if netloc.startswith("www.") else netloc


# Formats seen from providers whose dates are written by an LLM (Linkup, the
# Perplexity Agent): "October 7, 2026", "7 October 2026", "Oct 7, 2026".
_LOOSE_DATE_FORMATS = ("%B %d, %Y", "%d %B %Y", "%b %d, %Y", "%d %b %Y", "%b. %d, %Y")


def parse_loose_date(raw: str) -> datetime | None:
    """Parse a provider's date string: ISO 8601, RFC 2822 or a written-out full
    date. Returns None for anything else, including partial dates ("2026-08")
    and prose ("Not stated in the supplied source").

    Callers must keep the article with a blank date rather than turn it into an
    error row: an unreadable date is a metadata failure, scored on the metadata
    axis, not an API failure. Linkup's errors in the 2026-10-25 run were all
    this (319 articles) and wrongly drove its trust cap.
    """
    raw = (raw or "").strip()
    if not raw:
        return None
    parsers = [datetime.fromisoformat, parsedate_to_datetime] + [
        (lambda s, f=f: datetime.strptime(s, f)) for f in _LOOSE_DATE_FORMATS
    ]
    for parser in parsers:
        try:
            parsed = parser(raw)
        except Exception:
            continue
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    return None


def set_error_log_dir(dir_path: str):
    global ERROR_LOG_DIR
    ERROR_LOG_DIR = dir_path

def log_undated(provider: str, query_context: str, raw_date: str, url: str = ""):
    """Note an article kept without a clean date, one line each, in
    {run_dir}/errors/{Provider}-undated.log. Not an error: the row is in the
    CSV with its raw date string, and the analysis decides whether it is
    undated, month-level ("partial") or stale. Kept apart from {Provider}.log so
    that file holds only real API and parse failures."""
    os.makedirs(ERROR_LOG_DIR, exist_ok=True)
    time_str = datetime.now(tz=timezone.utc).strftime("%H:%M:%S")
    with open(os.path.join(ERROR_LOG_DIR, f"{_label(provider)}-undated.log"), "a") as f:
        f.write(f"[{time_str}] {query_context} | {raw_date!r} | {url}\n")


def log_error(provider: str, error_type: str, query_context: str, error_message: str, data: dict = None):
    """
    Log errors to a file organized by provider and date.

    Args:
        provider: Name of the provider (e.g., "Tavily", "Exa")
        error_type: Type of error (e.g., "API_QUERY", "PARSE_ARTICLE")
        query_context: Context of the query (e.g., "company=Apple" or "industry=Tech, location=US")
        error_message: The actual error message
        data: Optional additional data to log (will be JSON serialized)
    """
    os.makedirs(ERROR_LOG_DIR, exist_ok=True)

    timestamp = datetime.now(tz=timezone.utc)
    time_str = timestamp.strftime("%H:%M:%S")

    # Create filename: {run_dir}/errors/{Provider}.log
    log_file = os.path.join(ERROR_LOG_DIR, f"{_label(provider)}.log")
    
    error_entry = {
        "timestamp": timestamp.isoformat(),
        "error_type": error_type,
        "query_context": query_context,
        "error_message": error_message,
    }
    
    if data:
        error_entry["data"] = data
    
    # Append to log file
    with open(log_file, 'a') as f:
        f.write(f"[{time_str}] {error_type} - {query_context}\n")
        f.write(f"Error: {error_message}\n")
        if data:
            f.write(f"Data: {json.dumps(data, indent=2)}\n")
        f.write("-" * 80 + "\n")

# ---------------------------------------------------------------------------
# Spend tracking
#
# Every API call is recorded, one JSON line each, in {run_dir}/usage.jsonl:
# which provider label it was made for, at which tier, whether it succeeded,
# and what it cost. Cost comes from the provider's own response where the API
# reports one (Exa's costDollars, the Perplexity Agent's usage.cost) and from
# LIST_PRICES_USD otherwise. analyse.py totals it per provider and divides by
# clean rows; cost is reported, never scored.
# ---------------------------------------------------------------------------

# Per successful call, USD, at the settings the clients use. Checked 2026-12-08.
# Update the date and the figure together when a price changes; runs record the
# price they used, so old runs are not reinterpreted.
LIST_PRICES_CHECKED = "2026-12-08"
# docs.tavily.com/documentation/api-credits: "Pay-as-you-go: $0.008 per
# credit"; monthly plans run $0.0075 down to $0.005. Pay-as-you-go is the price
# any caller can get, so it is the one used, as for every other provider.
TAVILY_USD_PER_CREDIT = 0.008
LIST_PRICES_USD = {
    # docs.linkup.so search overview, "Pricing": structured output carries a
    # $0.001 premium over searchResults. linkup.so/pricing shows only
    # "$0.005 - $0.006" and omits deep; the docs table is the specific one.
    ("Linkup", "standard"): 0.006,
    ("Linkup", "deep"): 0.055,
    # docs.perplexity.ai/getting-started/pricing: $5 / 1k requests (search_type
    # not "fast"), billed per successful request.
    ("Perplexity Search", None): 0.005,
    # docs.tavily.com/documentation/api-credits: basic 1 credit, advanced 2,
    # at the pay-as-you-go rate. Used only if a response omits usage.credits.
    ("Tavily", "basic"): 0.008,
    ("Tavily", "advanced"): 0.016,
    # Syracuse's published list price. Left unset until there is one: a cost
    # the author of Syracuse chose for this table would not be credible.
    ("Syracuse", None): None,
    # TinySearch: unset, as the client was contributed by TinyFish; the public
    # price is on tinyfish.ai/pricing. One request per query.
    ("TinySearch", None): None,
}

def rank_in_order(articles: list[dict]) -> list[dict]:
    """Record each article's position in the provider's own list as `rank`
    (1 = first), before the client re-sorts by date. The CSV is date-sorted,
    so without this the provider's ranking is lost, and with it the analysis
    can score each provider's top 5 / 10 / 20 from one call."""
    for i, art in enumerate(articles, 1):
        art["rank"] = i
    return articles


# Providers whose price depends on how many results a call returns, keyed by
# client name: (results included in the base price, USD per extra result).
# Exa: $7 / 1k requests covers 10 results, then $1 / 1k per result above 10
# (exa.ai/pricing, checked 2026-12-08, auto). analyse.cost_at_k uses it to price
# a provider's top 5 / 10 / 20 from one 20-result call. Perplexity Search and
# Tavily charge per request whatever the count, so they are not listed.
RESULT_COUNT_PRICING = {"Exa": (10, 0.001)}

USAGE_LOG_NAME = "usage.jsonl"
_provider_label = None


class provider_scope:
    """Attribute calls, error logs and usage to a provider *label* rather than
    the client's own PROVIDER_NAME, so "Linkup (deep)" and "Linkup (standard)"
    in one run keep separate logs. main.py wraps each client call in one."""
    def __init__(self, label: str):
        self.label = label

    def __enter__(self):
        global _provider_label
        self._prev, _provider_label = _provider_label, self.label
        return self

    def __exit__(self, *exc):
        global _provider_label
        _provider_label = self._prev


def _label(provider: str) -> str:
    return _provider_label or provider


def record_call(provider: str, tier, query_context: str, ok: bool,
                cost_usd: float | None = None, cost_source: str | None = None,
                n_results: int | None = None):
    """Record one API call. Pass `cost_usd` only when the provider's response
    reported it (`cost_source="response"`); otherwise the list price for
    (provider, tier) is used for a successful call. Failed calls are recorded
    with no cost: none of these APIs documents billing for them."""
    if cost_usd is None and ok:
        price = LIST_PRICES_USD.get((provider, tier))
        if price is not None:
            cost_usd, cost_source = price, f"list price {LIST_PRICES_CHECKED}"
    entry = {
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        "provider": _label(provider),
        "client": provider,
        "tier": tier,
        "query_context": query_context,
        "ok": ok,
        "n_results": n_results,
        "cost_usd": cost_usd,
        "cost_source": cost_source if cost_usd is not None else None,
    }
    run_dir = os.path.dirname(ERROR_LOG_DIR.rstrip("/")) or "."
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, USAGE_LOG_NAME), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
