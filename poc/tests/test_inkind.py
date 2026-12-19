"""Settle the long stop in kind or in cash (assumptions and a public proxy)."""
import math

import pytest

from steadpoc import inkind as ik
from steadpoc import longstopcause as lc
from steadpoc import pricemoves
from steadpoc.economics import SwapCase
from steadpoc.pricemoves import Point

POINTS = pricemoves.load_series()
SEPT = lc.Rolled(0.506, 6.65, "2026-09")
SALVAGE = lc.SalvageTerms()
TERMS = ik.InKindTerms()
V = SALVAGE.agreed_value_usd


def series(values, start_year=2020):
    return [Point(f"{start_year + i // 12}-{i % 12 + 1:02d}", v) for i, v in enumerate(values)]


FLAT = series([100.0] * 40)
FALLING = series([100.0 * 0.9 ** i for i in range(40)])       # -10% every month
RISING = series([100.0 * 1.1 ** i for i in range(40)])        # +10% every month


# ------------------------------------------------------------ terms
@pytest.mark.parametrize("kw", [
    {"spot_premium": -0.01}, {"spot_premium": 1.0}, {"spot_premium": float("nan")},
    {"spot_premium": True}, {"sourcing_usd_per_teu": -1}, {"sourcing_usd_per_teu": float("inf")},
    {"availability": -0.1}, {"availability": 1.01}, {"availability": "0.5"},
    {"availability": None},
])
def test_terms_reject_bad_inputs(kw):
    with pytest.raises(ValueError):
        ik.InKindTerms(**kw)


def test_terms_accept_edges():
    ik.InKindTerms(0.0, 0.0, 0.0)
    ik.InKindTerms(0.999, 1e6, 1.0)


def test_defaults_are_the_documented_invented_values():
    assert TERMS == ik.InKindTerms(0.03, 150.0, 0.75)


# ------------------------------------------------------------ arithmetic
def test_replacement_cost_arithmetic():
    assert ik.replacement_cost(SALVAGE, TERMS, 0.0) == pytest.approx(V * 1.03 + 40 * 150)
    assert ik.replacement_cost(SALVAGE, TERMS, -0.10) == pytest.approx(V * 0.9 * 1.03 + 6000)
    free = ik.InKindTerms(0, 0, 1)
    assert ik.replacement_cost(SALVAGE, free, 0.0) == pytest.approx(V)


@pytest.mark.parametrize("bad", [-1.0, -1.5, float("nan"), float("inf"), True])
def test_replacement_cost_rejects_bad_change(bad):
    with pytest.raises(ValueError):
        ik.replacement_cost(SALVAGE, TERMS, bad)


def test_carry_factor():
    assert ik.carry_factor(SALVAGE, 0) == pytest.approx(1 + 0.08 * 14 / 365)
    assert ik.carry_factor(SALVAGE, 7.5) == pytest.approx(1 + 0.08 * 21.5 / 365)
    zero = lc.SalvageTerms(cost_of_capital=0.0)
    assert ik.carry_factor(zero, 100) == 1.0


@pytest.mark.parametrize("bad", [-1, -0.01, float("nan"), True])
def test_carry_factor_rejects_bad_days(bad):
    with pytest.raises(ValueError):
        ik.carry_factor(SALVAGE, bad)


def test_saving_is_payment_difference_times_carry():
    for c in (-0.2, -0.05, 0.0, 0.07):
        r = ik.replacement_cost(SALVAGE, TERMS, c)
        assert ik.saving(SALVAGE, TERMS, c, 9) == pytest.approx((V - r) * ik.carry_factor(SALVAGE, 9))


def test_breakeven_default_value():
    be = ik.breakeven_change(SALVAGE, TERMS)
    assert be == pytest.approx((1 - 6000 / V) / 1.03 - 1)
    assert -0.035 < be < -0.033


def test_saving_changes_sign_at_breakeven():
    be = ik.breakeven_change(SALVAGE, TERMS)
    assert ik.saving(SALVAGE, TERMS, be, 7) == pytest.approx(0, abs=1e-6)
    assert ik.saving(SALVAGE, TERMS, be - 0.001, 7) > 0
    assert ik.saving(SALVAGE, TERMS, be + 0.001, 7) < 0


def test_breakeven_zero_without_costs_and_none_when_sourcing_eats_value():
    assert ik.breakeven_change(SALVAGE, ik.InKindTerms(0, 0, 1)) == 0
    assert ik.breakeven_change(SALVAGE, ik.InKindTerms(0, V / 40, 1)) is None
    assert ik.breakeven_change(SALVAGE, ik.InKindTerms(0, V, 1)) is None


def test_higher_costs_need_a_deeper_fall():
    a = ik.breakeven_change(SALVAGE, ik.InKindTerms(0.01, 100, 1))
    b = ik.breakeven_change(SALVAGE, ik.InKindTerms(0.05, 100, 1))
    c = ik.breakeven_change(SALVAGE, ik.InKindTerms(0.05, 2000, 1))
    assert a > b > c


@pytest.mark.parametrize("c", [-0.5, -0.1, -0.01, 0.0, 0.03, 0.2, 1.0])
def test_floating_value_never_favours_in_kind(c):
    assert ik.floating_value_saving(SALVAGE, TERMS, c, 10) < 0
    assert ik.floating_value_saving(SALVAGE, ik.InKindTerms(0, 0, 1), c, 10) == pytest.approx(0, abs=1e-6)


def test_window_months():
    assert ik.window_months(SALVAGE, 30) == 1          # 38 days
    assert ik.window_months(SALVAGE, 45) == 2          # 53 days
    assert ik.window_months(SALVAGE, 60) == 2          # 68 days
    assert ik.window_months(lc.SalvageTerms(bind_lead_days=0), 12) == 1


# ------------------------------------------------------------ comparison
def test_cash_matches_longstopcause_severity():
    k = ik.compare(SEPT, POINTS)
    sev = lc.severity(SEPT, POINTS)
    assert k.cash_usd == pytest.approx(sev.expected.total_usd)
    assert k.chance == pytest.approx(sev.chance)
    assert k.mean_days_after == pytest.approx(sev.mean_days_after)


def test_flat_prices_never_favour_in_kind():
    k = ik.compare(SEPT, FLAT)
    assert k.share_cheaper == 0
    assert k.mean_saving_option == 0
    assert k.option_usd == pytest.approx(k.cash_usd)
    assert k.always_usd > k.cash_usd
    assert k.lender_windfall_forgone_usd == 0
    assert k.mean_saving_when_cheaper == 0


def test_falling_prices_favour_in_kind_everywhere():
    k = ik.compare(SEPT, FALLING)
    assert k.share_cheaper == 1
    assert k.option_usd == pytest.approx(k.always_usd)
    assert k.option_usd < k.cash_usd
    assert k.lender_windfall_forgone_usd == pytest.approx(0.75 * 0.1 * V)


def test_rising_prices_make_forced_in_kind_costly():
    k = ik.compare(SEPT, RISING)
    assert k.share_cheaper == 0
    assert k.option_usd == pytest.approx(k.cash_usd)
    assert k.worst_always_usd > 0.1 * V
    assert k.worst_change == pytest.approx(0.1)


@pytest.mark.parametrize("pts", [POINTS, FLAT, FALLING, RISING])
@pytest.mark.parametrize("terms", [TERMS, ik.InKindTerms(0, 0, 1), ik.InKindTerms(0.06, 500, 0.25),
                                   ik.InKindTerms(0.03, 150, 0.0)])
@pytest.mark.parametrize("long_stop", [30, 45, 60])
def test_option_never_worse_than_cash_or_forced_in_kind(pts, terms, long_stop):
    k = ik.compare(SEPT, pts, SALVAGE, terms, 11, long_stop)
    assert k.option_usd <= k.cash_usd + 1e-6
    assert k.option_usd <= k.always_usd + 1e-6
    assert 0 <= k.share_cheaper <= 1
    assert k.mean_saving_option >= 0
    assert k.premium_option <= k.premium_cash + 1e-9


def test_availability_scales_saving_linearly_and_zero_gives_cash():
    full = ik.compare(SEPT, POINTS, SALVAGE, ik.InKindTerms(0.03, 150, 1.0))
    half = ik.compare(SEPT, POINTS, SALVAGE, ik.InKindTerms(0.03, 150, 0.5))
    none = ik.compare(SEPT, POINTS, SALVAGE, ik.InKindTerms(0.03, 150, 0.0))
    assert half.mean_saving_option == pytest.approx(full.mean_saving_option / 2)
    assert half.mean_saving_always == pytest.approx(full.mean_saving_always / 2)
    assert none.option_usd == pytest.approx(none.cash_usd)
    assert none.always_usd == pytest.approx(none.cash_usd)
    assert half.share_cheaper == full.share_cheaper     # share is before availability


def test_higher_spot_premium_lowers_option_saving():
    vals = [ik.compare(SEPT, POINTS, SALVAGE, ik.InKindTerms(p, 150, 0.75)).mean_saving_option
            for p in (0.0, 0.03, 0.06, 0.2)]
    assert vals == sorted(vals, reverse=True)
    assert vals[0] > vals[-1]


def test_saving_never_exceeds_lender_windfall_times_carry():
    """The insurer's gain comes from the lender's windfall under cash, less costs."""
    for terms in (TERMS, ik.InKindTerms(0, 0, 1), ik.InKindTerms(0.06, 500, 1)):
        k = ik.compare(SEPT, POINTS, SALVAGE, terms)
        f = ik.carry_factor(SALVAGE, k.mean_days_after)
        assert k.mean_saving_option <= k.lender_windfall_forgone_usd * f + 1e-6


def test_salvage_side_cancels_credit_rises_changes_cash_not_saving():
    a = ik.compare(SEPT, POINTS, lc.SalvageTerms(credit_rises=False))
    b = ik.compare(SEPT, POINTS, lc.SalvageTerms(credit_rises=True))
    assert a.savings == pytest.approx(b.savings)
    assert b.cash_usd <= a.cash_usd


def test_one_move_per_window_start():
    k = ik.compare(SEPT, POINTS)
    assert k.n == len(POINTS) - k.months
    assert len(k.savings) == k.n
    assert not k.windows_capped


def test_short_series_window_is_capped_and_flagged():
    two = series([100.0, 95.0])
    k = ik.compare(SEPT, two, long_stop_day=60)
    assert k.months == 2 and k.windows_capped and k.n == 1
    assert k.changes[0] == pytest.approx(-0.05)


def test_cause_that_never_passes_is_refused():
    always_on_time = lc.Rolled(1.0, 6.0, "x")
    with pytest.raises(ValueError, match="never passed"):
        ik.compare(always_on_time, POINTS)


@pytest.mark.parametrize("delay, stop", [(-1, 30), (11, 11), (11, 5), (11.5, 30), (True, 30)])
def test_bad_dates_refused(delay, stop):
    with pytest.raises(ValueError):
        ik.compare(SEPT, POINTS, delay_days=delay, long_stop_day=stop)


def test_bad_series_refused():
    gap = [Point("2020-01", 100.0), Point("2020-03", 100.0)]
    with pytest.raises(ValueError):
        ik.compare(SEPT, gap)
    with pytest.raises(ValueError):
        ik.compare(SEPT, [Point("2020-01", 100.0)])


def test_premium_arithmetic():
    k = ik.compare(SEPT, POINTS)
    assert k.premium_cash == pytest.approx(k.chance * k.cash_usd / 0.6)
    assert k.premium_option == pytest.approx(k.chance * k.option_usd / 0.6)
    assert k.premium_cash == pytest.approx(lc.severity(SEPT, POINTS).premium_usd)


def test_zero_cash_loss_share_is_zero():
    # a synthetic comparison with no cash loss must not divide by zero
    k = ik.compare(SEPT, FLAT)
    z = ik.Comparison(k.cause, 11, 30, k.chance, 0.0, k.mean_days_after, 1, False,
                      k.changes, k.savings, k.breakeven, SALVAGE, TERMS)
    assert z.option_share_of_cash == 0.0


# ------------------------------------------------------------ public-data findings (proxy)
def test_on_the_proxy_in_kind_wins_rarely_at_t30():
    """Pinned so a data change is noticed. Proxy index, invented costs: not a result."""
    k = ik.compare(SEPT, POINTS)
    assert 0 < k.share_cheaper < 0.2
    assert 0 < k.option_share_of_cash < 0.05
    assert k.always_usd > k.cash_usd          # forcing in kind costs more on average


def test_later_long_stop_gives_more_room_for_in_kind():
    a = ik.compare(SEPT, POINTS, long_stop_day=30)
    b = ik.compare(SEPT, POINTS, long_stop_day=45)
    assert b.share_cheaper > a.share_cheaper


def test_published_worked_case_untouched():
    c = SwapCase()
    assert (c.notional_usd, c.teu, c.premium_usd, c.swap_cost_usd) == (1_200_000, 40, 16_000, 68_000)


# ------------------------------------------------------------ report and command line
def test_report_labels_and_sections():
    r = ik.report(POINTS)
    for s in ("NOT A QUOTE OR A RESULT", "PART 1", "PART 2", "PART 3", "Invented:",
              "Public:", "insurer's option", "Who gains", "never be", "Simulated", "3.4%",
              "declined at T+30"):
        assert s in r, s
    assert "\u2014" not in r and "Lodestar" not in r


def test_report_without_prices():
    r = ik.report(None, price_error="file missing")
    assert "Not available: file missing" in r
    assert "PART 1" not in r


@pytest.mark.parametrize("terms, text", [
    (ik.InKindTerms(0, 0, 1), "whenever the index falls at all"),
    (ik.InKindTerms(0, 1e6, 1), "never cheaper"),
])
def test_report_breakeven_lines(terms, text):
    assert text in ik.report(POINTS, terms=terms)


def test_report_marks_causes_that_never_pass(monkeypatch):
    real = lc.causes
    monkeypatch.setattr(lc, "causes", lambda r, d=lc.Disruption(): real(r, d) + [lc.Rolled(1.0, 5.0, "z")])
    r = ik.report(POINTS)
    assert "never passes the long stop; nothing to settle" in r


def test_report_is_deterministic():
    assert ik.report(POINTS) == ik.report(POINTS)


def test_main_runs(capsys):
    assert ik.main([]) == 0
    out = capsys.readouterr().out
    assert "PART 3" in out


def test_main_other_long_stop(capsys):
    assert ik.main(["--long-stop", "45", "--availability", "1", "--spot-premium", "0"]) == 0
    assert "T+45" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["--availability", "2"], ["--spot-premium", "-0.1"],
                                  ["--sourcing", "-5"], ["--long-stop", "5"],
                                  ["--delay", "-1"], ["--availability", "nan"]])
def test_main_rejects_bad_args(args):
    with pytest.raises(SystemExit) as e:
        ik.main(args)
    assert e.value.code == 2


def test_main_missing_price_file(capsys, tmp_path):
    assert ik.main(["--price-file", str(tmp_path / "none.csv")]) == 1
    assert "Not available" in capsys.readouterr().out
