"""Long stop by delay cause, with net salvage (assumptions and a public proxy)."""
import math

import pytest

from steadpoc import longstopcause as lc
from steadpoc import pricemoves
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.longstop import LongStop
from steadpoc.pricemoves import Point

MONTHS = load_months()
POINTS = pricemoves.load_series()
SEPT = lc.Rolled(0.506, 6.65, "2026-09")


def series(values, start_year=2020):
    return [Point(f"{start_year + i // 12}-{i % 12 + 1:02d}", v) for i, v in enumerate(values)]


FLAT = series([100.0] * 40)


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-12-10")


# ------------------------------------------------------------ causes: validation
@pytest.mark.parametrize("on_time, late", [(-0.1, 6), (1.1, 6), (0.5, 0), (0.5, -1),
                                           (float("nan"), 6), (0.5, float("inf")), (True, 6)])
def test_rolled_rejects_bad_inputs(on_time, late):
    with pytest.raises(ValueError):
        lc.Rolled(on_time, late)


@pytest.mark.parametrize("shape, mean", [(1.0, 14), (0.5, 14), (2, 0), (2, -3),
                                         (float("nan"), 14), (2, float("inf"))])
def test_disruption_rejects_bad_inputs(shape, mean):
    with pytest.raises(ValueError):
        lc.Disruption(shape, mean)


@pytest.mark.parametrize("mean, stretch", [(0, 1), (-1, 1), (6.65, 0), (6.65, -1)])
def test_unknown_rejects_bad_inputs(mean, stretch):
    with pytest.raises(ValueError):
        lc.Unknown(mean, stretch)


# ------------------------------------------------------------ survival shapes
@pytest.mark.parametrize("cause", [SEPT, lc.Disruption(), lc.Unknown(6.65),
                                   lc.Disruption(1.5, 7), lc.Rolled(0.0, 3.0)])
def test_survival_is_one_before_zero_and_never_rises(cause):
    assert cause.survival(-1) == 1.0
    vals = [cause.survival(x) for x in range(0, 400, 3)]
    assert all(0 <= v <= 1 for v in vals)
    assert all(a >= b for a, b in zip(vals, vals[1:]))


def test_rolled_on_time_mass_at_zero():
    assert SEPT.survival(0) == pytest.approx(1 - 0.506)
    assert lc.Rolled(1.0, 6.65).survival(0) == 0.0
    assert lc.Rolled(0.0, 6.65).survival(0) == 1.0


def test_rolled_formula():
    assert SEPT.survival(19) == pytest.approx(0.494 * math.exp(-19 / 6.65))


def test_disruption_formula_and_mean():
    d = lc.Disruption(2.0, 14.0)
    assert d.scale == pytest.approx(14.0)
    assert d.survival(19) == pytest.approx((1 + 19 / 14) ** -2)
    # mean of a Lomax = integral of survival
    integral = sum(d.survival(x + 0.005) * 0.01 for x in [i * 0.01 for i in range(200_000)])
    assert integral == pytest.approx(14.0, rel=0.02)


def test_unknown_matches_longstop_py_exactly():
    for days, stretch in [(21, 1.0), (30, 1.0), (45, 1.5)]:
        ls = LongStop(long_stop_day=days, tail_stretch=stretch)
        assert lc.chance_of_passing(lc.Unknown(6.65, stretch), 11, days) == pytest.approx(ls.chance_of_passing)


def test_rolled_with_no_on_time_share_equals_unknown():
    assert lc.chance_of_passing(lc.Rolled(0.0, 6.65)) == pytest.approx(lc.chance_of_passing(lc.Unknown(6.65)))


def test_roll_never_riskier_than_unknown_with_same_mean():
    for m in MONTHS:
        if m.usable:
            r = lc.Rolled(m.on_time_share, m.mean_lateness_days)
            assert lc.chance_of_passing(r) <= lc.chance_of_passing(lc.Unknown(m.mean_lateness_days))


# ------------------------------------------------------------ chance_of_passing
@pytest.mark.parametrize("delay, stop", [(11, 11), (11, 5), (-1, 30), (11.0, 30), (11, 30.5), (True, 30)])
def test_dates_rejected(delay, stop):
    with pytest.raises(ValueError):
        lc.chance_of_passing(SEPT, delay, stop)


def test_chance_falls_as_long_stop_moves_out():
    for cause in (SEPT, lc.Disruption(), lc.Unknown(6.65)):
        chances = [lc.chance_of_passing(cause, 11, d) for d in range(12, 120)]
        assert all(a >= b for a, b in zip(chances, chances[1:]))


def test_zero_delay_still_needs_full_slip():
    assert lc.chance_of_passing(SEPT, 0, 30) == pytest.approx(SEPT.survival(30))


def test_delay_shorter_than_stock_still_priced_on_the_gap_only():
    # the long stop does not care about safety stock, only the gap to the long stop
    assert lc.chance_of_passing(SEPT, 3, 30) == pytest.approx(SEPT.survival(27))


def test_headline_chances_on_public_month():
    assert lc.chance_of_passing(SEPT) == pytest.approx(0.0284, abs=0.0005)
    assert lc.chance_of_passing(lc.Unknown(6.65)) == pytest.approx(0.0574, abs=0.0005)
    assert lc.chance_of_passing(lc.Disruption()) == pytest.approx(0.180, abs=0.001)


# ------------------------------------------------------------ excess distribution
@pytest.mark.parametrize("cause", [SEPT, lc.Disruption(), lc.Disruption(1.5, 28), lc.Unknown(6.65)])
@pytest.mark.parametrize("cap", [1, 5, 365])
def test_excess_distribution_sums_to_one(cause, cap):
    dist = lc.excess_after_long_stop(cause, 11, 30, cap)
    assert len(dist) == cap
    assert [k for k, _ in dist] == list(range(1, cap + 1))
    assert sum(p for _, p in dist) == pytest.approx(1.0)
    assert all(p >= 0 for _, p in dist)


def test_excess_is_empty_when_never_passed():
    assert lc.excess_after_long_stop(lc.Rolled(1.0, 6.65)) == []


@pytest.mark.parametrize("cap", [0, -1, 1.5, True])
def test_excess_cap_rejected(cap):
    with pytest.raises(ValueError):
        lc.excess_after_long_stop(SEPT, 11, 30, cap)


def test_exponential_excess_is_memoryless():
    a = lc.excess_after_long_stop(SEPT, 11, 30)
    b = lc.excess_after_long_stop(SEPT, 11, 60)
    c = lc.excess_after_long_stop(lc.Unknown(6.65), 11, 30)
    for (k1, p1), (k2, p2), (k3, p3) in zip(a[:50], b[:50], c[:50]):
        assert p1 == pytest.approx(p2) == pytest.approx(p3)


def test_fat_tail_runs_longer_once_passed():
    def mean(cause, stop):
        return sum(k * p for k, p in lc.excess_after_long_stop(cause, 11, stop))
    d = lc.Disruption(2.0, 14.0)
    assert mean(d, 60) > mean(d, 30) > mean(SEPT, 30)
    # Lomax mean excess past d is (scale + d) / (shape - 1); here (14 + 19) / 1 = 33 days,
    # minus a little for the cap and plus about half a day for counting at the bucket end
    assert mean(d, 30) == pytest.approx(33, abs=3)


def test_tail_beyond_cap():
    assert lc.tail_beyond(SEPT, 11, 30, 365) < 1e-12
    assert 0 < lc.tail_beyond(lc.Disruption(), 11, 30, 365) < 0.02
    assert lc.tail_beyond(lc.Rolled(1.0, 6.65), 11, 30) == 0.0


# ------------------------------------------------------------ salvage terms
@pytest.mark.parametrize("kw", [
    dict(agreed_value_usd=0), dict(agreed_value_usd=-1), dict(agreed_value_usd=float("nan")),
    dict(teu=0), dict(teu=1.5), dict(bind_lead_days=-1), dict(sale_lag_days=-1),
    dict(sale_lag_days=2.5), dict(storage_usd_per_teu_day=-1), dict(cost_of_capital=-0.1),
    dict(resale_discount=-0.01), dict(resale_discount=1.0), dict(target_loss_ratio=0),
    dict(target_loss_ratio=1.1), dict(storage_usd_per_teu_day=float("inf"))])
def test_salvage_terms_reject_bad_inputs(kw):
    with pytest.raises(ValueError):
        lc.SalvageTerms(**kw)


def test_salvage_defaults_follow_the_worked_case():
    t = lc.SalvageTerms()
    assert t.agreed_value_usd == SwapCase().notional_usd == 1_200_000
    assert t.teu == SwapCase().teu == 40
    assert t.target_loss_ratio == LongStop().target_loss_ratio
    assert t.credit_rises is False
    assert t.price_window_days(30, 5) == 8 + 30 + 5 + 14


# ------------------------------------------------------------ net loss arithmetic
def test_net_loss_flat_price_by_hand():
    t = lc.SalvageTerms()
    n = lc.net_loss(t, 0.0, 6)
    assert n.price_usd == 0.0
    assert n.discount_usd == pytest.approx(24_000)
    assert n.storage_usd == pytest.approx(40 * 10 * 14)
    assert n.carry_usd == pytest.approx(1_200_000 * 0.08 * 20 / 365)
    assert n.total_usd == pytest.approx(24_000 + 5_600 + 1_200_000 * 0.08 * 20 / 365)


def test_net_loss_fall_and_rise():
    t = lc.SalvageTerms(storage_usd_per_teu_day=0, cost_of_capital=0, resale_discount=0)
    assert lc.net_loss(t, -0.10, 0).total_usd == pytest.approx(120_000)
    assert lc.net_loss(t, 0.10, 0).total_usd == 0.0              # rise not credited
    t2 = lc.SalvageTerms(storage_usd_per_teu_day=0, cost_of_capital=0, resale_discount=0,
                         credit_rises=True)
    assert lc.net_loss(t2, 0.10, 0).total_usd == pytest.approx(-120_000)


def test_discount_applies_to_the_moved_price():
    t = lc.SalvageTerms(storage_usd_per_teu_day=0, cost_of_capital=0, resale_discount=0.02)
    # proceeds = 1.2M x 0.9 x 0.98; loss = 1.2M - proceeds
    assert lc.net_loss(t, -0.10, 0).total_usd == pytest.approx(1_200_000 - 1_200_000 * 0.9 * 0.98)


def test_net_loss_scales_with_a_partial_lot():
    whole = lc.SalvageTerms()
    half = lc.SalvageTerms(agreed_value_usd=600_000, teu=20)
    assert lc.net_loss(half, -0.05, 10).total_usd == pytest.approx(lc.net_loss(whole, -0.05, 10).total_usd / 2)


@pytest.mark.parametrize("change, days", [(-1.0, 0), (-1.5, 0), (0.0, -1), (float("nan"), 0)])
def test_net_loss_rejects_bad_inputs(change, days):
    with pytest.raises(ValueError):
        lc.net_loss(lc.SalvageTerms(), change, days)


def test_no_negative_zero_price_part():
    assert str(lc.net_loss(lc.SalvageTerms(), 0.05, 0).price_usd) == "0.0"


# ------------------------------------------------------------ severity
def test_severity_on_flat_series_is_costs_only():
    t = lc.SalvageTerms()
    s = lc.severity(SEPT, FLAT, t)
    assert s.expected.price_usd == pytest.approx(0)
    expected_carry = sum(p * lc.net_loss(t, 0, k).carry_usd for k, p in lc.excess_after_long_stop(SEPT))
    assert s.expected.carry_usd == pytest.approx(expected_carry)
    assert s.expected.total_usd == pytest.approx(24_000 + 5_600 + expected_carry)
    assert s.stress_change == 0.0


def test_severity_on_steady_fall():
    # 1% fall every month; the window is 2 months for a roll, so about a 2% fall
    pts = series([100 * 0.99 ** i for i in range(40)])
    t = lc.SalvageTerms(storage_usd_per_teu_day=0, cost_of_capital=0, resale_discount=0)
    s = lc.severity(SEPT, pts, t)
    months = pricemoves.months_for_days(t.price_window_days(30, s.median_days_after))
    assert s.stress_change == pytest.approx(0.99 ** months - 1)
    assert 0.015 < s.share < 0.05


def test_rising_series_costs_nothing_on_price_unless_credited():
    pts = series([100 * 1.01 ** i for i in range(40)])
    assert lc.severity(SEPT, pts).expected.price_usd == pytest.approx(0)
    credited = lc.severity(SEPT, pts, lc.SalvageTerms(credit_rises=True))
    assert credited.expected.price_usd < 0


def test_crediting_rises_never_raises_the_loss():
    a = lc.severity(SEPT, POINTS)
    b = lc.severity(SEPT, POINTS, lc.SalvageTerms(credit_rises=True))
    assert b.expected.total_usd <= a.expected.total_usd


def test_severity_never_passed_raises():
    with pytest.raises(ValueError, match="never passed"):
        lc.severity(lc.Rolled(1.0, 6.65), POINTS)


def test_severity_rejects_a_broken_series():
    with pytest.raises(ValueError):
        lc.severity(SEPT, [Point("2020-01", 100), Point("2020-03", 99)])
    with pytest.raises(ValueError):
        lc.severity(SEPT, [Point("2020-01", 100)])


def test_short_series_windows_capped_and_flagged():
    s = lc.severity(lc.Disruption(), series([100, 99, 98]))
    assert s.windows_capped is True
    assert s.expected.price_usd > 0
    assert lc.severity(SEPT, POINTS).windows_capped is False


def test_fat_tail_costs_more_per_claim():
    roll, dis = lc.severity(SEPT, POINTS), lc.severity(lc.Disruption(), POINTS)
    assert dis.mean_days_after > roll.mean_days_after
    assert dis.expected.carry_usd > roll.expected.carry_usd
    assert dis.expected.total_usd > roll.expected.total_usd


def test_unknown_and_roll_share_severity_when_means_match():
    # both exponential past the long stop with the same mean: same arrival spread
    a, b = lc.severity(SEPT, POINTS), lc.severity(lc.Unknown(6.65), POINTS)
    assert a.expected.total_usd == pytest.approx(b.expected.total_usd)


def test_public_proxy_severity_is_well_below_longstop_assumption_but_stress_is_near_it():
    s = lc.severity(SEPT, POINTS)
    assert 0.03 < s.share < 0.07
    assert s.share < LongStop().net_severity_share
    assert 0.10 < s.stress_share < 0.16


def test_premium_formula():
    s = lc.severity(SEPT, POINTS)
    assert s.pure_cost_usd == pytest.approx(s.chance * s.expected.total_usd)
    assert s.premium_usd == pytest.approx(s.pure_cost_usd / 0.60)


def test_premium_by_cause_order():
    p = {type(c): lc.severity(c, POINTS).premium_usd for c in lc.causes(SEPT)}
    assert p[lc.Rolled] < p[lc.Unknown] < p[lc.Disruption]


def test_worst_month_roll_still_cheaper_than_placeholder():
    worst = max(lc.rolled_by_month(MONTHS), key=lambda x: x[1])
    m = next(m for m in MONTHS if m.month == worst[0])
    s = lc.severity(lc.Rolled(m.on_time_share, m.mean_lateness_days, m.month), POINTS)
    assert s.premium_usd < SwapCase().premium_usd


# ------------------------------------------------------------ decisions
def test_decide_boundaries():
    s = lc.severity(SEPT, POINTS)
    assert not lc.decide(s, s.chance).declined           # equal to appetite is priced
    assert lc.decide(s, s.chance - 1e-9).declined
    assert lc.decide(s, 1.0).declined is False
    assert lc.decide(s, 0.0).declined is True
    assert "purchase route" in lc.decide(s, 0.0).reason
    assert "within" in lc.decide(s, 1.0).reason


@pytest.mark.parametrize("bad", [-0.1, 1.1, float("nan")])
def test_decide_rejects_bad_appetite(bad):
    with pytest.raises(ValueError):
        lc.decide(lc.severity(SEPT, POINTS), bad)


def test_default_disruption_declined_and_roll_priced():
    assert lc.decide(lc.severity(lc.Disruption(), POINTS)).declined
    assert not lc.decide(lc.severity(SEPT, POINTS)).declined


def test_first_long_stop_within():
    d = lc.Disruption()
    day = lc.first_long_stop_within(d)
    assert lc.chance_of_passing(d, 11, day) <= 0.10 < lc.chance_of_passing(d, 11, day - 1)
    roll = lc.first_long_stop_within(SEPT)
    assert lc.chance_of_passing(SEPT, 11, roll) <= 0.10 < lc.chance_of_passing(SEPT, 11, roll - 1)
    assert roll < day                                     # a roll fits sooner than a disruption
    assert lc.first_long_stop_within(SEPT, max_chance=1.0) == 12   # the first day after the delay
    assert lc.first_long_stop_within(lc.Disruption(1.5, 200), limit=90) is None


# ------------------------------------------------------------ public months
def test_latest_rolled_reads_last_usable_month():
    r = lc.latest_rolled(MONTHS)
    last = [m for m in MONTHS if m.usable][-1]
    assert (r.month, r.on_time_share, r.mean_lateness_days) == (last.month, last.on_time_share,
                                                                last.mean_lateness_days)


def test_latest_rolled_skips_unusable_and_fails_on_none():
    ms = [month("2025-01", 0.5, 6.0), Month("2025-02", 0.4, None, "https://x.org", "d")]
    assert lc.latest_rolled(ms).month == "2025-01"
    with pytest.raises(ValueError):
        lc.latest_rolled([Month("2025-02", 0.4, None, "https://x.org", "d")])


def test_rolled_by_month_covers_every_usable_month():
    rows = lc.rolled_by_month(MONTHS)
    assert len(rows) == sum(m.usable for m in MONTHS) == 23
    assert all(0 < c < 0.05 for _, c in rows)


# ------------------------------------------------------------ report and CLI
@pytest.fixture(scope="module")
def text():
    return lc.report(POINTS, MONTHS)


def test_report_labels(text):
    assert "NOT A QUOTE" in text
    assert "Invented" in text and "proxy" in text
    assert "Not a quote, not a result." in text
    assert "—" not in text and "–" not in text
    assert "Lodestar" not in text


def test_report_sections_and_placeholder(text):
    for part in ("PART 1", "PART 2", "PART 3", "Selection:", "DECLINED", "$16,000", "$17,230"):
        assert part in text


def test_report_without_prices_keeps_part_one():
    t = lc.report(None, MONTHS, price_error="file missing")
    assert "PART 1" in t and "not available (file missing)" in t and "PART 3" not in t


def test_report_with_never_passing_roll():
    ms = [month("2025-01", 1.0, 6.0)]
    t = lc.report(POINTS, ms)
    assert "never passes the long stop" in t
    assert "Selection:" in t  # unknown and disruption still priced


def test_report_long_stop_beyond_grid_and_delay_past_some_columns():
    t = lc.report(POINTS, MONTHS, delay_days=40, long_stop_day=70)
    assert "n/a" in t


def test_main_runs(capsys):
    assert lc.main([]) == 0
    assert "PART 3" in capsys.readouterr().out


def test_main_flags(capsys):
    assert lc.main(["--long-stop", "45", "--shape", "3", "--mean-extra", "7", "--credit-rises",
                    "--sale-lag", "0", "--storage", "0", "--discount", "0", "--max-chance", "0.5"]) == 0
    out = capsys.readouterr().out
    assert "long stop at T+45" in out and "Price rises credited to the insurer: yes" in out
    assert "DECLINED" not in out


def test_main_missing_price_file(capsys, tmp_path):
    assert lc.main(["--price-file", str(tmp_path / "none.csv")]) == 0
    assert "not available" in capsys.readouterr().out


@pytest.mark.parametrize("argv", [["--long-stop", "11"], ["--shape", "1"], ["--discount", "1"],
                                  ["--max-chance", "2"], ["--sale-lag", "-1"], ["--delay", "-2"]])
def test_main_rejects_bad_flags(argv):
    with pytest.raises(SystemExit) as e:
        lc.main(argv)
    assert e.value.code == 2


def test_worked_case_untouched():
    c = SwapCase()
    assert (c.premium_usd, c.swap_cost_usd, c.delay_days) == (16_000, 68_000, 11)
