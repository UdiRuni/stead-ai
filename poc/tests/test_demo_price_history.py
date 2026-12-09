"""Purchase route (d): past price falls on the demo term sheet, beside the break-evens.

The row must agree with steadpoc.pricemoves (same series, same counting), sit next
to "The loan wins", keep its proxy and floor wording, and never break the demo when
the series is missing, broken or too short."""
from dataclasses import replace

import pytest

from steadpoc import demo as demo_mod
from steadpoc import pricemoves
from steadpoc.demo import (PRICE_HISTORY_LABEL, build_demo, price_history_text, purchase_rows,
                           render_html, render_text, term_sheet_rows)
from steadpoc.economics import SwapCase
from steadpoc.pricemoves import Point
from steadpoc.purchase import PURCHASE, PurchaseCase

SECTION = "Or the plant buys the stock outright (assumptions)"
SERIES = pricemoves.load_series()


def section_rows(demo):
    found = [rows for title, rows in term_sheet_rows(demo.term_sheet, demo.arrival) if title == SECTION]
    assert len(found) == 1
    return found[0]


def row(demo):
    return dict(section_rows(demo)).get(PRICE_HISTORY_LABEL)


def expected_counts(p: PurchaseCase):
    ms = pricemoves.moves(SERIES, pricemoves.months_for_days(p.extra_holding_days))
    hit = pricemoves.falls_beyond(ms, p.breakeven_price_fall)
    return len(hit), len(ms), pricemoves.share(hit, ms)


def series(values, start_year=2020):
    return [Point(f"{start_year + i // 12}-{i % 12 + 1:02d}", v) for i, v in enumerate(values)]


@pytest.fixture
def fresh_cache():
    demo_mod._PRICE_SERIES_CACHE.clear()
    yield
    demo_mod._PRICE_SERIES_CACHE.clear()


# ---- default: agrees with pricemoves ----

def test_default_row_matches_pricemoves_30_day_count():
    r = row(build_demo())
    hit, total, sh = expected_counts(PurchaseCase())
    assert (hit, total) == (8, 93)          # as logged 2026-11-28 for the 30-day hold
    assert f"fell more than the 3.0% break-even in {hit} of {total} 1-month periods ({sh:.0%})" in r
    assert "(9%)" in r


def test_default_row_names_series_window_and_worst_fall():
    r = row(build_demo())
    assert "BLS PPI WPU06621201" in r
    assert f"{SERIES[0].month} to {SERIES[-1].month}" in r
    worst = min(pricemoves.moves(SERIES, 1), key=lambda m: m.change)
    assert f"largest fall {-worst.change:.1%} ({worst.start} to {worst.end})" in r


def test_row_keeps_proxy_floor_and_not_a_forecast_wording():
    r = row(build_demo())
    assert "floor" in r and "Not a forecast" in r and "price index" in r
    assert "—" not in r and "–" not in r


def test_row_sits_between_loan_wins_and_stead_earns():
    labels = [l for l, _ in section_rows(build_demo())]
    i = labels.index(PRICE_HISTORY_LABEL)
    assert labels[i - 1] == "The loan wins"
    assert labels[i + 1] == "stead.ai earns"


def test_break_even_in_row_is_the_one_in_loan_wins_row():
    rows = dict(section_rows(build_demo()))
    fall = PurchaseCase().breakeven_price_fall
    assert f"{fall:.1%}" in rows["The loan wins"]
    assert f"the {fall:.1%} break-even" in rows[PRICE_HISTORY_LABEL]


def test_published_loan_numbers_untouched():
    rows = {l: v for _, sec in term_sheet_rows(build_demo().term_sheet) for l, v in sec}
    assert rows["Total"] == "$68,000"


# ---- holding periods and fee ----

def test_90_day_hold_uses_three_month_periods():
    p = PurchaseCase(extra_holding_days=90)
    hit, total, sh = expected_counts(p)
    assert (hit, total) == (32, 91)
    t = price_history_text(p)
    assert f"in 32 of 91 3-month periods ({sh:.0%})" in t
    assert f"{p.breakeven_price_fall:.1%} break-even" in t


def test_demo_hold_days_flag_reaches_the_row(capsys):
    demo_mod.main(["--hold-days", "90"])
    out = capsys.readouterr().out
    assert "32 of 91 3-month periods" in out


def test_direct_purchase_uses_its_own_higher_break_even():
    p = PurchaseCase(purchase_fee_rate=0.0)
    hit, total, _ = expected_counts(p)
    t = price_history_text(p)
    assert f"{p.breakeven_price_fall:.1%} break-even" in t
    assert f"in {hit} of {total} " in t
    assert hit == 3


def test_zero_holding_days_reads_one_month():
    p = PurchaseCase(extra_holding_days=0)
    t = price_history_text(p)
    assert t is not None and "1-month periods" in t


def test_price_move_flag_does_not_change_the_history():
    base = price_history_text(PurchaseCase())
    moved = PurchaseCase(price_change=-0.05)
    assert moved.cheaper_route != PURCHASE      # the loan now wins
    assert price_history_text(moved) == base     # break-even ignores the move itself


# ---- when the row does not apply ----

@pytest.mark.parametrize("kw", [{"has_cash": False}, {"has_room": False}])
def test_no_row_when_buying_is_not_possible(kw):
    p = PurchaseCase(**kw)
    assert p.purchase_blockers
    assert price_history_text(p) is None
    assert PRICE_HISTORY_LABEL not in dict(purchase_rows(p))


def test_no_cash_flag_drops_the_row():
    d = build_demo(purchase=PurchaseCase(has_cash=False))
    assert row(d) is None


def test_no_row_when_stock_covers_the_delay():
    case = replace(SwapCase(), delay_days=4)
    assert case.downtime_days == 0
    p = PurchaseCase(swap=case)
    assert price_history_text(p) is None
    assert PRICE_HISTORY_LABEL not in dict(purchase_rows(p))


def test_break_even_at_or_below_zero_says_not_needed():
    p = PurchaseCase(storage_usd_per_teu_day=200)
    assert p.breakeven_price_fall <= 0
    t = price_history_text(p)
    assert t.startswith("Not needed here") and "%" not in t


def test_purchase_sheet_on_short_warning_has_no_history_row():
    d = build_demo(warning_days=3)
    assert d.purchase_sheet is not None
    assert PRICE_HISTORY_LABEL not in render_text(d)


# ---- invented series: exact counting ----

def test_invented_series_counts_only_falls_past_break_even():
    p = PurchaseCase()
    f = p.breakeven_price_fall
    vals = [100.0, 100 * (1 - 2 * f), 100 * (1 - 2 * f) * (1 - f / 2), 100.0, 100.0 * (1 - 3 * f)]
    t = price_history_text(p, series(vals))
    assert "in 2 of 4 1-month periods (50%)" in t
    assert f"largest fall {3 * f:.1%}" in t


def test_invented_series_with_rises_only_counts_zero():
    t = price_history_text(PurchaseCase(), series([100, 101, 102, 103]))
    assert "in 0 of 3 1-month periods (0%)" in t


def test_series_too_short_for_the_hold():
    p = PurchaseCase(extra_holding_days=90)
    t = price_history_text(p, series([100, 99]))
    assert t.startswith("Not available") and "too short" in t and "90 days" in t


def test_series_exactly_long_enough_for_the_hold():
    p = PurchaseCase(extra_holding_days=90)
    t = price_history_text(p, series([100, 99, 98, 90]))
    assert "in 1 of 1 3-month periods (100%)" in t


def test_broken_series_says_not_available():
    pts = [Point("2020-01", 100), Point("2020-03", 95)]     # a month missing
    t = price_history_text(PurchaseCase(), pts)
    assert t.startswith("Not available") and "missing" in t


def test_series_with_bad_value_says_not_available():
    t = price_history_text(PurchaseCase(), [Point("2020-01", 100), Point("2020-02", 0)])
    assert t.startswith("Not available") and "above 0" in t


# ---- the stored file missing or broken: the demo carries on ----

def test_missing_file_does_not_break_the_demo(monkeypatch, fresh_cache):
    def boom(*a, **k):
        raise FileNotFoundError("no such file")
    monkeypatch.setattr(pricemoves, "load_series", boom)
    d = build_demo()
    r = row(d)
    assert r.startswith("Not available: the public price series could not be read")
    assert "no such file" in r
    rows = {l: v for _, sec in term_sheet_rows(d.term_sheet) for l, v in sec}
    assert rows["Total"] == "$68,000"
    assert PRICE_HISTORY_LABEL in render_text(d)


def test_rejected_file_does_not_break_the_demo(monkeypatch, fresh_cache):
    def bad(*a, **k):
        raise ValueError("price series rejected: row 3: duplicate month")
    monkeypatch.setattr(pricemoves, "load_series", bad)
    assert "duplicate month" in row(build_demo())


def test_series_is_read_once_per_process(monkeypatch, fresh_cache):
    calls = []

    def counting(*a, **k):
        calls.append(1)
        return SERIES
    monkeypatch.setattr(pricemoves, "load_series", counting)
    assert row(build_demo()) is not None
    assert row(build_demo(purchase=PurchaseCase(extra_holding_days=60))) is not None
    assert len(calls) == 1


# ---- rendering ----

def test_text_and_html_both_carry_the_row():
    d = build_demo()
    r = row(d)
    assert PRICE_HISTORY_LABEL in render_text(d)
    html = render_html(d)
    assert PRICE_HISTORY_LABEL in html and "WPU06621201" in html
    assert r in render_text(d)


def test_warning_12_still_gives_the_default_text():
    assert render_text(build_demo(warning_days=12)) == render_text(build_demo())
