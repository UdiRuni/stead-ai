"""Purchase route (e): the plant's price risk on the short-warning purchase sheet.

With too little warning for the loan, the plant must buy, so there is no loan to set a
break-even against. The "Price risk" row instead says how the same public proxy index
moved over the holding period and what the average and largest past falls would cost
on this lot. It must agree with steadpoc.pricemoves, keep its proxy, floor and
not-a-forecast wording, and never break the demo when the series is missing, broken
or too short."""
from dataclasses import replace

import pytest

from steadpoc import demo as demo_mod
from steadpoc import pricemoves
from steadpoc.demo import (PRICE_RISK_LABEL, build_demo, price_risk_text, purchase_sheet_rows,
                           render_html, render_text, term_sheet_rows, usd)
from steadpoc.economics import SwapCase
from steadpoc.pricemoves import Point
from steadpoc.purchase import PurchaseCase

SERIES = pricemoves.load_series()
COST_SECTION = "Cost to the plant (assumptions)"


def series(values, start_year=2020):
    return [Point(f"{start_year + i // 12}-{i % 12 + 1:02d}", v) for i, v in enumerate(values)]


def sheet_rows(demo):
    return {title: dict(rows) for title, rows in purchase_sheet_rows(demo.purchase_sheet, demo.arrival)}


def risk_row(demo):
    return sheet_rows(demo)[COST_SECTION][PRICE_RISK_LABEL]


def expected(p: PurchaseCase, points=SERIES):
    months = pricemoves.months_for_days(p.extra_holding_days)
    ms = pricemoves.moves(points, months)
    falls = pricemoves.falls_beyond(ms, 0.0)
    avg = sum(-m.change for m in falls) / len(falls)
    worst = min(falls, key=lambda m: m.change)
    return months, ms, falls, avg, worst


@pytest.fixture
def fresh_cache():
    demo_mod._PRICE_SERIES_CACHE.clear()
    yield
    demo_mod._PRICE_SERIES_CACHE.clear()


# ---- the default short-warning demo ----

def test_three_day_warning_sheet_has_price_risk_row_from_public_proxy():
    d = build_demo(warning_days=3)
    assert d.purchase_sheet is not None and d.term_sheet is None
    r = risk_row(d)
    assert "BLS PPI WPU06621201" in r
    assert f"{SERIES[0].month} to {SERIES[-1].month}" in r


def test_default_counts_agree_with_pricemoves():
    p = PurchaseCase()
    months, ms, falls, avg, worst = expected(p)
    r = price_risk_text(p)
    assert months == 1
    assert (len(falls), len(ms)) == (51, 93)
    assert f"it fell in {len(falls)} of {len(ms)} ({pricemoves.share(falls, ms):.0%})" in r
    assert f"the average fall was {avg:.1%}" in r
    assert f"the largest {-worst.change:.1%} ({worst.start} to {worst.end}" in r


def test_largest_fall_is_the_same_as_on_the_loan_term_sheet():
    # The 30-day largest fall (6.6%, 2026-06 to 2026-07) is the one the past price falls row shows.
    r = price_risk_text(PurchaseCase())
    assert "the largest 6.6% (2026-06 to 2026-07" in r
    loan_row = dict(next(rows for t, rows in term_sheet_rows(build_demo().term_sheet)
                         if t.startswith("Or the plant buys")))["Past price falls"]
    assert "largest fall 6.6% (2026-06 to 2026-07)" in loan_row


def test_dollar_amounts_are_lot_value_times_fall():
    p = PurchaseCase()
    _, _, _, avg, worst = expected(p)
    r = price_risk_text(p)
    assert f"about {usd(1_200_000 * avg)} on this $1,200,000 lot" in r
    assert f"about {usd(1_200_000 * -worst.change)})" in r


def test_compares_largest_fall_with_the_stoppage():
    r = price_risk_text(PurchaseCase())
    assert "Even the largest is less than the $1,080,000 stoppage the purchase avoids" in r


def test_wording_keeps_assumption_floor_not_a_forecast_and_no_dashes():
    r = risk_row(build_demo(warning_days=3))
    assert "assumption" in r and "floor" in r and "Not a forecast" in r and "price index" in r
    assert "—" not in r and "–" not in r


def test_row_sits_after_stead_earns_in_cost_section():
    d = build_demo(warning_days=3)
    rows = next(rows for t, rows in purchase_sheet_rows(d.purchase_sheet) if t == COST_SECTION)
    labels = [l for l, _ in rows]
    assert labels[-1] == PRICE_RISK_LABEL
    assert labels[-2] == "stead.ai earns"


def test_text_and_html_both_show_the_row():
    d = build_demo(warning_days=3)
    text, html = render_text(d), render_html(d)
    assert "BLS PPI WPU06621201" in text and "BLS PPI WPU06621201" in html
    assert "Not a forecast" in text and "Not a forecast" in html


@pytest.mark.parametrize("warning", [3, 4, 5, 6, 7])
def test_every_short_warning_that_buys_shows_the_row(warning):
    d = build_demo(warning_days=warning)
    assert d.purchase_sheet is not None
    assert "BLS PPI WPU06621201" in risk_row(d)


@pytest.mark.parametrize("warning", [None, 8, 12])
def test_loan_route_has_no_purchase_sheet_and_keeps_68000(warning):
    d = build_demo(warning_days=warning)
    assert d.purchase_sheet is None
    rows = {l: v for _, sec in term_sheet_rows(d.term_sheet) for l, v in sec}
    assert rows["Total"] == "$68,000"


@pytest.mark.parametrize("warning", [0, 1, 2])
def test_too_little_warning_for_a_purchase_has_no_sheet(warning):
    d = build_demo(warning_days=warning)
    assert d.purchase_sheet is None and d.term_sheet is None


# ---- holding periods ----

def test_90_day_hold_uses_three_month_periods():
    p = PurchaseCase(extra_holding_days=90)
    months, ms, falls, avg, worst = expected(p)
    r = price_risk_text(p)
    assert months == 3 and "3-month periods" in r and "about 90 days" in r
    assert f"it fell in {len(falls)} of {len(ms)}" in r
    assert f"the largest {-worst.change:.1%}" in r


def test_hold_days_flow_from_purchase_case_into_the_sheet():
    d = build_demo(warning_days=3, purchase=PurchaseCase(extra_holding_days=90))
    assert "3-month periods" in risk_row(d)


def test_zero_holding_days_means_no_price_risk_and_no_series_read(fresh_cache, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("series should not be read")
    monkeypatch.setattr(pricemoves, "load_series", boom)
    r = price_risk_text(PurchaseCase(extra_holding_days=0))
    assert "none here" in r and "0 holding days" in r


def test_one_day_hold_still_reads_one_month_periods():
    r = price_risk_text(PurchaseCase(extra_holding_days=1))
    assert "1-month periods" in r and "about 1 day," in r


def test_hold_longer_than_series_says_not_available():
    r = price_risk_text(PurchaseCase(extra_holding_days=400), series([100, 99, 98]))
    assert "Past price moves not available" in r and "too short" in r
    assert r.startswith("The plant carries the price")


# ---- other inputs ----

def test_price_change_input_does_not_change_the_history():
    base = price_risk_text(PurchaseCase())
    assert price_risk_text(PurchaseCase(price_change=-0.05)) == base


def test_fee_does_not_change_the_history():
    assert price_risk_text(PurchaseCase(purchase_fee_rate=0.0)) == price_risk_text(PurchaseCase())


def test_smaller_lot_scales_the_dollars():
    small = replace(SwapCase(), notional_usd=600_000)
    r = price_risk_text(PurchaseCase(swap=small))
    assert "on this $600,000 lot" in r


def test_largest_fall_above_stoppage_says_so():
    cheap_stop = replace(SwapCase(), downtime_cost_per_day_usd=1_000)   # 6 days, $6,000
    r = price_risk_text(PurchaseCase(swap=cheap_stop))
    assert "The largest would cost more than the $6,000 stoppage" in r


# ---- invented series: edge cases ----

def test_series_that_never_falls():
    r = price_risk_text(PurchaseCase(), series([100, 101, 102, 102, 103]))
    assert "it did not fall in any of 4 periods" in r
    assert "Not a forecast" in r and "average" not in r


def test_flat_month_is_not_a_fall():
    r = price_risk_text(PurchaseCase(), series([100, 100, 90]))
    assert "it fell in 1 of 2 (50%)" in r
    assert "the average fall was 10.0%" in r and "the largest 10.0%" in r


def test_average_and_largest_on_invented_series():
    r = price_risk_text(PurchaseCase(), series([100, 98, 98 * 0.96, 100]))
    assert "it fell in 2 of 3 (67%)" in r
    assert "the average fall was 3.0%" in r
    assert "the largest 4.0% (2020-02 to 2020-03, about $48,000)" in r


def test_tie_for_largest_fall_names_the_first():
    r = price_risk_text(PurchaseCase(), series([100, 95, 100, 95]))
    assert "the largest 5.0% (2020-01 to 2020-02" in r


def test_broken_series_is_not_available_not_a_crash():
    r = price_risk_text(PurchaseCase(), [Point("2020-01", 100), Point("2020-03", 90)])
    assert "Past price moves not available" in r and "missing" in r


def test_zero_value_series_is_not_available():
    r = price_risk_text(PurchaseCase(), [Point("2020-01", 100), Point("2020-02", 0)])
    assert "Past price moves not available" in r


def test_missing_file_keeps_demo_running(fresh_cache, monkeypatch):
    def missing(*a, **k):
        raise FileNotFoundError("no such file")
    monkeypatch.setattr(pricemoves, "load_series", missing)
    d = build_demo(warning_days=3)
    r = risk_row(d)
    assert "could not be read" in r and "no such file" in r
    assert "PURCHASE SHEET" in render_text(d)


def test_unreadable_file_reason_falls_back_to_type_name(fresh_cache, monkeypatch):
    def bad(*a, **k):
        raise ValueError("")
    monkeypatch.setattr(pricemoves, "load_series", bad)
    assert "(ValueError)" in price_risk_text(PurchaseCase())


def test_demo_main_runs_with_warning_3(capsys):
    assert demo_mod.main(["--warning", "3"]) == 0
    out = capsys.readouterr().out
    assert "Price risk" in out and "BLS PPI WPU06621201" in out
