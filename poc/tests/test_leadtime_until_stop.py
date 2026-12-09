"""Warning lead time, second view: stock that frees before the line stops (simulated).

Backlog item "warning lead time (b)", 2026-12-05. A lot that frees after T but no
later than T plus the plant's safety stock days also counts. Deadlines still count
back from T, costs are as in the strict view, and the strict default is unchanged.
"""
from dataclasses import replace

import pytest

from steadpoc import leadtime as lt
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot, Need
from steadpoc.purchase import PurchaseCase
from steadpoc.simulate import Assumptions

GRADE = ("SABIC", "Geleen", "PP 575P")
NEED = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=0)


def lot(teu=40, days=0, distributor="Hub A", grade=GRADE, port="Rotterdam"):
    return Lot(distributor, *grade, port, teu=teu, days_until_available=days)


def delay(stock=(), delay_days=11, safety=5, need=NEED):
    return lt.Delay(delay_days, safety, need, tuple(stock))


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-12-05")


def stop(d, w, **kw):
    return lt.classify(d, w, until_stop=True, **kw)


# days_stock_may_free
@pytest.mark.parametrize("w,safety,strict,late", [(3, 5, 3, 8), (0, 0, 0, 0), (8, 0, 8, 8), (12, 10, 12, 22)])
def test_days_stock_may_free(w, safety, strict, late):
    d = delay(safety=safety, delay_days=safety + 6)
    assert lt.days_stock_may_free(d, w) == strict
    assert lt.days_stock_may_free(d, w, until_stop=True) == late


# The core rule
def test_lot_freeing_between_t_and_stop_is_rescued_on_short_warning():
    d = delay([lot(days=5)], safety=5)            # frees at T+2 with 3 days warning
    assert lt.classify(d, 3) == lt.NO_STOCK
    assert stop(d, 3) == lt.PURCHASE_ONLY


def test_lot_freeing_between_t_and_stop_lets_the_loan_bind():
    d = delay([lot(days=12)], safety=5)           # frees at T+4 with 8 days warning
    assert lt.classify(d, 8) == lt.NO_STOCK
    assert stop(d, 8) == lt.LOAN_BINDS


def test_lot_freeing_on_the_stop_day_counts():
    d = delay([lot(days=8)], safety=5)            # 3 days warning, stop at day 8
    assert stop(d, 3) == lt.PURCHASE_ONLY


def test_lot_freeing_one_day_after_the_stop_does_not_count():
    d = delay([lot(days=9)], safety=5)
    assert stop(d, 3) == lt.NO_STOCK


def test_zero_safety_stock_is_the_strict_rule():
    d = delay([lot(days=4)], delay_days=6, safety=0)
    for w in range(0, 15):
        assert stop(d, w) == lt.classify(d, w)


def test_too_little_warning_stays_too_little_even_with_stock_until_the_stop():
    d = delay([lot(days=0)], safety=5)
    for w in (0, 1, 2):
        assert stop(d, w) == lt.TOO_LITTLE_WARNING


def test_stock_free_by_t_gives_the_same_answer_in_both_views():
    d = delay([lot(days=0)])
    for w in range(0, 15):
        assert stop(d, w) == lt.classify(d, w)


def test_no_lot_at_all_is_still_no_stock():
    assert stop(delay([]), 5) == lt.NO_STOCK


@pytest.mark.parametrize("bad_lot", [lot(grade=("SABIC", "Geleen", "PP 576P"), days=4),
                                     lot(port="Antwerp", days=4),
                                     lot(grade=("Borealis", "Geleen", "PP 575P"), days=4),
                                     lot(teu=0, days=4)])
def test_late_view_keeps_identical_grade_and_port_rules(bad_lot):
    assert stop(delay([bad_lot]), 3) == lt.NO_STOCK


# Partial lots and ties between distributors
def test_partial_lots_from_one_distributor_combine_across_t():
    d = delay([lot(teu=20, days=0), lot(teu=20, days=6)], safety=5)    # one free now, one at T+3
    assert lt.classify(d, 3) == lt.NO_STOCK
    assert stop(d, 3) == lt.PURCHASE_ONLY


def test_partial_lots_from_two_distributors_never_combine():
    d = delay([lot(teu=20, days=0, distributor="Hub A"),
               lot(teu=20, days=6, distributor="Hub B")], safety=5)
    assert stop(d, 3) == lt.NO_STOCK


def test_too_small_late_lot_does_not_count():
    d = delay([lot(teu=20, days=6)], safety=5)
    assert stop(d, 3) == lt.NO_STOCK


def test_tie_between_distributors_still_matches():
    d = delay([lot(days=6, distributor="Hub B"), lot(days=6, distributor="Hub A")], safety=5)
    assert stop(d, 3) == lt.PURCHASE_ONLY


# Costs are unchanged by the late view
def test_dear_swap_is_still_not_worth_it():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=0)
    d = delay([lot(days=6)], safety=5)
    assert stop(d, 12, swap=swap) == lt.NOT_WORTH_IT
    assert stop(d, 4, swap=swap) == lt.NOT_WORTH_IT


def test_dear_purchase_is_still_not_worth_it():
    p = replace(PurchaseCase(), spot_premium=1.0)
    assert stop(delay([lot(days=6)], safety=5), 4, purchase=p) == lt.NOT_WORTH_IT


# Validation
@pytest.mark.parametrize("bad", [1, 0, "yes", None])
def test_until_stop_must_be_a_bool(bad):
    with pytest.raises(ValueError):
        lt.classify(delay([lot()]), 5, until_stop=bad)


def test_delay_within_stock_still_refused():
    with pytest.raises(ValueError):
        stop(delay([lot()], delay_days=5, safety=5), 5)


def test_negative_warning_still_refused():
    with pytest.raises(ValueError):
        stop(delay([lot()]), -1)


# Never worse than the strict view, on the simulated draws
def test_late_view_never_turns_a_swap_into_no_swap():
    a = replace(Assumptions(), on_time_share=0.5, mean_lateness_days=6.0, seed=7, shipments=400)
    delays = lt.draw_delays(a)
    assert delays
    swaps = (lt.LOAN_BINDS, lt.PURCHASE_ONLY)
    for d in delays:
        for w in range(0, 15):
            strict, late = lt.classify(d, w), stop(d, w)
            if strict in swaps:
                assert late == strict
            if strict != lt.NO_STOCK:
                assert late == strict          # only "no stock" can change


# Study and report on the public file
STRICT = lt.study(load_months())
LATE = lt.study(load_months(), until_stop=True)


def test_strict_default_is_unchanged():
    assert STRICT.until_stop is False
    assert STRICT.delays == 1652                     # as published in the log, 2026-11-29
    assert round(100 * STRICT.share(3, lt.PURCHASE_ONLY)) == 69
    assert round(100 * STRICT.share(5, lt.PURCHASE_ONLY)) == 78
    assert round(100 * STRICT.share(8, lt.LOAN_BINDS)) == 78
    assert round(100 * STRICT.share(12, lt.LOAN_BINDS)) == 85


def test_late_study_judges_the_same_delays():
    assert LATE.until_stop is True
    assert LATE.delays == STRICT.delays
    assert [m.delays for m in LATE.months] == [m.delays for m in STRICT.months]


def test_late_study_shares_sum_to_one():
    for w in LATE.warnings:
        assert sum(LATE.share(w, o) for o in lt.OUTCOMES) == pytest.approx(1)


def test_late_study_gains_on_short_warning_and_never_loses():
    for w in LATE.warnings:
        assert LATE.share(w, lt.NO_STOCK) <= STRICT.share(w, lt.NO_STOCK)
        assert lt._swap_share(LATE, w) >= lt._swap_share(STRICT, w)
    assert lt._swap_share(LATE, 3) > lt._swap_share(STRICT, 3)


def test_no_gain_at_twelve_days_with_the_invented_stock_model():
    # every invented lot frees by day 12, so at 12 days the strict rule already sees all
    assert LATE.total(12, lt.NO_STOCK) == STRICT.total(12, lt.NO_STOCK)


def test_route_shape_is_kept():
    assert LATE.share(3, lt.LOAN_BINDS) == LATE.share(5, lt.LOAN_BINDS) == 0
    assert LATE.share(8, lt.PURCHASE_ONLY) == LATE.share(12, lt.PURCHASE_ONLY) == 0


def test_until_stop_lines_need_matching_studies():
    other = lt.study(load_months(), warnings=(3, 5), until_stop=True)
    with pytest.raises(ValueError):
        lt.until_stop_lines(STRICT, other)
    with pytest.raises(ValueError):
        lt.until_stop_lines(LATE, STRICT)                    # wrong order
    with pytest.raises(ValueError):
        lt.until_stop_lines(STRICT, STRICT)                  # second not late
    routes = lt.study(load_months(), routes=lt.Routes(8, 2), until_stop=True)
    with pytest.raises(ValueError):
        lt.until_stop_lines(STRICT, routes)


def test_until_stop_lines_on_empty_studies():
    s = lt.study([], base=Assumptions(shipments=10))
    late = lt.study([], base=Assumptions(shipments=10), until_stop=True)
    lines = lt.until_stop_lines(s, late)
    assert any("no delays" in line for line in lines)


def test_report_shows_second_view_only_when_given():
    plain = lt.report(STRICT)
    both = lt.report(STRICT, until_stop=LATE)
    header = "before the line stops also counts"
    assert header not in plain
    assert header in both
    assert both.startswith(plain.split("\nRead:")[0])          # first view unchanged
    assert "gain over free by T" in both and "no stock before the stop" in both
    assert "\u2014" not in both


def test_report_gain_row_matches_the_shares():
    text = lt.report(STRICT, until_stop=LATE)
    row = next(line for line in text.splitlines() if line.startswith("gain over free by T"))
    for w in LATE.warnings:
        gain = round(100 * (lt._swap_share(LATE, w) - lt._swap_share(STRICT, w)))
        assert f"{gain:+d} pt" in row


def test_main_prints_both_views(capsys):
    assert lt.main([]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED")
    assert "no stock free by T" in out and "no stock before the stop" in out


def test_main_second_view_follows_the_route_flags(capsys):
    assert lt.main(["--purchase-min", "5"]) == 0
    out = capsys.readouterr().out
    late_part = out.split("before the line stops also counts")[1]
    purchase_row = next(l for l in late_part.splitlines() if l.startswith("only the purchase works"))
    assert purchase_row.split()[4] == "0%"                 # 3 days of warning, purchase needs 5


def test_single_month_late_study_runs():
    s = lt.study([month()], base=Assumptions(shipments=300), until_stop=True)
    assert s.until_stop and len(s.months) == 1
