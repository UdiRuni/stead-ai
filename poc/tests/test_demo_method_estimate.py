"""Long stop priced by delay cause on the demo's term sheet and in the deal pack.

The video-ready demo ask (CEO, 2026-12-13): a paused frame showed three premium figures
($16,000 placeholder, longstop.py's $17,230, and the brief's $2.5k to $5.2k). The term
sheet now shows the cause-priced method of longstopcause.py, the same as slide 5 and the
brief, and never lets it touch the total."""
from dataclasses import replace

import pytest

from steadpoc import demo, longstopcause as lc, pricemoves
from steadpoc.backtest import load_months
from steadpoc.dealpack import loan_pack
from steadpoc.demo import (BOOKING, METHOD_LABEL, ROLLED, Feed, build_demo, method_estimate,
                           render_html, render_text, term_sheet_rows)
from steadpoc.economics import SwapCase
from steadpoc.warning import EtaUpdate

CASE = SwapCase()
POINTS = pricemoves.load_series()
MONTHS = load_months()


def rows(d):
    return {label: value for _, section in term_sheet_rows(d.term_sheet, d.arrival)
            for label, value in section}


@pytest.fixture
def fresh_caches(monkeypatch):
    monkeypatch.setattr(demo, "_PRICE_SERIES_CACHE", {})
    monkeypatch.setattr(demo, "_MONTHS_CACHE", {})


# ---- agrees with longstopcause.py, and with the figures the brief quotes ----

def test_worked_case_prices_the_roll_first_then_cause_unknown():
    m = method_estimate(CASE, 30, 8, ROLLED, POINTS, MONTHS)
    assert [p.cause for p in m.prices] == [ROLLED, "unknown"]
    rolled = lc.latest_rolled(MONTHS)
    roll = lc.severity(rolled, POINTS)
    unknown = lc.severity(lc.Unknown(rolled.mean_lateness_days), POINTS)
    assert m.prices[0].premium_usd == pytest.approx(roll.premium_usd)
    assert m.prices[1].premium_usd == pytest.approx(unknown.premium_usd)
    assert m.month == rolled.month
    assert not any(p.declined for p in m.prices)


def test_worked_case_sits_inside_the_published_2_5k_to_5_2k_band():
    # brief and slide 5: "a first method gives $2.5k to $5.2k by delay cause (not a quote)"
    m = method_estimate(CASE, 30, 8, ROLLED, POINTS, MONTHS)
    roll, unknown = (p.premium_usd for p in m.prices)
    assert 2_500 <= roll < unknown <= 5_200 + 49      # $5,150 rounds to "$5.2k"
    assert round(roll / 1000, 1) == 2.5 and round(unknown / 1000, 1) == 5.2


def test_a_roll_never_prices_above_cause_unknown():
    # a roll's tail is the unknown tail times the late share, so it is never fatter
    for ls in (13, 20, 30, 45, 60):
        m = method_estimate(CASE, ls, 8, ROLLED, POINTS, MONTHS)
        assert m.prices[0].chance <= m.prices[1].chance


def test_term_sheet_line_is_labelled_and_never_in_the_total():
    d = build_demo()
    r = rows(d)
    assert d.term_sheet.delay_cause == ROLLED
    assert r[METHOD_LABEL].startswith("$2,544 if rolled to a later ship, as here")
    assert "$5,150 if cause unknown" in r[METHOD_LABEL]
    assert "Assumptions, not a quote; not in the total" in r[METHOD_LABEL]
    assert "$17,230" not in render_text(d) and "$17,230" not in render_html(d)
    assert r["Total"] == "$68,000" and r["Long-stop premium"].startswith("$16,000, PLACEHOLDER")


def test_deal_pack_premium_shows_the_same_two_figures():
    premium = {f.label: f.value for f in loan_pack(build_demo().term_sheet).step("bind").fields}["Premium"]
    assert premium == ("$16,000 PLACEHOLDER; method estimate $2,544 (rolled, as here), "
                       "$5,150 (cause unknown), not a quote")


# ---- the cause comes from the update that raised the alert ----

def _feed(cause):
    return (Feed(EtaUpdate(BOOKING, 20, 2), "early"),
            Feed(EtaUpdate(BOOKING, 12, CASE.delay_days), "late, no reason given", cause))


def test_a_feed_that_names_no_cause_prices_cause_unknown_only():
    d = build_demo(feed=_feed(None))
    assert d.term_sheet.delay_cause is None
    m = rows(d)[METHOD_LABEL]
    assert m.startswith("$5,150 if cause unknown") and "rolled" not in m


def test_a_cause_on_an_update_that_did_not_alert_is_not_used():
    feed = (Feed(EtaUpdate(BOOKING, 20, 2), "early, rolled", ROLLED),
            Feed(EtaUpdate(BOOKING, 12, CASE.delay_days), "late", None))
    assert build_demo(feed=feed).term_sheet.delay_cause is None


@pytest.mark.parametrize("cause", ["disruption", "", "ROLLED", 1])
def test_unknown_cause_names_are_refused(cause):
    with pytest.raises(ValueError):
        Feed(EtaUpdate(BOOKING, 12, 11), "x", cause)


# ---- edge cases: the method declines, or the long stop cannot be passed ----

def test_declined_cause_says_so_instead_of_a_price():
    m = method_estimate(CASE, 21, 8, ROLLED, POINTS, MONTHS)
    assert all(p.declined for p in m.prices)
    assert m.text().startswith("declined if rolled to a later ship, as here (")
    assert "over the 10% appetite, invented" in m.text()
    assert m.short() == "method estimate declined (rolled, as here), declined (cause unknown)"


def test_a_stricter_appetite_declines_only_the_riskier_cause():
    m = method_estimate(CASE, 30, 8, ROLLED, POINTS, MONTHS, max_chance=0.04)
    assert [p.declined for p in m.prices] == [False, True]        # 2.8% roll, 5.7% unknown


def test_a_month_with_every_vessel_on_time_gives_a_zero_roll_price():
    on_time = [replace(MONTHS[-1], on_time_share=1.0)]
    m = method_estimate(CASE, 30, 8, ROLLED, POINTS, on_time)
    assert m.prices[0].chance == 0 and m.prices[0].premium_usd == 0 and not m.prices[0].declined
    assert m.prices[1].premium_usd > 0       # cause unknown has no on-time share


def test_bind_lead_changes_the_price_window_only_slightly():
    a = method_estimate(CASE, 30, 8, ROLLED, POINTS, MONTHS)
    b = method_estimate(CASE, 30, 0, ROLLED, POINTS, MONTHS)
    assert a.prices[0].chance == b.prices[0].chance
    assert a.prices[0].premium_usd == pytest.approx(b.prices[0].premium_usd, rel=0.25)


def test_bigger_shipment_scales_the_premium():
    big = replace(CASE, notional_usd=2 * CASE.notional_usd, teu=2 * CASE.teu)
    a = method_estimate(CASE, 30, 8, ROLLED, POINTS, MONTHS).prices[0].premium_usd
    b = method_estimate(big, 30, 8, ROLLED, POINTS, MONTHS).prices[0].premium_usd
    assert b == pytest.approx(2 * a)


# ---- never breaks the demo when public files are missing or broken ----

def test_missing_price_series_keeps_the_demo_running(fresh_caches, monkeypatch):
    def gone(*a, **k):
        raise FileNotFoundError("no such file")
    monkeypatch.setattr(pricemoves, "load_series", gone)
    r = rows(build_demo())
    assert r[METHOD_LABEL].startswith("Not available: the public price series could not be read")
    assert "placeholder above stands" in r[METHOD_LABEL] and r["Total"] == "$68,000"
    pack = loan_pack(build_demo().term_sheet)
    assert "method estimate not available" in {f.label: f.value for f in pack.step("bind").fields}["Premium"]


def test_missing_reliability_file_keeps_the_demo_running(fresh_caches, monkeypatch):
    def gone(*a, **k):
        raise OSError("unreadable")
    monkeypatch.setattr(demo, "load_months", gone)
    assert rows(build_demo())[METHOD_LABEL].startswith(
        "Not available: the public reliability file could not be read (unreadable)")


def test_no_usable_month_is_reported_not_raised():
    unusable = [replace(m, mean_lateness_days=None) for m in MONTHS]
    m = method_estimate(CASE, 30, 8, ROLLED, POINTS, unusable)
    assert m.prices == () and "no public month" in m.text()


def test_a_bad_case_value_is_reported_not_raised():
    m = method_estimate(replace(CASE, notional_usd=0), 30, 8, ROLLED, POINTS, MONTHS)
    assert m.prices == () and m.text().startswith("Not available: agreed value must be above 0")


def test_uk_spelling_on_every_output():
    d = build_demo()
    for out in (render_text(d), render_html(d)):
        assert "annualised" in out and "annualized" not in out
