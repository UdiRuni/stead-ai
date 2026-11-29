"""Warning lead time sensitivity (simulated)."""
from dataclasses import replace

import pytest

from steadpoc import leadtime as lt
from steadpoc.backtest import Month, load_months
from steadpoc.demo import Schedule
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
    return Month(m, on_time, late, "https://example.org/x", "2026-11-29")


# Assumptions tie to the rest of the POC
def test_loan_minimum_matches_simulate_and_demo():
    assert lt.Routes().loan_min_lead_days == Assumptions().min_lead_days_to_act == -Schedule().bind == 8


def test_default_warnings_are_the_ones_the_ceo_asked_for():
    assert lt.WARNINGS == (3, 5, 8, 12)


def test_sensitivity_covers_the_48_to_72_hour_lag():
    assert 2 in lt.SENSITIVITY_WARNINGS and 3 in lt.SENSITIVITY_WARNINGS
    assert lt.Routes().purchase_min_lead_days in lt.PURCHASE_MIN_SENSITIVITY


def test_every_outcome_has_a_label():
    assert set(lt.LABELS) == set(lt.OUTCOMES)
    assert len(set(lt.LABELS.values())) == len(lt.OUTCOMES)


# Routes validation
@pytest.mark.parametrize("bad", [-1, 2.5, "3", None, True])
def test_routes_reject_bad_days(bad):
    with pytest.raises(ValueError):
        lt.Routes(loan_min_lead_days=bad)
    with pytest.raises(ValueError):
        lt.Routes(purchase_min_lead_days=bad)


def test_routes_accept_zero():
    assert lt.Routes(0, 0).loan_min_lead_days == 0


# classify: the core rule
@pytest.mark.parametrize("w", [8, 9, 12, 30])
def test_loan_binds_from_eight_days(w):
    assert lt.classify(delay([lot()]), w) == lt.LOAN_BINDS


@pytest.mark.parametrize("w", [3, 4, 5, 6, 7])
def test_purchase_only_between_three_and_eight(w):
    assert lt.classify(delay([lot()]), w) == lt.PURCHASE_ONLY


@pytest.mark.parametrize("w", [0, 1, 2])
def test_too_little_warning_below_three(w):
    assert lt.classify(delay([lot()]), w) == lt.TOO_LITTLE_WARNING


def test_too_little_warning_even_without_stock():
    assert lt.classify(delay([]), 2) == lt.TOO_LITTLE_WARNING


def test_no_stock_when_feed_empty():
    for w in (3, 8, 12):
        assert lt.classify(delay([]), w) == lt.NO_STOCK


def test_stock_that_frees_after_t_is_too_late():
    d = delay([lot(days=5)])
    assert lt.classify(d, 3) == lt.NO_STOCK
    assert lt.classify(d, 4) == lt.NO_STOCK
    assert lt.classify(d, 5) == lt.PURCHASE_ONLY
    assert lt.classify(d, 8) == lt.LOAN_BINDS


def test_stock_freeing_on_the_bind_day_counts():
    assert lt.classify(delay([lot(days=8)]), 8) == lt.LOAN_BINDS


def test_partial_lot_is_not_enough():
    assert lt.classify(delay([lot(teu=20)]), 12) == lt.NO_STOCK


def test_partial_lots_from_one_distributor_combine():
    assert lt.classify(delay([lot(teu=20), lot(teu=20)]), 12) == lt.LOAN_BINDS


def test_partial_lots_never_combine_across_distributors():
    d = delay([lot(teu=20, distributor="Hub A"), lot(teu=20, distributor="Hub B")])
    assert lt.classify(d, 12) == lt.NO_STOCK


def test_tie_between_distributors_still_one_answer():
    d = delay([lot(distributor="Hub B"), lot(distributor="Hub A")])
    assert lt.classify(d, 12) == lt.LOAN_BINDS
    assert lt.classify(d, 4) == lt.PURCHASE_ONLY


def test_wrong_grade_or_port_is_no_stock():
    other = ("Borealis", "Schwechat", "HD120MO")
    assert lt.classify(delay([lot(grade=other)]), 12) == lt.NO_STOCK
    assert lt.classify(delay([lot(port="Antwerp")]), 12) == lt.NO_STOCK


def test_fewer_lots_free_as_warning_shrinks():
    d = delay([lot(teu=20, days=0), lot(teu=20, days=6)])
    assert lt.classify(d, 5) == lt.NO_STOCK
    assert lt.classify(d, 6) == lt.PURCHASE_ONLY


# classify: inputs
def test_delay_shorter_than_stock_is_refused():
    with pytest.raises(ValueError):
        lt.classify(delay([lot()], delay_days=5, safety=5), 12)
    with pytest.raises(ValueError):
        lt.classify(delay([lot()], delay_days=3, safety=10), 12)


@pytest.mark.parametrize("bad", [-1, 2.5, True, "8"])
def test_bad_warning_refused(bad):
    with pytest.raises(ValueError):
        lt.classify(delay([lot()]), bad)


def test_zero_safety_stock_is_fine():
    assert lt.classify(delay([lot()], delay_days=1, safety=0), 12) == lt.LOAN_BINDS


# classify: other route timings
def test_purchase_needing_more_than_loan():
    r = lt.Routes(loan_min_lead_days=4, purchase_min_lead_days=6)
    assert lt.classify(delay([lot()]), 3, r) == lt.TOO_LITTLE_WARNING
    assert lt.classify(delay([lot()]), 4, r) == lt.LOAN_BINDS


def test_zero_minimums_act_at_t():
    assert lt.classify(delay([lot()]), 0, lt.Routes(0, 0)) == lt.LOAN_BINDS


def test_equal_minimums_leave_no_purchase_only_band():
    r = lt.Routes(5, 5)
    assert lt.classify(delay([lot()]), 4, r) == lt.TOO_LITTLE_WARNING
    assert lt.classify(delay([lot()]), 5, r) == lt.LOAN_BINDS


# classify: economics
def test_cheap_downtime_makes_loan_not_worth_it_but_purchase_may_be():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=10_000)   # 6 days: $60,000 < $68,000
    # purchase: 2% fee + 30 days at 8% on $1.2M, about $31,900 < $60,000
    assert lt.classify(delay([lot()]), 12, swap=swap) == lt.PURCHASE_ONLY


def test_nothing_worth_it_when_downtime_is_free():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=0)
    assert lt.classify(delay([lot()]), 12, swap=swap) == lt.NOT_WORTH_IT
    assert lt.classify(delay([lot()]), 4, swap=swap) == lt.NOT_WORTH_IT


def test_loan_not_worth_it_and_purchase_not_yet_possible():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=10_000)
    r = lt.Routes(loan_min_lead_days=4, purchase_min_lead_days=6)
    assert lt.classify(delay([lot()]), 5, r, swap=swap) == lt.TOO_LITTLE_WARNING


def test_expensive_purchase_leaves_only_the_loan():
    p = replace(PurchaseCase(), spot_premium=1.0)     # spot at twice the price
    assert lt.classify(delay([lot()]), 12, purchase=p) == lt.LOAN_BINDS
    assert lt.classify(delay([lot()]), 4, purchase=p) == lt.NOT_WORTH_IT


def test_worked_case_untouched():
    c = SwapCase()
    assert (c.delay_days, c.safety_stock_days, c.swap_cost_usd) == (11, 5, 68_000)


# draw_delays
def test_draw_only_delays_that_outrun_stock():
    ds = lt.draw_delays(Assumptions(shipments=500))
    assert ds and all(d.stockout_days > 0 for d in ds)
    assert all(d.need.teu in (20, 40) and d.stock for d in ds)


def test_draw_is_deterministic():
    assert lt.draw_delays(Assumptions(shipments=200)) == lt.draw_delays(Assumptions(shipments=200))


def test_draw_none_when_all_on_time():
    assert lt.draw_delays(Assumptions(on_time_share=1.0)) == []


def test_draw_none_with_zero_shipments():
    assert lt.draw_delays(Assumptions(shipments=0)) == []


def test_draw_close_to_simulate_alert_count():
    from steadpoc.simulate import run
    a = Assumptions()
    n, alerts = len(lt.draw_delays(a)), run(a).alerts
    assert abs(n - alerts) <= 0.25 * alerts


# count and study
def test_counts_add_up_to_delays():
    ds = lt.draw_delays(Assumptions(shipments=400))
    for w, c in lt.count(ds).items():
        assert sum(c.values()) == len(ds)
        assert set(c) == set(lt.OUTCOMES)


def test_some_swap_never_falls_with_more_warning():
    ds = lt.draw_delays(Assumptions(shipments=1000))
    c = lt.count(ds, warnings=range(0, 16))
    some = [c[w][lt.LOAN_BINDS] + c[w][lt.PURCHASE_ONLY] for w in range(0, 16)]
    assert some == sorted(some)
    loan = [c[w][lt.LOAN_BINDS] for w in range(0, 16)]
    assert loan == sorted(loan)
    assert all(c[w][lt.LOAN_BINDS] == 0 for w in range(0, 8))
    assert all(c[w][lt.PURCHASE_ONLY] == 0 for w in range(8, 16))


def test_study_skips_months_without_lateness():
    months = [month("2025-01"), Month("2025-02", 0.5, None, "https://e.org", "x"), month("2025-03")]
    s = lt.study(months, base=Assumptions(shipments=200))
    assert [m.month for m in s.months] == ["2025-01", "2025-03"]
    assert len(s.skipped) == 1


def test_study_refuses_empty_or_repeated_warnings():
    with pytest.raises(ValueError):
        lt.study([month()], warnings=())
    with pytest.raises(ValueError):
        lt.study([month()], warnings=(3, 3))


def test_study_no_months():
    s = lt.study([])
    assert s.delays == 0 and s.share(3, lt.LOAN_BINDS) is None
    assert s.month_range(3, lt.LOAN_BINDS) is None
    assert "no delays" in lt.report(s)


def test_study_all_on_time_months():
    s = lt.study([month(on_time=1.0)], base=Assumptions(shipments=100))
    assert s.delays == 0 and "no delays" in lt.report(s)


def test_study_uses_backtest_seeds():
    months = [month("2025-01"), month("2025-02")]
    base = Assumptions(shipments=300)
    s = lt.study(months, base=base)
    again = lt.draw_delays(replace(base, on_time_share=0.5, mean_lateness_days=6.0, seed=base.seed + 1))
    assert s.months[1].delays == len(again)


def test_month_range_inside_zero_and_one():
    s = lt.study(load_months(), base=Assumptions(shipments=300))
    for w in s.warnings:
        lo, hi = s.month_range(w, lt.LOAN_BINDS)
        assert 0 <= lo <= hi <= 1


# On the public file
STUDY = lt.study(load_months())


def test_public_study_replays_usable_months():
    usable = [m for m in load_months() if m.usable]
    assert len(STUDY.months) == len(usable) > 12


def test_public_study_headline_shape():
    share = STUDY.share
    assert share(3, lt.LOAN_BINDS) == share(5, lt.LOAN_BINDS) == 0
    assert share(8, lt.PURCHASE_ONLY) == share(12, lt.PURCHASE_ONLY) == 0
    assert share(12, lt.LOAN_BINDS) >= share(8, lt.LOAN_BINDS) > 0.5
    assert 0 < share(3, lt.PURCHASE_ONLY) <= share(5, lt.PURCHASE_ONLY)
    assert share(3, lt.NO_STOCK) >= share(12, lt.NO_STOCK)


def test_shares_sum_to_one():
    for w in STUDY.warnings:
        assert sum(STUDY.share(w, o) for o in lt.OUTCOMES) == pytest.approx(1)


# report and command line
def test_report_is_labelled_simulated_and_names_assumptions():
    text = lt.report(STUDY)
    assert text.startswith("SIMULATED")
    for phrase in ("not sourced", "T-8", "cash and room", "free by T", "Assumptions, not evidence"):
        assert phrase in text
    assert "\u2014" not in text


def test_report_columns_and_rows():
    text = lt.report(STUDY)
    for w in lt.WARNINGS:
        assert f"{w:>2d} days" in text
    assert "loan binds" in text and "only the purchase works" in text
    assert lt.LABELS[lt.NOT_WORTH_IT] not in text       # empty row hidden


def test_report_shows_not_worth_it_row_when_present():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=0)
    s = lt.study([month()], base=Assumptions(shipments=300), swap=swap)
    assert lt.LABELS[lt.NOT_WORTH_IT] in lt.report(s)


def test_main_prints_sensitivity(capsys):
    assert lt.main([]) == 0
    out = capsys.readouterr().out
    assert "purchase needs 1 day " in out and "purchase needs 5 days" in out
    assert out.startswith("SIMULATED")


def test_main_other_minimums(capsys):
    assert lt.main(["--loan-min", "5", "--purchase-min", "2"]) == 0
    assert "bound by T-5" in capsys.readouterr().out


def test_main_rejects_negative(capsys):
    with pytest.raises(SystemExit):
        lt.main(["--purchase-min", "-1"])
