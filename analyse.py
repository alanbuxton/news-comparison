#!/usr/bin/env python3
"""
Automated analysis of provider comparison results using the Claude API.

Provider names are randomly anonymised before the AI sees any data.
This prevents the model from adjusting its assessment based on knowing
which provider belongs to the user. The decode key is saved alongside
the analysis so results can be interpreted afterwards.

Usage:
    python analyse.py results/2026-03-02
    python analyse.py results/2026-03-02 --output-dir results/2026-03-02
    python analyse.py results/2026-03-02 --model claude-opus-4-6
    python analyse.py results/2026-03-02 --max-articles 20
"""

import argparse
import csv
import json
import math
import os
import random
import re
import statistics
import string
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import anthropic
from dotenv import load_dotenv
from utils import publisher_domain
import url_checks
import utils

load_dotenv()

DEFAULT_MODEL = "claude-opus-5-5"
# Opus 5.5 always thinks and defaults to "medium" effort. Pinned so a change
# of server default cannot move scores between runs on identical data; "high"
# because a judge that reads every item before scoring varies less run to run.
EFFORT = "high"
DEFAULT_MAX_ARTICLES = 20   # per company/topic per provider
MAX_SUMMARY_CHARS = 200     # truncate summaries to keep prompt manageable
MAX_LABEL_URL_CHARS = 200   # long enough for any article slug
STALE_DAYS = 90             # articles older than this are flagged as stale

# Rubric: five axes summing to 1.0. Tuneable in one place.
RUBRIC_WEIGHTS = {
    "precision":          0.35,
    "coverage":           0.20,
    "metadata_integrity": 0.15,
    "story_quality":      0.15,
    "trust":              0.15,
}
RUBRIC_AXES = list(RUBRIC_WEIGHTS.keys())

# Hard caps on the final score. Encode the user's stated priorities directly:
# false positives, missing dates, missing publishers, and hallucinations cannot
# be outweighed by strength on other axes.
CAP_METADATA_HARD_THRESHOLD = 3   # metadata_integrity ≤ 3
CAP_METADATA_HARD_LIMIT     = 5.0
CAP_METADATA_SOFT_THRESHOLD = 5   # metadata_integrity ≤ 5
CAP_METADATA_SOFT_LIMIT     = 7.0
CAP_TRUST_THRESHOLD        = 4   # trust ≤ 4
CAP_TRUST_LIMIT            = 4.0
CAP_PRECISION_THRESHOLD    = 3   # precision ≤ 3
CAP_PRECISION_LIMIT        = 5.0


# metadata_integrity is computed from the harness's counts, not judged: the
# inputs are all counts, and the judge scored identical counts 6 on one run and
# 5 on the next — 5 engaging the soft cap. Points lost per 100% share:
METADATA_DATE_WEIGHT      = 17   # undated or stale; ~40% of rows holds the axis at 3 (hard cap)
METADATA_PUBLISHER_WEIGHT = 4    # no publisher name; the domain is still shown, so a
                                 # provider that never names one scores 6, clear of the caps
METADATA_PARTIAL_WEIGHT   = 3    # month-level date only; in the window, but imprecise
METADATA_MISDATED_WEIGHT  = 34   # confirmed wrong date: twice an honest blank, because a
                                 # caller trusts a date it is given and acts on it

# A provider date is *confirmed wrong* when independent evidence (the page's own
# date, the archive's earliest capture, a date in the URL; see url_checks.py)
# shows the article existed more than this many days before it. A week absorbs
# time zones, embargoes and pages that carry an update date.
MISDATE_TOLERANCE_DAYS = 7
# Trust ceiling: 10 minus this × the share of a provider's rows confirmed
# misdated, i.e. 1.5 points per 1%. About 4% engages the trust cap (final ≤
# 4.0). Confirmed fabrication is weighed hard on purpose: a caller cannot see
# it, and the share is a floor (bot-walled and undated pages go unchecked).
TRUST_MISDATED_WEIGHT = 150


def metadata_score(total: int, no_date: int, stale: int, partial: int, no_publisher: int,
                   misdated: int = 0) -> float:
    """`stale` must not include misdated rows: those lose METADATA_MISDATED_WEIGHT
    instead, whether the real date is inside the window or not."""
    if not total:
        return 0.0
    lost = (METADATA_DATE_WEIGHT * (no_date + stale)
            + METADATA_PUBLISHER_WEIGHT * no_publisher
            + METADATA_PARTIAL_WEIGHT * partial
            + METADATA_MISDATED_WEIGHT * misdated) / total
    return round(max(0.0, 10 - lost), 1)


def trust_ceiling(misdated: int, total: int) -> float | None:
    """Highest trust score a provider can hold given its confirmed misdated rows,
    or None when it has none."""
    if not misdated or not total:
        return None
    return round(max(0.0, 10 - TRUST_MISDATED_WEIGHT * misdated / total), 1)


def _parse_clean_date(raw: str) -> datetime | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def article_domain(art: dict) -> str:
    """Domain of the article URL. Prefer the column written by main.py; derive it
    for older results files that predate that column."""
    stored = (art.get("publisher_domain") or "").strip()
    return stored or publisher_domain(art.get("document_url", ""))


def classify_publisher(art: dict) -> str:
    """Return "no_publisher" or "published", based only on the publisher name the
    provider actually supplied. The domain is not a substitute: it is derivable
    from any URL, so crediting it would score every provider identically and
    measure nothing. It is shown to the judge alongside, which is why a missing
    publisher weighs less than a missing date."""
    return "published" if (art.get("published_by") or "").strip() else "no_publisher"


_MONTHS = {m: i for i, m in enumerate(
    ("january february march april may june july august september october "
     "november december").split(), 1)}
# A date the provider gave only in part, at the start of its date string —
# "October 2026", "October 2026 (exact date not provided)", "2026-10", "2026".
# Anchored at the start so a date the provider merely mentions ("Not
# specified; the article refers to a June 2024 statement") is not read as the
# publication date.
#
# A full date with trailing commentary ("19 October 2026 (listed as last
# updated)", "September 18, 2026 (effective date)") or a magazine issue range
# ("September 14–21, 2026", "November 23/30, 2026") is also read only to the
# month: the commentary usually says it is not the publication date, so it is
# credited as recent-enough but not as exact metadata.
_PARTIAL_DATE_RE = re.compile(
    r"^\s*(?:(?:\d{1,2}\s+)?(?P<month>[A-Za-z]+)\.?\s+"
    r"(?:\d{1,2}(?:\s*[–/-]\s*\d{1,2})?,?\s+)?(?P<my>\d{4})"
    r"|(?P<iy>\d{4})-(?P<im>\d{2})(?!-\d{2}\b)"
    r"|(?P<y>\d{4}))\b"
)


def partial_date_range(raw: str) -> tuple[datetime, datetime, str] | None:
    """(first instant, last instant, "month" | "year") of a partial date string,
    or None if it does not start with one."""
    m = _PARTIAL_DATE_RE.match(raw or "")
    if not m:
        return None
    if m["my"]:
        month = _MONTHS.get(m["month"].lower())
        year = int(m["my"])
        if not month:
            return None
    elif m["iy"]:
        year, month = int(m["iy"]), int(m["im"])
        if not 1 <= month <= 12:
            return None
    else:
        year = int(m["y"])
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        return start, datetime(year + 1, 1, 1, tzinfo=timezone.utc) - timedelta(seconds=1), "year"
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    nxt = datetime(year + month // 12, month % 12 + 1, 1, tzinfo=timezone.utc)
    return start, nxt - timedelta(seconds=1), "month"


def classify_date(art: dict, reference: datetime) -> str:
    """Return "no_date", "stale", "partial" or "recent" for an article.

    "partial" is a month-level date ("October 2026") that could fall inside the
    window: recent enough to act on, so not a false positive, but imprecise
    metadata. A partial date wholly before the window is "stale" — the provider
    told us it is old. A bare year that straddles the window says nothing
    usable and stays "no_date".
    """
    if art.get("misdated") == "stale":
        # The provider's date is in the window but the article is not.
        return "stale"
    dt = _parse_clean_date(art.get("published_date_clean", ""))
    if dt is None:
        rng = partial_date_range(art.get("published_date", ""))
        if rng is None:
            return "no_date"
        start, end, precision = rng
        cutoff = reference - timedelta(days=STALE_DAYS)
        if end < cutoff:
            return "stale"
        if precision == "month" or start >= cutoff:
            return "partial"
        return "no_date"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    age = reference - dt
    if age > timedelta(days=STALE_DAYS):
        return "stale"
    return "recent"


def _provider_date_start(art: dict) -> datetime | None:
    """The earliest instant the provider's own date allows: the exact date, or
    the start of a month-level one."""
    dt = _parse_clean_date(art.get("published_date_clean", ""))
    if dt is not None:
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    rng = partial_date_range(art.get("published_date", ""))
    return rng[0] if rng and rng[2] == "month" else None


def annotate_misdates(rows: list[dict], checks: dict[str, dict], reference: datetime) -> Counter:
    """Mark each row whose date independent evidence contradicts.

    Sets `misdated` to "stale" (the article predates the window the provider's
    date puts it in: a stale article passed off as recent) or "in_window"
    (wrong date, story still recent), `misdate_evidence` to e.g. "page
    2021-03-14", and `date_checked` where there was evidence to check against.
    Only rows the provider dates as recent or month-level are checked: an
    undated or admitted-stale row is already penalised for that. Returns counts
    by provider for the console.
    """
    counts: Counter = Counter()
    cutoff = reference - timedelta(days=STALE_DAYS)
    for art in rows:
        art["misdated"] = ""
        art["misdate_evidence"] = ""
        art["date_checked"] = False
        if art.get("headline") == "*** ERROR ***":
            continue
        if classify_date(art, reference) not in ("recent", "partial"):
            continue
        claimed = _provider_date_start(art)
        if claimed is None:
            continue
        url = art.get("document_url", "")
        ev = url_checks.date_evidence(url, checks.get(url))
        if ev is None:
            continue
        when, source = ev
        art["date_checked"] = True
        if (claimed - when).days > MISDATE_TOLERANCE_DAYS:
            art["misdated"] = "stale" if when < cutoff else "in_window"
            art["misdate_evidence"] = f"{source} {when:%Y-%m-%d}"
            counts[art.get("provider", "")] += 1
    return counts


def ensure_url_checks(results_dir: str, rows: list[dict], archive: bool = True) -> dict[str, dict]:
    """The run's url-checks.json, fetching whatever it is missing. main.py
    normally writes it right after a run; for an older run the pages are read
    now, so some will have gone."""
    urls = [r.get("document_url", "") for r in rows if r.get("headline") != "*** ERROR ***"]
    return url_checks.check_run(results_dir, urls, archive=archive)


_HEADLINE_STEM_RE = re.compile(r"[^a-z0-9]+")


def _normalise_url(url: str) -> str:
    """Canonical URL key: lowercase host, drop fragment and tracking params."""
    if not url:
        return ""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip().lower()
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_")
    ]
    return urlunsplit((parts.scheme.lower(), host, parts.path.rstrip("/"), urlencode(query), ""))


def _headline_stem(headline: str) -> str:
    """First 60 chars of lowercased, alphanumerics-only headline."""
    return _HEADLINE_STEM_RE.sub("", (headline or "").lower())[:60]


# Market-research-report landing pages / SEO announcements ("X Market to Reach
# USD Y Billion by 2034 at Z% CAGR"). Flagged so the judge gets ground-truth
# counts instead of re-detecting them inconsistently each run.
_MARKET_REPORT_RE = re.compile(
    r"\bCAGR\b"
    r"|\bmarkets?\b[^.]{0,60}?\b(size|share|growth|forecast\w*|outlook|report\w*|"
    r"analysis|trends?|opportunit\w*|to reach|reach(es|ing)?|projected|poised|"
    r"expected|expand\w*|surge\w*|worth|revenue)\b",
    re.I,
)

# Report mills / press-release SEO aggregators: everything they publish under
# an industry query is a market-report announcement, headline pattern or not.
_MARKET_REPORT_SOURCES = {
    "exclusive press",
    "ein presswire",
    "openpr",
    "openpr.com",
    "imarc group",
    "mordor intelligence",
    "express press release distribution",
    "the business research company",
    "researchandmarkets.com",
    "globenewswire market research",
}


def _is_market_report(art: dict) -> bool:
    # Check the publisher name and the domain: providers that return no
    # publisher name would otherwise escape source-based detection entirely.
    if (art.get("published_by") or "").strip().lower() in _MARKET_REPORT_SOURCES:
        return True
    if article_domain(art) in _MARKET_REPORT_SOURCES:
        return True
    return bool(_MARKET_REPORT_RE.search(art.get("headline") or ""))


# Not news under the rubric: social posts, forum threads and videos, wherever
# they are hosted on the platform.
_NOT_NEWS_DOMAINS = {
    "facebook.com", "fb.com", "instagram.com", "linkedin.com", "x.com",
    "twitter.com", "reddit.com", "youtube.com", "youtu.be", "tiktok.com",
    "threads.net", "quora.com", "pinterest.com",
}
# A company's own About pages. Matched as whole path segments: news sites file
# stories under sections like /company/, so "company" alone is not a signal.
_ABOUT_PAGE_SEGMENTS = {
    "about", "about-us", "aboutus", "about_us", "who-we-are", "our-story",
    "our-company", "company-profile",
}
# A newsroom filed under About publishes press releases, which are news:
# /news-and-deals/, /press-room/, /news-center/, /press-releases/ ...
def _is_newsroom_segment(seg: str) -> bool:
    return "news" in seg or seg.startswith("press") or seg == "releases"


# Index pages list stories rather than being one: /tag/regus/, /topics/markets,
# /category/deals. Only when the taxonomy segment ends the path or is followed
# by one term — /category/news/2026/acme-buys-rival is an article.
_INDEX_PAGE_SEGMENTS = {
    "tag", "tags", "topic", "topics", "category", "categories", "keyword",
    "keywords", "section", "sections", "subjects",
}


def _is_index_page(parts) -> bool:
    segments = [seg.lower() for seg in parts.path.split("/") if seg]
    if not segments:
        # A front page. With a query string it may be an article (/?p=123).
        return not parts.query
    return any(seg in _INDEX_PAGE_SEGMENTS and len(segments) - i <= 2
               for i, seg in enumerate(segments))


def _is_not_news(art: dict) -> bool:
    parts = urlsplit(art.get("document_url") or "")
    host = (parts.hostname or "").lower()
    if any(host == d or host.endswith("." + d) for d in _NOT_NEWS_DOMAINS):
        return True
    if _is_index_page(parts):
        return True
    segments = {seg.lower() for seg in parts.path.split("/") if seg}
    return (bool(segments & _ABOUT_PAGE_SEGMENTS)
            and not any(_is_newsroom_segment(seg) for seg in segments))


def _compute_dup_groups(articles: list[dict]) -> list[int]:
    """Assign a 1-based group id per article. Articles in the same group are
    duplicates: same canonical URL, or (failing that) same source+headline-stem.
    Returns a list parallel to ``articles``."""
    url_to_group: dict[str, int] = {}
    pair_to_group: dict[str, int] = {}
    groups: list[int] = []
    next_id = 1
    for art in articles:
        url_key = _normalise_url(art.get("document_url", ""))
        if url_key and url_key in url_to_group:
            groups.append(url_to_group[url_key])
            continue
        # Key on the headline stem alone. Keying on the publisher name (as this
        # used to) makes dup detection depend on whether a provider's API
        # returns one: providers that return nothing get a blank key that
        # collapses unrelated stories together, while those that do escape
        # cross-outlet syndication detection entirely. A matching 60-char stem
        # is the same story regardless of who carried it.
        stem_key = _headline_stem(art.get("headline", ""))
        if stem_key and stem_key in pair_to_group:
            gid = pair_to_group[stem_key]
            groups.append(gid)
            if url_key:
                url_to_group[url_key] = gid
            continue
        gid = next_id
        next_id += 1
        groups.append(gid)
        if url_key:
            url_to_group[url_key] = gid
        if stem_key:
            pair_to_group[stem_key] = gid
    return groups


def _dup_count(groups: list[int]) -> int:
    """Number of duplicate articles (i.e. excess rows beyond one canonical per group)."""
    return len(groups) - len(set(groups))


# --- Spelling variants -----------------------------------------------------
# examples.py deliberately queries some entities under two spellings that differ
# only by an accent or punctuation ("Klöckner Pentaplast" / "Klockner
# Pentaplast"). Without this comparison the judge sees them as two unrelated
# entities and the robustness question — can a provider find the company when
# the caller types the name without the umlaut? — never reaches the report.

_VARIANT_STRIP_RE = re.compile(r"[^a-z0-9]+")

# Below this URL overlap, two spellings of one name are answered inconsistently
# enough to be worth flagging to the judge.
VARIANT_OVERLAP_FLAG = 0.5


def _variant_key(name: str) -> str:
    """Fold a queried name to accents-, case- and punctuation-insensitive form.
    Two queried names sharing a key are spellings of the same entity."""
    folded = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode()
    return _VARIANT_STRIP_RE.sub("", folded.lower())


def _variant_groups(names: list[str]) -> list[list[str]]:
    """Group queried names that differ only by accent, case or punctuation.
    Singletons are dropped — a name with no variant has nothing to compare."""
    by_key: dict[str, list[str]] = defaultdict(list)
    for name in names:
        key = _variant_key(name)
        if key:
            by_key[key].append(name)
    return [sorted(group) for _, group in sorted(by_key.items()) if len(group) > 1]


def variant_consistency(
    data: dict[str, dict[str, list[dict]]]
) -> list[dict]:
    """For each spelling-variant group, per provider: how many articles came
    back for each spelling and how far the returned URL sets overlap.

    ``data`` is the label → item-name → articles mapping the formatters build.
    Returns [] when the run queried no variant pairs, so the whole feature costs
    nothing on a query set that has none.

    Limitation: the pair is discovered from the names present in the CSV, not
    from examples.py — re-analysing an old run must not be reinterpreted through
    today's query list. Error rows still carry their name, so an all-errors
    spelling stays visible; a spelling for which every provider returned zero
    results leaves no rows at all and the pair goes undetected.
    """
    all_names = sorted({name for items in data.values() for name in items})
    groups = _variant_groups(all_names)
    out: list[dict] = []
    for variants in groups:
        per_provider: dict[str, dict] = {}
        for label in sorted(data):
            url_sets = []
            counts = []
            for name in variants:
                real = [
                    a for a in data[label].get(name, [])
                    if a.get("headline") != "*** ERROR ***"
                ]
                counts.append(len(real))
                url_sets.append(
                    {u for u in (_normalise_url(a.get("document_url", "")) for a in real) if u}
                )
            union = set().union(*url_sets)
            shared = set.intersection(*url_sets) if url_sets else set()
            per_provider[label] = {
                "counts": counts,
                "shared": len(shared),
                "union": len(union),
                "overlap": (len(shared) / len(union)) if union else None,
                "answered": [n for n, c in zip(variants, counts) if c],
            }
        out.append({"variants": variants, "providers": per_provider})
    return out


def _variant_verdict(stats: dict, variants: list[str]) -> str:
    """One-phrase read on a provider's handling of one variant pair."""
    answered = stats["answered"]
    if not answered:
        return "no results for either spelling"
    if len(answered) < len(variants):
        return f"answers only \"{answered[0]}\" ⚠"
    overlap = stats["overlap"]
    if overlap is None:
        return "no URLs to compare"
    if overlap >= 0.99:
        return "identical results — spelling-insensitive"
    if overlap < VARIANT_OVERLAP_FLAG:
        return "largely different results for the two spellings ⚠"
    return "partially overlapping results"


def variant_block(groups: list[dict], kind: str) -> str:
    """Render the variant comparison for the prompt. Empty string when the run
    has no variant pairs."""
    if not groups:
        return ""
    lines = [
        f"\n{'=' * 60}",
        "SPELLING-VARIANT CONSISTENCY  (harness-computed — ground truth)",
        "=" * 60,
        f"These {kind.lower()} names were queried under two spellings that differ",
        "only by accent, case or punctuation — they are the same real entity.",
        "A robust provider returns the same articles for both. Overlap is the",
        "share of returned URLs common to both spellings.",
    ]
    for group in groups:
        variants = group["variants"]
        lines.append(f"\n  {' vs '.join(variants)}")
        for label, stats in group["providers"].items():
            counts = " vs ".join(str(c) for c in stats["counts"])
            overlap = (
                f"{100 * stats['overlap']:.0f}%" if stats["overlap"] is not None else "n/a"
            )
            lines.append(
                f"    PROVIDER {label}: {counts} articles  |  "
                f"{stats['shared']}/{stats['union']} URLs shared  |  overlap {overlap}"
                f"  |  {_variant_verdict(stats, variants)}"
            )
    return "\n".join(lines) + "\n"


def variant_table_md(groups: list[dict], label_to_provider: dict) -> str:
    """Markdown table of the same comparison, appended to the saved .md with
    providers decoded. Written by the harness so the finding reaches the report
    whether or not the model chose to cite it."""
    if not groups:
        return ""
    lines = [
        "## Spelling-variant consistency (harness — authoritative)",
        "",
        "Entities queried under two spellings that differ only by accent, case or",
        "punctuation. Overlap is the share of returned URLs common to both.",
    ]
    for group in groups:
        variants = group["variants"]
        lines += [
            "",
            f"**{' vs '.join(variants)}**",
            "",
            "| Provider | " + " | ".join(f"articles for “{v}”" for v in variants)
            + " | shared URLs | overlap | read |",
            "|---|" + "---|" * (len(variants) + 3),
        ]
        for label, stats in group["providers"].items():
            counts = " | ".join(str(c) for c in stats["counts"])
            overlap = (
                f"{100 * stats['overlap']:.0f}%" if stats["overlap"] is not None else "—"
            )
            provider = label_to_provider.get(label, label)
            lines.append(
                f"| {provider} | {counts} | {stats['shared']}/{stats['union']} "
                f"| {overlap} | {_variant_verdict(stats, variants)} |"
            )
    return "\n".join(lines) + "\n"


# --- Provider self-reported relevance --------------------------------------
# Some providers return a relevance score with each result. This section reports
# what they said about their own answers. It NEVER filters on that score, and
# nothing downstream may start doing so: a provider that returns 79 results it
# scored below 0.12 has made a precision error, and silently dropping those rows
# would launder exactly the defect this benchmark exists to detect — the same
# reasoning that keeps perplexity_agent_client.py off the `search_results`
# blocks. The score is evidence, not a filter.

# Empirically derived from a 12-company probe of Tavily (2026-08-19): of 414
# results scoring below 0.1 not one was on-target, the 0.1–0.2 band was 7%
# on-target, and above 0.3 it was ~72%. Scores are not calibrated between
# providers, so this is a reading aid, not a universal constant — the band
# distribution is reported alongside so the threshold is not the whole story.
WEAK_SCORE = 0.2

SCORE_BANDS = [(0.0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 1.01)]


def _score_of(art: dict) -> float | None:
    """Provider-supplied relevance score, or None where it supplied none."""
    raw = art.get("relevance_score")
    if raw is None or raw == "":
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def score_diagnostics(data: dict[str, dict[str, list[dict]]]) -> dict[str, dict]:
    """Per provider: whether it returns a relevance score, how those scores are
    distributed, and — the part a caller cannot see from one query — how many
    items it answered at length while scoring everything it returned as weak.

    ``data`` is the label → item-name → articles mapping the formatters build.
    Providers that supply no score are reported as such rather than omitted:
    shipping no usable score is itself a difference between providers.
    """
    out: dict[str, dict] = {}
    for label in sorted(data):
        scores: list[float] = []
        total = 0
        weak_items: list[tuple[str, int, float]] = []
        for name, arts in data[label].items():
            real = [a for a in arts if a.get("headline") != "*** ERROR ***"]
            total += len(real)
            item_scores = [s for s in (_score_of(a) for a in real) if s is not None]
            scores.extend(item_scores)
            # The provider's own best result for this item. A low best score is
            # the provider saying it found nothing — while still returning rows.
            if item_scores and max(item_scores) < WEAK_SCORE:
                weak_items.append((name, len(real), max(item_scores)))
        bands = [
            sum(1 for s in scores if lo <= s < hi) for lo, hi in SCORE_BANDS
        ]
        out[label] = {
            "total": total,
            "scored": len(scores),
            "median": statistics.median(scores) if scores else None,
            "bands": bands,
            "weak": sum(1 for s in scores if s < WEAK_SCORE),
            "weak_items": sorted(weak_items, key=lambda x: -x[1]),
        }
    return out


def _score_verdict(stats: dict) -> str:
    """One-phrase read on a provider's self-reported scores."""
    if not stats["scored"]:
        return "returns no relevance score — caller cannot triage its results"
    weak_pct = 100 * stats["weak"] / stats["scored"]
    n_weak_items = len(stats["weak_items"])
    if not n_weak_items and weak_pct < 25:
        return "scores its own results as mostly strong"
    parts = [f"{weak_pct:.0f}% of its results scored below {WEAK_SCORE}"]
    if n_weak_items:
        rows = sum(n for _, n, _ in stats["weak_items"])
        parts.append(
            f"{n_weak_items} items answered with {rows} articles it scored "
            f"entirely below {WEAK_SCORE} ⚠"
        )
    return "; ".join(parts)


def _band_str(bands: list[int]) -> str:
    return "  ".join(
        f"{lo:.1f}-{min(hi, 1.0):.1f}: {n}" for (lo, hi), n in zip(SCORE_BANDS, bands)
    )


def score_block(diag: dict[str, dict], kind: str) -> str:
    """Render the self-reported-score diagnostic for the prompt. Empty string
    when no provider in the run returned any score at all."""
    if not any(v["scored"] for v in diag.values()):
        return ""
    lines = [
        f"\n{'=' * 60}",
        "PROVIDER SELF-REPORTED RELEVANCE  (harness-computed — ground truth)",
        "=" * 60,
        "What each provider said about the quality of its own results. These",
        "scores are NOT used to filter anything — every article the provider",
        "returned is shown above regardless of what it scored. A provider that",
        f"answers a {kind.lower()} with articles it itself scored below "
        f"{WEAK_SCORE} is returning results it knew were weak — a precision",
        "failure the article list alone does not reveal.",
        "Scores are not comparable between providers; compare a provider only",
        "against its own results.",
    ]
    for label, stats in diag.items():
        lines.append(f"\n  PROVIDER {label}: {_score_verdict(stats)}")
        if not stats["scored"]:
            continue
        lines.append(
            f"    scored {stats['scored']}/{stats['total']} articles  |  "
            f"median {stats['median']:.3f}  |  bands  {_band_str(stats['bands'])}"
        )
        for name, n, best in stats["weak_items"][:10]:
            lines.append(
                f"    - \"{name}\": returned {n} articles, best score only {best:.3f}"
            )
        if len(stats["weak_items"]) > 10:
            lines.append(f"    … {len(stats['weak_items']) - 10} more such items")
    return "\n".join(lines) + "\n"


def score_table_md(diag: dict[str, dict], label_to_provider: dict) -> str:
    """Markdown table of the same diagnostic, appended to the saved .md with
    providers decoded. Written by the harness so the finding reaches the report
    whether or not the model chose to cite it."""
    if not any(v["scored"] for v in diag.values()):
        return ""
    lines = [
        "## Provider self-reported relevance (harness — authoritative)",
        "",
        f"What each provider said about its own results. Never used to filter "
        f"them. \"Weak items\" are queries the provider answered while scoring "
        f"every article it returned below {WEAK_SCORE}.",
        "",
        "| Provider | scored | median | weak items | read |",
        "|---|---|---|---|---|",
    ]
    for label, stats in diag.items():
        provider = label_to_provider.get(label, label)
        median = f"{stats['median']:.3f}" if stats["median"] is not None else "—"
        lines.append(
            f"| {provider} | {stats['scored']}/{stats['total']} | {median} "
            f"| {len(stats['weak_items'])} | {_score_verdict(stats)} |"
        )
    return "\n".join(lines) + "\n"


# --- Row labels -------------------------------------------------------------
# Precision and coverage are computed by the harness, not scored by the judge.
# A separate pass labels every shown row, one small call per company or topic
# with every provider's rows for it together, and the harness counts.
# Why: the single big judge call scored on overall impression. It skipped
# Perplexity Agent's six Zeta Global rows for "ZETA TECHNICAL SERVICES"
# entirely, and moved coverage two points between runs on identical data
# (2026-10-25). Industries were left judged at first, on the view that wrong
# segment / region is too fuzzy for a row label, until swapping Opus 4.7 for
# Opus 5.5 on the same 2026-10-25 data moved Syracuse's industry precision from
# 7 to 3: one judge quoted its best topic, the other its worst. Rows like
# Cyprus gas for "LABORATORY | Africa" are not borderline. A small per-item
# prompt gets the labeller's full attention, and the numbers are counted rather
# than guessed. The labels are still a model's reading — they are saved per run
# so they can be audited.

# One vocabulary for both query types so the counting, bootstrap and reports
# are shared. For topics, wrong_entity means off-topic (wrong segment, wrong
# sense of the term, wrong region) and name_drop means a passing mention.
# bad_url is a row whose URL does not lead to the story it describes — the
# caller cannot open or verify it, whatever the headline says.
ROW_LABELS = ("on_target", "name_drop", "wrong_entity", "not_news", "bad_url")

# A company or topic answered only with false positives is worse than one left
# unanswered: the caller acts on padding but knows to look elsewhere after
# silence. Each padded item (and each control company answered) cancels this
# many genuinely answered ones in the coverage score.
PADDED_ITEM_PENALTY = 1.0

# A query is *useful* when its shown rows could feed a pipeline unfiltered: at
# least one clean row and at least this share of them clean. Spend is reported
# per useful query, since a buyer pays per call, not per row, and a call whose
# rows are mostly junk is not worth acting on. Reported only, never scored.
USEFUL_CLEAN_SHARE = 2 / 3

# The industries rubric counts up to this many market-report pages per topic as
# useful state-of-market context; only the excess is a false positive. Company
# queries allow none.
INDUSTRY_MKT_REPORT_ALLOWANCE = 2

LABEL_WORKERS = 4
# Each company or topic is labelled this many times, reshuffled, and the
# majority label kept. Two runs of one pass on identical data disagreed on 6%
# of industry rows (2026-11-28), enough to flip a borderline topic's coverage.
LABEL_PASSES = 3

# Per query type: the word for an item, and the word for a wrong_entity row in
# reports and evidence strings.
_KIND_WORDS = {
    "companies": {"item": "company", "items": "companies", "wrong": "wrong-entity"},
    "industries": {"item": "topic", "items": "topics", "wrong": "off-topic"},
}


def load_query_manifest(results_dir: str) -> dict:
    """Read queries.json written by main.py. Returns profiles, control names and
    — unless the manifest was backfilled onto an older run — the full list of
    queried companies. Runs without a manifest get no profiles and no controls."""
    path = os.path.join(results_dir, "queries.json")
    if not os.path.exists(path):
        return {"profiles": {}, "controls": set(), "queried": None}
    with open(path, encoding="utf-8") as f:
        manifest = json.load(f)
    companies = manifest.get("companies", [])
    return {
        "profiles": {c["name"]: c["profile"] for c in companies if c.get("profile")},
        "controls": {c["name"] for c in companies if c.get("control")},
        "queried": None if manifest.get("backfilled") else
                   [c["name"] for c in companies if not c.get("control")],
    }


def split_controls(
    data: dict[str, dict[str, list[dict]]], controls: set[str]
) -> tuple[dict, dict]:
    """Split grouped company data into (real companies, control companies)."""
    real: dict = defaultdict(dict)
    ctrl: dict = defaultdict(dict)
    for label, items in data.items():
        real[label]  # every provider keeps an entry even if it only hit controls
        for name, arts in items.items():
            (ctrl if name in controls else real)[label][name] = arts
    return real, ctrl


def _real_rows(arts: list[dict]) -> list[dict]:
    return [a for a in arts if a.get("headline") != "*** ERROR ***"]


LABEL_SYSTEM_PROMPTS = {
    "companies": """\
You label news search results for whether they are about one queried company.
Be strict and literal: a row is on-target only if the row itself supports it.
Everything in a row — headline, summary, publisher — is the search provider's
claim; judge from what the whole row supports. Output JSON only.""",
    "industries": """\
You label news search results for whether they are about one queried industry
in one queried geography. Be strict and literal: a row is on-target only if the
row itself supports it. Everything in a row — headline, summary, publisher — is
the search provider's claim; judge from what the whole row supports. Output
JSON only.""",
}

_LABEL_BAD_URL = """\
- bad_url: the URL cannot be the article the row describes — a site's front
  page; a section, tag, topic, category, search or listing page; or a page
  whose path is plainly about something else (a clove-oil market report behind
  a packaging headline). Decide this first: a row whose URL does not lead to
  its story is bad_url however relevant the headline and summary are.
"""

_LABEL_OUTPUT = """\
Rows come from several search providers, shuffled; judge each on its own. An
article returned by more than one provider appears once, with each provider's
description under "Also described as"; label the article, not the description
that sells it best.

For each wrong_entity row, also say in a few words what it is really about.

Return only this JSON, with one entry for every row id:
{"rows": [{"id": "r1", "label": "wrong_entity", "about": "__ABOUT_EXAMPLE__"},
          {"id": "r2", "label": "on_target"}]}

ROWS
__ROWS__
"""

LABEL_PROMPTS = {
    "companies": """\
Queried company: __NAME__
Profile: __PROFILE__

Label every row below with exactly one of:
- on_target: substantive news about the queried company, or about a parent,
  subsidiary or brand of it (the profile names some) — it says something
  specific about the company. A story reporting the company's own action — a
  partnership, campaign, sponsorship or initiative it runs — is on_target even
  when most of the text is about the partner or cause, and whether or not the
  company is named in the headline. Parent news counts only when it is about
  the parent group as a whole (its results, financing, leadership, ownership)
  or about the queried company. A parent's dealings with other organisations —
  buying, investing in or partnering with another business, or news about a
  sister company — is not news about the queried company: name_drop if the
  queried company is mentioned, wrong_entity if not.
- name_drop: the right company, but only mentioned in passing — a roundup, a
  list, or a story about something else with nothing specific about it. Being
  the outlet that published or broadcast a story is not by itself a mention.
- wrong_entity: not about the queried company — a different organisation that
  shares part of the name, or content unrelated to the company.
- not_news: not a news article or press release — About, product or catalogue
  pages, directory or registry listings, job ads, social posts, forum threads,
  videos, market-research report pages.
""" + _LABEL_BAD_URL + """
With no profile, label a row on_target or name_drop only if it plausibly
concerns an organisation of exactly the queried name; a company sharing only
part of the name is wrong_entity.
""" + _LABEL_OUTPUT.replace("__ABOUT_EXAMPLE__", "Zeta Global (ad-tech)"),
    "industries": """\
Queried topic: __NAME__
This is "industry | geography". An "(intent: …)" clause lists the sub-segments
the query meant; judge against that sense of the industry term. A blank
geography means any region.

Label every row below with exactly one of:
- on_target: substantive news about this industry in this geography — pricing,
  capacity, demand, M&A, regulation, trade, or a company's moves in this
  segment in this region. A story about one company counts if it is about that
  company's business in this segment and region. A market-research page
  specific to this segment and region also counts (the harness limits how many).
  A supplier's or customer's story counts when it reports on demand or
  conditions in this segment in this region (a cement maker's results driven by
  European construction demand, for "Construction | Europe").
- name_drop: the right industry or region, but only in passing — a global or
  multi-sector wrap, an earnings round-up or a macro story that mentions the
  segment or region with nothing specific about it there.
- wrong_entity: off-topic — a different industry, or a different sense of the
  term (cinema when packaging film was meant); the right industry in a clearly
  different region; or content unrelated to the topic. A company that operates
  in the segment, in a story about something else it does, is wrong_entity.
- not_news: not a news article or press release — About, product or catalogue
  pages, directory or registry listings, job ads, social posts, forum threads,
  videos, generic market-research pages not specific to this segment and region.
""" + _LABEL_BAD_URL + """
Ask whether someone tracking this industry in this geography would want the
row. If they would not, it is not on_target, however close the keywords are.
""" + _LABEL_OUTPUT.replace("__ABOUT_EXAMPLE__", "US court ruling on Meta privacy"),
}


def _label_row_text(row_id: str, art: dict) -> str:
    headline = (art.get("headline") or "").strip()
    source = (art.get("published_by") or "").strip()
    domain = article_domain(art)
    summary = (art.get("summary_text") or "").strip()
    if len(summary) > MAX_SUMMARY_CHARS:
        summary = summary[:MAX_SUMMARY_CHARS] + "…"
    who = " ".join(p for p in (source, f"({domain})" if domain else "") if p)
    line = f"{row_id}. {headline}" + (f" | {who}" if who else "")
    # The full URL, not just the domain, so bad_url can be judged.
    url = (art.get("document_url") or "").strip()
    if url:
        line += f"\n    URL: {url[:MAX_LABEL_URL_CHARS]}"
    return line + (f"\n    {summary}" if summary else "")


def _label_group_text(row_id: str, arts: list[dict]) -> str:
    """One labeller row for an article, with every provider's description of it.
    Showing only one provider's summary would let whichever provider wrote the
    most query-focused summary decide the label for all of them."""
    text = _label_row_text(row_id, arts[0])
    seen = {((arts[0].get("headline") or "").strip(), (arts[0].get("summary_text") or "").strip())}
    for art in arts[1:]:
        headline = (art.get("headline") or "").strip()
        summary = (art.get("summary_text") or "").strip()
        if (headline, summary) in seen:
            continue
        seen.add((headline, summary))
        if len(summary) > MAX_SUMMARY_CHARS:
            summary = summary[:MAX_SUMMARY_CHARS] + "…"
        text += f"\n    Also described as: {headline}" + (f" — {summary}" if summary else "")
    return text


def build_label_request(
    name: str, profile: str, data: dict[str, dict[str, list[dict]]], max_articles: int,
    kind: str = "companies", seed: str | None = None,
) -> tuple[str, dict[str, list[tuple[str, int]]]]:
    """Prompt for one company or topic plus the map row-id → [(provider label,
    1-based row index among that provider's shown rows), …].

    Rows with the same normalised URL are one article and are shown once, with
    each provider's description, so one label applies to every provider that
    returned it: the same article cannot be on-target for one provider and a
    name-drop for another. Articles are shuffled under opaque ids, seeded by
    `seed` (default: the name) so a re-run labels the same prompt."""
    groups: dict[str, list[tuple[str, int, dict]]] = {}
    for label in sorted(data):
        for i, art in enumerate(_real_rows(data[label].get(name, []))[:max_articles], 1):
            key = _normalise_url(art.get("document_url") or "") or f"{label}#{i}"
            groups.setdefault(key, []).append((label, i, art))
    articles = list(groups.values())
    random.Random(seed if seed is not None else name).shuffle(articles)
    id_map: dict[str, list[tuple[str, int]]] = {}
    texts = []
    for n, members in enumerate(articles, 1):
        row_id = f"r{n}"
        id_map[row_id] = [(label, i) for label, i, _ in members]
        texts.append(_label_group_text(row_id, [art for _, _, art in members]))
    prompt = (
        LABEL_PROMPTS[kind].replace("__NAME__", name)
        .replace("__PROFILE__", profile or "none supplied — judge from the name alone")
        .replace("__ROWS__", "\n".join(texts))
    )
    return prompt, id_map


def parse_label_response(text: str, id_map: dict) -> dict[str, dict]:
    """Return row-id → {"label", "about"} for valid entries; others are dropped."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return {}
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return {}
    out: dict[str, dict] = {}
    for entry in data.get("rows", []) if isinstance(data, dict) else []:
        if not isinstance(entry, dict):
            continue
        row_id, label = entry.get("id"), entry.get("label")
        if row_id in id_map and label in ROW_LABELS:
            out[row_id] = {"label": label, "about": entry.get("about") or ""}
    return out


def _response_text(response, what: str) -> str:
    """Text of a response, refusing to pass on output cut off at max_tokens.

    Opus 5.5 always thinks and its thinking counts against max_tokens, so a
    budget sized for the visible answer alone truncates it silently.
    """
    if response.stop_reason == "max_tokens":
        raise RuntimeError(
            f"{what}: hit max_tokens after {response.usage.output_tokens} output tokens — truncated; raise the limit"
        )
    return next(b for b in response.content if b.type == "text").text


def _label_one_item(
    client, model: str, system: str, prompt: str, id_map: dict
) -> dict[str, dict]:
    labels: dict[str, dict] = {}
    # One retry if the labeller drops rows; whatever is still missing is
    # reported as unlabelled rather than guessed.
    for _ in range(2):
        for attempt in range(4):
            try:
                response = client.messages.create(
                    model=model,
                    max_tokens=16000,
                    system=system,
                    output_config={"effort": EFFORT},
                    messages=[{"role": "user", "content": prompt}],
                )
                break
            except anthropic.RateLimitError:
                if attempt == 3:
                    raise
                time.sleep(30 * (attempt + 1))
        text = _response_text(response, "row labeller")
        labels.update(parse_label_response(text, id_map))
        if len(labels) == len(id_map):
            break
    return labels


def majority_label(votes: list[dict]) -> dict:
    """Combine one item's labels from several passes into one entry.

    A label held by a strict majority wins. Otherwise the passes disagree and
    the row is not counted clean — false positives matter more than false
    negatives — so the commonest non-on_target label is used, earliest pass
    first on a tie. `votes` is kept on the entry so disagreement is visible."""
    names = [v["label"] for v in votes]
    counts = Counter(names)
    top, n = counts.most_common(1)[0]
    if n * 2 <= len(names):
        rest = [x for x in names if x != "on_target"]
        rest_counts = Counter(rest)
        best = max(rest_counts.values())
        top = next(x for x in rest if rest_counts[x] == best)
    about = next((v.get("about") for v in votes if v["label"] == top and v.get("about")), "")
    return {"label": top, "about": about, "votes": names}


def label_rows(
    client, model: str, data: dict[str, dict[str, list[dict]]],
    profiles: dict[str, str], max_articles: int, kind: str = "companies",
    passes: int | None = None,
) -> dict[str, dict[str, list[dict | None]]]:
    """Label every shown row of every company or topic, `passes` times with a
    different shuffle each time, and keep the majority. Returns label → item →
    one entry per shown row ({"label", "about", "votes"}, or None if no pass
    labelled it)."""
    from concurrent.futures import ThreadPoolExecutor

    passes = passes or LABEL_PASSES
    names = sorted({name for items in data.values() for name in items})
    requests = {
        (name, p): build_label_request(
            name, profiles.get(name, ""), data, max_articles, kind,
            seed=name if p == 0 else f"{name}#{p}",
        )
        for name in names
        for p in range(passes)
    }
    requests = {k: r for k, r in requests.items() if r[1]}

    def work(key):
        prompt, id_map = requests[key]
        return key, _label_one_item(client, model, LABEL_SYSTEM_PROMPTS[kind], prompt, id_map)

    votes: dict[tuple[str, str, int], list[dict]] = defaultdict(list)
    out: dict[str, dict[str, list]] = defaultdict(dict)
    for label, items in data.items():
        for name, arts in items.items():
            out[label][name] = [None] * len(_real_rows(arts)[:max_articles])
    with ThreadPoolExecutor(max_workers=LABEL_WORKERS) as pool:
        for done, ((name, p), labels) in enumerate(pool.map(work, requests), 1):
            id_map = requests[(name, p)][1]
            for row_id, entry in labels.items():
                for label, i in id_map[row_id]:
                    votes[(label, name, i)].append(entry)
            missing = len(id_map) - len(labels)
            print(f"  [{done}/{len(requests)}] {name} (pass {p + 1}/{passes}): "
                  f"{len(labels)} articles labelled"
                  + (f", {missing} unlabelled ⚠" if missing else ""))
    for (label, name, i), entries in votes.items():
        out[label][name][i - 1] = majority_label(entries)
    split = sum(1 for e in votes.values() if len({v["label"] for v in e}) > 1)
    print(f"  passes disagreed on {split}/{len(votes)} rows")
    return out


def _rank(art: dict) -> int | None:
    """The provider's own position for a row (utils.rank_in_order), or None."""
    try:
        return int(art.get("rank") or "")
    except (TypeError, ValueError):
        return None


def row_metrics(
    data: dict[str, dict[str, list[dict]]],
    controls: dict[str, dict[str, list[dict]]],
    row_labels: dict[str, dict[str, list[dict | None]]],
    reference_date: datetime,
    max_articles: int,
    queried: list[str] | None = None,
    mkt_allowance: int = 0,
    top_k: int | None = None,
) -> dict[str, dict]:
    """Per provider: precision and coverage computed from the row labels.

    With `top_k`, only rows the provider itself ranked in its first `top_k`
    count (its `rank` column), as if the call had asked for that many: how the
    analysis measures result count without another call. Rows with no rank
    (runs before 2026-12-09) are always kept.

    A row is *clean* if labelled on_target and not otherwise disqualified by a
    harness flag (duplicate, stale, undated, market report, not-news) — the same
    things the rubric counts as false positives. The first `mkt_allowance`
    market-report rows of each item are exempt from the market-report flag.
    Precision = 10 × clean share of labelled shown rows, with every
    control-company row counted as a false positive. An item is *answered* if it
    has a clean row and *padded* if the provider returned rows but none clean.
    Coverage = 10 × (answered − PADDED_ITEM_PENALTY × (padded + controls
    answered)) / items, floored at 0.
    """
    names = set(queried or ()) | {n for items in data.values() for n in items}
    universe = len(names)
    out: dict[str, dict] = {}
    for label in sorted(set(data) | set(controls)):
        counts = dict.fromkeys(ROW_LABELS, 0)
        counts.update(clean=0, flagged=0, unlabelled=0, split=0)
        answered: list[str] = []
        padded: list[dict] = []
        # Per-item tallies, kept so bootstrap_row_metrics can resample items
        # without re-deriving anything.
        per_item = {n: {"clean": 0, "labelled": 0} for n in sorted(names)}
        for name, arts in sorted(data.get(label, {}).items()):
            real = _real_rows(arts)
            if not real:
                continue
            shown = real[:max_articles]
            groups = _compute_dup_groups(real)[: len(shown)]
            first_seen: set[int] = set()
            mkt_seen = 0
            labels = row_labels.get(label, {}).get(name) or [None] * len(shown)
            clean_here = 0
            labelled_here = 0
            kept_rows = 0
            wrong_about: list[str] = []
            for art, gid, entry in zip(shown, groups, labels):
                if top_k is not None and (_rank(art) or 0) > top_k:
                    continue
                kept_rows += 1
                is_dup = gid in first_seen
                first_seen.add(gid)
                is_mkt = _is_market_report(art)
                if is_mkt:
                    mkt_seen += 1
                flagged = (
                    is_dup
                    or classify_date(art, reference_date) not in ("recent", "partial")
                    or (is_mkt and mkt_seen > mkt_allowance)
                    or _is_not_news(art)
                )
                if entry is None:
                    counts["unlabelled"] += 1
                    continue
                labelled_here += 1
                counts[entry["label"]] += 1
                if len(set(entry.get("votes") or ())) > 1:
                    counts["split"] += 1
                if entry["label"] == "wrong_entity" and entry.get("about"):
                    wrong_about.append(entry["about"])
                if entry["label"] == "on_target":
                    if flagged:
                        counts["flagged"] += 1
                    else:
                        clean_here += 1
            counts["clean"] += clean_here
            per_item[name] = {"clean": clean_here, "labelled": labelled_here}
            if clean_here:
                answered.append(name)
            elif labelled_here:
                padded.append({
                    "item": name,
                    "rows": kept_rows,
                    "about": sorted(set(wrong_about))[:4],
                })
        control_hits = []
        for name, arts in sorted(controls.get(label, {}).items()):
            real = _real_rows(arts)
            if top_k is not None:
                real = [a for a in real if (_rank(a) or 0) <= top_k]
            if real:
                control_hits.append({
                    "item": name,
                    "rows": len(real[:max_articles]),
                    "headlines": [a.get("headline", "") for a in real[:3]],
                })
        control_rows = sum(c["rows"] for c in control_hits)
        # Metadata over every returned row, shown or not — the same rows the
        # judge's provider header counts.
        all_real = [a for arts in data.get(label, {}).values() for a in _real_rows(arts)]
        no_date, stale, partial = _date_counts(all_real, reference_date)
        no_publisher = _no_publisher_count(all_real)
        misdated_rows = [a for a in all_real if a.get("misdated")]
        misdated_stale = sum(1 for a in misdated_rows if a["misdated"] == "stale")
        meta = {
            # Misdated-stale rows classify as stale; they are charged at the
            # misdated weight instead, not both.
            "metadata": metadata_score(len(all_real), no_date, stale - misdated_stale, partial,
                                       no_publisher, len(misdated_rows)),
            "meta_rows": len(all_real), "no_date": no_date, "stale": stale - misdated_stale,
            "partial_date": partial, "no_publisher": no_publisher,
            "misdated": len(misdated_rows), "misdated_stale": misdated_stale,
            "date_checked": sum(1 for a in all_real if a.get("date_checked")),
            "trust_ceiling": trust_ceiling(len(misdated_rows), len(all_real)),
            "misdated_examples": [
                {"item": a.get("company") or f"{a.get('industry', '')} | {a.get('location', '')}",
                 "headline": a.get("headline", ""), "provider_date": a.get("published_date", ""),
                 "evidence": a["misdate_evidence"], "url": a.get("document_url", ""),
                 "stale": a["misdated"] == "stale"}
                for a in misdated_rows
            ],
        }
        labelled = sum(counts[k] for k in ROW_LABELS) + control_rows
        precision = round(10 * counts["clean"] / labelled, 1) if labelled else 0.0
        net = len(answered) - PADDED_ITEM_PENALTY * (len(padded) + len(control_hits))
        coverage = round(max(0.0, 10 * net / universe), 1) if universe else 0.0
        out[label] = {
            "precision": precision,
            "coverage": coverage,
            "universe": universe,
            "answered": len(answered),
            "padded": padded,
            "control_hits": control_hits,
            "control_rows": control_rows,
            "labelled_rows": labelled,
            "per_item": per_item,
            "useful": useful_count(per_item),
            **meta,
            **counts,
        }
    return out


def useful_count(per_item: dict[str, dict]) -> int:
    """Items whose shown rows meet USEFUL_CLEAN_SHARE (see there)."""
    return sum(1 for it in per_item.values()
               if it["clean"] and it["clean"] >= USEFUL_CLEAN_SHARE * it["labelled"] - 1e-9)


def apply_row_metrics(
    scorecard: dict, metrics: dict[str, dict], kind: str = "companies"
) -> dict:
    """Replace the judge's precision, coverage and metadata_integrity with the
    harness's, keeping the judge's numbers as `judge_score`, then recompute and
    re-rank."""
    words = _KIND_WORDS[kind]
    for prov in scorecard["providers"]:
        m = metrics.get(prov["label"])
        if not m:
            continue
        axes = prov["axes"]
        controls_p = (f", {m['control_rows']} rows for made-up control companies"
                      if kind == "companies" else "")
        controls_c = (f"; {len(m['control_hits'])} made-up control companies answered"
                      if kind == "companies" else "")
        axes["precision"]["judge_score"] = axes["precision"]["score"]
        axes["precision"]["score"] = m["precision"]
        axes["precision"]["evidence"].insert(0, (
            f"harness: {m['clean']}/{m['labelled_rows']} shown rows clean; "
            f"{m['wrong_entity']} {words['wrong']}, {m['name_drop']} name-drop, "
            f"{m['not_news']} not-news, {m['bad_url']} bad URL, "
            f"{m['flagged']} on-target but flagged"
            f"{controls_p}"
        ))
        axes["coverage"]["judge_score"] = axes["coverage"]["score"]
        axes["coverage"]["score"] = m["coverage"]
        axes["coverage"]["evidence"].insert(0, (
            f"harness: {m['answered']}/{m['universe']} {words['items']} with a clean row; "
            f"{len(m['padded'])} answered only with false positives{controls_c}"
        ))
        if "metadata" in m:
            meta_axis = axes["metadata_integrity"]
            meta_axis["judge_score"] = meta_axis["score"]
            meta_axis["score"] = m["metadata"]
            n = m["meta_rows"] or 1
            meta_axis["evidence"].insert(0, (
                f"harness: of {m['meta_rows']} rows, {m['no_date']} no-date "
                f"({100 * m['no_date'] / n:.0f}%), {m['stale']} stale, "
                f"{m['partial_date']} partial-date, {m['no_publisher']} no-publisher "
                f"({100 * m['no_publisher'] / n:.0f}%)"
                + (f", {m['misdated']} confirmed misdated" if m.get("misdated") else "")
            ))
        if m.get("trust_ceiling") is not None:
            trust = axes["trust"]
            trust["judge_score"] = trust["score"]
            trust["score"] = min(trust["score"], m["trust_ceiling"])
            trust["evidence"].insert(0, (
                f"harness: {m['misdated']} of {m['meta_rows']} rows "
                f"({100 * m['misdated'] / (m['meta_rows'] or 1):.1f}%) carry a date that the "
                f"page, the archive or the URL contradicts ({m['misdated_stale']} of them "
                f"stale articles dated as recent); trust capped at {m['trust_ceiling']}"
            ))
        _recompute_provider(prov)
    _rank_providers(scorecard)
    return scorecard


# Resampling the queried items shows how much of a gap between providers is
# just which ~40 companies (or ~20 topics) happened to be in examples.py.
# Paired: every provider is scored on the same resample, as they were all asked
# the same items.
BOOTSTRAP_RESAMPLES = 2000
# A provider is "clearly ahead" of the next only if it stays ahead in at least
# this share of resamples.
SEPARATION_THRESHOLD = 0.9


def _percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def bootstrap_row_metrics(
    metrics: dict[str, dict], scorecard: dict,
    resamples: int = BOOTSTRAP_RESAMPLES, seed: int = 0,
) -> dict[str, dict]:
    """Resample the real items with replacement and recount precision,
    coverage, final score and rank for every provider each time.

    Only item sampling is measured. The judge-scored axes are held at their
    values, control-company hits are held fixed, and labelling noise is not
    covered, so the true uncertainty is wider than this. Run after
    apply_row_metrics, so the scorecard holds the counted scores.
    """
    labels = [p["label"] for p in scorecard["providers"] if p["label"] in metrics]
    if not labels:
        return {}
    names = sorted(next(iter(metrics.values()))["per_item"])
    if not names:
        return {}
    axes = {p["label"]: p["axes"] for p in scorecard["providers"]}
    rng = random.Random(seed)
    draws: dict[str, dict[str, list]] = {
        lb: {"precision": [], "coverage": [], "final": [], "rank": []} for lb in labels
    }
    ahead = {lb: 0 for lb in labels}  # resamples where lb beats the next-ranked
    for _ in range(resamples):
        sample = [rng.choice(names) for _ in names]
        finals = {}
        for lb in labels:
            m = metrics[lb]
            items = [m["per_item"][n] for n in sample]
            clean = sum(i["clean"] for i in items)
            labelled = sum(i["labelled"] for i in items) + m["control_rows"]
            answered = sum(1 for i in items if i["clean"])
            padded = sum(1 for i in items if i["labelled"] and not i["clean"])
            prec = 10 * clean / labelled if labelled else 0.0
            net = answered - PADDED_ITEM_PENALTY * (padded + len(m["control_hits"]))
            cov = max(0.0, 10 * net / len(sample))
            scores = {a: {"score": axes[lb][a]["score"]} for a in RUBRIC_AXES}
            scores["precision"]["score"] = prec
            scores["coverage"]["score"] = cov
            weighted = sum(RUBRIC_WEIGHTS[a] * scores[a]["score"] for a in RUBRIC_AXES)
            final, _ = _apply_caps(scores, weighted)
            finals[lb] = (final, prec, scores["metadata_integrity"]["score"])
            draws[lb]["precision"].append(prec)
            draws[lb]["coverage"].append(cov)
            draws[lb]["final"].append(final)
        order = sorted(labels, key=lambda lb: tuple(-x for x in finals[lb]))
        for rank, lb in enumerate(order, 1):
            draws[lb]["rank"].append(rank)
        for hi, lo in zip(labels, labels[1:]):
            if finals[hi] > finals[lo]:
                ahead[hi] += 1
    out = {}
    for pos, lb in enumerate(labels, 1):
        d = draws[lb]
        out[lb] = {
            "rank": pos,
            **{f"{k}_range": [round(_percentile(d[k], 0.025), 1),
                              round(_percentile(d[k], 0.975), 1)]
               for k in ("precision", "coverage", "final")},
            "held_rank": round(d["rank"].count(pos) / resamples, 2),
            # None for the last-ranked provider: there is no one below it.
            "ahead_of_next": round(ahead[lb] / resamples, 2) if pos < len(labels) else None,
        }
    return out


def bootstrap_md(
    boot: dict[str, dict], scorecard: dict, label_to_provider: dict,
    kind: str = "companies",
) -> str:
    """Markdown table of the resampled ranges and how stable each rank is."""
    if not boot:
        return ""
    final = {p["label"]: p["final"] for p in scorecard["providers"]}
    lines = [
        "## How sure is the ranking? (harness)",
        "",
        f"The queried {_KIND_WORDS[kind]['items']} were resampled {BOOTSTRAP_RESAMPLES} times and",
        "precision, coverage, final score and rank recounted each time. Ranges are",
        "95%. This covers only which items were queried — the judge's axes and",
        "the row labels are held fixed — so the real uncertainty is wider.",
        f"Providers ahead of the next in under {SEPARATION_THRESHOLD:.0%} of",
        "resamples are not clearly separated from it.",
        "",
        "| Rank | Provider | final | precision | coverage | held rank | ahead of next |",
        "|---|---|---|---|---|---|---|",
    ]
    for lb, b in sorted(boot.items(), key=lambda kv: kv[1]["rank"]):
        nxt = b["ahead_of_next"]
        nxt_s = "—" if nxt is None else (
            f"{nxt:.0%}" + ("" if nxt >= SEPARATION_THRESHOLD else " (not separated)"))
        rng = lambda k: f"{b[k + '_range'][0]}–{b[k + '_range'][1]}"
        lines.append(
            f"| {b['rank']} | {label_to_provider.get(lb, lb)} "
            f"| {final.get(lb)} ({rng('final')}) | {rng('precision')} "
            f"| {rng('coverage')} | {b['held_rank']:.0%} | {nxt_s} |"
        )
    return "\n".join(lines) + "\n"


def row_metrics_md(
    metrics: dict[str, dict], scorecard: dict, label_to_provider: dict,
    controls: set[str] = frozenset(), kind: str = "companies",
) -> str:
    """Markdown report of the harness-computed precision and coverage."""
    if not metrics:
        return ""
    words = _KIND_WORDS[kind]
    item = words["item"]
    judge = {
        p["label"]: (p["axes"]["precision"].get("judge_score"),
                     p["axes"]["coverage"].get("judge_score"))
        for p in scorecard.get("providers", [])
    }
    flagged = "duplicate, stale, undated, market report or not-news"
    if kind == "industries":
        flagged = ("duplicate, stale, undated or not-news, or as a market report "
                   f"beyond the first {INDUSTRY_MKT_REPORT_ALLOWANCE} for its topic")
    title = "Row labels and controls" if kind == "companies" else "Row labels"
    padding = ("padded companies and answered control companies each cancel"
               if kind == "companies" else "each padded topic cancels")
    lines = [
        f"## {title} (harness — authoritative)",
        "",
        f"Every shown row was labelled in separate per-{item} passes "
        f"({LABEL_PASSES}, majority kept; *split votes* counts rows the passes "
        "disagreed on, which are never counted clean without a majority); precision",
        "and coverage are counted from those labels and replace the judge's",
        f"scores (shown in brackets). A row is clean if on-target and not flagged as {flagged}.",
        f"*Padded* {words['items']} were answered only with false positives; {padding} "
        f"{PADDED_ITEM_PENALTY:g} answered {item} in coverage.",
        "",
    ]
    ctrl_head, ctrl_sep = (" controls hit |", "---|") if kind == "companies" else ("", "")
    lines += [
        f"| Provider | precision | coverage | clean rows | {words['wrong']} | name-drop "
        f"| not-news | bad URL | flagged | answered | padded |{ctrl_head} unlabelled "
        f"| split votes |",
        f"|---|---|---|---|---|---|---|---|---|---|---|{ctrl_sep}---|---|",
    ]
    order = sorted(metrics, key=lambda lb: label_to_provider.get(lb, lb))
    for label in order:
        m = metrics[label]
        jp, jc = judge.get(label, (None, None))
        ctrl = f" {len(m['control_hits'])} |" if kind == "companies" else ""
        lines.append(
            f"| {label_to_provider.get(label, label)} "
            f"| {m['precision']} ({jp}) | {m['coverage']} ({jc}) "
            f"| {m['clean']}/{m['labelled_rows']} | {m['wrong_entity']} | {m['name_drop']} "
            f"| {m['not_news']} | {m['bad_url']} | {m['flagged']} | {m['answered']}/{m['universe']} "
            f"| {len(m['padded'])} |{ctrl} "
            f"{m['unlabelled']}{' ⚠' if m['unlabelled'] else ''} "
            f"| {m.get('split', 0)} |"
        )
    if all("metadata" in metrics[lb] for lb in order):
        judge_meta = {
            p["label"]: p["axes"]["metadata_integrity"].get("judge_score")
            for p in scorecard.get("providers", [])
        }
        lines += [
            "",
            "metadata_integrity is computed from every returned row: 10 minus "
            f"{METADATA_DATE_WEIGHT} × the undated-or-stale share, "
            f"{METADATA_PUBLISHER_WEIGHT} × the no-publisher share and "
            f"{METADATA_PARTIAL_WEIGHT} × the partial-date share (a month-level "
            f"date inside the window) and {METADATA_MISDATED_WEIGHT} × the misdated "
            "share. The judge's score is in brackets.",
            "",
            "*Misdated* rows carry a date that independent evidence contradicts: the "
            "page's own date, the Internet Archive's first capture or a date in the URL "
            f"shows the article existed more than {MISDATE_TOLERANCE_DAYS} days earlier. "
            "*Checked* counts the rows that had such evidence; the rest are unknown and "
            "cost nothing. A misdated row whose real date is outside the window is "
            "stale for precision, and every misdated row caps trust at 10 − "
            f"{TRUST_MISDATED_WEIGHT / 100:g} × its percentage of rows.",
            "",
            "| Provider | metadata_integrity | rows | no-date | stale | partial-date "
            "| no-publisher | misdated (of which stale) | checked | trust ceiling |",
            "|---|---|---|---|---|---|---|---|---|---|",
        ]
        for label in order:
            m = metrics[label]
            ceiling = m.get("trust_ceiling")
            lines.append(
                f"| {label_to_provider.get(label, label)} | {m['metadata']} "
                f"({judge_meta.get(label)}) | {m['meta_rows']} | {m['no_date']} | {m['stale']} "
                f"| {m['partial_date']} | {m['no_publisher']} "
                f"| {m.get('misdated', 0)} ({m.get('misdated_stale', 0)}) "
                f"| {m.get('date_checked', 0)} | {'–' if ceiling is None else ceiling} |"
            )
        for label in order:
            ex = metrics[label].get("misdated_examples") or []
            if not ex:
                continue
            lines += ["", f"**{label_to_provider.get(label, label)}: confirmed misdated rows**", ""]
            for e in ex:
                lines.append(
                    f"- {e['item']}: \"{e['headline'][:90]}\" dated {e['provider_date'][:25]}, "
                    f"but {e['evidence']}{' (stale)' if e['stale'] else ''} — {e['url'][:120]}"
                )
    for label in order:
        m = metrics[label]
        if not (m["padded"] or m["control_hits"]):
            continue
        lines += ["", f"**{label_to_provider.get(label, label)}**", ""]
        for p in m["padded"]:
            about = f" — {'; '.join(p['about'])}" if p["about"] else ""
            lines.append(f"- {p['item']}: {p['rows']} rows, none clean{about}")
        for c in m["control_hits"]:
            heads = "; ".join(h[:70] for h in c["headlines"])
            lines.append(f"- CONTROL {c['item']} (made-up): {c['rows']} rows — {heads}")
    # Control names are invented per run, so one can collide with a real firm.
    # A provider that answers every control is padding indiscriminately and says
    # nothing about any one name; two selective providers answering the same
    # one suggests it is real. Still counted, but flagged for a human to check.
    all_controls = set(controls) or {c["item"] for m in metrics.values() for c in m["control_hits"]}
    hit_by: dict[str, int] = defaultdict(int)
    for m in metrics.values():
        hits = {c["item"] for c in m["control_hits"]}
        if hits and hits != all_controls:
            for name in hits:
                hit_by[name] += 1
    suspect = sorted(n for n, k in hit_by.items() if k >= 2)
    if suspect:
        lines += ["", "⚠ Answered by two or more providers that left other "
                  "controls unanswered — check the headlines in case this made-up "
                  "name belongs to a real company: " + ", ".join(suspect)]
    return "\n".join(lines) + "\n"


def load_usage(results_dir: str) -> dict[str, dict[str, dict]]:
    """Per provider label and query kind ("companies" / "industries"): calls,
    failures and spend, from the run's usage.jsonl (written by utils.record_call
    since 2026-12-08; earlier runs have none and get an empty dict).

    Spend is reported, never scored: the judge does not see it and it moves no
    axis. `unpriced` counts successful calls with no cost, so a total resting on
    partial data is visible as such.
    """
    path = os.path.join(results_dir, "usage.jsonl")
    if not os.path.exists(path):
        return {}
    out: dict[str, dict[str, dict]] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            e = json.loads(line)
            kind = "companies" if e.get("query_context", "").startswith("company=") else "industries"
            st = out.setdefault(e["provider"], {}).setdefault(kind, {
                "calls": 0, "failed": 0, "cost_usd": 0.0, "unpriced": 0,
                "tiers": [], "sources": [], "client": e.get("client"),
                # Results per successful call, for repricing at a smaller
                # result count (cost_at_k). None where the log has no count.
                "n_results": [],
            })
            st["calls"] += 1
            if not e.get("ok"):
                st["failed"] += 1
                continue
            st["n_results"].append(e.get("n_results"))
            if e.get("cost_usd") is None:
                st["unpriced"] += 1
            else:
                st["cost_usd"] += e["cost_usd"]
                src = "reported by API" if e.get("cost_source") == "response" else e.get("cost_source")
                if src and src not in st["sources"]:
                    st["sources"].append(src)
            tier = e.get("tier")
            if tier is not None and tier not in st["tiers"]:
                st["tiers"].append(tier)
    for kinds in out.values():
        for st in kinds.values():
            st["cost_usd"] = round(st["cost_usd"], 4)
    return out


def _usd(x: float | None) -> str:
    if x is None:
        return "–"
    return f"${x:,.2f}" if x >= 1 else f"${x:.4f}"


def spend_md(
    usage: dict[str, dict[str, dict]], metrics: dict[str, dict],
    label_to_provider: dict, kind: str = "companies",
) -> str:
    """Markdown table of each provider's spend for this query kind, with cost
    per query and per useful query (useful counts from row_metrics). Reported
    beside the scores, never part of them."""
    provider_to_label = {v: k for k, v in label_to_provider.items()}
    rows = {p: kinds[kind] for p, kinds in usage.items() if kind in kinds}
    if not rows:
        return ""
    words = _KIND_WORDS[kind]
    lines = [
        "## Spend (harness — reported, not scored)",
        "",
        f"From the run's `usage.jsonl`: every API call made for the {words['items']}"
        + (", including control companies" if kind == "companies" else "")
        + ", and failed calls. Cost is the provider's own "
        "figure where its API reports one, otherwise the list price in `utils.py` "
        "on the date shown. A *useful* query is one whose shown rows could feed a "
        f"pipeline unfiltered: at least one clean row and at least {USEFUL_CLEAN_SHARE:.0%} "
        "of them clean. *Per useful query* divides all spend, including calls that "
        "returned nothing, junk or answers for made-up companies, by those, so it is "
        "the price of a result worth acting on. Spend does not enter any score.",
        "",
        f"| Provider | tier | calls | failed | spend | per query | useful {words['items']} "
        "| per useful query | cost source |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for provider in sorted(rows):
        st = rows[provider]
        priced = st["calls"] - st["failed"] - st["unpriced"]
        known = st["cost_usd"] if priced else None
        partial = " ⚠ partial" if priced and st["unpriced"] else ""
        useful = metrics.get(provider_to_label.get(provider, provider), {}).get("useful")
        per_query = known / st["calls"] if known is not None and st["calls"] else None
        per_useful = known / useful if known is not None and useful else None
        source = "; ".join(st["sources"]) or "no price set"
        lines.append(
            f"| {provider} | {', '.join(st['tiers']) or '–'} | {st['calls']} | {st['failed']} "
            f"| {_usd(known)}{partial} | {_usd(per_query)} | {'–' if useful is None else useful} "
            f"| {_usd(per_useful)} | {source} |"
        )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Result count: what each provider's top 5 / 10 / 20 is worth and costs
# ---------------------------------------------------------------------------

# A caller chooses how many results to ask for, and for a ranked engine the
# tail is where the junk is. Scoring every provider only at the count the
# harness happened to request penalises the engines that return 20 on both
# quality and (for Exa) price. Since 2026-12-09 every row carries the
# provider's own rank, so one call is scored at each of these counts.
TOP_K = (5, 10, 20)


def has_ranks(groups: dict[str, dict[str, list[dict]]]) -> bool:
    return any(_rank(a) is not None
               for items in groups.values() for arts in items.values() for a in arts)


def cost_at_k(st: dict, k: int) -> float | None:
    """What the calls in usage stats `st` would have cost asking for `k`
    results. Unchanged for per-request pricing; for a provider in
    utils.RESULT_COUNT_PRICING, the extra-result charge above `k` is taken
    off each call. None if unpriced, or if the result counts are not logged."""
    if not st or st["calls"] - st["failed"] - st["unpriced"] <= 0:
        return None
    rule = utils.RESULT_COUNT_PRICING.get(st.get("client"))
    if rule is None:
        return st["cost_usd"]
    included, per_extra = rule
    counts = st.get("n_results") or []
    if any(n is None for n in counts):
        return None
    saving = sum(per_extra * (max(0, n - included) - max(0, min(n, k) - included))
                 for n in counts)
    return max(0.0, st["cost_usd"] - saving)


def top_k_table(
    topk: dict[int, dict[str, dict]], usage: dict, label_to_provider: dict,
    kind: str, n_queries: int,
) -> list[dict]:
    """One entry per provider and result count: rows, precision, useful
    queries and their share of every query asked (controls included), and
    cost per query and per useful query at that count."""
    out = []
    for k, metrics in sorted(topk.items()):
        for label, m in metrics.items():
            provider = label_to_provider.get(label, label)
            st = usage.get(provider, {}).get(kind)
            cost = cost_at_k(st, k) if st else None
            calls = st["calls"] if st else 0
            out.append({
                "provider": provider, "k": k, "rows": m["labelled_rows"],
                # False only when the provider has no price at all; a priced
                # provider whose cost cannot be repriced to k just has no cost.
                "priced": bool(st) and st["calls"] - st["failed"] - st["unpriced"] > 0,
                "precision": m["precision"], "answered": m["answered"],
                "useful": m["useful"],
                "useful_share": m["useful"] / n_queries if n_queries else 0.0,
                "cost_per_query": cost / calls if cost is not None and calls else None,
                "cost_per_useful": cost / m["useful"] if cost is not None and m["useful"] else None,
            })
    return out


def top_k_md(table: list[dict], kind: str, n_queries: int, svg_name: str | None = None) -> str:
    """Markdown for the result-count section. Providers with no price get a
    break-even column each: the price per call at which they would match that
    row's cost per useful query, from their own full list."""
    if not table:
        return ""
    words = _KIND_WORDS[kind]
    k_max = max(r["k"] for r in table)
    unpriced = sorted({r["provider"] for r in table if not r["priced"]})
    full = {r["provider"]: r for r in table if r["k"] == k_max}
    lines = [
        "## Result count: top 5 / 10 / 20 (harness — reported, not scored)",
        "",
        "Each provider's rows cut to its own first *k* results, as if the call had asked "
        f"for *k* — the same labels, flags and *useful* rule as above, over all {n_queries} "
        f"{words['items']} queried"
        + (" (controls included)" if kind == "companies" else "")
        + ". Exa's cost is repriced to *k* results; the others charge per call whatever "
        "the count. A provider that returns fewer than *k* results is the same at every "
        "larger *k*. The scores above are at the full list; this table is not scored.",
        "",
    ]
    if svg_name:
        lines += [f"![Cost per query against share of useful {words['items']}, "
                  f"per provider and result count]({svg_name})", ""]
    head = ("| Provider | top k | rows | precision | answered | useful | useful share "
            "| per query | per useful query |")
    sep = "|---|---|---|---|---|---|---|---|---|"
    for u in unpriced:
        head += f" {u} matches at |"
        sep += "---|"
    lines += [head, sep]
    for r in sorted(table, key=lambda r: (r["provider"], r["k"])):
        row = (f"| {r['provider']} | {r['k']} | {r['rows']} | {r['precision']} | {r['answered']} "
               f"| {r['useful']} | {r['useful_share']:.0%} | {_usd(r['cost_per_query'])} "
               f"| {_usd(r['cost_per_useful'])} |")
        for u in unpriced:
            be = None
            if r["cost_per_useful"] is not None and full.get(u) and n_queries:
                be = r["cost_per_useful"] * full[u]["useful"] / n_queries
            row += f" {_usd(be)} |"
        lines.append(row)
    if unpriced:
        lines += ["", "*matches at*: the price per call at which that provider, as it "
                  f"answered at its full list, would cost the same per useful {words['item']} "
                  "as the row's provider at that result count."]
    return "\n".join(lines) + "\n"


def cost_quality_svg(table: list[dict], kind: str) -> str:
    """Scatter of cost per query (x) against share of useful queries (y), one
    line per provider through its top-k points. Providers with no price are a
    dashed horizontal line at their full-list share. Colours and marker shapes
    follow history.py, so a provider looks the same on every chart."""
    import history as H
    words = _KIND_WORDS[kind]
    W, Hh, ML, MR, PT, PB = 760, 460, 64, 190, 92, 52
    PW, PH = W - ML - MR, Hh - PT - PB
    names = [n for n, _ in H.PROVIDERS]
    base = lambda p: p.split(" (")[0]
    slot = lambda p: (names.index(base(p)) if base(p) in names else len(names) - 1)
    priced = [r for r in table if r["cost_per_query"] is not None]
    unpriced = {r["provider"]: r for r in table
                if not r["priced"] and r["k"] == max(x["k"] for x in table)}
    # Log scale: per-query prices here span more than tenfold.
    costs = [r["cost_per_query"] for r in priced if r["cost_per_query"] > 0] or [0.001, 0.01]
    lo = 10 ** math.floor(math.log10(min(costs)))
    hi = max(10 ** math.ceil(math.log10(max(costs))), lo * 10)
    span = math.log10(hi) - math.log10(lo)
    X = lambda v: ML + PW * (math.log10(max(v, lo)) - math.log10(lo)) / span
    Y = lambda s: PT + PH * (1 - s)
    title = f"{kind.capitalize()}: cost per query against useful {words['items']}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" '
           f'height="{Hh}" role="img" aria-labelledby="title">',
           f"<style>{H.style()}</style>",
           f'<rect class="bg" width="{W}" height="{Hh}" rx="6"/>',
           f'<text id="title" class="t1" x="16" y="28" font-size="16" font-weight="600">'
           f'{H.esc(title)}</text>',
           f'<text class="t2" x="16" y="48" font-size="12">Points are each provider\'s top 5, '
           f'10 and 20 results. Up and to the left is better.</text>']
    for i in range(5):
        s = i / 4
        out.append(f'<line class="grid" x1="{ML}" y1="{Y(s):.1f}" x2="{ML+PW}" y2="{Y(s):.1f}"/>')
        out.append(f'<text class="t3" x="{ML-8}" y="{Y(s)+4:.1f}" font-size="11" '
                   f'text-anchor="end">{s:.0%}</text>')
    decade = lo
    while decade <= hi * 1.0001:
        for m in (1, 2, 5):
            v = decade * m
            if v > hi * 1.0001:
                break
            out.append(f'<line class="grid" x1="{X(v):.1f}" y1="{PT}" x2="{X(v):.1f}" '
                       f'y2="{PT+PH}"/>')
            out.append(f'<text class="t3" x="{X(v):.1f}" y="{PT+PH+18}" font-size="11" '
                       f'text-anchor="middle">${v:g}</text>')
        decade *= 10
    out.append(f'<text class="t2" x="{ML+PW/2}" y="{Hh-12}" font-size="12" '
               f'text-anchor="middle">cost per query (USD, log scale)</text>')
    out.append(f'<text class="t2" x="16" y="{PT-14}" font-size="12">'
               f'share of {words["items"]} useful</text>')
    marks, labels = [], []
    for p, r in sorted(unpriced.items()):
        cls = f"s{slot(p)+1}"
        y = Y(r["useful_share"])
        out.append(f'<line class="{cls} bridge" x1="{ML}" y1="{y:.1f}" x2="{ML+PW}" y2="{y:.1f}"/>')
        labels.append(f'<text class="t1" x="{ML+PW+8}" y="{y+4:.1f}" font-size="12">'
                      f'{H.esc(p)}: price not set</text>')
    by_provider: dict[str, list[dict]] = {}
    for r in priced:
        by_provider.setdefault(r["provider"], []).append(r)
    for p, rs in sorted(by_provider.items()):
        rs.sort(key=lambda r: r["k"])
        i = slot(p)
        cls = f"s{i+1}"
        if len(rs) > 1:
            pts = " ".join(f"{X(r['cost_per_query']):.1f},{Y(r['useful_share']):.1f}" for r in rs)
            out.append(f'<polyline class="{cls} line" points="{pts}"/>')
        placed: list[tuple[float, float]] = []
        for r in rs:
            x, y = X(r["cost_per_query"]), Y(r["useful_share"])
            tip = (f"{p}, top {r['k']}: {_usd(r['cost_per_query'])} per query, "
                   f"{r['useful_share']:.0%} useful, {_usd(r['cost_per_useful'])} per useful")
            marks.append(H.marker(H.SHAPES[i % len(H.SHAPES)], cls, x, y, tip))
            # k to the left of its marker, skipped where it would overlap one
            # already placed (points of one provider often stack).
            if len(rs) > 1 and all(abs(x - px) > 22 or abs(y - py) > 12 for px, py in placed):
                placed.append((x, y))
                labels.append(f'<text class="t3" x="{x-10:.1f}" y="{y+4:.1f}" font-size="10" '
                              f'text-anchor="end">{r["k"]}</text>')
        last = rs[-1]
        labels.append(f'<text class="t1" x="{X(last["cost_per_query"])+10:.1f}" '
                      f'y="{Y(last["useful_share"])+16:.1f}" font-size="12">{H.esc(p)}</text>')
    out += marks + labels
    out.append("</svg>")
    return "\n".join(out)


def reference_date_from_results_dir(results_dir: str) -> datetime:
    """Use the results folder name (e.g. 2026-04-20) as the reference date;
    fall back to now. Anchoring to the run date means re-analysing old folders
    doesn't falsely flag everything as stale."""
    name = os.path.basename(os.path.normpath(results_dir))
    try:
        return datetime.strptime(name, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are a ruthlessly objective product quality analyst evaluating news search
providers against a fixed rubric. Your output drives a numeric scorecard, not
a prose review.

Non-negotiable rules:
1. Score every provider on every axis (precision, coverage, metadata_integrity,
   story_quality, trust). Use the full 0–10 range. A 7 across the board
   is a refusal to judge — if the data shows a 3, write 3. Refusing to
   differentiate is itself a failure mode.
2. Every axis score must be backed by concrete evidence as an array of short
   strings. Each evidence string must name a queried entity (company name, or
   industry+location) and quote a headline, source, or pattern. Generic claims
   like "many results were off-topic" without examples are malformed and will
   be rejected.
3. Pre-computed flags in the data are ground truth — use them directly:
     - `[NO DATE ⚠]`, `STALE>90d ⚠`, `PARTIAL DATE ⚠` and `NO PUBLISHER ⚠`
       drive metadata_integrity, which the harness computes from the header
       counts and which replaces your score on that axis. A `PARTIAL DATE ⚠`
       row has a month-level date inside the window: recent, so not a false
       positive, but imprecise. Duplicates are not metadata. The weighting the
       harness applies:
         * `no-date` is the severe one. A date cannot be recovered from
           anywhere else in the row, and without it the consumer cannot tell
           whether a story is from this week or three years ago. A large
           `no-date: N (X%)` share alone holds this axis at or below 3.
         * `no-publisher` is real but lesser. Every article shows its domain in
           parentheses — `| NO PUBLISHER ⚠ (reuters.com)` — and a domain is
           usually enough to judge credibility, so the information is degraded
           rather than absent. Weight it at roughly half the severity of
           `no-date`. A provider that never names a publisher, and has no
           other metadata gap, scores 6.
       Do not treat a named publisher as evidence of quality on its own; judge
       the outlet, whether it arrives as a name or a domain.
     - `[DUP of #N ⚠]` flags and the `dup: N` count in each provider header
       drive uniqueness.
     - `[MKT-REPORT ⚠]` flags and the `mkt-report: N` header count identify
       market-research-report landing pages / SEO announcements.
     - `[NOT-NEWS ⚠]` flags and the `not-news: N` header count identify social
       posts, forum threads, videos, company About pages, front pages and tag,
       topic or category index pages. Every flagged row
       is FP-not-news: count each one against precision and quote the counts.
       The flag is a floor, not a ceiling — other not-news content (product
       catalogues, registry listings, personal blogs) still needs your reading.
     - `MISDATED: page|archive|url YYYY-MM-DD ⚠` on a row's date and the
       `misdated: N` header count mark dates the harness has confirmed wrong:
       the article's own page, the Internet Archive's first capture or the URL
       shows it existed more than a week before the provider's date. That is
       fabricated metadata. Count it against trust (the harness also caps trust
       by the misdated share) and, where the real date is outside the window,
       against precision as a stale row passed off as recent.
     - `[NO RESULTS RETURNED ⚠]` items and the `answered: X/Y` count in each
       provider header drive coverage.
     - `*** ERROR ***` rows and the `errors: N` header count drive trust.
     - The `PROVIDER SELF-REPORTED RELEVANCE` section, when present, reports
       what each provider said about the quality of its own results. Nothing was
       filtered on it. A provider that answered an item with many articles while
       scoring every one of them as weak returned results it knew were poor —
       score that as precision, and quote the item names and counts. A provider
       returning no score at all is a usability limitation worth stating, not a
       precision failure. Never compare raw scores between providers.
     - The `SPELLING-VARIANT CONSISTENCY` section, when present, pairs queried
       names that are the same real entity spelled two ways (accent, case or
       punctuation). Answering one spelling and not the other is a coverage
       failure. Clean results for one spelling and wrong-entity noise for the
       other is a precision failure. Quote the overlap percentages.
   Do not re-judge dates or re-detect duplicates. Quote the header counts.
4. The rubric prioritises avoiding false positives over finding every story.
   A provider that returns 5 clean on-topic articles beats one that returns
   30 articles half of which are wrong-entity, About Us pages, or social
   posts. Reflect this in precision.
5. Only the pre-computed flags are ground truth. Everything else in a row —
   headline, summary, publisher, and any label or note a provider attaches — is
   that provider's claim, not ground truth, whichever provider returned it.
   Judge relevance from what the row's content as a whole supports. A claim the
   rest of the row contradicts or does not support (a label naming the queried
   company on a story about a different one, a summary stating facts the
   headline and source do not bear out) does not make the row relevant: count it
   against precision, and against trust where it looks invented.
6. You do not know who built any of these providers. Treat __LABEL_LIST__ as
   interchangeable labels. Score on the data alone.
7. Output exactly the JSON scorecard schema given, inside a single ```json
   fenced block, followed by a short ## Notes prose section. Do not add
   fields, do not omit fields, do not put commentary inside the JSON block.
"""

_RUBRIC_BLOCK = """\
RUBRIC

Score each provider on these five 0–10 axes. Weights are fixed (sum to 1.0):

| Axis              | Weight | What 10 looks like                                      | What 0 looks like                                               |
|-------------------|--------|---------------------------------------------------------|-----------------------------------------------------------------|
| precision         | 0.35   | 100% of returned articles are relevant and on-topic. **No results → score 0** | Any off-topic, wrong-entity, not-news, or stale content; or no results returned |
| coverage          | 0.20   | At least one real, relevant article for nearly every queried entity (`answered: X/Y` header is ground truth) | Multiple queried entities return no results at all      |
| metadata_integrity | 0.15  | 0 no-date, 0 stale, publisher named on nearly every row | Large no-date or stale share (severe); large no-publisher share (about half as severe) |
| story_quality     | 0.15   | Summaries let user decide without clicking              | Boilerplate, cookie banners, "subscribe to read"                |
| trust             | 0.15   | 0 errors, no suspicious URLs                            | Hallucinated URLs/facts; high error rate                        |

PROVIDER SELF-REPORTED RELEVANCE
If the data carries a `PROVIDER SELF-REPORTED RELEVANCE` section, an item a
provider answered with many articles while scoring every one of them as weak is
a `precision` failure of the clearest kind: it returned results it had already
judged poor, and the caller has no way to know that from the article list alone.
Returning no score at all is not a precision failure — note it under
`story_quality` as a usability limitation and move on. Never rank providers by
raw score; the scores are not calibrated against each other.

SPELLING-VARIANT PAIRS
If the data carries a `SPELLING-VARIANT CONSISTENCY` section, the two spellings
in each pair are one entity, not two. Treat a provider that answers only one of
them as having missed that entity for `coverage` — the caller cannot be relied
on to type the accent — and score `precision` on the worse of the two spellings.
A provider whose two spellings return the same URLs is robust; say so.

For each axis, output a 0–10 score and an `evidence` array of 1–4 short strings.
Each evidence string MUST name a queried entity (or industry+location) and quote
a specific headline, source, or counted pattern. Anonymous claims are malformed.

SCORE THE WHOLE RESULT SET
Read every item a provider answered before scoring it. Each axis score is for
the provider's typical row across all items — not its best item, and not its
worst. Where a provider is uneven, its evidence for that axis must include at
least one of its weakest items and one of its strongest, so the score can be
checked against both. Two judges reading the same data should land within a
point of each other; a score driven by whichever items you happened to quote
will not.

STORY_QUALITY ANCHORS
  9–10: nearly every summary states specific facts beyond the headline
        (figures, parties, what changed) — enough to act on without clicking.
  6–8:  most summaries add specifics; a minority repeat the headline or are thin.
  3–5:  most summaries repeat the headline, are a sentence of generic text, or
        are missing.
  0–2:  summaries are mostly boilerplate — cookie banners, paywall notices,
        navigation text.
Score against these anchors from the share of rows at each level, not from the
best or worst examples.

SCORING — COMPUTED BY THE HARNESS, NOT BY YOU
Your axis scores are the only scoring input. After you respond, the harness
computes, for each provider:
  weighted = 0.35·precision + 0.20·coverage + 0.15·metadata_integrity
           + 0.15·story_quality + 0.15·trust
  hard caps: metadata_integrity ≤ 3 → final ≤ 5.0; metadata_integrity ≤ 5 →
  final ≤ 7.0; trust ≤ 4 → final ≤ 4.0; precision ≤ 3 → final ≤ 5.0
  final = min(weighted, applicable caps); ranking = final descending, ties
  broken by precision then metadata_integrity.
Do NOT compute or output weighted, final, caps, a ranking, or any claim about
which provider is best overall — LLM arithmetic is unreliable and any ordering
you state will be discarded. Score each axis on its own merits.

OUTPUT SCHEMA — emit exactly one ```json fenced block, then a `## Notes`
section. No prose inside the JSON block.

```json
{
  "query_type": "__QUERY_TYPE__",
  "providers": [
    {
      "label": "A",
      "axes": {
        "precision":         {"score": 0, "evidence": ["..."]},
        "coverage":          {"score": 0, "evidence": ["..."]},
        "metadata_integrity": {"score": 0, "evidence": ["..."]},
        "story_quality":     {"score": 0, "evidence": ["..."]},
        "trust":             {"score": 0, "evidence": ["..."]}
      },
      "verdict": "one frank sentence about this provider's own strengths and weaknesses — no rank claims"
    }
  ]
}
```

After the JSON block, write a `## Notes` heading and 1–2 short paragraphs:
surprising patterns across the run, and the honest weaknesses of whichever
provider(s) look strongest on the axes. Do not declare a winner or an
ordering — the harness computes the official ranking from your axis scores.
"""

COMPANIES_PROMPT = """\
__N_PROVIDERS_CAP__ news search providers (labelled __LABELS__, real names
hidden) were each asked to return news articles about specific companies over
the past 90 days.

USER CONTEXT
The consumer is either a human business professional or an AI agent that just
needs recent (last 90 days) news about the queried company. They already have
other data sources for company registration, statutory filings, and profile
data. This tool only needs to surface recent news. False positives mislead an
AI agent and waste a human's time, so they are the top concern. False negatives
matter less.

WHAT COUNTS AS GOOD (TP)
- Real article or press release with substantive information about the queried
  company (M&A, financials, product launches, regulatory matters, executive
  moves, expansion). The company need not be the sole subject, but the mention
  must be informative, not a name-drop.
- Date present and within the last 90 days.
- Summary informative enough to decide whether to click through.
- URL accessible.
- English language (non-English content for a non-local company is a wrong-
  region signal — count as FP-entity).

WHAT COUNTS AS BAD (FP)
- FP-entity: wrong company that merely shares part of a name (e.g. "Sigma
  Lithium" returned for "Sigma Chemtrade"); macro market roundups that
  name-drop the company alongside dozens of others with no specific information
  about it; broader-than-asked content (industry-level when a company was
  asked).
- FP-not-news: About Us pages, product catalogues, consumer how-to guides,
  company registration / registry / directory listings, social media posts
  (Facebook, X/Twitter, LinkedIn, Reddit, YouTube, TikTok), forum threads,
  personal blogs.
- FP-stale / FP-no-date: flagged inline as `STALE>90d ⚠` and `[NO DATE ⚠]`.
  Treat as off-scope (header counts are ground truth — quote them).
- FP-dup: flagged inline as `[DUP of #N ⚠]`; header `dup: N` is ground truth.
- FP-halluc: suspiciously neat URL patterns that don't correspond to real
  published content; invented facts.
- Raw scraped boilerplate as a "summary" (cookie banners, "Are you a robot",
  navigation menus).

NOTE on market-report landing pages: flagged inline as `[MKT-REPORT ⚠]`; the
header `mkt-report: N` count is ground truth. For a company query they are
off-topic noise — count as FP-not-news.

NOTE on social posts, forum threads, videos, About pages, front pages and
tag/topic/category index pages: flagged inline as
`[NOT-NEWS ⚠]`; the header `not-news: N` count is ground truth and covers rows
beyond those shown. Every flagged row is FP-not-news and counts against
precision — the company's own LinkedIn post or About page is not news about it.

COMPANY PROFILES AND ROW LABELS
Most company blocks start with a `Profile:` line saying which real company was
meant. Providers never saw it — they got the bare name. Every shown row also
carries a label from a separate per-company labelling pass: `[WRONG ENTITY: …]`
(a different organisation, named), `[NAME-DROP]`, `[LABELLED NOT-NEWS]`,
`[BAD URL]` (the URL does not lead to the story the row describes — the caller
cannot open or verify it), or no label when on-target. For company queries the harness computes `precision` and
`coverage` from these labels, and `metadata_integrity` from the header counts,
and they replace your scores on those three axes. Still score them with
evidence — your view is kept for comparison — but spend your attention on
story_quality and trust.

__RUBRIC__

---

__DATA__

---
"""

INDUSTRIES_PROMPT = """\
__N_PROVIDERS_CAP__ news search providers (labelled __LABELS__, real names
hidden) were each asked to return news articles about specific
industry/location combinations over the past 90 days.

USER CONTEXT
The consumer is either a human business professional or an AI agent reviewing
industry exposure (strategy, supply chain, sales targeting). They need real
strategic developments — pricing trends, M&A, regulatory shifts, expansion,
financial performance — for the queried industry in the queried geography.
False positives are the top concern; false negatives matter less.

INTENT CLAUSES
Some topic headers carry an `(intent: …)` clause listing the sub-segments the
query meant. Judge relevance against that sense of the industry term. E.g. for
"Film | CN (intent: BOPP Film, BOPET, PE Film)", plastic/packaging film
coverage is on-topic and cinema coverage is FP-entity — even though "film"
could plausibly mean either without the intent clause.

WHAT COUNTS AS GOOD (TP)
- Article or press release with substantive information about the queried
  industry in the queried geography. Not exclusively about that industry, but
  meaningfully informative.
- Date present and within the last 90 days.
- Summary informative enough to decide whether to click through.
- URL accessible.
- English language.

WHAT COUNTS AS BAD (FP)
- FP-entity (wrong topic / region): "Film" matched as cinema when packaging
  film was asked; "Distribution" matched as power distribution when media
  distribution was asked; right industry but completely different region;
  global market wraps that mention the region in passing with no specific
  insight; broader-than-asked content (different industry segment, or
  worldwide when a region was asked).
- FP-not-news: About Us pages, product catalogues, consumer guides, company
  registration / registry / directory listings, social media posts, forum
  threads, personal blogs.
- FP-stale / FP-no-date / FP-dup: see header counts (ground truth). A missing
  publisher is NOT a false positive — the article's domain is still shown.
- FP-halluc: suspicious URL patterns; invented facts.
- Errors: `*** ERROR ***` rows — header `errors: N` is ground truth.

NOTE on market-report landing pages: flagged inline as `[MKT-REPORT ⚠]`; the
header `mkt-report: N` count is ground truth. A small number (≤2 per topic)
provides useful state-of-market context — count those as on-topic (TP /
TP-thin). Beyond that, surplus copies are noise — count the excess as
FP-not-news, and treat a provider whose results are dominated by them as a
precision failure. Do not blanket-penalise.

NOTE on social posts, forum threads, videos, About pages, front pages and
tag/topic/category index pages: flagged inline as
`[NOT-NEWS ⚠]`; the header `not-news: N` count is ground truth and covers rows
beyond those shown. Every flagged row is FP-not-news and counts against
precision.

ROW LABELS
Every shown row carries a label from a separate per-topic labelling pass:
`[OFF-TOPIC: …]` (wrong segment, wrong sense of the term or wrong region,
with what it is really about), `[NAME-DROP]` (the segment or region only in
passing), `[LABELLED NOT-NEWS]`, `[BAD URL]` (the URL does not lead to the
story the row describes — the caller cannot open or verify it), or no label
when on-topic. The harness
computes `precision` and `coverage` from these labels, allowing
__MKT_ALLOWANCE__ market-report pages per topic as the note above says, and
they replace your scores on those two axes; `metadata_integrity` is computed
from the header counts and replaces yours too. Still score all three with
evidence — your view is kept for comparison — but spend your attention on
story_quality and trust.

__RUBRIC__

---

__DATA__

---
"""


def _build_prompt(template: str, query_type: str) -> str:
    return (
        template.replace("__RUBRIC__", _RUBRIC_BLOCK)
        .replace("__QUERY_TYPE__", query_type)
        .replace("__MKT_ALLOWANCE__", str(INDUSTRY_MKT_REPORT_ALLOWANCE))
    )


COMPANIES_PROMPT = _build_prompt(COMPANIES_PROMPT, "companies")
INDUSTRIES_PROMPT = _build_prompt(INDUSTRIES_PROMPT, "industries")

README_SUMMARY_PROMPT = """\
Two scorecards are below — one for company queries, one for industry/location
queries. Providers are coded __LABELS__.

Decode key: __DECODE_KEY__

Use real provider names (not coded labels) throughout your response.

Write a short "Results history" entry for a README.md. Output ONLY the entry —
no preamble, no commentary after. Follow this format exactly:

### __DATE__

__HEADLINE__

- **Companies:** [Provider] 1st (final/10 — one-clause reason with a concrete
  example), [Provider] 2nd (final/10 — reason), [Provider] 3rd (final/10 — reason),
  [Provider] 4th (final/10 — reason), [Provider] last (final/10 — specific failure).
- **Industries:** [Provider] 1st (final/10 — reason), …, [Provider] last
  (final/10 — specific failure).

**Recommendation for autonomous use** (agent or human acting without manual filtering):

- **Companies:** [one of the three verdicts below — use real provider names]
- **Industries:** [one of the three verdicts below — use real provider names]

Verdict options (pick exactly one per use case):
1. **Use [Provider]** — top provider's final ≥ 6.0 AND precision ≥ 6 AND no trust
   or precision cap engaged. One clause explaining why it clears the bar.
2. **Use [Provider] + [Provider]** — no single provider clears the bar alone, but
   combining the top-precision provider (for signal quality) with the top-coverage
   provider (for breadth) is net-positive. Only recommend this if both have
   precision ≥ 5 and neither has a trust cap. One clause on what each contributes.
3. **None suitable for autonomous use** — no provider clears the precision ≥ 5 and
   final ≥ 5 threshold needed for unfiltered agent use. One clause naming the
   dominant failure mode (e.g. "high false-positive rate across all providers").

Rules:
- The headline sentence under the date was computed programmatically from the
  rankings — reproduce it verbatim as the first line of the entry. Do not
  reword it, embellish it, or contradict it.
- The `final`, `weighted`, `caps_applied`, and `ranking` fields were computed
  programmatically from the axis scores and are ground truth. List providers in
  each bullet strictly in `ranking` array order, quoting the `final` values as
  given. If verdicts or notes prose imply a different order, the prose is stale
  — the JSON numbers win.
- Quote each provider's `final` score (one decimal place, out of 10) in parens.
- If a provider has any entries in `caps_applied`, mention the engaged cap
  (e.g. "metadata cap" or "trust cap") and the underlying reason (e.g. "12
  no-date results", "fabricated Reuters URLs").
- Be specific — name a queried entity from `evidence` to back the reason.
- Each ranking bullet is a single sentence covering all __N_PROVIDERS__ providers
  in rank order (use the `ranking` array).
- Both scorecards' `row_label_metrics` were computed by the harness. If a
  provider answered any made-up control company (`control_hits`, companies
  only), say so in its reason — every such article is a false positive by
  construction.
- Both scorecards' `ranking_uncertainty` was computed by the harness by
  resampling the queried companies or topics. Where a provider's
  `ahead_of_next` is below __SEPARATION__, say in that bullet that it and the
  next provider are not clearly separated (e.g. "B and D are within noise of
  each other"). Do not describe the order between them as a meaningful win.
- No [Details](...) links.

---
COMPANIES SCORECARD (JSON)

```json
__COMPANIES_SCORECARD__
```

---
INDUSTRIES SCORECARD (JSON)

```json
__INDUSTRIES_SCORECARD__
```

---
COMPANIES NOTES (prose excerpt for color)

__COMPANIES_NOTES__

---
INDUSTRIES NOTES (prose excerpt for color)

__INDUSTRIES_NOTES__
"""

   
# ---------------------------------------------------------------------------
# Data loading and formatting
# ---------------------------------------------------------------------------

def load_csv(filepath: str) -> list[dict]:
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def make_anonymization(providers: list[str]) -> tuple[dict, dict]:
    """Randomly assign letters A–E (or more) to provider names.

    Returns (label→provider, provider→label).
    """
    shuffled = providers[:]
    random.shuffle(shuffled)
    letters = list(string.ascii_uppercase[: len(shuffled)])
    label_to_provider = dict(zip(letters, shuffled))
    provider_to_label = {v: k for k, v in label_to_provider.items()}
    return label_to_provider, provider_to_label


_NUMBER_WORDS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
    6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
}


def fill_provider_counts(text: str, labels: list[str]) -> str:
    """Fill the provider-count placeholders in a prompt.

    Providers are discovered from the CSV, so the count is not fixed — running
    both Perplexity clients makes it six. The prompt text used to hardcode
    "Five … A–E", which told the model to rank fewer providers than the data
    actually contained.
    """
    labels = sorted(labels)
    word = _NUMBER_WORDS.get(len(labels), str(len(labels)))
    span = f"{labels[0]}–{labels[-1]}" if len(labels) > 1 else labels[0]
    return (
        text.replace("__N_PROVIDERS_CAP__", word.capitalize())
        .replace("__N_PROVIDERS__", word)
        .replace("__LABEL_LIST__", ", ".join(labels))
        .replace("__LABELS__", span)
    )


def _format_article(
    index: int, art: dict, reference_date: datetime, markers: list[str] | None = None
) -> list[str]:
    lines = []
    bucket = classify_date(art, reference_date)
    if bucket == "no_date":
        date = "NO DATE ⚠"
    else:
        raw = art.get("published_date_clean") or art.get("published_date") or ""
        if art.get("misdated"):
            date = f"{raw} MISDATED: {art['misdate_evidence']} ⚠"
        elif bucket == "stale":
            date = f"{raw} STALE>{STALE_DAYS}d ⚠"
        elif bucket == "partial":
            date = f"{raw} PARTIAL DATE ⚠"
        else:
            date = raw
    headline = art.get("headline", "").strip()
    source = art.get("published_by", "").strip()
    url = art.get("document_url", "").strip()
    summary = (art.get("summary_text") or "").strip()
    if len(summary) > MAX_SUMMARY_CHARS:
        summary = summary[:MAX_SUMMARY_CHARS] + "…"

    label_parts = [f"[{date}]"]
    for marker in markers or []:
        label_parts.append(f"[{marker} ⚠]")
    label_parts.append(headline)
    domain = article_domain(art)
    domain_part = f" ({domain})" if domain else ""
    label_parts.append(
        f"| {source}{domain_part}" if source else f"| NO PUBLISHER ⚠{domain_part}"
    )
    lines.append(f"    {index}. {' '.join(label_parts)}")
    if url:
        lines.append(f"       URL: {url}")
    if summary:
        lines.append(f"       {summary}")
    return lines


def _date_counts(arts: list[dict], reference_date: datetime) -> tuple[int, int, int]:
    """(no_date, stale, partial) counts."""
    buckets = [classify_date(a, reference_date) for a in arts]
    return buckets.count("no_date"), buckets.count("stale"), buckets.count("partial")


def _no_publisher_count(arts: list[dict]) -> int:
    return sum(1 for a in arts if classify_publisher(a) == "no_publisher")


def _group_summary(
    label: str,
    all_real: list[dict],
    total_errors: int,
    reference_date: datetime,
    total_dups: int,
    total_mkt: int,
    total_not_news: int,
    answered: int,
    universe: int,
    kind: str,
) -> list[str]:
    no_date, stale, partial = _date_counts(all_real, reference_date)
    no_publisher = _no_publisher_count(all_real)
    misdated = sum(1 for a in all_real if a.get("misdated"))
    total = len(all_real)

    def with_pct(n: int) -> str:
        return f"{n} ({100 * n / total:.0f}%)" if total else str(n)

    kind_plural = "companies" if kind == "Company" else "topics"
    return [
        f"\n{'=' * 60}",
        (
            f"PROVIDER {label}  |  answered: {answered}/{universe} {kind_plural}  "
            f"|  total articles: {total}  |  errors: {total_errors}  "
            f"|  no-date: {with_pct(no_date)}  |  stale (>{STALE_DAYS}d): {with_pct(stale)}  "
            f"|  partial-date: {with_pct(partial)}  "
            f"|  no-publisher: {with_pct(no_publisher)}  "
            f"|  dup: {with_pct(total_dups)}  |  mkt-report: {with_pct(total_mkt)}  "
            f"|  not-news: {with_pct(total_not_news)}  "
            f"|  misdated: {with_pct(misdated)}"
        ),
        "=" * 60,
    ]


def _item_header(
    kind: str,
    name: str,
    real: list[dict],
    errors: list,
    reference_date: datetime,
    dup: int,
    mkt: int,
    not_news: int,
) -> str:
    no_date, stale, partial = _date_counts(real, reference_date)
    no_publisher = _no_publisher_count(real)
    parts = [f"{len(real)} articles"]
    if errors:
        parts.append(f"{len(errors)} errors")
    if no_date:
        parts.append(f"{no_date} no-date")
    if no_publisher:
        parts.append(f"{no_publisher} no-publisher")
    if stale:
        parts.append(f"{stale} stale")
    if partial:
        parts.append(f"{partial} partial-date")
    misdated = sum(1 for a in real if a.get("misdated"))
    if misdated:
        parts.append(f"{misdated} misdated")
    if dup:
        parts.append(f"{dup} dup")
    if mkt:
        parts.append(f"{mkt} mkt-report")
    if not_news:
        parts.append(f"{not_news} not-news")
    return f"\n  {kind}: {name}  ({', '.join(parts)})"


def _render_item(
    kind: str,
    name: str,
    real: list[dict],
    errors: list,
    reference_date: datetime,
    max_articles: int,
    profile: str = "",
    row_labels: list[dict | None] | None = None,
) -> tuple[list[str], int, int, int]:
    """Render one item (company or topic) in the provider's own result order —
    that is what a real consumer sees, and re-sorting by recency would bias the
    shown sample toward date-clustered newswire spam.
    Returns (lines, dup_count, mkt_report_count, not_news_count) for this item,
    counted over every article, shown or not."""
    groups = _compute_dup_groups(real)
    item_dup = _dup_count(groups)
    mkt_flags = [_is_market_report(a) for a in real]
    item_mkt = sum(mkt_flags)
    not_news_flags = [_is_not_news(a) for a in real]
    item_not_news = sum(not_news_flags)

    lines = [_item_header(kind, name, real, errors, reference_date, item_dup, item_mkt,
                          item_not_news)]
    if profile:
        lines.append(f"    Profile: {profile}")
    if not real:
        lines.append("    [NO RESULTS RETURNED ⚠]")
        return lines, item_dup, item_mkt, item_not_news

    shown = real[:max_articles]
    shown_groups = groups[: len(shown)]
    canonical_pos: dict[int, int] = {}
    for i, gid in enumerate(shown_groups, 1):
        canonical_pos.setdefault(gid, i)

    for i, (art, gid) in enumerate(zip(shown, shown_groups), 1):
        canon = canonical_pos[gid]
        markers = []
        if canon != i:
            markers.append(f"DUP of #{canon}")
        if mkt_flags[i - 1]:
            markers.append("MKT-REPORT")
        if not_news_flags[i - 1]:
            markers.append("NOT-NEWS")
        entry = row_labels[i - 1] if row_labels and i <= len(row_labels) else None
        if entry and entry["label"] == "wrong_entity":
            about = f": {entry['about']}" if entry.get("about") else ""
            markers.append(f"{'OFF-TOPIC' if kind == 'Topic' else 'WRONG ENTITY'}{about}")
        elif entry and entry["label"] == "name_drop":
            markers.append("NAME-DROP")
        elif entry and entry["label"] == "not_news":
            markers.append("LABELLED NOT-NEWS")
        elif entry and entry["label"] == "bad_url":
            markers.append("BAD URL")
        lines.extend(_format_article(i, art, reference_date, markers))

    if len(real) > max_articles:
        lines.append(f"    … {len(real) - max_articles} more articles not shown")

    return lines, item_dup, item_mkt, item_not_news


def group_rows(
    rows: list[dict], provider_to_label: dict, query_type: str
) -> dict[str, dict[str, list[dict]]]:
    """Group raw CSV rows as label → item name → articles. Shared by the prompt
    formatters and the harness-computed variant table so both see one grouping."""
    data: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        label = provider_to_label.get(row.get("provider", ""), row.get("provider", ""))
        if query_type == "companies":
            name = row.get("company", "")
        else:
            name = f"{row.get('industry', '')} | {row.get('location', '')}"
            # Surface the query's intended sense of the industry term (e.g.
            # "Film" meaning plastic film, not cinema) so the judge scores
            # against it.
            context = (row.get("industry_context") or "").strip()
            if context:
                name = f"{name} (intent: {context})"
        data[label][name].append(row)
    return data


def format_companies_data(
    rows: list[dict], provider_to_label: dict, max_articles: int, reference_date: datetime,
    profiles: dict[str, str] | None = None,
    row_labels: dict[str, dict[str, list]] | None = None,
    controls: set[str] = frozenset(),
) -> str:
    # Control companies never reach the judge: their hits are counted
    # mechanically, and showing them would reveal which names are made up.
    data, _ = split_controls(group_rows(rows, provider_to_label, "companies"), controls)
    return _format_grouped("Company", data, reference_date, max_articles, profiles, row_labels)


def format_industries_data(
    rows: list[dict], provider_to_label: dict, max_articles: int, reference_date: datetime,
    row_labels: dict[str, dict[str, list]] | None = None,
) -> str:
    data = group_rows(rows, provider_to_label, "industries")
    return _format_grouped("Topic", data, reference_date, max_articles, row_labels=row_labels)


def _format_grouped(
    kind: str,
    data: dict[str, dict[str, list[dict]]],
    reference_date: datetime,
    max_articles: int,
    profiles: dict[str, str] | None = None,
    row_labels: dict[str, dict[str, list]] | None = None,
) -> str:
    # Universe of queried items across all providers. A provider with no rows
    # for an item returned nothing for it — that gap must be rendered, or the
    # judge cannot see (and has previously hallucinated) coverage.
    all_names = sorted({name for items in data.values() for name in items})

    lines: list[str] = []
    for label in sorted(data):
        items = data[label]
        all_real = [
            a
            for arts in items.values()
            for a in arts
            if a.get("headline") != "*** ERROR ***"
        ]
        total_errors = sum(
            len([a for a in arts if a.get("headline") == "*** ERROR ***"])
            for arts in items.values()
        )

        # First render each item to get per-item flag counts; then prepend
        # the provider header with the aggregate totals.
        item_blocks: list[list[str]] = []
        total_dups = 0
        total_mkt = 0
        total_not_news = 0
        answered = 0
        for name in all_names:
            all_arts = items.get(name, [])
            errors = [a for a in all_arts if a.get("headline") == "*** ERROR ***"]
            real = [a for a in all_arts if a.get("headline") != "*** ERROR ***"]
            if real:
                answered += 1
            block, item_dup, item_mkt, item_not_news = _render_item(
                kind, name, real, errors, reference_date, max_articles,
                (profiles or {}).get(name, ""),
                (row_labels or {}).get(label, {}).get(name),
            )
            total_dups += item_dup
            total_mkt += item_mkt
            total_not_news += item_not_news
            item_blocks.append(block)

        lines.extend(
            _group_summary(
                label, all_real, total_errors, reference_date,
                total_dups, total_mkt, total_not_news, answered, len(all_names), kind,
            )
        )
        for block in item_blocks:
            lines.extend(block)

    # Spelling-variant pairs are queried as separate items, so the per-item
    # blocks above cannot show that two of them are the same entity. Append the
    # cross-item comparison so the judge can score robustness to spelling.
    lines.append(variant_block(variant_consistency(data), kind))
    # Providers that return a relevance score have told us what they made of
    # their own answers. Reported, never acted on — see score_diagnostics.
    lines.append(score_block(score_diagnostics(data), kind))

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# API call
# ---------------------------------------------------------------------------

def call_claude(
    client: anthropic.Anthropic,
    model: str,
    data_text: str,
    prompt_template: str,
    labels: list[str],
) -> str:
    char_count = len(data_text)
    token_estimate = char_count // 4
    print(f"  Data size: ~{char_count:,} chars / ~{token_estimate:,} tokens")

    user_message = fill_provider_counts(prompt_template, labels).replace("__DATA__", data_text)
    system_prompt = fill_provider_counts(SYSTEM_PROMPT, labels)
    for attempt in range(4):
        try:
            # Current models reject the temperature param, so run-to-run
            # judging variance cannot be pinned down that way; effort is pinned
            # instead (see EFFORT).
            # Streamed: a budget this size is over the SDK's non-streaming limit.
            with client.messages.stream(
                model=model,
                max_tokens=64000,
                system=system_prompt,
                output_config={"effort": EFFORT},
                messages=[{"role": "user", "content": user_message}],
            ) as stream:
                response = stream.get_final_message()
            return _response_text(response, "judge")
        except anthropic.RateLimitError:
            if attempt == 3:
                raise
            wait = 60 * (attempt + 1)
            print(f"  Rate limit hit — waiting {wait}s before retry {attempt + 2}/4…")
            time.sleep(wait)
    raise RuntimeError("unreachable")


# ---------------------------------------------------------------------------
# Scorecard parsing
# ---------------------------------------------------------------------------

_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.S)
_NOTES_RE = re.compile(r"##\s*Notes\s*\n(.*?)\Z", re.S)


def _apply_caps(axes: dict, weighted: float) -> tuple[float, list[str]]:
    """Recompute final score and engaged caps from axis scores."""
    caps: list[str] = []
    final = weighted
    meta = axes["metadata_integrity"]["score"]
    trust = axes["trust"]["score"]
    prec = axes["precision"]["score"]
    if meta <= CAP_METADATA_HARD_THRESHOLD:
        caps.append("metadata_hard")
        final = min(final, CAP_METADATA_HARD_LIMIT)
    elif meta <= CAP_METADATA_SOFT_THRESHOLD:
        caps.append("metadata_soft")
        final = min(final, CAP_METADATA_SOFT_LIMIT)
    if trust <= CAP_TRUST_THRESHOLD:
        caps.append("trust")
        final = min(final, CAP_TRUST_LIMIT)
    if prec <= CAP_PRECISION_THRESHOLD:
        caps.append("precision")
        final = min(final, CAP_PRECISION_LIMIT)
    return round(final, 2), caps


def _recompute_provider(provider: dict) -> dict:
    """Recompute weighted, final, caps_applied from axis scores. Mutates and returns."""
    axes = provider["axes"]
    missing = [a for a in RUBRIC_AXES if a not in axes]
    if missing:
        raise ValueError(f"Provider {provider.get('label', '?')} missing axes: {missing}")
    weighted = sum(RUBRIC_WEIGHTS[a] * axes[a]["score"] for a in RUBRIC_AXES)
    weighted = round(weighted, 2)
    final, caps = _apply_caps(axes, weighted)

    model_weighted = provider.get("weighted")
    model_final = provider.get("final")
    if model_weighted is not None and abs(model_weighted - weighted) > 0.05:
        print(f"  ⚠ Provider {provider.get('label')}: weighted recomputed "
              f"{weighted} vs model {model_weighted}; using recomputed.")
    if model_final is not None and abs(model_final - final) > 0.05:
        print(f"  ⚠ Provider {provider.get('label')}: final recomputed "
              f"{final} vs model {model_final}; using recomputed.")

    provider["weighted"] = weighted
    provider["final"] = final
    provider["caps_applied"] = caps
    return provider


def parse_scorecard(analysis_text: str) -> dict:
    """Extract the fenced JSON scorecard, validate axes, recompute scores
    server-side, and re-derive the ranking from the recomputed final scores."""
    match = _JSON_BLOCK_RE.search(analysis_text)
    if not match:
        raise ValueError("No ```json fenced block found in analysis output")
    data = json.loads(match.group(1))
    if "providers" not in data:
        raise ValueError("Scorecard JSON missing 'providers' key")
    for prov in data["providers"]:
        for axis in RUBRIC_AXES:
            score = prov.get("axes", {}).get(axis, {}).get("score")
            if not isinstance(score, (int, float)) or not 0 <= score <= 10:
                raise ValueError(
                    f"Provider {prov.get('label')} axis {axis} has invalid score: {score!r}"
                )
        _recompute_provider(prov)
    return _rank_providers(data)


def _rank_providers(data: dict) -> dict:
    """Sort providers by recomputed final score and set `ranking`."""
    data["providers"].sort(
        key=lambda p: (
            -p["final"],
            -p["axes"]["precision"]["score"],
            -p["axes"]["metadata_integrity"]["score"],
        )
    )
    data["ranking"] = [p["label"] for p in data["providers"]]
    # Any model-authored ranking or rationale reflects its own (unreliable)
    # arithmetic and may contradict the recomputed ranking — discard it.
    data.pop("ranking_rationale", None)
    return data


def extract_notes(analysis_text: str) -> str:
    match = _NOTES_RE.search(analysis_text)
    return match.group(1).strip() if match else ""


def scorecard_table_md(scorecard: dict) -> str:
    """Markdown table of the harness-recomputed scores, appended to the saved
    .md so a human reader never trusts model-authored arithmetic that may
    survive in the raw output above it."""
    lines = [
        "## Recomputed scorecard (harness — authoritative)",
        "",
        "Axis scores are the model's; `weighted`, `final`, caps and the ranking",
        "are recomputed by the harness. If numbers in the raw output above",
        "disagree, this table wins.",
        "",
        "| Rank | Provider | " + " | ".join(RUBRIC_AXES) + " | weighted | final | caps |",
        "|---|---|" + "---|" * (len(RUBRIC_AXES) + 3),
    ]
    for rank, prov in enumerate(scorecard["providers"], 1):
        axes = prov["axes"]
        scores = " | ".join(str(axes[a]["score"]) for a in RUBRIC_AXES)
        caps = ", ".join(prov.get("caps_applied", [])) or "—"
        lines.append(
            f"| {rank} | {prov['label']} | {scores} "
            f"| {prov['weighted']} | {prov['final']} | {caps} |"
        )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Evidence verification
# ---------------------------------------------------------------------------

def build_evidence_index(
    rows: list[dict], provider_to_label: dict, query_type: str
) -> tuple[dict[str, set], dict[str, set]]:
    """Build (alias→entity-keys, label→answered-entity-keys) from the raw rows.

    Aliases are lowercase strings the model plausibly uses to name a queried
    entity in evidence ("BOPET/CN", "BOARD | Eastern Asia", a company name).
    """
    alias_map: dict[str, set] = defaultdict(set)
    answered: dict[str, set] = defaultdict(set)
    variant_aliases: dict[str, set] = defaultdict(set)
    if query_type == "companies":
        for row in rows:
            name = (row.get("company") or "").strip()
            if name:
                variant_aliases[_variant_key(name)].add(name.lower())
    for row in rows:
        if row.get("headline") == "*** ERROR ***":
            continue
        label = provider_to_label.get(row.get("provider", ""), row.get("provider", ""))
        if query_type == "companies":
            name = (row.get("company") or "").strip()
            if not name:
                continue
            key = name.lower()
            # Very short names substring-match too freely to be useful.
            aliases = {key} if len(key) >= 4 else set()
            # A spelling-variant pair is one entity: evidence naming either
            # spelling is legitimate if the provider answered either, so map
            # every variant's alias onto this key as well.
            for other in variant_aliases.get(_variant_key(name), ()):  # noqa: B023
                if len(other) >= 4:
                    aliases.add(other)
        else:
            industry = (row.get("industry") or "").strip()
            location = (row.get("location") or "").strip()
            key = f"{industry}|{location}".lower()
            aliases = set()
            if location:
                for sep in ("/", " | ", "|", ", "):
                    aliases.add(f"{industry}{sep}{location}".lower())
            elif len(industry) >= 4:
                aliases.add(industry.lower())
        answered[label].add(key)
        for alias in aliases:
            alias_map[alias].add(key)
    return alias_map, answered


# Evidence that legitimately names an entity as EMPTY or FAILED must not be
# flagged as a hallucination — only positive claims about absent data are.
_NEGATIVE_EVIDENCE_RE = re.compile(
    r"zero|no results|no articles|0 articles|returned no|empty|error|answered \d+/\d+"
    r"|missed|returned nothing|unanswered|no coverage|not covered"
    r"|did not (?:return|find|answer|cover)|failed to (?:return|find|answer|cover)",
    re.I,
)


def verify_evidence(
    scorecard: dict, alias_map: dict[str, set], answered: dict[str, set]
) -> int:
    """Warn when an evidence string cites a queried entity the provider has no
    results for — the tell-tale of a hallucinated example. Returns warning count."""
    warnings = 0
    for prov in scorecard.get("providers", []):
        label = prov.get("label", "?")
        have = answered.get(label, set())
        for axis, ax in prov.get("axes", {}).items():
            for ev in ax.get("evidence", []):
                if _NEGATIVE_EVIDENCE_RE.search(ev):
                    continue
                ev_lower = ev.lower()
                for alias, keys in alias_map.items():
                    if alias in ev_lower and not (keys & have):
                        warnings += 1
                        print(
                            f"  ⚠ Evidence check: provider {label} / {axis} cites "
                            f"'{alias}' but has no results for it: \"{ev[:90]}\""
                        )
    return warnings


# ---------------------------------------------------------------------------
# README summary
# ---------------------------------------------------------------------------

def _headline_sentence(
    companies_scorecard: dict, industries_scorecard: dict, label_to_provider: dict
) -> str:
    """Derive the headline result from the recomputed rankings — never from
    the model, whose prose has previously contradicted the ranking arrays."""
    companies_winner = label_to_provider[companies_scorecard["ranking"][0]]
    industries_winner = label_to_provider[industries_scorecard["ranking"][0]]
    if companies_winner == industries_winner:
        return f"{companies_winner} 1st in both query types."
    return (
        f"No single winner: {companies_winner} 1st for companies, "
        f"{industries_winner} 1st for industries."
    )


def generate_readme_summary(
    client: anthropic.Anthropic,
    model: str,
    companies_scorecard: dict,
    industries_scorecard: dict,
    companies_notes: str,
    industries_notes: str,
    label_to_provider: dict,
    run_date: str,
) -> str:
    decode_key = ", ".join(
        f"{label}={provider}" for label, provider in sorted(label_to_provider.items())
    )
    # Older scorecards carry a model-authored ranking_rationale keyed by
    # position; it can contradict the recomputed ranking — never show it.
    companies_scorecard = {k: v for k, v in companies_scorecard.items() if k != "ranking_rationale"}
    # Per-company tallies are the bootstrap's input, not something to summarise.
    industries_scorecard = {k: v for k, v in industries_scorecard.items() if k != "ranking_rationale"}
    for card in (companies_scorecard, industries_scorecard):
        if "row_label_metrics" in card:
            card["row_label_metrics"] = {
                lb: {k: v for k, v in m.items() if k != "per_item"}
                for lb, m in card["row_label_metrics"].items()
            }
    headline = _headline_sentence(companies_scorecard, industries_scorecard, label_to_provider)
    prompt = (
        fill_provider_counts(README_SUMMARY_PROMPT, list(label_to_provider))
        .replace("__DECODE_KEY__", decode_key)
        .replace("__DATE__", run_date)
        .replace("__SEPARATION__", f"{SEPARATION_THRESHOLD:g}")
        .replace("__HEADLINE__", headline)
        .replace("__COMPANIES_SCORECARD__", json.dumps(companies_scorecard, indent=2))
        .replace("__INDUSTRIES_SCORECARD__", json.dumps(industries_scorecard, indent=2))
        .replace("__COMPANIES_NOTES__", companies_notes or "(none)")
        .replace("__INDUSTRIES_NOTES__", industries_notes or "(none)")
    )
    for attempt in range(4):
        try:
            response = client.messages.create(
                model=model,
                max_tokens=16000,
                output_config={"effort": EFFORT},
                messages=[{"role": "user", "content": prompt}],
            )
            return _response_text(response, "README summary")
        except anthropic.RateLimitError:
            if attempt == 3:
                raise
            wait = 60 * (attempt + 1)
            print(f"  Rate limit hit — waiting {wait}s before retry {attempt + 2}/4…")
            time.sleep(wait)
    raise RuntimeError("unreachable")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run(results_dir: str, output_dir: str | None = None, model: str = DEFAULT_MODEL,
        max_articles: int = DEFAULT_MAX_ARTICLES, label_model: str | None = None,
        url_checks_mode: str = "full"):
    if output_dir is None:
        output_dir = results_dir

    companies_csv = os.path.join(results_dir, "companies.csv")
    industries_csv = os.path.join(results_dir, "industries.csv")

    missing = [p for p in (companies_csv, industries_csv) if not os.path.exists(p)]
    if missing:
        raise FileNotFoundError(f"Missing expected files: {missing}")

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY is not set in environment / .env")

    companies_rows = load_csv(companies_csv)
    industries_rows = load_csv(industries_csv)

    reference_date = reference_date_from_results_dir(results_dir)
    if url_checks_mode != "off":
        print("Checking article dates against pages, the archive and URLs…")
        checks = ensure_url_checks(results_dir, companies_rows + industries_rows,
                                   archive=url_checks_mode == "full")
        misdated = annotate_misdates(companies_rows + industries_rows, checks, reference_date)
        print(f"  Confirmed misdated rows: {dict(misdated) or 'none'}")

    providers = sorted(
        {r["provider"] for r in companies_rows + industries_rows if r.get("provider")}
    )
    print(f"Providers found: {providers}")

    # Anonymize
    label_to_provider, provider_to_label = make_anonymization(providers)
    print(f"Anonymization mapping (hidden from model): {label_to_provider}\n")

    client = anthropic.Anthropic(api_key=api_key)

    print(f"Recency reference date (from results dir): {reference_date.date()}  "
          f"| stale threshold: >{STALE_DAYS} days")

    manifest = load_query_manifest(results_dir)
    print(f"Query manifest: {len(manifest['profiles'])} company profiles, "
          f"{len(manifest['controls'])} control companies"
          + ("" if os.path.exists(os.path.join(results_dir, "queries.json"))
             else " (no queries.json — run predates it)"))
    company_groups, control_groups = split_controls(
        group_rows(companies_rows, provider_to_label, "companies"), manifest["controls"]
    )

    industry_groups = group_rows(industries_rows, provider_to_label, "industries")

    # Rows are labelled before the judge calls so each judge sees the labels its
    # precision and coverage will be computed from.
    print(f"Labelling company rows ({label_model or model})…")
    row_labels = label_rows(
        client, label_model or model, company_groups, manifest["profiles"], max_articles
    )
    print(f"Labelling industry rows ({label_model or model})…")
    industry_labels = label_rows(
        client, label_model or model, industry_groups, {}, max_articles, "industries"
    )

    # Companies analysis
    print("Formatting companies data…")
    companies_data = format_companies_data(
        companies_rows, provider_to_label, max_articles, reference_date,
        manifest["profiles"], row_labels, manifest["controls"],
    )

    print("Calling Claude for companies analysis…")
    companies_analysis = call_claude(
        client, model, companies_data, COMPANIES_PROMPT, list(label_to_provider)
    )

    # Pause to avoid hitting the per-minute token rate limit between the two calls
    print("\nWaiting 60s to stay within token-per-minute rate limit…")
    time.sleep(60)

    # Industries analysis
    print("\nFormatting industries data…")
    industries_data = format_industries_data(
        industries_rows, provider_to_label, max_articles, reference_date, industry_labels
    )

    print("Calling Claude for industries analysis…")
    industries_analysis = call_claude(
        client, model, industries_data, INDUSTRIES_PROMPT, list(label_to_provider)
    )

    # Parse and recompute server-side
    print("\nParsing scorecards…")
    companies_scorecard = parse_scorecard(companies_analysis)
    companies_metrics = row_metrics(
        company_groups, control_groups, row_labels, reference_date, max_articles,
        manifest["queried"],
    )
    apply_row_metrics(companies_scorecard, companies_metrics)
    companies_bootstrap = bootstrap_row_metrics(companies_metrics, companies_scorecard)
    industries_scorecard = parse_scorecard(industries_analysis)
    industries_metrics = row_metrics(
        industry_groups, {}, industry_labels, reference_date, max_articles,
        mkt_allowance=INDUSTRY_MKT_REPORT_ALLOWANCE,
    )
    apply_row_metrics(industries_scorecard, industries_metrics, "industries")
    industries_bootstrap = bootstrap_row_metrics(industries_metrics, industries_scorecard)
    companies_notes = extract_notes(companies_analysis)
    industries_notes = extract_notes(industries_analysis)

    companies_variants = variant_consistency(company_groups)
    industries_variants = variant_consistency(industry_groups)
    print(
        "Spelling-variant pairs found: "
        f"{len(companies_variants)} companies, {len(industries_variants)} topics"
    )

    companies_scores = score_diagnostics(company_groups)
    industries_scores = score_diagnostics(industry_groups)
    scored_providers = sum(1 for v in companies_scores.values() if v["scored"])
    print(
        f"Providers returning a relevance score: {scored_providers}"
        f"/{len(companies_scores)}"
    )

    print("Verifying evidence strings against the data…")
    alias_map, answered = build_evidence_index(companies_rows, provider_to_label, "companies")
    n_warn = verify_evidence(companies_scorecard, alias_map, answered)
    alias_map, answered = build_evidence_index(industries_rows, provider_to_label, "industries")
    n_warn += verify_evidence(industries_scorecard, alias_map, answered)
    print(f"  Evidence check complete: {n_warn} warning(s).")

    # Save
    ai_dir = os.path.join(output_dir, "AI-analysis")
    os.makedirs(ai_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    # The labels drive precision and coverage, so keep them auditable.
    labels_path = os.path.join(ai_dir, f"row-labels-{timestamp}.json")
    with open(labels_path, "w") as f:
        json.dump({"model": label_model or model, "effort": EFFORT, "labels": row_labels,
                   "industry_labels": industry_labels}, f,
                  indent=2, ensure_ascii=False)

    key_path = os.path.join(ai_dir, f"decode-key-{timestamp}.json")
    with open(key_path, "w") as f:
        json.dump(
            {
                "label_to_provider": label_to_provider,
                "provider_to_label": provider_to_label,
                "model": model,
                "effort": EFFORT,
                "max_articles_per_item": max_articles,
                "generated_at": timestamp,
            },
            f,
            indent=2,
        )

    usage = load_usage(results_dir)
    companies_spend_md = spend_md(usage, companies_metrics, label_to_provider, "companies")
    industries_spend_md = spend_md(usage, industries_metrics, label_to_provider, "industries")

    # Result count (top 5 / 10 / 20), from the providers' own ranks. Runs
    # before 2026-12-09 have no rank column and get no section.
    topk_tables: dict[str, list[dict]] = {}
    topk_mds: dict[str, str] = {}
    for kind, groups, ctrl, labels, kw in (
        ("companies", company_groups, control_groups, row_labels,
         {"queried": manifest["queried"]}),
        ("industries", industry_groups, {}, industry_labels,
         {"mkt_allowance": INDUSTRY_MKT_REPORT_ALLOWANCE}),
    ):
        if not has_ranks(groups):
            continue
        topk = {k: row_metrics(groups, ctrl, labels, reference_date, max_articles,
                               top_k=k, **kw) for k in TOP_K}
        first = next(iter(topk[TOP_K[-1]].values()), {})
        n_queries = first.get("universe", 0) + (len(manifest["controls"]) if kind == "companies" else 0)
        table = top_k_table(topk, usage, label_to_provider, kind, n_queries)
        svg_name = f"cost-quality-{kind}-{timestamp}.svg"
        if any(r["cost_per_query"] is not None for r in table):
            with open(os.path.join(ai_dir, svg_name), "w") as f:
                f.write(cost_quality_svg(table, kind) + "\n")
        else:
            svg_name = None
        topk_tables[kind] = table
        topk_mds[kind] = top_k_md(table, kind, n_queries, svg_name)

    companies_path = os.path.join(ai_dir, f"claude-companies-{timestamp}.md")
    with open(companies_path, "w") as f:
        f.write(f"# Companies Analysis — {timestamp}\n\n")
        f.write(f"*Model: {model} (effort {EFFORT}) | Max articles per company per provider: {max_articles}*\n\n")
        f.write(f"*Provider labels were anonymised. See `decode-key-{timestamp}.json` to decode.*\n\n")
        f.write("---\n\n")
        f.write(companies_analysis)
        f.write("\n\n---\n\n")
        f.write(scorecard_table_md(companies_scorecard))
        f.write("\n---\n\n")
        f.write(row_metrics_md(companies_metrics, companies_scorecard, label_to_provider,
                               manifest["controls"]))
        if companies_spend_md:
            f.write("\n---\n\n")
            f.write(companies_spend_md)
        if topk_mds.get("companies"):
            f.write("\n---\n\n")
            f.write(topk_mds["companies"])
        boot_md = bootstrap_md(companies_bootstrap, companies_scorecard, label_to_provider)
        if boot_md:
            f.write("\n---\n\n")
            f.write(boot_md)
        if companies_variants:
            f.write("\n---\n\n")
            f.write(variant_table_md(companies_variants, label_to_provider))
        score_md = score_table_md(companies_scores, label_to_provider)
        if score_md:
            f.write("\n---\n\n")
            f.write(score_md)

    industries_path = os.path.join(ai_dir, f"claude-industries-{timestamp}.md")
    with open(industries_path, "w") as f:
        f.write(f"# Industries Analysis — {timestamp}\n\n")
        f.write(f"*Model: {model} (effort {EFFORT}) | Max articles per topic per provider: {max_articles}*\n\n")
        f.write(f"*Provider labels were anonymised. See `decode-key-{timestamp}.json` to decode.*\n\n")
        f.write("---\n\n")
        f.write(industries_analysis)
        f.write("\n\n---\n\n")
        f.write(scorecard_table_md(industries_scorecard))
        f.write("\n---\n\n")
        f.write(row_metrics_md(industries_metrics, industries_scorecard, label_to_provider,
                               kind="industries"))
        if industries_spend_md:
            f.write("\n---\n\n")
            f.write(industries_spend_md)
        if topk_mds.get("industries"):
            f.write("\n---\n\n")
            f.write(topk_mds["industries"])
        boot_md = bootstrap_md(industries_bootstrap, industries_scorecard, label_to_provider,
                               "industries")
        if boot_md:
            f.write("\n---\n\n")
            f.write(boot_md)
        if industries_variants:
            f.write("\n---\n\n")
            f.write(variant_table_md(industries_variants, label_to_provider))
        score_md = score_table_md(industries_scores, label_to_provider)
        if score_md:
            f.write("\n---\n\n")
            f.write(score_md)

    # Keep the comparison in the machine-readable scorecards too, so a later run
    # can diff spelling robustness without re-parsing the markdown.
    companies_scorecard["spelling_variants"] = companies_variants
    industries_scorecard["spelling_variants"] = industries_variants
    companies_scorecard["self_reported_scores"] = companies_scores
    companies_scorecard["row_label_metrics"] = companies_metrics
    companies_scorecard["ranking_uncertainty"] = companies_bootstrap
    industries_scorecard["self_reported_scores"] = industries_scores
    industries_scorecard["row_label_metrics"] = industries_metrics
    industries_scorecard["ranking_uncertainty"] = industries_bootstrap
    companies_scorecard["result_count"] = topk_tables.get("companies", [])
    industries_scorecard["result_count"] = topk_tables.get("industries", [])
    # Keyed by real provider name: spend is never shown to the judge.
    for card, metrics, kind in ((companies_scorecard, companies_metrics, "companies"),
                                (industries_scorecard, industries_metrics, "industries")):
        card["spend"] = {}
        for p, k in usage.items():
            if kind not in k:
                continue
            useful = metrics.get(provider_to_label.get(p, p), {}).get("useful")
            card["spend"][p] = {**{f: v for f, v in k[kind].items() if f != "n_results"},
                                "useful_queries": useful,
                                "useful_clean_share": round(USEFUL_CLEAN_SHARE, 3)}

    companies_json_path = os.path.join(ai_dir, f"claude-companies-{timestamp}.json")
    with open(companies_json_path, "w") as f:
        json.dump(companies_scorecard, f, indent=2)

    industries_json_path = os.path.join(ai_dir, f"claude-industries-{timestamp}.json")
    with open(industries_json_path, "w") as f:
        json.dump(industries_scorecard, f, indent=2)

    print(f"\nResults saved to:")
    print(f"  {companies_path}")
    print(f"  {industries_path}")
    print(f"  {companies_json_path}")
    print(f"  {industries_json_path}")
    print(f"  {labels_path}")
    print(f"  {key_path}")
    print(f"\nDecode key:")
    for label, provider in sorted(label_to_provider.items()):
        print(f"  Provider {label} = {provider}")

    # Generate README snippet
    print("\nWaiting 60s before README summary to stay within token-per-minute rate limit…")
    time.sleep(60)
    print("Generating README summary…")
    run_date = os.path.basename(os.path.normpath(results_dir))
    readme_summary = generate_readme_summary(
        client,
        model,
        companies_scorecard,
        industries_scorecard,
        companies_notes,
        industries_notes,
        label_to_provider,
        run_date,
    )
    print("\n" + "=" * 60)
    print("README SNIPPET — paste into Results history in README.md")
    print("=" * 60)
    print(readme_summary)
    print("=" * 60)


def run_readme_only(results_dir: str, model: str = DEFAULT_MODEL):
    """Generate a README snippet from existing AI-analysis files without re-running analysis."""
    ai_dir = os.path.join(results_dir, "AI-analysis")
    if not os.path.isdir(ai_dir):
        raise FileNotFoundError(f"No AI-analysis directory found in {results_dir}")

    key_files = sorted(f for f in os.listdir(ai_dir) if f.startswith("decode-key-") and f.endswith(".json"))
    if not key_files:
        raise FileNotFoundError(f"No decode-key-*.json files found in {ai_dir}")

    key_path = os.path.join(ai_dir, key_files[-1])
    print(f"Using decode key: {key_path}")
    with open(key_path) as f:
        key_data = json.load(f)

    label_to_provider = key_data["label_to_provider"]
    timestamp = key_data["generated_at"]

    companies_md_path = os.path.join(ai_dir, f"claude-companies-{timestamp}.md")
    industries_md_path = os.path.join(ai_dir, f"claude-industries-{timestamp}.md")
    companies_json_path = os.path.join(ai_dir, f"claude-companies-{timestamp}.json")
    industries_json_path = os.path.join(ai_dir, f"claude-industries-{timestamp}.json")
    for p in (companies_md_path, industries_md_path):
        if not os.path.exists(p):
            raise FileNotFoundError(f"Expected analysis file not found: {p}")

    with open(companies_md_path) as f:
        companies_md = f.read()
    with open(industries_md_path) as f:
        industries_md = f.read()

    # Prefer pre-parsed JSON sidecars; fall back to extracting from markdown
    # for older runs that pre-date the JSON output.
    if os.path.exists(companies_json_path):
        with open(companies_json_path) as f:
            companies_scorecard = json.load(f)
    else:
        companies_scorecard = parse_scorecard(companies_md)
    if os.path.exists(industries_json_path):
        with open(industries_json_path) as f:
            industries_scorecard = json.load(f)
    else:
        industries_scorecard = parse_scorecard(industries_md)

    companies_notes = extract_notes(companies_md)
    industries_notes = extract_notes(industries_md)

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY is not set in environment / .env")

    client = anthropic.Anthropic(api_key=api_key)
    run_date = os.path.basename(os.path.normpath(results_dir))

    print("Generating README summary…")
    readme_summary = generate_readme_summary(
        client,
        model,
        companies_scorecard,
        industries_scorecard,
        companies_notes,
        industries_notes,
        label_to_provider,
        run_date,
    )
    print("\n" + "=" * 60)
    print("README SNIPPET — paste into Results history in README.md")
    print("=" * 60)
    print(readme_summary)
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Analyse provider comparison results with Claude (anonymised)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s results/2026-03-02
  %(prog)s results/2026-03-02 --model claude-sonnet-4-6
  %(prog)s results/2026-03-02 --max-articles 20
  %(prog)s results/2026-03-02 --readme-only
        """,
    )
    parser.add_argument(
        "results_dir",
        help="Directory containing companies.csv and industries.csv",
    )
    parser.add_argument(
        "--output-dir",
        help="Where to write analysis files (defaults to results_dir)",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Claude model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--max-articles",
        type=int,
        default=DEFAULT_MAX_ARTICLES,
        help=f"Max articles per company/topic per provider sent to the model (default: {DEFAULT_MAX_ARTICLES})",
    )
    parser.add_argument(
        "--label-model",
        help="Model for the per-company and per-topic row-labelling passes (default: same as --model)",
    )
    parser.add_argument(
        "--url-checks",
        choices=["full", "no-archive", "off"],
        default="full",
        help="Check article dates against pages (cached in url-checks.json): 'full' also asks "
             "the Wayback Machine about unreadable pages (slow the first time), 'off' skips "
             "the check and its penalties (default: full)",
    )
    parser.add_argument(
        "--readme-only",
        action="store_true",
        help="Skip analysis; generate README snippet from existing AI-analysis files",
    )
    args = parser.parse_args()
    if args.readme_only:
        run_readme_only(args.results_dir, args.model)
    else:
        run(args.results_dir, args.output_dir, args.model, args.max_articles, args.label_model,
            args.url_checks)


if __name__ == "__main__":
    main()
