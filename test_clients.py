"""Tests for provider client parsing — pure-Python, no API calls."""

from datetime import datetime, timezone

import pytest

import perplexity_search_client as pxs
import queries as q
import syracuse_client as sy
import linkup_client as lk
import perplexity_agent_client as pxa
import tavily_client as tv
import tinysearch_client as ts
from utils import set_error_log_dir


@pytest.fixture(autouse=True)
def _isolate_error_log(tmp_path):
    """Several of these cases deliberately trip log_error. Without this the logs
    land in the repo's results/errors/ directory."""
    set_error_log_dir(str(tmp_path / "errors"))


# ---------------------------------------------------------------------------
# Tavily date handling
#
# Tavily returns published_date only when topic="news" ("Set to news for news
# sources (includes published_date metadata)"). The client used to hardcode the
# date to "" regardless, which showed up in every past run as Tavily scoring
# 100% no-date. These tests pin the fix.
# ---------------------------------------------------------------------------

class TestTavilyPublishedDate:
    def test_rfc2822(self):
        got = tv.parse_published_date("Wed, 13 Aug 2026 07:00:00 GMT", "ctx")
        assert got == datetime(2026, 8, 13, 7, 0, tzinfo=timezone.utc)

    def test_iso_with_z(self):
        got = tv.parse_published_date("2026-08-13T07:00:00Z", "ctx")
        assert got == datetime(2026, 8, 13, 7, 0, tzinfo=timezone.utc)

    def test_date_only_gets_utc(self):
        got = tv.parse_published_date("2026-08-13", "ctx")
        assert got == datetime(2026, 8, 13, 0, 0, tzinfo=timezone.utc)

    def test_empty_is_blank_not_error(self):
        assert tv.parse_published_date("", "ctx") == ""

    def test_unparseable_is_blank_not_error(self):
        assert tv.parse_published_date("not a date", "ctx") == ""

    def test_article_carries_date_through(self):
        art = tv.item_to_article(
            {"title": "T", "url": "https://x.com/1", "content": "c",
             "published_date": "Wed, 13 Aug 2026 07:00:00 GMT"}, "ctx")
        assert art["published_date"] == "Wed, 13 Aug 2026 07:00:00 GMT"
        assert art["published_date_clean"].year == 2026
        assert art["headline"] != "*** ERROR ***"

    def test_article_without_date_still_parses(self):
        art = tv.item_to_article({"title": "T", "url": "https://x.com/1", "content": "c"}, "ctx")
        assert art["published_date"] == ""
        assert art["published_date_clean"] == ""
        assert art["headline"] == "T"

    def test_missing_title_is_error_row(self):
        art = tv.item_to_article({"url": "https://x.com/1", "content": "c"}, "ctx")
        assert art["headline"] == "*** ERROR ***"
        assert art["document_url"] == "https://x.com/1"


# ---------------------------------------------------------------------------
# LLM-written dates (Linkup, Perplexity Agent)
#
# Linkup writes dates the way its model reads them ("October 7, 2026") or as
# prose when it has none. The client used to turn every non-ISO date into an
# ERROR row: 319 of them in the 2026-10-25 run, which put Linkup under the trust
# cap. An unreadable date is now a blank date, scored as undated.
# ---------------------------------------------------------------------------

def _lk_item(date):
    return {"headline": "H", "publication_date": date, "summary": "s",
            "source": "Business Wire", "url": "https://x.com/1"}


class TestLLMWrittenDates:
    @pytest.mark.parametrize("raw", ["October 7, 2026", "7 October 2026",
                                     "Oct 7, 2026", "2026-10-07"])
    def test_linkup_written_out_dates_parse(self, raw):
        art = lk.item_to_article(_lk_item(raw), "ctx")
        assert art["headline"] == "H"
        assert art["published_date_clean"] == datetime(2026, 10, 7, tzinfo=timezone.utc)

    @pytest.mark.parametrize("raw", ["Not stated in the supplied source",
                                     "2025 (exact date not provided)", "2026-08", ""])
    def test_linkup_missing_date_is_undated_not_error(self, raw):
        art = lk.item_to_article(_lk_item(raw), "ctx")
        assert art["headline"] == "H"
        assert art["published_date_clean"] == ""
        assert art["published_date"] == raw

    def test_linkup_missing_url_is_still_an_error(self):
        item = _lk_item("October 7, 2026"); del item["url"]
        assert lk.item_to_article(item, "ctx")["headline"] == "*** ERROR ***"

    def test_agent_unreadable_date_is_undated_not_error(self):
        arts = pxa.parse_perplexity_responses([
            {"headline": "H", "summary_text": "s", "published_date": "Not stated",
             "published_by": "P", "document_url": "https://x.com/1"},
            {"headline": "G", "summary_text": "s", "published_date": "October 7, 2026",
             "published_by": "P", "document_url": "https://x.com/2"},
        ], "ctx")
        assert [a["headline"] for a in arts].count("*** ERROR ***") == 0
        dates = {a["headline"]: a["published_date_clean"] for a in arts}
        assert dates == {"H": "", "G": datetime(2026, 10, 7, tzinfo=timezone.utc)}


# ---------------------------------------------------------------------------
# Perplexity Search mapping
# ---------------------------------------------------------------------------

class TestPerplexitySearch:
    def _item(self, **kw):
        base = {"title": "T", "url": "https://x.com/1", "snippet": "a\nb",
                "date": "2026-08-01", "last_updated": None}
        base.update(kw)
        return base

    def test_maps_fields(self):
        art = pxs.item_to_article(self._item(), "ctx")
        assert art["headline"] == "T"
        assert art["summary_text"] == "a b"          # newlines flattened
        assert art["published_date_clean"].tzinfo is not None

    def test_null_date_is_blank_not_error(self):
        art = pxs.item_to_article(self._item(date=None), "ctx")
        assert art["published_date"] == ""
        assert art["published_date_clean"] == ""
        assert art["headline"] == "T"

    def test_publisher_always_blank(self):
        # The Search API returns no publisher field at all — this is a real gap
        # that analyse.py scores via no-source, not something to paper over.
        assert pxs.item_to_article(self._item(), "ctx")["published_by"] == ""

    def test_missing_url_is_error_row(self):
        art = pxs.item_to_article({"title": "T", "snippet": "s", "date": None}, "ctx")
        assert art["headline"] == "*** ERROR ***"

    def test_response_without_results_key(self):
        assert pxs.perplexity_response_to_articles({}, "ctx") == []


# ---------------------------------------------------------------------------
# Syracuse matched organizations
#
# Every other provider's summary is chosen for the query: a written summary, or
# the passage the search engine matched. Syracuse's extract is the article's
# lead, which on a funding round never reaches the investor list. The API names
# the searched company and its role in `matched_organizations`; carrying that into
# the summary lets the judge see why the row is there.
# ---------------------------------------------------------------------------

class TestSyracuse:
    def _item(self, **kw):
        base = {"headline": "Clay raises $115M", "published_date": "2026-09-09T12:00:00+00:00",
                "document_extract": "Clay raised a Series D.", "published_by": "Business Wire",
                "document_url": "https://x.com/1", "activity_class": "CorporateFinanceActivity"}
        base.update(kw)
        return base

    def test_matched_organizations_lead_the_summary(self):
        art = sy.item_to_article(self._item(matched_organizations=[
            {"name": "Bloomberg Beta", "role": "investor", "uri": "u1"},
            {"name": "Bloomberg", "role": "partnership", "uri": "u2"}]), "ctx")
        assert art["summary_text"] == ("[Bloomberg Beta: investor; Bloomberg: partnership] "
                                       "Clay raised a Series D.")

    def test_summary_unchanged_without_matched_organizations(self):
        for item in (self._item(), self._item(matched_organizations=None)):
            assert sy.item_to_article(item, "ctx")["summary_text"] == "Clay raised a Series D."


# ---------------------------------------------------------------------------
# Canonical queries
#
# Company and industry queries are different questions. Normalising them onto a
# single company-shaped topic list ("financial performance", "supplier risk")
# made Linkup return 0 articles for an industry topic that returns ~10 with the
# industry list. These pin the two apart.
# ---------------------------------------------------------------------------

class TestCanonicalQueries:
    def test_topic_lists_are_distinct(self):
        assert q.COMPANY_TOPICS != q.INDUSTRY_TOPICS
        assert q.COMPANY_KEYWORDS != q.INDUSTRY_KEYWORDS

    def test_industry_topics_are_not_company_shaped(self):
        joined = " ".join(q.INDUSTRY_TOPICS).lower()
        for company_term in ("financial performance", "product launches", "supplier risk"):
            assert company_term not in joined

    def test_industry_queries_carry_industry_and_location(self):
        for built in (q.industry_keyword_query("BOPET", "plastic film", "CN"),
                      q.industry_prose_query("BOPET", "plastic film", "CN")):
            assert "BOPET" in built and "CN" in built
            assert "plastic film" in built      # context disambiguates the term

    def test_company_queries_carry_company(self):
        for built in (q.company_keyword_query("Commerzbank"),
                      q.company_prose_query("Commerzbank")):
            assert "Commerzbank" in built

    def test_industry_str_without_context(self):
        assert q.industry_str("PAPER", "") == "PAPER"

    def test_keyword_queries_stay_short(self):
        # Tavily truncates the query at 400 chars.
        built = q.industry_keyword_query("CLEANING SUPPLIES", "janitorial", "New England")
        assert len(built) < 400

    def test_credibility_instruction_reaches_every_prose_query(self):
        assert q.CREDIBILITY in q.company_prose_query("Acme")
        assert q.CREDIBILITY in q.industry_prose_query("PAPER", "", "Europe")

    def test_all_text_clients_use_the_canonical_queries(self):
        import exa_client, tavily_client, perplexity_search_client
        import linkup_client, perplexity_agent_client
        expected_kw = q.company_keyword_query("Acme")
        for mod in (exa_client, tavily_client):
            assert mod.company_query("Acme") == expected_kw
        assert perplexity_search_client.build_company_query("Acme") == expected_kw
        expected_prose = q.company_prose_query("Acme")
        assert linkup_client.company_query("Acme").startswith(expected_prose)
        assert perplexity_agent_client.build_company_user_command("Acme").startswith(expected_prose)


# ---------------------------------------------------------------------------
# Spend tracking. Cost comes from the response where the API reports it, from
# utils.LIST_PRICES_USD otherwise, and is attributed to the provider *label* so
# two tiers of one client in a run stay apart.
# ---------------------------------------------------------------------------

import json
import types

import exa_client as ex
import utils


def _usage(tmp_path):
    path = tmp_path / utils.USAGE_LOG_NAME
    return [json.loads(line) for line in path.read_text().splitlines()]


class TestUsage:
    def test_list_price_used_when_response_has_none(self, tmp_path):
        utils.record_call("Linkup", "standard", "company=X", ok=True, n_results=3)
        (e,) = _usage(tmp_path)
        assert e["cost_usd"] == utils.LIST_PRICES_USD[("Linkup", "standard")]
        assert e["cost_source"].startswith("list price")

    def test_reported_cost_wins_over_list_price(self, tmp_path):
        utils.record_call("Linkup", "deep", "ctx", ok=True, cost_usd=0.5, cost_source="response")
        assert _usage(tmp_path)[0]["cost_usd"] == 0.5

    def test_failed_call_has_no_cost(self, tmp_path):
        utils.record_call("Linkup", "deep", "ctx", ok=False)
        (e,) = _usage(tmp_path)
        assert e["ok"] is False and e["cost_usd"] is None

    def test_unpriced_provider_records_call_without_cost(self, tmp_path):
        utils.record_call("Syracuse", None, "ctx", ok=True)
        (e,) = _usage(tmp_path)
        assert e["cost_usd"] is None and e["cost_source"] is None

    def test_scope_labels_usage_and_error_logs(self, tmp_path):
        with utils.provider_scope("Linkup (standard)"):
            utils.record_call("Linkup", "standard", "ctx", ok=True)
            utils.log_error("Linkup", "API_QUERY", "ctx", "boom")
        utils.record_call("Linkup", "deep", "ctx", ok=True)
        first, second = _usage(tmp_path)
        assert first["provider"] == "Linkup (standard)" and first["client"] == "Linkup"
        assert second["provider"] == "Linkup"
        assert (tmp_path / "errors" / "Linkup (standard).log").exists()


class TestReportedCost:
    def test_exa_cost_dollars(self):
        resp = types.SimpleNamespace(cost_dollars=types.SimpleNamespace(total=0.012))
        assert ex.response_cost(resp) == 0.012

    def test_exa_without_cost(self):
        assert ex.response_cost(types.SimpleNamespace(cost_dollars=None)) is None

    def test_agent_usage_cost(self):
        body = {"usage": {"cost": {"currency": "USD", "total_cost": 0.02913}}}
        assert pxa.response_cost(body) == 0.02913

    @pytest.mark.parametrize("body", [{}, {"usage": {}}, {"usage": {"cost": None}},
                                      {"usage": {"cost": {"currency": "EUR", "total_cost": 1}}}])
    def test_agent_cost_missing_or_not_usd(self, body):
        assert pxa.response_cost(body) is None

    def test_tavily_credits_priced_per_credit(self):
        assert tv.response_cost({"usage": {"credits": 2}}) == 0.016
        assert tv.response_cost({"results": []}) is None

    def test_tavily_search_uses_tier_and_reports_usage(self, monkeypatch, tmp_path):
        import utils
        seen = {}

        class FakeClient:
            def __init__(self, api_key):
                pass

            def search(self, **kw):
                seen.update(kw)
                return {"results": [{"title": "T", "url": "https://x.com/1", "content": "c"}],
                        "usage": {"credits": 2}}

        monkeypatch.setattr(tv, "TavilyClient", FakeClient)
        monkeypatch.setattr(tv, "TAVILY_API_KEY", "k")
        monkeypatch.setattr(utils, "ERROR_LOG_DIR", str(tmp_path / "errors"))
        tv.get_company_articles_for("Acme", tier="advanced")
        assert seen["search_depth"] == "advanced" and seen["include_usage"] is True
        entry = json.loads((tmp_path / "usage.jsonl").read_text().splitlines()[0])
        assert (entry["tier"], entry["cost_usd"]) == ("advanced", 0.016)

    def test_agent_payload_uses_tier(self):
        assert pxa.build_payload("u", "s", "medium")["preset"] == "medium"
        assert pxa.build_payload("u", "s")["preset"] == pxa.DEFAULT_TIER


# ---------------------------------------------------------------------------
# Lineups. The regular one runs standard tiers; --tier-sweep adds premium
# columns labelled by tier; re-querying an old run uses the tier it had.
# ---------------------------------------------------------------------------

import main


class TestRank:
    def test_rank_is_provider_order_not_date_order(self):
        from utils import rank_in_order
        arts = [{"published_date": "2026-01-01"}, {"published_date": "2026-03-01"}]
        out = sorted(rank_in_order(arts), key=lambda x: x["published_date"], reverse=True)
        assert [a["rank"] for a in out] == [2, 1]

    def test_tavily_rows_carry_rank(self, monkeypatch):
        monkeypatch.setattr(tv, "do_query", lambda *a, **k: {"results": [
            {"title": "Old", "url": "https://x.com/1", "content": "c", "published_date": "2026-01-01"},
            {"title": "New", "url": "https://x.com/2", "content": "c", "published_date": "2026-03-01"},
        ]})
        arts = tv.get_company_articles_for("Acme")
        assert [(a["headline"], a["rank"]) for a in arts] == [("New", 2), ("Old", 1)]


class TestLineup:
    def test_regular_lineup_is_standard_tier(self):
        tiers = {k: p.tier for k, p in main.CLIENTS.items()}
        assert tiers["Linkup"] == "standard"
        assert tiers["Exa"] == "auto"
        assert tiers["Perplexity Agent"] == "fast"
        assert tiers["Tavily"] == "basic"

    def test_tiers_are_valid_for_their_clients(self):
        for p in main.tier_sweep_lineup().values():
            if p.tier is not None:
                assert p.tier in p.client.TIERS

    def test_sweep_labels_every_tiered_column(self):
        labels = set(main.tier_sweep_lineup())
        assert {"Linkup (standard)", "Linkup (deep)", "Exa (auto)", "Exa (deep)",
                "Perplexity Agent (fast)", "Perplexity Agent (medium)",
                "Tavily (basic)", "Tavily (advanced)",
                "Syracuse", "Perplexity Search"} == labels

    def test_recorded_tier_wins(self):
        m = {"providers": {"Linkup": {"client": "Linkup", "tier": "deep"}}}
        assert main.provider_for_label("Linkup", m).tier == "deep"

    def test_old_run_without_tiers_gets_legacy_tiers(self):
        assert main.provider_for_label("Linkup", {}).tier == "deep"
        assert main.provider_for_label("Perplexity Agent", {}).tier == "low"
        assert main.provider_for_label("Syracuse", {}).tier is None

    def test_sweep_label_resolves(self):
        assert main.provider_for_label("Exa (deep)", {"providers": {}}).tier == "deep"

    def test_manifest_records_tiers(self, tmp_path):
        path = main.write_query_manifest(str(tmp_path), [], clients=main.CLIENTS)
        with open(path) as f:
            providers = json.load(f)["providers"]
        assert providers["Linkup"] == {"client": "Linkup", "tier": "standard"}
        assert providers["Syracuse"] == {"client": "Syracuse", "tier": None}


# ---------------------------------------------------------------------------
# TinySearch mapping and paging. No API calls: requests.get is replaced.
# ---------------------------------------------------------------------------


class _FakeResponse:
    def __init__(self, body, status=200):
        self._body, self.status_code = body, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise ts.requests.HTTPError(f"{self.status_code} error")

    def json(self):
        return self._body


def _ts_page(start, n):
    return {"results": [{"position": i + 1, "title": f"T{start + i}", "url": f"https://x.com/{start + i}",
                         "snippet": "a\nb", "site_name": "x.com", "date": "2026-12-01",
                         "publisher": "X News"} for i in range(n)]}


class TestTinySearch:
    @pytest.fixture
    def calls(self, monkeypatch):
        sent = []
        monkeypatch.setattr(ts, "TINYFISH_API_KEY", "test-key\n")
        monkeypatch.setattr(ts, "record_call", lambda *a, **k: sent.append(("record", k.get("ok"))))
        return sent

    def test_maps_fields(self):
        art = ts.item_to_article(_ts_page(0, 1)["results"][0], "ctx")
        assert art["headline"] == "T0"
        assert art["summary_text"] == "a b"
        assert art["published_by"] == "X News"
        assert art["published_date_clean"].tzinfo is not None

    def test_null_fields_are_blank_not_error(self):
        art = ts.item_to_article({"title": "T", "url": "https://x.com/1", "snippet": None,
                                  "date": None, "publisher": None}, "ctx")
        assert (art["summary_text"], art["published_date"], art["published_by"]) == ("", "", "")

    def test_missing_url_is_error_row(self):
        assert ts.item_to_article({"title": "T"}, "ctx")["headline"] == "*** ERROR ***"

    def test_one_request_ranked_in_api_order(self, monkeypatch, calls):
        sent = []

        def fake_get(url, headers, params, timeout):
            sent.append(params)
            assert headers["X-API-Key"] == "test-key"
            return _FakeResponse(_ts_page(0, 10))

        monkeypatch.setattr(ts.requests, "get", fake_get)
        arts = ts.get_company_articles_for("Acme")
        assert len(sent) == 1 and "page" not in sent[0]
        assert sent[0]["domain_type"] == "news"
        assert sent[0]["query"] == q.company_keyword_query("Acme")
        assert {a["document_url"]: a["rank"] for a in arts}["https://x.com/0"] == 1
        assert sorted(a["rank"] for a in arts) == list(range(1, 11))
        assert calls == [("record", True)]

    def test_failed_request_is_failed_call(self, monkeypatch, calls):
        monkeypatch.setattr(ts.requests, "get", lambda url, headers, params, timeout: _FakeResponse({}, 401))
        assert ts.get_company_articles_for("Acme") == []
        assert calls == [("record", False)]

    def test_key_with_control_character_is_not_sent(self, monkeypatch, calls):
        monkeypatch.setattr(ts, "TINYFISH_API_KEY", "abc\ndef")
        monkeypatch.setattr(ts.requests, "get", lambda *a, **k: pytest.fail("called"))
        assert ts.get_company_articles_for("Acme") == []
        assert calls == []

    def test_non_dict_results_are_skipped(self, monkeypatch, calls):
        body = {"results": ["oops", *_ts_page(0, 2)["results"]]}
        monkeypatch.setattr(ts.requests, "get", lambda url, headers, params, timeout: _FakeResponse(body))
        assert len(ts.get_company_articles_for("Acme")) == 2

    def test_no_key_makes_no_call(self, monkeypatch):
        monkeypatch.setattr(ts, "TINYFISH_API_KEY", None)
        monkeypatch.setattr(ts.requests, "get", lambda *a, **k: pytest.fail("called"))
        assert ts.get_company_articles_for("Acme") == []

    def test_industry_query_and_date_window(self, monkeypatch, calls):
        sent = []
        monkeypatch.setattr(ts.requests, "get",
                            lambda url, headers, params, timeout: sent.append(params) or _FakeResponse({"results": []}))
        ts.get_industry_articles_for("PAPER", "", "Europe")
        assert sent[0]["query"] == q.industry_keyword_query("PAPER", "", "Europe")
        assert sent[0]["after_date"] < sent[0]["before_date"]
