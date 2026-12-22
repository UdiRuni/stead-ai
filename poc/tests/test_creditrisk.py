"""Plant credit risk on a loan swap (invented inputs, simulated arithmetic)."""
import itertools
import math
import random
from dataclasses import replace

import pytest

from steadpoc import creditrisk as cr
from steadpoc.economics import SwapCase

CASE = cr.CreditCase()
T = CASE.terms
V = SwapCase().notional_usd
FEE = SwapCase().lender_yield_usd


# ------------------------------------------------------------ inputs
@pytest.mark.parametrize("kw", [
    {"unsecured_recovery": -0.01}, {"unsecured_recovery": 1.01},
    {"unsecured_recovery": float("nan")}, {"unsecured_recovery": True},
    {"pledge_failure": -0.1}, {"pledge_failure": 2}, {"pledge_failure": "0.1"},
    {"enforcement_usd": -1}, {"enforcement_usd": float("inf")},
    {"handling_usd_per_teu": -5}, {"enforcement_days": -1}, {"enforcement_days": 1.5},
    {"enforcement_days": True}, {"cost_of_capital": -0.01}, {"pledge_setup_usd": -1},
    {"cover_premium_rate": -0.001}, {"cover_premium_rate": 1.5}, {"indemnity": 1.1},
    {"indemnity": None},
])
def test_terms_reject_bad_inputs(kw):
    with pytest.raises(ValueError):
        cr.CreditTerms(**kw)


def test_terms_accept_edges():
    cr.CreditTerms(unsecured_recovery=0, pledge_failure=0, enforcement_usd=0,
                   handling_usd_per_teu=0, enforcement_days=0, cost_of_capital=0,
                   pledge_setup_usd=0, cover_premium_rate=0, indemnity=0)
    cr.CreditTerms(unsecured_recovery=1, pledge_failure=1, cover_premium_rate=1, indemnity=1)


@pytest.mark.parametrize("kw", [
    {"annual_pd": -0.01}, {"annual_pd": 1.0}, {"annual_pd": float("nan")}, {"annual_pd": True},
    {"distress": -1}, {"distress": float("inf")},
    {"swap": SwapCase(notional_usd=0)}, {"swap": SwapCase(notional_usd=-5)},
    {"swap": SwapCase(teu=0)}, {"swap": SwapCase(delay_days=-1)},
])
def test_case_rejects_bad_inputs(kw):
    with pytest.raises(ValueError):
        cr.CreditCase(**kw)


def test_worked_case_numbers_untouched():
    s = SwapCase()
    assert (s.notional_usd, s.teu, s.delay_days, s.lender_yield_usd) == (1_200_000, 40, 11, 28_000)
    assert s.swap_cost_usd == 68_000


# ------------------------------------------------------------ default chance
def test_default_chance_zero_cases():
    assert cr.default_chance(0, 11) == 0
    assert cr.default_chance(0.05, 0) == 0
    assert cr.default_chance(0.05, 11, distress=0) == 0


def test_default_chance_full_year_equals_annual_rate():
    for p in (0.001, 0.02, 0.5, 0.99):
        assert cr.default_chance(p, 365) == pytest.approx(p, rel=1e-12)


def test_default_chance_compounds_over_periods():
    p = 0.1
    d1 = cr.default_chance(p, 11)
    d2 = cr.default_chance(p, 22)
    assert 1 - d2 == pytest.approx((1 - d1) ** 2, rel=1e-12)


def test_default_chance_matches_worked_number():
    # 2% a year over 11 days, constant hazard: 1 - 0.98 ** (11/365)
    assert CASE.chance == pytest.approx(1 - 0.98 ** (11 / 365), rel=1e-12)
    assert CASE.chance == pytest.approx(0.000609, abs=1e-6)


def test_default_chance_monotone_in_rate_days_and_distress():
    rates = [cr.default_chance(p, 11) for p in (0.001, 0.01, 0.1, 0.5)]
    assert rates == sorted(rates)
    days = [cr.default_chance(0.05, d) for d in (1, 11, 30, 60, 365)]
    assert days == sorted(days)
    dist = [cr.default_chance(0.05, 11, m) for m in (0.5, 1, 3, 10)]
    assert dist == sorted(dist)


def test_distress_multiplies_hazard_not_chance():
    one = cr.default_chance(0.05, 11)
    three = cr.default_chance(0.05, 11, 3)
    assert 1 - three == pytest.approx((1 - one) ** 3, rel=1e-12)
    assert three < 3 * one


def test_default_chance_stays_below_one():
    assert cr.default_chance(0.999999, 365 * 50, 100) <= 1


@pytest.mark.parametrize("args", [(-0.1, 11), (1.0, 11), (0.1, -1), (0.1, 11, -1),
                                  (0.1, float("nan"))])
def test_default_chance_rejects(args):
    with pytest.raises(ValueError):
        cr.default_chance(*args)


@pytest.mark.parametrize("p,d,m", [(0.001, 11, 1), (0.02, 11, 1), (0.3, 30, 2), (0.9, 60, 0.5)])
def test_annual_rate_for_inverts(p, d, m):
    assert cr.annual_rate_for(cr.default_chance(p, d, m), d, m) == pytest.approx(p, rel=1e-9)


def test_annual_rate_for_edges():
    assert cr.annual_rate_for(0, 11) == 0
    assert cr.annual_rate_for(1, 11) is None
    assert cr.annual_rate_for(0.1, 0) is None
    assert cr.annual_rate_for(0.1, 11, 0) is None
    with pytest.raises(ValueError):
        cr.annual_rate_for(1.5, 11)


# ------------------------------------------------------------ loss paths
def test_secured_loss_by_hand():
    expected = 15_000 + 40 * 100 + V * 0.08 * 60 / 365
    assert CASE.secured_loss_usd == pytest.approx(expected)
    assert CASE.secured_loss_usd == pytest.approx(34_781, abs=1)


def test_unsecured_shortfall_and_premium():
    assert CASE.unsecured_shortfall_usd == pytest.approx(900_000)
    assert CASE.cover_premium_usd == pytest.approx(2_400)


def test_option_none():
    o = CASE.option(cr.NONE)
    assert o.fixed_usd == 0
    assert o.loss_given_default_usd == pytest.approx(900_000)
    assert o.worst_usd == pytest.approx(900_000)
    assert o.expected_cost_usd == pytest.approx(CASE.chance * 900_000)


def test_option_pledge():
    o = CASE.option(cr.PLEDGE)
    sec = CASE.secured_loss_usd
    assert o.fixed_usd == 1_500
    assert o.loss_given_default_usd == pytest.approx(0.9 * sec + 0.1 * 900_000)
    assert o.worst_usd == pytest.approx(1_500 + 900_000)


def test_option_cover():
    o = CASE.option(cr.COVER)
    assert o.fixed_usd == pytest.approx(2_400)
    assert o.loss_given_default_usd == pytest.approx(90_000)
    assert o.worst_usd == pytest.approx(92_400)


def test_option_both():
    o = CASE.option(cr.BOTH)
    sec = CASE.secured_loss_usd
    assert o.fixed_usd == pytest.approx(3_900)
    assert o.loss_given_default_usd == pytest.approx(0.9 * sec + 0.1 * 90_000)
    assert o.worst_usd == pytest.approx(3_900 + max(sec, 90_000))


def test_unknown_option():
    with pytest.raises(ValueError):
        CASE.option("guarantee")


def test_pledge_never_fails_worst_is_enforcement():
    c = replace(CASE, terms=replace(T, pledge_failure=0))
    o = c.option(cr.PLEDGE)
    assert o.worst_usd == pytest.approx(o.fixed_usd + c.secured_loss_usd)
    assert o.loss_given_default_usd == pytest.approx(c.secured_loss_usd)


def test_pledge_always_fails_equals_unsecured_plus_setup():
    c = replace(CASE, terms=replace(T, pledge_failure=1))
    assert c.option(cr.PLEDGE).loss_given_default_usd == pytest.approx(c.unsecured_shortfall_usd)
    assert c.option(cr.BOTH).loss_given_default_usd == pytest.approx(
        c.option(cr.COVER).loss_given_default_usd)
    assert c.option(cr.BOTH).worst_usd == pytest.approx(
        c.option(cr.COVER).worst_usd + T.pledge_setup_usd)


def test_full_recovery_means_no_unsecured_loss():
    c = replace(CASE, terms=replace(T, unsecured_recovery=1))
    assert c.option(cr.NONE).expected_cost_usd == 0
    assert c.option(cr.COVER).loss_given_default_usd == 0


def test_full_indemnity_cover_leaves_only_premium():
    c = replace(CASE, terms=replace(T, indemnity=1))
    o = c.option(cr.COVER)
    assert o.loss_given_default_usd == 0
    assert o.expected_cost_usd == pytest.approx(c.cover_premium_usd)


def test_zero_default_rate_leaves_fixed_costs():
    c = replace(CASE, annual_pd=0)
    for n in cr.OPTIONS:
        o = c.option(n)
        assert o.expected_cost_usd == pytest.approx(o.fixed_usd)
    assert c.cheapest().option == cr.NONE


def test_zero_day_loan_has_no_credit_loss():
    c = replace(CASE, swap=replace(SwapCase(), delay_days=0))
    assert c.chance == 0
    assert c.option(cr.NONE).expected_cost_usd == 0


def test_secured_loss_below_unsecured_on_defaults():
    assert CASE.secured_loss_usd < CASE.unsecured_shortfall_usd


def test_cheapest_switches_from_none_to_pledge_as_rate_rises():
    assert replace(CASE, annual_pd=0.005).cheapest().option == cr.NONE
    assert replace(CASE, annual_pd=0.20).cheapest().option == cr.PLEDGE


def test_cheapest_tie_goes_to_first_listed():
    zero = cr.CreditTerms(pledge_setup_usd=0, cover_premium_rate=0)
    c = cr.CreditCase(terms=zero, annual_pd=0)
    assert c.cheapest().option == cr.NONE


def test_expected_cost_grows_with_loan_days():
    for n in cr.OPTIONS:
        costs = [replace(CASE, swap=replace(SwapCase(), delay_days=d)).option(n).expected_cost_usd
                 for d in (0, 11, 30, 60)]
        assert costs == sorted(costs)


def test_expected_loss_is_linear_in_value():
    big = replace(CASE, swap=replace(SwapCase(), notional_usd=2 * V))
    # unsecured shortfall and premium double; fixed enforcement does not
    assert big.option(cr.NONE).expected_cost_usd == pytest.approx(
        2 * CASE.option(cr.NONE).expected_cost_usd)
    assert big.cover_premium_usd == pytest.approx(2 * CASE.cover_premium_usd)
    assert big.secured_loss_usd < 2 * CASE.secured_loss_usd


@pytest.mark.parametrize("seed", range(20))
def test_random_terms_invariants(seed):
    rnd = random.Random(seed)
    t = cr.CreditTerms(unsecured_recovery=rnd.random(), pledge_failure=rnd.random(),
                       enforcement_usd=rnd.uniform(0, 50_000),
                       handling_usd_per_teu=rnd.uniform(0, 300),
                       enforcement_days=rnd.randint(0, 365),
                       cost_of_capital=rnd.uniform(0, 0.2),
                       pledge_setup_usd=rnd.uniform(0, 5_000),
                       cover_premium_rate=rnd.uniform(0, 0.01), indemnity=rnd.random())
    c = cr.CreditCase(terms=t, annual_pd=rnd.uniform(0, 0.5), distress=rnd.uniform(0, 5))
    for n in cr.OPTIONS:
        o = c.option(n)
        lo, hi = sorted((o.hold_loss_usd, o.fail_loss_usd))
        assert lo - 1e-9 <= o.loss_given_default_usd <= hi + 1e-9
        assert o.expected_cost_usd >= o.fixed_usd - 1e-9
        assert o.worst_usd >= o.fixed_usd + o.loss_given_default_usd - 1e-6
    # cover never leaves more shortfall than no cover
    assert c.option(cr.COVER).fail_loss_usd <= c.option(cr.NONE).fail_loss_usd + 1e-9
    assert c.option(cr.BOTH).fail_loss_usd <= c.option(cr.PLEDGE).fail_loss_usd + 1e-9


# ------------------------------------------------------------ breakeven
@pytest.mark.parametrize("name", cr.OPTIONS)
@pytest.mark.parametrize("share", [0.05, 0.1, 0.5])
def test_breakeven_round_trip(name, share):
    budget = share * FEE
    p = CASE.breakeven_annual_pd(name, budget)
    if p in (None, 0.0):
        return
    cost = replace(CASE, annual_pd=p).option(name).expected_cost_usd
    assert cost == pytest.approx(budget, rel=1e-9)


def test_breakeven_unsecured_ten_percent_of_fee():
    p = CASE.breakeven_annual_pd(cr.NONE, 2_800)
    assert p == pytest.approx(0.098, abs=0.001)


def test_breakeven_fixed_cost_alone():
    assert CASE.breakeven_annual_pd(cr.BOTH, 2_800) == 0.0
    assert CASE.breakeven_annual_pd(cr.PLEDGE, 0) == 0.0


def test_breakeven_never_when_loss_too_small():
    c = replace(CASE, terms=replace(T, indemnity=1))
    assert c.breakeven_annual_pd(cr.COVER, FEE) is None
    # a budget above fixed plus the whole loss given default cannot be reached
    o = CASE.option(cr.COVER)
    assert CASE.breakeven_annual_pd(cr.COVER, o.fixed_usd + o.loss_given_default_usd + 1) is None


def test_breakeven_zero_day_loan_is_never():
    c = replace(CASE, swap=replace(SwapCase(), delay_days=0))
    assert c.breakeven_annual_pd(cr.NONE, 2_800) is None


def test_breakeven_rejects_negative_budget():
    with pytest.raises(ValueError):
        CASE.breakeven_annual_pd(cr.NONE, -1)


def test_breakeven_falls_with_distress():
    a = CASE.breakeven_annual_pd(cr.NONE, 2_800)
    b = replace(CASE, distress=3).breakeven_annual_pd(cr.NONE, 2_800)
    assert b < a


# ------------------------------------------------------------ book
def test_book_view():
    b = CASE.book(cr.NONE, 40)
    assert b["chance_any_default"] == pytest.approx(1 - (1 - CASE.chance) ** 40)
    assert b["chance_any_default"] == pytest.approx(0.024, abs=0.001)
    assert b["fees_usd"] == 40 * FEE
    assert b["fees_to_cover_worst"] == pytest.approx(900_000 / FEE)
    assert b["expected_cost_usd"] == pytest.approx(40 * CASE.option(cr.NONE).expected_cost_usd)


def test_book_zero_fee_and_zero_loans():
    c = replace(CASE, swap=replace(SwapCase(), lender_yield_usd=0))
    assert c.book(cr.NONE)["fees_to_cover_worst"] is None
    b = CASE.book(cr.NONE, 0)
    assert b["chance_any_default"] == 0 and b["expected_cost_usd"] == 0


@pytest.mark.parametrize("bad", [-1, 1.5, True])
def test_book_rejects_bad_loans(bad):
    with pytest.raises(ValueError):
        CASE.book(cr.NONE, bad)


def _brute_tail(case, name, loans, level):
    """Enumerate every loan's outcome (no default, hold, fail): only for small books."""
    o = case.option(name)
    p, q = o.chance, o.pledge_failure
    outs = [(0.0, 1 - p), (o.hold_loss_usd, p * (1 - q)), (o.fail_loss_usd, p * q)]
    dist = {}
    for combo in itertools.product(outs, repeat=loans):
        loss = sum(c[0] for c in combo)
        w = math.prod(c[1] for c in combo)
        dist[round(loss, 6)] = dist.get(round(loss, 6), 0) + w
    cum = 0.0
    for loss in sorted(dist):
        cum += dist[loss]
        if cum >= level - 1e-12:
            return loans * o.fixed_usd + loss
    return loans * o.fixed_usd + max(dist)


@pytest.mark.parametrize("name", cr.OPTIONS)
@pytest.mark.parametrize("pd_,level", [(0.3, 0.9), (0.6, 0.95), (0.05, 0.99), (0.9, 0.5)])
def test_book_tail_matches_brute_force(name, pd_, level):
    c = replace(CASE, annual_pd=pd_, swap=replace(SwapCase(), delay_days=200),
                terms=replace(T, pledge_failure=0.3))
    assert cr.book_tail_usd(c, name, 5, level) == pytest.approx(_brute_tail(c, name, 5, level))


def test_book_tail_defaults():
    # 40 loans at 2%: a default is a 2.4% event, a pledge failure 0.24%
    assert cr.book_tail_usd(CASE, cr.NONE) == pytest.approx(900_000)
    sec = CASE.secured_loss_usd
    assert cr.book_tail_usd(CASE, cr.PLEDGE) == pytest.approx(40 * 1_500 + sec)
    assert cr.book_tail_usd(CASE, cr.COVER) == pytest.approx(40 * 2_400 + 90_000)
    assert cr.book_tail_usd(CASE, cr.PLEDGE, level=0.999) == pytest.approx(40 * 1_500 + 900_000)
    assert cr.book_tail_usd(CASE, cr.BOTH, level=0.999) == pytest.approx(40 * 3_900 + 90_000)


def test_book_tail_pledge_best_at_1_in_100_both_best_at_1_in_1000():
    t99 = {n: cr.book_tail_usd(CASE, n, 40, 0.99) for n in cr.OPTIONS}
    t999 = {n: cr.book_tail_usd(CASE, n, 40, 0.999) for n in cr.OPTIONS}
    assert min(t99, key=t99.get) == cr.PLEDGE
    assert min(t999, key=t999.get) == cr.COVER
    assert t999[cr.COVER] < t999[cr.BOTH] < t999[cr.NONE] < t999[cr.PLEDGE]


def test_book_tail_monotone_in_level_and_loans():
    levels = [cr.book_tail_usd(replace(CASE, annual_pd=0.2), cr.PLEDGE, 40, l)
              for l in (0.5, 0.9, 0.99, 0.999, 0.9999)]
    assert levels == sorted(levels)
    books = [cr.book_tail_usd(replace(CASE, annual_pd=0.2), cr.NONE, n) for n in (1, 10, 40, 200)]
    assert books == sorted(books)


def test_book_tail_edges():
    assert cr.book_tail_usd(CASE, cr.PLEDGE, 0) == 0
    assert cr.book_tail_usd(replace(CASE, annual_pd=0), cr.COVER, 40) == pytest.approx(40 * 2_400)
    # a large book runs and stays finite
    big = cr.book_tail_usd(replace(CASE, annual_pd=0.2), cr.BOTH, cr.MAX_BOOK_LOANS)
    assert math.isfinite(big) and big > 0


@pytest.mark.parametrize("kw", [{"loans": -1}, {"loans": cr.MAX_BOOK_LOANS + 1},
                                {"level": 0}, {"level": 1}, {"level": float("nan")}])
def test_book_tail_rejects(kw):
    with pytest.raises(ValueError):
        cr.book_tail_usd(CASE, cr.NONE, **kw)


# ------------------------------------------------------------ timing
def test_timing():
    assert cr.timing(cr.PLEDGE).startswith("in time")
    assert cr.timing(cr.NONE).startswith("in time")
    assert cr.timing(cr.COVER).startswith("in time")
    assert cr.timing(cr.COVER, limit_preset=False).startswith("unknown")
    assert cr.timing(cr.BOTH, limit_preset=False, limit_decision_days=2).startswith("in time")
    assert cr.timing(cr.COVER, limit_preset=False, limit_decision_days=2.5).startswith("too late")
    assert cr.timing(cr.COVER, limit_preset=False, limit_decision_days=0).startswith("in time")
    # the pledge never waits on an outside decision, whatever the limit
    assert cr.timing(cr.PLEDGE, limit_preset=False, limit_decision_days=30).startswith("in time")


@pytest.mark.parametrize("kw", [{"name": "x"},
                                {"name": cr.COVER, "limit_preset": False, "limit_decision_days": -1},
                                {"name": cr.COVER, "window_days": -1}])
def test_timing_rejects(kw):
    with pytest.raises(ValueError):
        cr.timing(**kw)


# ------------------------------------------------------------ report and CLI
def test_report_labels_and_house_rules():
    r = cr.report()
    assert r.startswith(cr.BANNER)
    assert "invented" in r.lower()
    assert "\u2014" not in r and "\u2013" not in r
    assert "lodestar" not in r.lower()
    for n in cr.OPTIONS:
        assert n in r
    assert "$28,000" in r and "$900,000" in r
    assert "1 in 100" in r and "1 in 1,000" in r
    assert "interview" in r.lower()


def test_report_uses_feeband_floor_as_published():
    from steadpoc.feeband import FeeBand, resin_adverse_move
    s = SwapCase()
    floor = FeeBand(swap=s, price_risk=resin_adverse_move(s.loan_days)).floor_usd
    assert f"${floor:,.0f}" in cr.report()


def test_report_flags_when_fee_no_longer_covers():
    c = replace(CASE, annual_pd=0.9, distress=10)
    assert "does NOT cover it" in cr.report(c)


def test_report_zero_fee_does_not_crash():
    c = replace(CASE, swap=replace(SwapCase(), lender_yield_usd=0))
    r = cr.report(c)
    assert "n/a" in r and "no fee to compare" in r


def test_module_source_has_no_em_dash():
    from pathlib import Path
    src = Path(cr.__file__).read_text(encoding="utf-8")
    assert "\u2014" not in src


def test_main_runs(capsys):
    assert cr.main([]) == 0
    assert cr.BANNER in capsys.readouterr().out
    assert cr.main(["--pd", "0.1", "--delay", "30", "--distress", "2", "--loans", "10"]) == 0


@pytest.mark.parametrize("args", [["--pd", "1.2"], ["--pd", "-0.1"], ["--delay", "-3"],
                                  ["--distress", "-1"], ["--loans", "-2"],
                                  ["--loans", str(cr.MAX_BOOK_LOANS + 1)]])
def test_main_rejects(args):
    with pytest.raises(SystemExit) as e:
        cr.main(args)
    assert e.value.code == 2
