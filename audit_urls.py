"""Check a sample of a run's rows against the live pages they point to.

Every other check in this repo works on what a provider *says* about a row. For
Exa and Perplexity Search that is close to the page itself (title and snippet
come from it); for Linkup and the Perplexity Agent a model writes the headline,
date, publisher and summary, so a dead URL, a re-dated old article or a wrong
publisher would pass as clean. This fetches a random sample of each provider's
URLs once and compares:

- reachability: dead (404/410, unknown host, soft-404 to a front page) versus
  unverifiable (403/429/5xx/timeouts, usually bot blocking — not a failure)
- date: the page's own publication date (meta tags / JSON-LD) against the
  provider's. Only "provider later" (the provider dates the article more than
  DATE_TOLERANCE_DAYS after the page does) is a finding: it is how a stale
  article passes as recent. "Provider earlier" is almost always a page whose
  date tags carry its last-modified time or today's date.
- title: the page title against the provider's headline (token overlap)
- publisher: og:site_name / JSON-LD publisher against `published_by`, where
  the provider gives one

    uv run python audit_urls.py results/2026-11-28 [--per-provider 40] [--seed 0]
    uv run python audit_urls.py results/2026-11-28 --all --providers "Linkup,Perplexity Agent"

A page that cannot be fetched (bot wall, timeout) or is dead gets three
fallbacks, none of which needs the page:
- corroborated: another provider in the run returned the same URL
- url date: a date written in the URL itself (/2026/11/20/, -2026-11-20/)
- archived: the Wayback Machine's earliest 200 capture. Proves the URL was
  real, and bounds the publication date: a capture before the provider's date
  means the provider dated the article later than it can have been published.
The URL-date check runs on every row, fetched or not.

    uv run python audit_urls.py results/2026-11-28 --from-csv rows-all.csv

re-runs only the fallbacks on an earlier audit's rows, without refetching.

Writes {run}/url-audit/rows-{sampleN|all}.csv and summary-{…}.md. No API keys, plain HTTP GETs.
Title and publisher matching are crude: read the mismatches in rows.csv before
drawing conclusions from them.
"""

import argparse
import csv
import json
import os
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests

from utils import parse_loose_date

DATE_TOLERANCE_DAYS = 3
TITLE_OVERLAP_MIN = 0.5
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


def _is_front_page(url: str) -> bool:
    path = urlparse(url).path.strip("/")
    return path == "" or path.lower() in {"en", "home", "index.html", "news"}


def reachability(row: dict, got: dict) -> str:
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
    if _is_front_page(got["final_url"]) and not _is_front_page(row["document_url"]):
        return "dead"
    return "ok"


def _tokens(s: str) -> set[str]:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return {w for w in re.findall(r"[a-z0-9]+", s) if len(w) > 2}


def title_overlap(headline: str, page_title: str) -> float | None:
    a, b = _tokens(headline), _tokens(page_title)
    if not a or not b:
        return None
    return len(a & b) / min(len(a), len(b))


def _provider_date(row: dict) -> datetime | None:
    clean = row.get("published_date_clean") or ""
    if clean:
        try:
            d = datetime.fromisoformat(clean)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return parse_loose_date(row.get("published_date", ""))


def compare(row: dict, got: dict) -> dict:
    facts = page_facts(got["html"]) if got["html"] else {"page_title": "", "page_date_raw": "", "page_site": ""}
    reach = reachability(row, got)
    out = {**facts, "reach": reach, "status": got["status"], "final_url": got["final_url"],
           "fetch_error": got["fetch_error"], "date_check": "", "date_diff_days": "",
           "title_overlap": "", "title_check": "", "publisher_check": ""}
    if reach != "ok":
        return out
    prov = _provider_date(row)
    page = parse_loose_date(facts["page_date_raw"])
    if prov is None:
        out["date_check"] = "provider undated"
    elif page is None:
        out["date_check"] = "page undated"
    else:
        diff = (prov.date() - page.date()).days
        out["date_diff_days"] = diff
        out["date_check"] = "match" if abs(diff) <= DATE_TOLERANCE_DAYS else (
            "provider later" if diff > 0 else "provider earlier")
    ov = title_overlap(row["headline"], facts["page_title"])
    if ov is None:
        out["title_check"] = "no page title"
    else:
        out["title_overlap"] = round(ov, 2)
        out["title_check"] = "match" if ov >= TITLE_OVERLAP_MIN else "mismatch"
    if row.get("published_by") and facts["page_site"]:
        a, b = _tokens(row["published_by"]), _tokens(facts["page_site"])
        domain = _tokens(urlparse(row["document_url"]).netloc.replace("www.", ""))
        out["publisher_check"] = "match" if (a & b or a & domain) else "mismatch"
    return out


# ---------------------------------------------------------------------------
# Fallbacks for pages that cannot be fetched
# ---------------------------------------------------------------------------

WAYBACK_CDX = "https://web.archive.org/cdx/search/cdx"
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


def url_date_check(row: dict) -> tuple[str, str]:
    """(url_date, check): "provider later" when the provider dates the row more
    than DATE_TOLERANCE_DAYS after the date in its own URL (after the end of
    the month, for a month-only URL date)."""
    found = url_date(row["document_url"])
    if not found:
        return "", ""
    when, precision = found
    prov = _provider_date(row)
    shown = when.strftime("%Y-%m-%d" if precision == "day" else "%Y-%m")
    if prov is None:
        return shown, "provider undated"
    end = when if precision == "day" else (
        datetime(when.year + (when.month == 12), when.month % 12 + 1, 1, tzinfo=timezone.utc))
    diff = (prov.date() - end.date()).days
    return shown, ("provider later" if diff > DATE_TOLERANCE_DAYS else "match")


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


def resolve(row: dict, corroborators: set[str]) -> dict:
    """Fallback evidence for one row. Archive lookups only for rows whose page
    could not be checked directly."""
    others = sorted(corroborators - {row["provider"]})
    u_date, u_check = url_date_check(row)
    out = {"corroborated_by": "; ".join(others), "url_date": u_date, "url_date_check": u_check,
           "wayback": "", "wayback_first": "", "wayback_check": "", "resolution": ""}
    if row["reach"] == "ok":
        return out
    if row.get("wayback") in ("archived", "not archived"):
        # Already answered by an earlier --from-csv pass: keep it.
        status, ts = row["wayback"], (row.get("wayback_first") or "").replace("-", "")
    else:
        status, ts = wayback_first_capture(row["document_url"])
    out["wayback"] = status
    if ts:
        first = datetime.strptime(ts[:8], "%Y%m%d").replace(tzinfo=timezone.utc)
        out["wayback_first"] = first.strftime("%Y-%m-%d")
        prov = _provider_date(row)
        if prov is not None:
            # A section or index page has been captured for years whatever
            # story the provider attached to it: that is a bad URL, not a
            # re-dated article, so it is reported separately.
            path = urlparse(row["document_url"]).path.lower()
            index_like = bool(re.search(r"/(category|tag|topic|topics|section|archive|companies|company)/", path)) \
                or path.rstrip("/").count("/") <= 1
            if (prov - first).days > DATE_TOLERANCE_DAYS:
                out["wayback_check"] = "index page" if index_like else "provider later"
            else:
                out["wayback_check"] = "consistent"
    found = [k for k, ok in (("archived", status == "archived"), ("corroborated", others)) if ok]
    if row["reach"] == "dead":
        out["resolution"] = ("existed, now gone" if found else
                             "dead, archive lookup failed" if status == "lookup failed" else
                             "dead, no trace")
    else:
        out["resolution"] = (" + ".join(found) if found else
                             "archive lookup failed" if status == "lookup failed" else "unresolved")
    return out


def run_corroboration_index(run_dir: str) -> dict[str, set[str]]:
    by_url: dict[str, set[str]] = defaultdict(set)
    for kind in ("companies", "industries"):
        with open(os.path.join(run_dir, f"{kind}.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["headline"] != "*** ERROR ***":
                    by_url[r["document_url"]].add(r["provider"])
    return by_url


def resolution_summary(results: list[dict]) -> str:
    lines = [
        "Pages that could not be fetched, or were dead, checked without the page. "
        "*Archive earlier* = the Wayback Machine captured the URL more than "
        f"{DATE_TOLERANCE_DAYS} days before the provider's date. *URL date earlier* is "
        "checked on every row.",
        "",
        "| Provider | unverifiable | archived | corroborated only | unresolved | lookup failed "
        "| dead: existed | dead: no trace | archive earlier than provider date "
        "| …on an index page | URL date earlier (all rows) |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    by_p = defaultdict(list)
    for r in results:
        by_p[r["provider"]].append(r)
    for p in sorted(by_p):
        rs = by_p[p]
        unv = [r for r in rs if r["reach"] == "unverifiable"]
        res = Counter(r["resolution"] for r in unv)
        archived = sum(v for k, v in res.items() if "archived" in k)
        dead = Counter(r["resolution"] for r in rs if r["reach"] == "dead")
        wb_later = sum(1 for r in rs if r["wayback_check"] == "provider later")
        wb_index = sum(1 for r in rs if r["wayback_check"] == "index page")
        wb_dated = sum(1 for r in rs if r["wayback_check"])
        u_later = sum(1 for r in rs if r["url_date_check"] == "provider later")
        u_dated = sum(1 for r in rs if r["url_date_check"] in ("match", "provider later"))
        lines.append(
            f"| {p} | {len(unv)} | {archived} | {res['corroborated']} | {res['unresolved']} "
            f"| {res['archive lookup failed']} | {dead['existed, now gone']} "
            f"| {dead['dead, no trace'] + dead['dead, archive lookup failed']}"
            f"{' (lookup failed: %d)' % dead['dead, archive lookup failed'] if dead['dead, archive lookup failed'] else ''} "
            f"| {wb_later}/{wb_dated} | {wb_index} | {u_later}/{u_dated} |"
        )
    return "\n".join(lines) + "\n"


def sample_rows(run_dir: str, per_provider: int | None, seed: int,
                providers: set[str] | None = None) -> list[dict]:
    rows = []
    for kind in ("companies", "industries"):
        with open(os.path.join(run_dir, f"{kind}.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if (r["headline"] != "*** ERROR ***" and r["document_url"].startswith("http")
                        and (not providers or r["provider"] in providers)):
                    rows.append({**r, "kind": kind})
    by_provider = defaultdict(list)
    for r in rows:
        by_provider[r["provider"]].append(r)
    rng = random.Random(seed)
    out = []
    for p in sorted(by_provider):
        pool = by_provider[p]
        out += pool if per_provider is None else rng.sample(pool, min(per_provider, len(pool)))
    return out


def _pct(n: int, d: int) -> str:
    return f"{n} ({100 * n / d:.0f}%)" if d else "–"


def summarise(results: list[dict]) -> str:
    lines = [
        "| Provider | rows | dead | unverifiable | reachable | dated later than page "
        "| page undated | title mismatch | publisher mismatch |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    by_p = defaultdict(list)
    for r in results:
        by_p[r["provider"]].append(r)
    for p in sorted(by_p):
        rs = by_p[p]
        reach = Counter(r["reach"] for r in rs)
        ok = [r for r in rs if r["reach"] == "ok"]
        dated = [r for r in ok if r["date_check"] in ("match", "provider later", "provider earlier")]
        later = sum(1 for r in dated if r["date_check"] == "provider later")
        titled = [r for r in ok if r["title_check"] in ("match", "mismatch")]
        tmis = sum(1 for r in titled if r["title_check"] == "mismatch")
        pubbed = [r for r in ok if r["publisher_check"]]
        pmis = sum(1 for r in pubbed if r["publisher_check"] == "mismatch")
        lines.append(
            f"| {p} | {len(rs)} | {_pct(reach['dead'], len(rs))} | {_pct(reach['unverifiable'], len(rs))} "
            f"| {len(ok)} | {later}/{len(dated)} "
            f"| {sum(1 for r in ok if r['date_check'] == 'page undated')} "
            f"| {tmis}/{len(titled)} | {pmis}/{len(pubbed) if pubbed else '–'} |"
        )
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--per-provider", type=int, default=40)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--all", action="store_true", help="every row, not a sample")
    ap.add_argument("--providers", help="comma-separated provider names to include")
    ap.add_argument("--from-csv", help="an earlier audit's rows-*.csv in {run}/url-audit/: "
                                       "re-run only the fallbacks, without refetching pages")
    args = ap.parse_args()

    out_dir = os.path.join(args.run_dir, "url-audit")
    if args.from_csv:
        src = os.path.join(out_dir, args.from_csv)
        with open(src, newline="", encoding="utf-8") as f:
            results = list(csv.DictReader(f))
        tag = os.path.splitext(args.from_csv)[0].removeprefix("rows-")
        with open(os.path.join(out_dir, f"summary-{tag}.md"), encoding="utf-8") as f:
            header = f.read().split("\n\n|")[0]
        scope = header.split("; ", 1)[1].rstrip(".") if "; " in header else tag
    else:
        providers = {p.strip() for p in args.providers.split(",")} if args.providers else None
        rows = sample_rows(args.run_dir, None if args.all else args.per_provider, args.seed, providers)
        scope = "all rows" if args.all else f"{args.per_provider} random rows per provider, seed {args.seed}"
        tag = "all" if args.all else f"sample{args.per_provider}"
        print(f"Fetching {len(rows)} URLs…")
        with ThreadPoolExecutor(args.workers) as ex:
            fetched = list(ex.map(lambda r: fetch(r["document_url"]), rows))
        results = [{**row, **compare(row, got)} for row, got in zip(rows, fetched)]

    corroboration = run_corroboration_index(args.run_dir)
    pending = sum(1 for r in results if r["reach"] != "ok")
    print(f"Fallbacks: corroboration and URL dates for {len(results)} rows, "
          f"Wayback lookups for {pending}…")
    # The archive rate-limits hard: one request at a time, with backoff.
    with ThreadPoolExecutor(1) as ex:
        extra = list(ex.map(lambda r: resolve(r, corroboration.get(r["document_url"], set())), results))
    results = [{**r, **e} for r, e in zip(results, extra)]

    os.makedirs(out_dir, exist_ok=True)
    cols = ["provider", "kind", "company", "industry", "location", "document_url", "reach", "status",
            "fetch_error", "final_url", "headline", "page_title", "title_overlap", "title_check",
            "published_date", "published_date_clean", "page_date_raw", "date_diff_days", "date_check",
            "published_by", "page_site", "publisher_check", "corroborated_by", "url_date",
            "url_date_check", "wayback", "wayback_first", "wayback_check", "resolution"]
    with open(os.path.join(out_dir, f"rows-{tag}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(results)
    summary = summarise(results) + "\n" + resolution_summary(results)
    with open(os.path.join(out_dir, f"summary-{tag}.md"), "w", encoding="utf-8") as f:
        f.write(f"# URL audit — {args.run_dir}\n\nFetched {datetime.now(timezone.utc):%Y-%m-%d}; "
                f"{scope}.\n\n{summary}")
    print(summary)
    print(f"Details: {out_dir}/rows-{tag}.csv")


if __name__ == "__main__":
    main()
