"""Shared hold across plants (simulated)."""
import math
import random
from dataclasses import replace

import pytest

from steadpoc import holds
from steadpoc import sharedhold as sh
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.simulate import Assumptions

TERMS = sh.PoolTerms()
MONTHS = load_months()


def p(need=40, day=0, delay=11, safety=5):
    return sh.PlantShipment(need, day, delay, safety)


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-12-09")


@pytest.fixture(scope="module")
def default_study():
    return sh.study(MONTHS)


@pytest.fixture(scope="module")
def small_grid():
    return sh.grid_studies(MONTHS[:6], groups_per_month=30)


# Terms
def test_defaults_are_the_labelled_assumptions():
    assert TERMS.plants == 4
    assert TERMS.window_days == 30
    assert TERMS.hold_fee_rate == 0.0025
    assert TERMS.refill_on_return is True
    assert TERMS.common_shock == 0.0
    assert TERMS.same_vessel is False
    assert TERMS.short_target == 0.01


def test_fee_rate_is_the_same_invented_rate_as_the_paid_hold():
    assert TERMS.hold_fee_rate == holds.HoldTerms().hold_fee_rate


def test_needs_match_the_rest_of_the_poc():
    assert sh.NEED_CHOICES == (20, 40)
    assert sh.THIN_STOCK_DAYS == SwapCase().safety_stock_days


@pytest.mark.parametrize("kwargs", [
    {"plants": 0}, {"plants": -1}, {"plants": 2.0}, {"plants": True},
    {"window_days": 0}, {"window_days": 1.5}, {"window_days": False},
    {"hold_fee_rate": -0.001}, {"hold_fee_rate": 1}, {"hold_fee_rate": True},
    {"hold_fee_rate": float("nan")}, {"hold_fee_rate": "0.01"},
    {"common_shock": -0.1}, {"common_shock": 1.01}, {"common_shock": float("nan")},
    {"short_target": -0.01}, {"short_target": 2}, {"short_target": None},
    {"refill_on_return": 1}, {"same_vessel": "yes"},
])
def test_bad_terms_are_refused(kwargs):
    with pytest.raises(ValueError):
        sh.PoolTerms(**kwargs)


@pytest.mark.parametrize("kwargs", [
    {"plants": 1}, {"window_days": 1}, {"hold_fee_rate": 0}, {"common_shock": 1},
    {"common_shock": 0}, {"short_target": 0}, {"short_target": 1},
])
def test_edge_terms_are_accepted(kwargs):
    sh.PoolTerms(**kwargs)


@pytest.mark.parametrize("plants", [1, 2, 4, 8])
def test_cover_counts_run_from_one_plant_to_all(plants):
    assert sh.PoolTerms(plants=plants).cover_counts == tuple(range(1, plants + 1))


# One plant's shipment
@pytest.mark.parametrize("kwargs", [
    {"need": 0}, {"need": -20}, {"need": 20.0}, {"day": -1}, {"delay": -1},
    {"safety": -1}, {"delay": 1.5}, {"safety": True},
])
def test_bad_shipments_are_refused(kwargs):
    with pytest.raises(ValueError):
        p(**kwargs)


@pytest.mark.parametrize("delay,safety,draws", [
    (0, 0, False), (0, 5, False), (5, 5, False), (4, 5, False),
    (6, 5, True), (1, 0, True), (11, 5, True), (40, 39, True),
])
def test_a_plant_draws_only_when_the_delay_outruns_its_stock(delay, safety, draws):
    assert p(delay=delay, safety=safety).draws is draws


def test_no_draw_when_a_swap_costs_more_than_the_stoppage(monkeypatch):
    cheap_stop = lambda **kw: SwapCase(downtime_cost_per_day_usd=1, **kw)
    monkeypatch.setattr(sh, "SwapCase", cheap_stop)
    assert p(delay=11, safety=5).draws is False


def test_stock_goes_out_at_t_and_comes_back_at_t_plus_the_delay():
    assert p(day=7, delay=11).return_day == 18
    assert p(day=7, delay=11).return_day - 7 == SwapCase().loan_days


# Sizing a shared hold
def test_a_hold_covering_k_plants_sets_aside_the_k_largest_needs():
    g = (p(need=20), p(need=40), p(need=20), p(need=40))
    assert [sh.pool_teu_for(g, k) for k in range(0, 6)] == [0, 40, 80, 100, 120, 120]


def test_bad_cover_is_refused():
    with pytest.raises(ValueError):
        sh.pool_teu_for((p(),), -1)
    with pytest.raises(ValueError):
        sh.pool_teu_for((p(),), 1.0)


# Serving one period
def test_no_draws_nothing_served():
    s = sh.serve((p(delay=0), p(delay=3, safety=5)), 40)
    assert (s.draws, s.covered, s.short, s.overlapped) == (0, 0, 0, 0)
    assert not s.any_short


def test_one_draw_is_covered_by_a_hold_of_its_size():
    s = sh.serve((p(need=40),), 40)
    assert (s.draws, s.covered, s.short) == (1, 1, 0)


def test_an_empty_hold_is_short():
    s = sh.serve((p(),), 0)
    assert (s.covered, s.short) == (0, 1)
    assert s.any_short


def test_a_need_is_never_split():
    assert sh.serve((p(need=40),), 39).short == 1
    s = sh.serve((p(need=20, day=0), p(need=40, day=1)), 50)
    assert (s.covered, s.short) == (1, 1)


def test_two_delays_landing_together_run_a_one_plant_hold_short():
    g = (p(need=40, day=0, delay=11), p(need=40, day=3, delay=11))
    s = sh.serve(g, 40)
    assert (s.draws, s.covered, s.short, s.overlapped) == (2, 1, 1, 1)
    assert sh.serve(g, 80).short == 0


def test_returned_stock_serves_a_later_plant():
    g = (p(need=40, day=0, delay=8, safety=0), p(need=40, day=20, delay=8, safety=0))
    s = sh.serve(g, 40)
    assert (s.covered, s.short, s.overlapped) == (2, 0, 0)


def test_without_refill_stock_used_is_gone_for_the_period():
    g = (p(need=40, day=0, delay=8, safety=0), p(need=40, day=20, delay=8, safety=0))
    s = sh.serve(g, 40, refill=False)
    assert (s.covered, s.short, s.overlapped) == (1, 1, 0)


def test_boxes_back_on_the_day_of_the_next_draw_are_counted_first():
    g = (p(need=40, day=0, delay=10, safety=0), p(need=40, day=10, delay=10, safety=0))
    s = sh.serve(g, 40)
    assert (s.covered, s.short, s.overlapped) == (2, 0, 0)
    one_day_early = (g[0], p(need=40, day=9, delay=10, safety=0))
    s = sh.serve(one_day_early, 40)
    assert (s.covered, s.short, s.overlapped) == (1, 1, 1)


def test_ties_go_in_the_groups_order():
    first, second = p(need=40, day=5), p(need=20, day=5)
    assert sh.serve((first, second), 40).covered == 1   # 40 served, 20 short
    assert sh.serve((second, first), 40).covered == 1   # 20 served, 40 short
    assert sh.serve((second, first), 60).covered == 2


def test_order_is_by_arrival_day_not_by_position():
    late_need, early_need = p(need=40, day=9), p(need=40, day=1)
    s = sh.serve((late_need, early_need), 40)
    assert (s.covered, s.short, s.overlapped) == (1, 1, 1)


def test_overlap_is_counted_on_draws_the_hold_could_not_serve():
    g = (p(day=0), p(day=1), p(day=2))
    s = sh.serve(g, 0)
    assert (s.short, s.overlapped) == (3, 2)


def test_first_come_first_served_can_cover_fewer_with_a_bigger_hold():
    """The documented artefact: rows need not rise one by one."""
    g = (p(need=40, day=0, delay=20, safety=0), p(need=20, day=2, delay=3, safety=0),
         p(need=20, day=10, delay=3, safety=0))
    assert sh.serve(g, 20).covered == 2
    assert sh.serve(g, 40).covered == 1


def test_bad_serve_inputs_are_refused():
    with pytest.raises(ValueError):
        sh.serve((p(),), -1)
    with pytest.raises(ValueError):
        sh.serve((p(),), 40.0)
    with pytest.raises(ValueError):
        sh.serve((p(),), 40, refill=1)


@pytest.mark.parametrize("seed", range(40))
@pytest.mark.parametrize("refill", [True, False])
def test_a_hold_of_every_plants_need_is_never_short(seed, refill):
    rng = random.Random(seed)
    g = tuple(p(need=rng.choice((20, 40)), day=rng.randrange(30), delay=rng.randrange(0, 25),
                safety=rng.randrange(0, 15)) for _ in range(rng.randrange(1, 9)))
    s = sh.serve(g, sum(x.need_teu for x in g), refill)
    assert s.short == 0 and s.covered == s.draws == sum(x.draws for x in g)


@pytest.mark.parametrize("seed", range(40))
def test_covered_plus_short_is_every_draw(seed):
    rng = random.Random(seed)
    g = tuple(p(need=rng.choice((20, 40)), day=rng.randrange(30), delay=rng.randrange(0, 25),
                safety=rng.randrange(0, 15)) for _ in range(6))
    for pool in (0, 20, 40, 60, 120, 240):
        s = sh.serve(g, pool, rng.random() < 0.5)
        assert s.covered + s.short == s.draws
        assert 0 <= s.overlapped <= max(0, s.draws - 1)


# Drawing a group
A = replace(Assumptions(), seed=7)


def test_a_group_has_one_shipment_per_plant_within_the_period():
    g = sh.draw_group(random.Random(1), A, sh.PoolTerms(plants=6, window_days=10))
    assert len(g) == 6
    assert all(x.need_teu in sh.NEED_CHOICES and 0 <= x.arrival_day < 10 for x in g)


def test_groups_are_reproducible_from_the_seed():
    assert sh.draw_group(random.Random(3), A, TERMS) == sh.draw_group(random.Random(3), A, TERMS)


def test_same_vessel_means_same_arrival_day_and_same_delay():
    for seed in range(30):
        g = sh.draw_group(random.Random(seed), A, replace(TERMS, same_vessel=True))
        assert len({x.arrival_day for x in g}) == 1
        assert len({x.delay_days for x in g}) == 1


def test_a_common_event_gives_every_vessel_the_same_delay_but_its_own_day():
    days_differ = False
    for seed in range(30):
        g = sh.draw_group(random.Random(seed), A, replace(TERMS, common_shock=1.0))
        assert len({x.delay_days for x in g}) == 1
        days_differ |= len({x.arrival_day for x in g}) > 1
    assert days_differ


def test_vessel_settings_change_which_draws_are_used_not_the_draws():
    for seed in range(30):
        base = sh.draw_group(random.Random(seed), A, TERMS)
        for change in ({"common_shock": 1.0}, {"same_vessel": True}):
            other = sh.draw_group(random.Random(seed), A, replace(TERMS, **change))
            assert [x.need_teu for x in base] == [x.need_teu for x in other]
            assert [x.safety_stock_days for x in base] == [x.safety_stock_days for x in other]


def test_independent_vessels_do_not_all_share_one_delay():
    shared = sum(len({x.delay_days for x in sh.draw_group(random.Random(s), A, TERMS)}) == 1
                 for s in range(200))
    assert shared < 50   # all four on time together happens, but not most of the time


def test_every_vessel_on_time_means_no_draws():
    on_time = replace(A, on_time_share=1.0)
    for seed in range(20):
        assert not any(x.draws for x in sh.draw_group(random.Random(seed), on_time, TERMS))


# The study
def test_study_skips_months_without_a_mean_delay_and_non_months():
    ms = [month("2025-01"), Month("2025-02", 0.5, None, "u", "r"), "junk", month("2025-03")]
    s = sh.study(ms, groups_per_month=5)
    assert s.months == ("2025-01", "2025-03")
    assert s.skipped == 2
    assert s.groups == 10 and s.plant_periods == 40


def test_study_with_no_months_reports_it():
    s = sh.study([], groups_per_month=5)
    assert s.groups == 0 and s.draws == 0 and s.sized is None
    assert "(no months replayed)" in sh.report(s)


def test_study_with_no_late_vessels_has_no_draws_and_no_size():
    s = sh.study([month(on_time=1.0)], groups_per_month=20)
    assert s.draws == 0 and s.sized is None
    text = sh.report(s, sh.grid_studies([month(on_time=1.0)], groups_per_month=5))
    assert "n/a (no draws)" in text and "no draws" in text


@pytest.mark.parametrize("bad", [0, -1, 2.5, True])
def test_bad_group_counts_are_refused(bad):
    with pytest.raises(ValueError):
        sh.study(MONTHS[:1], groups_per_month=bad)


def test_one_hold_per_plant_is_never_short(default_study):
    per = default_study.per_plant
    assert per.cover == TERMS.plants
    assert per.short == 0 and per.covered == default_study.draws


def test_every_hold_size_sees_the_same_draws(default_study):
    for pool in default_study.pools:
        assert pool.draws == default_study.draws
        assert pool.covered + pool.short == pool.draws
        assert pool.groups == default_study.groups


def test_held_stock_rises_with_the_plants_covered(default_study):
    held = [pool.held_teu for pool in default_study.pools]
    assert held == sorted(held)
    assert default_study.share_of_per_plant(default_study.per_plant) == 1.0


def test_the_sized_hold_meets_the_service_level(default_study):
    sized = default_study.sized
    assert sized.short_share <= TERMS.short_target
    smaller = [x for x in default_study.pools if x.cover < sized.cover]
    assert all(x.short_share > TERMS.short_target for x in smaller)


def test_a_zero_service_level_still_finds_a_size():
    s = sh.study(MONTHS[:3], terms=replace(TERMS, short_target=0.0), groups_per_month=50)
    assert s.sized is not None and s.sized.short == 0


def test_a_full_service_level_takes_the_smallest_hold():
    s = sh.study(MONTHS[:3], terms=replace(TERMS, short_target=1.0), groups_per_month=50)
    assert s.sized.cover == 1


def test_study_is_reproducible():
    a = sh.study(MONTHS[:4], groups_per_month=30)
    b = sh.study(MONTHS[:4], groups_per_month=30)
    assert a == b


def test_thin_stock_means_more_draws(default_study):
    thin = sh.study(MONTHS, replace(Assumptions(), mean_safety_stock_days=sh.THIN_STOCK_DAYS))
    assert thin.draws > default_study.draws


def test_one_plant_group_holds_its_own_need():
    s = sh.study(MONTHS[:3], terms=replace(TERMS, plants=1), groups_per_month=100)
    assert len(s.pools) == 1 and s.pools[0].short == 0 and s.overlapped == 0


# Regression on the public months (simulated, fixed seeds)
def test_headline_on_the_public_months(default_study):
    s = default_study
    assert s.months[0] == "2024-06" and s.months[-1] == "2026-09" and len(s.months) == 23
    assert s.groups == 23 * 400
    assert 0.05 < s.draws / s.plant_periods < 0.09
    one = s.pool(1)
    assert 0.01 < one.short_share < 0.10        # one plant's need is not enough at 1%
    assert s.sized.cover == 2
    assert math.isclose(s.share_of_per_plant(s.sized), 0.60, abs_tol=0.03)


def test_a_common_event_needs_a_bigger_shared_hold(default_study):
    shocked = sh.study(MONTHS, terms=replace(TERMS, common_shock=0.25))
    assert shocked.sized.cover >= default_study.sized.cover
    assert shocked.pool(1).short_share > default_study.pool(1).short_share


def test_plants_on_one_vessel_gain_little_from_sharing(default_study):
    one_vessel = sh.study(MONTHS, terms=replace(TERMS, same_vessel=True))
    assert one_vessel.sized.cover > default_study.sized.cover
    assert one_vessel.pool(1).short_share > default_study.pool(1).short_share


def test_no_refill_is_short_more_often(default_study):
    bought = sh.study(MONTHS, terms=replace(TERMS, refill_on_return=False))
    assert bought.pool(1).short >= default_study.pool(1).short


def test_bigger_groups_pool_better():
    shares = []
    for n in (2, 4, 8):
        s = sh.study(MONTHS, terms=replace(TERMS, plants=n), groups_per_month=200)
        shares.append(s.share_of_per_plant(s.sized))
    assert shares[0] >= shares[1] >= shares[2]
    assert shares[2] < 0.5


# Money
def test_fee_per_plant_on_the_held_value():
    assert sh.held_value_usd(40) == 1_200_000
    assert math.isclose(sh.fee_per_plant_usd(120, TERMS), 120 * 30_000 * 0.0025 / 4)
    assert sh.fee_per_plant_usd(0, TERMS) == 0
    assert sh.fee_per_plant_usd(120, replace(TERMS, hold_fee_rate=0)) == 0


def test_worked_case_is_untouched():
    assert SwapCase().swap_cost_usd == 68_000


# Grid and report
def test_grid_has_every_variant_and_column(small_grid):
    assert list(small_grid) == ["vessels independent (loan)", "no refill (purchase route)",
                                "one event delays all, 10%", "one event delays all, 25%",
                                "all on one vessel (never shared)"]
    for row in small_grid.values():
        assert list(row) == ["2 plants", "4 plants", "8 plants", "4, thin"]
    assert small_grid["vessels independent (loan)"]["4, thin"].base.mean_safety_stock_days == 5
    assert small_grid["no refill (purchase route)"]["2 plants"].terms.refill_on_return is False
    assert small_grid["all on one vessel (never shared)"]["8 plants"].terms.same_vessel is True


def test_grid_rows_reset_settings_given_on_the_command_line():
    g = sh.grid_studies(MONTHS[:2], terms=replace(TERMS, common_shock=0.5), groups_per_month=5,
                        group_sizes=(2,))
    assert g["vessels independent (loan)"]["2 plants"].terms.common_shock == 0.0


def test_grid_needs_a_group_size():
    with pytest.raises(ValueError):
        sh.grid_studies(MONTHS[:1], group_sizes=())


def test_report_is_labelled_and_honest(default_study, small_grid):
    text = sh.report(default_study, small_grid)
    flat = " ".join(text.split())
    for phrase in ("SIMULATED", "Assumptions, not evidence", "invented", "not a forecast",
                   "no distributor has agreed to hold stock", "never share",
                   "not that a swap was bound", "one per plant (all)", "covers 1",
                   "Sea-Intelligence"):
        assert phrase in flat, phrase
    assert "\u2014" not in text and "Lodestar" not in text
    assert "Lloyd's" not in text


def test_report_lines_fit_a_terminal(default_study, small_grid):
    assert max(len(line) for line in sh.report(default_study, small_grid).splitlines()) <= 96


def test_main_runs(capsys):
    assert sh.main(["--groups", "5", "--no-grid"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED")


def test_main_with_grid_and_flags(capsys):
    assert sh.main(["--groups", "3", "--plants", "3", "--stock", "5", "--common-shock", "0.1",
                    "--target", "0.05", "--fee-rate", "0.001", "--window", "20"]) == 0
    out = capsys.readouterr().out
    assert "3 plants need one identical grade" in out and "20-day" in out
    assert "mean safety stock 5 days" in out and "0.10% of held value" in out


@pytest.mark.parametrize("argv", [
    ["--plants", "0"], ["--window", "0"], ["--fee-rate", "1"], ["--target", "-0.1"],
    ["--common-shock", "2"], ["--stock", "-1"], ["--stock", "nan"], ["--groups", "0"],
    ["--plants", "x"],
])
def test_main_refuses_bad_flags(argv):
    with pytest.raises(SystemExit) as e:
        sh.main(argv)
    assert e.value.code == 2
