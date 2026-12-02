"""Paid hold on port stock (simulated)."""
from dataclasses import replace

import pytest

from steadpoc import holds as h
from steadpoc import leadtime as lt
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot, Need
from steadpoc.purchase import PurchaseCase
from steadpoc.simulate import Assumptions

GRADE = ("SABIC", "Geleen", "PP 575P")
OTHER = ("Borealis", "Schwechat", "HD120MO")
NEED = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=0)
TERMS = h.HoldTerms()
SMALL = Assumptions(shipments=150)


def lot(teu=40, days=0, distributor="Hub A", grade=GRADE, port="Rotterdam"):
    return Lot(distributor, *grade, port, teu=teu, days_until_available=days)


def ship(stock=(lot(),), delay=11, safety=5, estimate=None, need=NEED):
    return h.Shipment(delay, safety, delay if estimate is None else estimate, need, tuple(stock))


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-12-02")


# Terms and their checks
def test_defaults_are_the_labelled_assumptions():
    assert TERMS.hold_lead_days == 12
    assert TERMS.signal_error_sd_days == 3
    assert TERMS.trigger_margin_days == 0
    assert TERMS.hold_fee_rate == 0.0025
    assert TERMS.loan_papers_during_hold is False


def test_default_warnings_match_the_lead_time_study():
    assert h.WARNINGS == lt.WARNINGS == (3, 5, 8, 12)


def test_signal_sensitivity_includes_a_perfect_signal():
    assert 0 in h.SIGNAL_SD_SENSITIVITY


@pytest.mark.parametrize("kwargs", [
    {"hold_lead_days": -1}, {"hold_lead_days": 2.5}, {"hold_lead_days": True},
    {"trigger_margin_days": 1.5}, {"trigger_margin_days": False},
    {"signal_error_sd_days": -0.1}, {"signal_error_sd_days": True},
    {"hold_fee_rate": -0.01}, {"hold_fee_rate": 1}, {"hold_fee_rate": True},
])
def test_bad_terms_are_refused(kwargs):
    with pytest.raises(ValueError):
        h.HoldTerms(**kwargs)


def test_negative_margin_is_allowed_and_holds_less():
    s = ship(delay=6, safety=5, estimate=6)
    assert h.hold_triggered(s, h.HoldTerms(trigger_margin_days=0))
    assert not h.hold_triggered(s, h.HoldTerms(trigger_margin_days=-1))


def test_zero_fee_and_zero_lead_are_allowed():
    h.HoldTerms(hold_lead_days=0, hold_fee_rate=0.0, signal_error_sd_days=0)


@pytest.mark.parametrize("delay,safety", [(-1, 5), (5, -1)])
def test_negative_shipment_values_are_refused(delay, safety):
    with pytest.raises(ValueError):
        h.Shipment(delay, safety, 0, NEED, ())


# Fees
def test_fee_is_a_share_of_held_value_at_the_worked_case_price():
    assert h.held_value_usd(NEED) == pytest.approx(1_200_000)
    assert h.hold_fee_usd(NEED) == pytest.approx(3_000)
    assert h.hold_fee_usd(replace(NEED, teu=20)) == pytest.approx(1_500)


def test_fee_follows_the_rate():
    assert h.hold_fee_usd(NEED, h.HoldTerms(hold_fee_rate=0.01)) == pytest.approx(12_000)
    assert h.hold_fee_usd(NEED, h.HoldTerms(hold_fee_rate=0.0)) == 0


# Trigger
def test_hold_triggers_only_when_estimate_passes_the_stock():
    assert h.hold_triggered(ship(delay=0, safety=5, estimate=6))
    assert not h.hold_triggered(ship(delay=20, safety=5, estimate=5))


def test_margin_holds_earlier():
    s = ship(delay=0, safety=5, estimate=4)
    assert not h.hold_triggered(s)
    assert h.hold_triggered(s, h.HoldTerms(trigger_margin_days=2))


# route_for agrees with the lead time study when there is no hold
@pytest.mark.parametrize("w", range(0, 15))
def test_route_without_hold_agrees_with_leadtime(w):
    delays = lt.draw_delays(replace(SMALL, seed=7))
    assert delays
    for d in delays:
        match = lt.find_match(replace(d.need, days_until_needed=w), list(d.stock))
        got = h.route_for(d, w, match, w >= 8, True)
        assert got == lt.classify(d, w)


def test_route_refuses_delays_that_do_not_outrun_stock():
    with pytest.raises(ValueError):
        h.route_for(lt.Delay(5, 5, NEED, ()), 5, None, False, True)


@pytest.mark.parametrize("w", [-1, 2.0, True])
def test_route_refuses_bad_warning(w):
    with pytest.raises(ValueError):
        h.route_for(lt.Delay(11, 5, NEED, ()), w, None, False, True)


def test_loan_only_plant_with_short_warning_has_no_route():
    d = lt.Delay(11, 5, NEED, (lot(),))
    assert h.route_for(d, 3, object(), False, False) == lt.TOO_LITTLE_WARNING


def test_too_little_warning_is_reported_before_missing_stock():
    d = lt.Delay(11, 5, NEED, ())
    assert h.route_for(d, 1, None, False, True) == lt.TOO_LITTLE_WARNING
    assert h.route_for(d, 3, None, False, True) == lt.NO_STOCK


def test_not_worth_it_when_the_stoppage_is_tiny():
    swap = replace(SwapCase(), downtime_cost_per_day_usd=1.0)
    d = lt.Delay(6, 5, NEED, (lot(),))
    assert h.route_for(d, 12, object(), True, True, swap=swap) == lt.NOT_WORTH_IT


# judge: the hold's two effects
def test_hold_keeps_a_lot_that_frees_after_short_warning():
    s = ship(stock=(lot(days=5),))
    j = h.judge(s, 3, can_buy=True)
    assert j.without_hold == lt.NO_STOCK
    assert j.with_hold == lt.PURCHASE_ONLY
    assert j.hold_placed and not j.hold_released
    assert j.fee_usd == pytest.approx(3_000)


def test_lot_freeing_after_the_hold_date_is_not_held():
    s = ship(stock=(lot(days=13),))
    j = h.judge(s, 3, can_buy=True)
    assert not j.hold_placed and j.fee_usd == 0
    assert j.with_hold == j.without_hold == lt.NO_STOCK


def test_lot_freeing_exactly_on_the_hold_lead_is_held():
    j = h.judge(ship(stock=(lot(days=12),)), 5, can_buy=True)
    assert j.hold_placed and j.with_hold == lt.PURCHASE_ONLY


def test_hold_does_not_shorten_the_loan_paperwork():
    s = ship(stock=(lot(),))
    j = h.judge(s, 5, can_buy=False)
    assert j.hold_placed
    assert j.without_hold == j.with_hold == lt.TOO_LITTLE_WARNING


def test_loan_papers_during_the_hold_open_the_loan_on_short_warning():
    s = ship(stock=(lot(days=5),))
    terms = h.HoldTerms(loan_papers_during_hold=True)
    j = h.judge(s, 3, can_buy=False, terms=terms)
    assert j.without_hold == lt.TOO_LITTLE_WARNING
    assert j.with_hold == lt.LOAN_BINDS


def test_loan_papers_need_the_hold_itself_to_be_early_enough():
    terms = h.HoldTerms(hold_lead_days=7, loan_papers_during_hold=True)
    j = h.judge(ship(), 3, can_buy=False, terms=terms)
    assert j.hold_placed and j.with_hold == lt.TOO_LITTLE_WARNING


def test_released_hold_pays_the_fee_and_has_no_route():
    s = ship(delay=2, safety=5, estimate=9)
    j = h.judge(s, 3, can_buy=True)
    assert j.hold_placed and j.hold_released
    assert j.without_hold is None and j.with_hold is None
    assert j.fee_usd == pytest.approx(3_000)
    assert j.stoppage_usd == 0


def test_on_time_shipment_can_still_be_held_and_released():
    j = h.judge(ship(delay=0, safety=0, estimate=4), 3, can_buy=True)
    assert j.hold_released


def test_no_stock_means_no_hold_and_no_fee_even_on_a_false_alarm():
    j = h.judge(ship(stock=(lot(grade=OTHER),), delay=0, estimate=20), 3, can_buy=True)
    assert not j.hold_placed and not j.hold_released and j.fee_usd == 0


def test_missed_signal_falls_back_to_no_hold():
    s = ship(stock=(lot(days=5),), estimate=0)
    j = h.judge(s, 3, can_buy=True)
    assert not j.hold_placed and j.with_hold == j.without_hold == lt.NO_STOCK


@pytest.mark.parametrize("w", [12, 13, 20])
def test_hold_no_earlier_than_certainty_adds_nothing(w):
    s = ship(stock=(lot(days=5),))
    j = h.judge(s, w, can_buy=True)
    assert not j.hold_placed and j.with_hold == j.without_hold


def test_partial_lots_from_one_distributor_are_held_together():
    s = ship(stock=(lot(teu=20, days=5), lot(teu=20, days=12)))
    j = h.judge(s, 3, can_buy=True)
    assert j.with_hold == lt.PURCHASE_ONLY


def test_partial_lots_split_across_distributors_are_not_a_hold():
    s = ship(stock=(lot(teu=20, days=5), lot(teu=20, days=5, distributor="Hub B")))
    j = h.judge(s, 3, can_buy=True)
    assert not j.hold_placed


def test_ties_between_distributors_still_give_one_hold():
    s = ship(stock=(lot(days=5), lot(days=5, distributor="Hub B")))
    j = h.judge(s, 3, can_buy=True)
    assert j.hold_placed and j.fee_usd == pytest.approx(3_000)


def test_stoppage_is_the_worked_case_rate():
    j = h.judge(ship(), 3, can_buy=True)
    assert j.stoppage_usd == pytest.approx(6 * 180_000)


def test_zero_safety_stock_one_day_late_is_a_delay():
    j = h.judge(ship(delay=1, safety=0, estimate=1), 3, can_buy=True)
    assert j.without_hold is not None


# Tally
def test_tally_counts_and_fees():
    ships = [ship(stock=(lot(days=5),)),             # extra swap through the hold
             ship(delay=2, safety=5, estimate=9),    # released
             ship(stock=(lot(),))]                   # saved either way, hold converted
    t = h.tally(ships, 3, True)
    assert t.shipments == 3 and t.delays == 2
    assert t.saved_without == 1 and t.saved_with == 2 and t.extra_swaps == 1
    assert t.holds == 3 and t.released == 1
    assert t.fees_released_usd == pytest.approx(3_000)
    assert t.fees_converted_usd == pytest.approx(6_000)
    assert t.fees_per_extra_swap_usd == pytest.approx(9_000)
    assert t.stoppage_avoided_per_extra_swap_usd == pytest.approx(6 * 180_000)


def test_tally_with_no_extra_swaps_gives_none_not_a_division_error():
    t = h.tally([ship(delay=2, safety=5, estimate=9)], 3, True)
    assert t.extra_swaps == 0
    assert t.fees_per_extra_swap_usd is None
    assert t.stoppage_avoided_per_extra_swap_usd is None


def test_empty_tally():
    t = h.tally([], 3, True)
    assert t.shipments == t.delays == t.holds == 0


def test_merge_adds_everything():
    a = h.tally([ship(stock=(lot(days=5),))], 3, True)
    b = h.tally([ship(delay=2, safety=5, estimate=9)], 3, True)
    a.merge(b)
    assert (a.shipments, a.delays, a.holds, a.released) == (2, 1, 2, 1)
    assert a.outcomes_with == {lt.PURCHASE_ONLY: 1}


# Drawing shipments
def test_draw_is_reproducible():
    assert h.draw_shipments(SMALL) == h.draw_shipments(SMALL)


def test_draw_covers_every_shipment_on_time_or_late():
    ships = h.draw_shipments(SMALL)
    assert len(ships) == SMALL.shipments
    assert any(s.delay_days == 0 for s in ships) and any(s.delay_days > 0 for s in ships)


def test_signal_error_changes_estimates_only():
    a = h.draw_shipments(SMALL, h.HoldTerms(signal_error_sd_days=0))
    b = h.draw_shipments(SMALL, h.HoldTerms(signal_error_sd_days=5))
    assert [(x.delay_days, x.safety_stock_days, x.need, x.stock) for x in a] == \
           [(x.delay_days, x.safety_stock_days, x.need, x.stock) for x in b]
    assert all(x.estimated_delay_days == x.delay_days for x in a)
    assert any(x.estimated_delay_days != x.delay_days for x in b)


def test_estimates_are_never_negative():
    ships = h.draw_shipments(SMALL, h.HoldTerms(signal_error_sd_days=20))
    assert all(s.estimated_delay_days >= 0 for s in ships)


def test_all_on_time_month_has_no_delays():
    ships = h.draw_shipments(replace(SMALL, on_time_share=1.0))
    assert all(s.delay_days == 0 for s in ships)


def test_late_share_close_to_public_figure():
    ships = h.draw_shipments(replace(SMALL, shipments=2000, on_time_share=0.5))
    late = sum(s.delay_days > 0 for s in ships) / len(ships)
    assert 0.45 < late < 0.55


# Properties over many simulated shipments
@pytest.mark.parametrize("w", [0, 2, 3, 5, 8, 11])
@pytest.mark.parametrize("can_buy", [True, False])
def test_a_hold_never_loses_a_swap(w, can_buy):
    for s in h.draw_shipments(replace(SMALL, seed=3)):
        j = h.judge(s, w, can_buy)
        if j.without_hold in h.SAVED:
            assert j.with_hold in h.SAVED


@pytest.mark.parametrize("w", [3, 5, 8])
def test_perfect_signal_never_releases_a_hold(w):
    ships = h.draw_shipments(SMALL, h.HoldTerms(signal_error_sd_days=0))
    t = h.tally(ships, w, True, h.HoldTerms(signal_error_sd_days=0))
    assert t.released == 0


def test_bigger_margin_never_saves_fewer_or_releases_fewer():
    ships = h.draw_shipments(replace(SMALL, seed=5))
    narrow = h.tally(ships, 3, True, h.HoldTerms(trigger_margin_days=0))
    wide = h.tally(ships, 3, True, h.HoldTerms(trigger_margin_days=3))
    assert wide.saved_with >= narrow.saved_with
    assert wide.released >= narrow.released
    assert wide.saved_without == narrow.saved_without


def test_zero_fee_means_zero_fees_but_same_swaps():
    ships = h.draw_shipments(SMALL)
    free = h.tally(ships, 3, True, h.HoldTerms(hold_fee_rate=0.0))
    paid = h.tally(ships, 3, True)
    assert free.fees_released_usd == free.fees_converted_usd == 0
    assert free.saved_with == paid.saved_with


# Study over months
def test_study_skips_unusable_months_and_replays_the_rest():
    months = [month("2025-01"), "not a month", month("2025-02")]
    s = h.study(months, base=SMALL, warnings=(3, 12))
    assert s.months == ("2025-01", "2025-02") and s.skipped == 1
    assert s.shipments == 2 * SMALL.shipments
    assert set(s.results) == {(3, True), (3, False), (12, True), (12, False)}


def test_study_at_twelve_days_hold_and_no_hold_match():
    s = h.study([month()], base=SMALL, warnings=(12,))
    for cb in (True, False):
        t = s.results[(12, cb)]
        assert t.saved_with == t.saved_without and t.holds == 0


@pytest.mark.parametrize("warnings", [(), (3, 3), (-1,), (2.5,)])
def test_study_refuses_bad_warnings(warnings):
    with pytest.raises(ValueError):
        h.study([month()], base=SMALL, warnings=warnings)


def test_study_with_no_months():
    s = h.study([], base=SMALL)
    assert s.months == () and s.shipments == 0
    assert "no delays" in h.report(s)


def test_loan_only_plant_saves_nothing_below_eight_days_without_papers():
    s = h.study([month()], base=SMALL, warnings=(3, 5))
    for w in (3, 5):
        assert s.results[(w, False)].saved_without == 0
        assert s.results[(w, False)].saved_with == 0


def test_study_uses_the_same_seeds_as_the_backtest():
    months = [month("2025-01"), month("2025-02")]
    s = h.study(months, base=SMALL, warnings=(3,))
    a0 = replace(SMALL, on_time_share=0.5, mean_lateness_days=6.0, seed=SMALL.seed)
    a1 = replace(a0, seed=SMALL.seed + 1)
    expected = h.tally(h.draw_shipments(a0), 3, True)
    expected.merge(h.tally(h.draw_shipments(a1), 3, True))
    got = s.results[(3, True)]
    assert (got.delays, got.saved_with, got.holds) == (expected.delays, expected.saved_with, expected.holds)


# Report
def _report():
    months = [month("2025-01"), month("2025-02")]
    s = h.study(months, base=SMALL)
    papers = h.study(months, base=SMALL, terms=h.HoldTerms(loan_papers_during_hold=True))
    sens = {sd: h.study(months, base=SMALL, terms=h.HoldTerms(signal_error_sd_days=sd))
            for sd in (0, 3)}
    return h.report(s, papers, sens)


def test_report_is_labelled_simulated_and_names_its_assumptions():
    text = _report()
    assert text.startswith("SIMULATED")
    for words in ("Assumptions, not evidence", "T-12", "sd 3", "0.25%", "not sourced",
                  "no distributor has agreed", "$180,000 a day", "by construction"):
        assert words in text


def test_report_shows_both_plant_types_and_the_papers_row():
    text = _report()
    assert "plant can buy" in text and "plant cannot buy" in text
    assert "loan papers in the hold" in text
    assert "sd 0 days" in text


def test_report_has_no_em_dash():
    assert "\u2014" not in _report()


def test_module_docstring_has_no_em_dash():
    assert "\u2014" not in h.__doc__


def test_cli_refuses_bad_terms(capsys):
    with pytest.raises(SystemExit):
        h.main(["--hold-lead", "-1"])


def test_worked_case_is_untouched():
    c = SwapCase()
    assert c.swap_cost_usd == 68_000
    assert PurchaseCase().swap == c


# Full public replay, the numbers the log quotes (simulated)
def test_public_replay_headline():
    months = load_months()
    s = h.study(months, warnings=(3, 12))
    buy3, loan3, buy12 = s.results[(3, True)], s.results[(3, False)], s.results[(12, True)]
    assert len(s.months) == 23
    assert buy3.saved_with > buy3.saved_without
    assert loan3.saved_without == loan3.saved_with == 0
    assert buy12.saved_with == buy12.saved_without
    assert 0.80 <= buy3.saved_with / buy3.delays <= 0.86
    assert 0.65 <= buy3.saved_without / buy3.delays <= 0.72
