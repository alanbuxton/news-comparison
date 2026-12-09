"""Evidence about each article URL that does not come from the provider.

Every other check in this repo works on what a provider *says* about a row. A
model-written row (Linkup, Perplexity Agent) can give an old article a recent
date, and nothing in the row shows it: on the 2026-11-28 run the Agent dated
2012–2025 articles as November 2026 (see CLAUDE.md, "Why audit_urls.py
exists"). This module gathers three kinds of independent date evidence per URL:

- the page's own publication date (meta tags / JSON-LD), when the page loads
- the Wayback Machine's earliest capture, when it does not (bot walls, dead
  pages): a capture proves the URL existed then, so the article cannot have
  been published later
- a date written into the URL itself (/2026/11/20/, -2026-11-20/)

`check_run` fetches every unique URL in a run once and caches the result in
{run}/url-checks.json, so re-analysing a run costs nothing. main.py calls it
straight after a run, while pages are fresh; analyse.py calls it when the cache
is missing. `date_evidence` turns a cached check into the earliest date the
article can have been published. A URL with no evidence is unknown, never a
failure: providers that cite bot-walled publishers must not be penalised for it.
"""

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests

from utils import parse_loose_date

CACHE_NAME = "url-checks.json"
TIMEOUT = 20
MAX_BYTES = 3_000_000
HEADERS = {
    # A plain browser UA: many news sites refuse python-requests outright,
    # which would make every provider look equally unverifiable.
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en;q=0.9,*;q=0.5",
}
DATE_META = {
    "article:published_time", "og:published_time", "og:article:published_time",
    "datepublished", "date", "pubdate", "publishdate", "publish-date",
    "parsely-pub-date", "sailthru.date", "dc.date", "dc.date.issued",
    "dcterms.created", "article.published", "cxenseparse:recs:publishtime",
}
WAYBACK_CDX = "https://web.archive.org/cdx/search/cdx"


class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.title = ""
        self.ld: list[str] = []
        self.time_datetime: str | None = None
        self._in_title = False
        self._in_ld = False
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "meta":
            key = (a.get("property") or a.get("name") or a.get("itemprop") or "").lower()
            if key and "content" in a and key not in self.meta:
                self.meta[key] = a["content"].strip()
        elif tag == "title":
            self._in_title, self._buf = True, []
        elif tag == "script" and "ld+json" in a.get("type", ""):
            self._in_ld, self._buf = True, []
        elif tag == "time" and a.get("datetime") and self.time_datetime is None:
            self.time_datetime = a["datetime"]

    def handle_endtag(self, tag):
        if tag == "title" and self._in_title:
            self.title = self.title or "".join(self._buf).strip()
            self._in_title = False
        elif tag == "script" and self._in_ld:
            self.ld.append("".join(self._buf))
            self._in_ld = False

    def handle_data(self, data):
        if self._in_title or self._in_ld:
            self._buf.append(data)


def _walk_ld(obj):
    if isinstance(obj, list):
        for x in obj:
            yield from _walk_ld(x)
    elif isinstance(obj, dict):
        yield obj
        for k in ("@graph", "mainEntity", "itemListElement"):
            if k in obj:
                yield from _walk_ld(obj[k])


def page_facts(html: str) -> dict:
    """Title, publication date string and site name a page declares about itself."""
    p = _PageParser()
    try:
        p.feed(html)
    except Exception:
        pass
    date_raw, site = None, p.meta.get("og:site_name") or p.meta.get("application-name")
    ld_headline = None
    for blob in p.ld:
        try:
            data = json.loads(blob)
        except Exception:
            continue
        for node in _walk_ld(data):
            if not date_raw and node.get("datePublished"):
                date_raw = str(node["datePublished"])
            if not ld_headline and node.get("headline"):
                ld_headline = str(node["headline"])
            pub = node.get("publisher")
            if not site and isinstance(pub, dict) and pub.get("name"):
                site = str(pub["name"])
    if not date_raw:
        date_raw = next((p.meta[k] for k in DATE_META if p.meta.get(k)), None)
    if not date_raw:
        date_raw = p.time_datetime
    return {
        "page_title": p.meta.get("og:title") or ld_headline or p.title,
        "page_date_raw": date_raw or "",
        "page_site": site or "",
    }


def fetch(url: str) -> dict:
    out = {"status": "", "final_url": "", "fetch_error": "", "html": ""}
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True, stream=True)
        out["status"] = r.status_code
        out["final_url"] = r.url
        if "html" in r.headers.get("Content-Type", "html"):
            body = r.raw.read(MAX_BYTES, decode_content=True)
            out["html"] = body.decode(r.encoding or "utf-8", errors="replace")
        r.close()
    except requests.exceptions.ConnectionError as e:
        msg = str(e)
        out["fetch_error"] = "dns" if ("NameResolution" in msg or "getaddrinfo" in msg
                                       or "nodename nor servname" in msg) else "connection"
    except requests.exceptions.Timeout:
        out["fetch_error"] = "timeout"
    except Exception as e:
        out["fetch_error"] = type(e).__name__
    return out


def is_front_page(url: str) -> bool:
    path = urlparse(url).path.strip("/")
    return path == "" or path.lower() in {"en", "home", "index.html", "news"}


# Earlier page dates are CMS placeholders (0001-01-01, the Unix epoch).
MIN_EVIDENCE_YEAR = 1995


def is_index_like(url: str) -> bool:
    """A section, tag, search, company or paginated listing page. Such a URL
    has existed for years whatever story a provider attaches to it, and its
    page date belongs to whichever item it lists, so neither says anything
    about the story's date (it is a bad URL, which the row labeller and the
    not-news flag handle)."""
    parsed = urlparse(url)
    path = parsed.path.lower()
    if re.search(r"/(category|tag|tags|topic|topics|section|archive|companies|company|latest|search)(/|$)",
                 path):
        return True
    if re.search(r"/page/\d+/?$", path) or re.search(r"(^|&)page=\d+", parsed.query.lower()):
        return True
    return path.rstrip("/").count("/") <= 1


def reachability(url: str, got: dict) -> str:
    """ok | dead | unverifiable. A bot wall (403/429) or timeout is unverifiable,
    not dead: it is returned for real and invented URLs alike."""
    if got["fetch_error"] == "dns":
        return "dead"
    if got["fetch_error"]:
        return "unverifiable"
    s = got["status"]
    if s in (404, 410):
        return "dead"
    if s != 200:
        return "unverifiable"
    # Redirected from an article URL to a front page: the article is gone.
    if is_front_page(got["final_url"]) and not is_front_page(url):
        return "dead"
    return "ok"


_URL_DATE_PATTERNS = [
    # /2026/11/20/ or /2026-11-20/ or -2026-11-20/ (Reuters) or /20261120/
    (re.compile(r"[/_-](20\d\d)[/-](0[1-9]|1[0-2])[/-](0[1-9]|[12]\d|3[01])(?:[/._?-]|$)"), "day"),
    (re.compile(r"/(20\d\d)(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])/"), "day"),
    (re.compile(r"/(20\d\d)/(0[1-9]|1[0-2])/"), "month"),
]


def url_date(url: str) -> tuple[datetime, str] | None:
    """A date written into the URL path, and whether it is a day or a month."""
    path = urlparse(url).path
    for rx, precision in _URL_DATE_PATTERNS:
        m = rx.search(path)
        if m:
            y, mo = int(m.group(1)), int(m.group(2))
            d = int(m.group(3)) if precision == "day" else 1
            try:
                return datetime(y, mo, d, tzinfo=timezone.utc), precision
            except ValueError:
                return None
    return None


def wayback_first_capture(url: str, retries: int = 4) -> tuple[str, str]:
    """(status, timestamp) of the Internet Archive's earliest 200 capture:
    ("archived", "20211103…"), ("not archived", "") or ("lookup failed", "")."""
    params = {"url": url, "output": "json", "limit": "1",
              "fl": "timestamp", "filter": "statuscode:200"}
    for attempt in range(retries):
        try:
            r = requests.get(WAYBACK_CDX, params=params, timeout=40,
                             headers={"User-Agent": "p-v-s url audit"})
            if r.status_code in (429, 503):
                time.sleep(15 * (attempt + 1))
                continue
            r.raise_for_status()
            data = r.json() if r.text.strip() else []
            return ("archived", data[1][0]) if len(data) > 1 else ("not archived", "")
        except Exception:
            time.sleep(3 * (attempt + 1))
    return "lookup failed", ""


def check_url(url: str) -> dict:
    """Fetch one URL and keep only what the date checks need."""
    got = fetch(url)
    facts = page_facts(got["html"]) if got["html"] else {}
    return {
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "reach": reachability(url, got),
        "status": got["status"],
        "fetch_error": got["fetch_error"],
        "final_url": got["final_url"],
        "page_date_raw": facts.get("page_date_raw", ""),
        "page_title": facts.get("page_title", ""),
        "wayback": "",
        "wayback_first": "",
    }


def load_cache(run_dir: str) -> dict[str, dict]:
    path = os.path.join(run_dir, CACHE_NAME)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save_cache(run_dir: str, cache: dict) -> None:
    path = os.path.join(run_dir, CACHE_NAME)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1, ensure_ascii=False, sort_keys=True)
    os.replace(tmp, path)


def check_run(run_dir: str, urls: list[str], archive: bool = True, workers: int = 16) -> dict[str, dict]:
    """Check every URL not already in the run's cache, then look up the archive
    for the ones whose page could not be read. Saves as it goes, so an
    interrupted check resumes where it stopped."""
    cache = load_cache(run_dir)
    todo = sorted({u for u in urls if u and u.startswith("http") and u not in cache})
    if todo:
        print(f"  Fetching {len(todo)} article pages ({len(cache)} already checked)…")
        with ThreadPoolExecutor(workers) as ex:
            for i, (url, res) in enumerate(zip(todo, ex.map(check_url, todo)), 1):
                cache[url] = res
                if i % 250 == 0:
                    _save_cache(run_dir, cache)
                    print(f"    {i}/{len(todo)}")
        _save_cache(run_dir, cache)
    if archive:
        # Only where the page gave no date of its own, and never for section
        # pages, whose archive history predates any story put on them.
        need = sorted(u for u, c in cache.items()
                      if c["reach"] != "ok" and not is_index_like(u)
                      and c.get("wayback") in ("", "lookup failed"))
        if need:
            print(f"  Looking up {len(need)} unreadable pages in the Wayback Machine "
                  "(one at a time; the archive rate-limits)…")
            for i, url in enumerate(need, 1):
                status, ts = wayback_first_capture(url)
                cache[url]["wayback"] = status
                cache[url]["wayback_first"] = (
                    f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}" if ts else "")
                if i % 50 == 0:
                    _save_cache(run_dir, cache)
                    print(f"    {i}/{len(need)}")
            _save_cache(run_dir, cache)
    return cache


def date_evidence(url: str, check: dict | None) -> tuple[datetime, str] | None:
    """The latest date the article at `url` can have been published by, and
    where that comes from ("page", "archive" or "url"), or None if nothing is
    known. The page date is the publication date; an archive capture shows the
    page existed by then; a month in the URL bounds it by that month's end. The
    earliest of these is the tightest bound.

    A provider dating the article after this bound is contradicted. The reverse
    is not evidence: a page whose date tags carry today's date or a
    last-modified time only loosens the bound, so it cannot produce a false
    finding against the provider."""
    if is_index_like(url):
        return None
    found: list[tuple[datetime, str]] = []
    if check:
        if check.get("reach") == "ok" and check.get("page_date_raw"):
            page = parse_loose_date(check["page_date_raw"])
            # Placeholder dates (0001-01-01, 1970-01-01) are not evidence.
            if page is not None and page.year >= MIN_EVIDENCE_YEAR:
                found.append((page, "page"))
        if check.get("wayback_first"):
            found.append((datetime.fromisoformat(check["wayback_first"]).replace(tzinfo=timezone.utc),
                          "archive"))
    u = url_date(url)
    if u is not None:
        when, precision = u
        if precision == "month":
            # Lenient: the article can be from any day of that month.
            when = datetime(when.year + (when.month == 12), when.month % 12 + 1, 1, tzinfo=timezone.utc)
        found.append((when, "url"))
    return min(found, key=lambda x: x[0]) if found else None
