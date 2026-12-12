"""Stockout probability from arrival-estimate revisions (SIMULATED, invented history)."""
import math
import random
from dataclasses import replace

import pytest

from steadpoc import stockoutrisk as sr
from steadpoc.simulate import Assumptions
from steadpoc.warning import EtaUpdate, evaluate


def u(lead, delay, booking="B1"):
    return EtaUpdate(booking, lead, delay)


def hist(final, safety, updates, booking="B1", key=("P", "Plant", "G")):
    return sr.ShipmentHistory(booking, *key, safety, final,
                              tuple(EtaUpdate(booking, lead, d) for lead, d in updates))


SMALL = sr.HistoryAssumptions(shipments=300)


@pytest.fixture(scope="module")
def train():
    return sr.synthetic_histories(sr.HistoryAssumptions())


@pytest.fixture(scope="module")
def test_set():
    return sr.synthetic_histories(sr.HistoryAssumptions(seed=19))


@pytest.fixture(scope="module")
def normal(train):
    return sr.fit(train)


@pytest.fixture(scope="module")
def empirical(train):
    return sr.fit_empirical(train)


# ---------------------------------------------------------------- horizon and inputs

@pytest.mark.parametrize("lead,delay,h", [(10, 0, 10), (10, 5, 15), (0, 0, 0), (0, 4, 4),
                                          (-3, 5, 2), (-5, 5, 0), (-9, 5, 0), (30, 11, 41)])
def test_horizon_is_days_to_estimated_arrival_never_negative(lead, delay, h):
    assert sr.horizon_days(u(lead, delay)) == h


@pytest.mark.parametrize("bad", [u(5, -1), u(5.0, 1), u(5, 1.5), u(True, 1), u(5, None)])
def test_bad_updates_are_refused(bad):
    with pytest.raises((TypeError, ValueError)):
        sr.horizon_days(bad)


def test_non_update_refused():
    with pytest.raises(TypeError):
        sr.horizon_days((5, 1))


# ---------------------------------------------------------------- normal model

@pytest.mark.parametrize("kw", [dict(var_per_day=-0.1), dict(var_per_day=math.nan),
                                dict(bias_per_day=math.inf), dict(bias_per_day=True),
                                dict(var_per_day="1"), dict(residuals=-1),
                                dict(residuals=1.0)])
def test_revision_model_validates(kw):
    with pytest.raises((TypeError, ValueError)):
        sr.RevisionModel(**kw)


@pytest.mark.parametrize("e", range(0, 21, 2))
@pytest.mark.parametrize("s", range(0, 21, 3))
def test_no_horizon_left_equals_the_rule(e, s, normal, empirical):
    upd = u(-e, e)                       # arrival day: horizon 0
    rule = evaluate(upd, s)
    for m in (normal, empirical, sr.RevisionModel(0.5, 4.0)):
        f = m.forecast(upd, s)
        assert f.probability == (1.0 if rule else 0.0)
        assert f.expected_days == (rule.stockout_days if rule else 0)
        assert f.spread_days == 0


@pytest.mark.parametrize("e,s", [(0, 0), (5, 5), (6, 5), (11, 5), (3, 12), (20, 0)])
def test_no_error_model_equals_the_rule_at_any_horizon(e, s):
    m = sr.RevisionModel(0.0, 0.0)
    for lead in (30, 12, 8, 0):
        r = sr.assess(u(lead, e), s, m)
        assert r.stockout_probability == (1.0 if r.rule_alerts else 0.0)
        assert r.expected_stockout_days == max(0, e - s)


def test_drift_without_spread_uses_whole_days():
    m = sr.RevisionModel(bias_per_day=0.1, var_per_day=0.0)
    # estimate 4, horizon 14 -> mean 5.4; stock 5: 5.4 < 5.5, no stockout in whole days
    assert m.forecast(u(10, 4), 5).probability == 0.0
    # horizon 15 -> mean 5.5 -> stockout
    assert m.forecast(u(11, 4), 5).probability == 1.0
    assert m.forecast(u(11, 4), 5).expected_days == pytest.approx(0.5)


def test_probability_is_one_half_at_the_half_day_boundary():
    m = sr.RevisionModel(0.0, 1.0)
    # estimate 5, stock 4.5 is not allowed (whole days); estimate 5 vs stock 5 -> mean 5,
    # threshold 5.5 -> below one half; estimate 6 vs stock 5 -> above one half
    assert m.forecast(u(10, 5), 5).probability < 0.5
    assert m.forecast(u(9, 6), 5).probability > 0.5
    # same horizon (15 days), so the same spread: symmetric around 5.5
    lo, hi = m.forecast(u(10, 5), 5).probability, m.forecast(u(9, 6), 5).probability
    assert lo + hi == pytest.approx(1.0)


def test_normal_probability_and_days_move_the_right_way(normal):
    ps = [normal.forecast(u(15, 6), s).probability for s in range(0, 25)]
    ds = [normal.forecast(u(15, 6), s).expected_days for s in range(0, 25)]
    assert all(b <= a for a, b in zip(ps, ps[1:]))
    assert all(b <= a for a, b in zip(ds, ds[1:]))
    pe = [normal.forecast(u(15, e), 8).probability for e in range(0, 25)]
    assert all(b >= a for a, b in zip(pe, pe[1:]))
    assert all(0 <= p <= 1 for p in ps + pe)


def test_more_horizon_means_more_spread():
    m = sr.RevisionModel(0.0, 1.0)
    spreads = [m.forecast(u(lead, 3), 5).spread_days for lead in (0, 3, 8, 15, 30)]
    assert all(b > a for a, b in zip(spreads, spreads[1:]))
    # a delay just below stock is likelier to break through from farther out
    p = [m.forecast(u(lead, 3), 5).probability for lead in (0, 3, 8, 15, 30)]
    assert all(b > a for a, b in zip(p, p[1:]))


def test_normal_expected_days_matches_monte_carlo():
    m = sr.RevisionModel(0.2, 1.5)
    upd, s = u(12, 7), 9
    f = m.forecast(upd, s)
    rng = random.Random(1)
    draws = [rng.gauss(f.mean_days, f.spread_days) for _ in range(200_000)]
    mc = sum(max(0.0, d - s) for d in draws) / len(draws)
    assert f.expected_days == pytest.approx(mc, rel=0.02)
    assert f.expected_days >= max(0.0, f.mean_days - s)


# ---------------------------------------------------------------- empirical model

def _hand_histories():
    # every update at horizon 10 (lead 10, estimate 0) for shipments whose final
    # delays are 0, 0, 2, 4, 10: errors 0, 0, 2, 4, 10 in band 8-14, not flagged
    return [hist(f, 3, [(10, 0)] + [(-f, f)], booking=f"H{i}")
            for i, f in enumerate((0, 0, 2, 4, 10))]


def test_empirical_exact_share_and_expected_days():
    m = sr.fit_empirical(_hand_histories(), min_count=1)
    f = m.forecast(u(10, 0, "X"), 3)
    assert f.probability == pytest.approx(2 / 5)            # finals 4 and 10 exceed 3
    assert f.expected_days == pytest.approx((1 + 7) / 5)
    assert f.mean_days == pytest.approx(16 / 5)
    # stock 0: three errors above 0
    assert m.forecast(u(10, 0, "X"), 0).probability == pytest.approx(3 / 5)
    # estimate 2 at the same horizon band shifts errors by 2: finals 2, 2, 4, 6, 12
    f2 = m.forecast(u(8, 2, "X"), 3)          # horizon 10, but flagged: falls back
    assert m.pool_for(u(8, 2, "X")) is m.pools[(None, None)]
    assert f2.probability == pytest.approx(3 / 5)   # finals 4, 6 and 12 exceed 3


def test_empirical_falls_back_when_a_band_is_thin():
    hs = _hand_histories()
    m = sr.fit_empirical(hs, min_count=6)       # every pool has 5 errors
    assert m.pool_for(u(10, 0, "X")) is m.pools[(None, None)]
    m1 = sr.fit_empirical(hs, min_count=5)
    band = m1.band(10)
    assert m1.pool_for(u(10, 0, "X")) is m1.pools[(band, False)]
    # a band with no errors at all uses the flag pool
    assert m1.pool_for(u(30, 0, "X")) is m1.pools[(None, False)]


@pytest.mark.parametrize("kw", [dict(min_count=0), dict(edges=(8, 4)), dict(edges=(4, 4)),
                                dict(edges=(0, 4)), dict(edges=(4.5,)), dict(min_count=2.0)])
def test_empirical_fit_validates(kw):
    with pytest.raises((TypeError, ValueError)):
        sr.fit_empirical(_hand_histories(), **kw)


def test_fits_need_updates_with_a_horizon():
    only_arrivals = [hist(5, 3, [(-5, 5)])]
    with pytest.raises(ValueError):
        sr.fit(only_arrivals)
    with pytest.raises(ValueError):
        sr.fit_empirical(only_arrivals)
    with pytest.raises(ValueError):
        sr.fit([])
    with pytest.raises(ValueError):
        sr.fit([hist(5, 3, [(10, 0), (-5, 5)])])    # one pair is not enough for two numbers


def test_empirical_monotone_and_bounded(empirical):
    for upd in (u(25, 0), u(12, 4), u(9, 9), u(3, 15)):
        ps = [empirical.forecast(upd, s).probability for s in range(0, 30)]
        ds = [empirical.forecast(upd, s).expected_days for s in range(0, 30)]
        assert all(b <= a for a, b in zip(ps, ps[1:]))
        assert all(b <= a + 1e-12 for a, b in zip(ds, ds[1:]))
        assert all(0 <= p <= 1 for p in ps) and all(d >= 0 for d in ds)


def test_empirical_expected_days_brute_force(empirical):
    upd, s = u(12, 3), 4
    pool = empirical.pool_for(upd)
    brute = sum(max(0, 3 + r - s) for r in pool.residuals) / len(pool.residuals)
    assert empirical.forecast(upd, s).expected_days == pytest.approx(brute)


def test_on_time_news_far_out_still_carries_risk_for_a_thin_stock(empirical):
    """The one pattern in the invented history: delays show about 10 days before T."""
    far = empirical.forecast(u(25, 0), 0).probability
    near = empirical.forecast(u(2, 0), 0).probability
    assert far > near
    assert far > 0.3                    # about half of shipments are late
    assert evaluate(u(25, 0), 0) is None   # the rule says nothing


# ---------------------------------------------------------------- fit recovers a known model

def test_normal_fit_recovers_parameters_from_its_own_model():
    rng = random.Random(7)
    hs = []
    for i in range(3000):
        lead = rng.choice([5, 10, 20, 30])
        est = rng.randint(25, 35)          # far from 0, so no draw needs clamping
        h = lead + est
        final = round(est + 0.05 * h + rng.gauss(0, math.sqrt(0.8 * h)))
        assert final > 0
        hs.append(hist(final, 5, [(lead, est), (-final, final)], booking=f"F{i}"))
    m = sr.fit(hs)
    assert m.bias_per_day == pytest.approx(0.05, abs=0.02)
    assert m.var_per_day == pytest.approx(0.8, rel=0.15)
    assert m.residuals == len(hs)


def test_fit_ignores_arrival_day_updates():
    hs = [hist(4, 2, [(10, 2), (-4, 4)], "A"), hist(0, 2, [(10, 0), (0, 0)], "B")]
    m = sr.fit(hs)
    assert m.residuals == 2
    assert m.bias_per_day == pytest.approx(2 / (12 + 10))


# ---------------------------------------------------------------- assess and histories

def test_assess_reports_the_rule_beside_the_model(normal):
    r = sr.assess(u(12, 9, "BK"), 5, normal)
    assert r.booking == "BK" and r.lead_days == 12 and r.estimate_days == 9
    assert r.rule_alerts is True and r.safety_stock_days == 5
    assert sr.assess(u(12, 5), 5, normal).rule_alerts is False      # equal is no alert


@pytest.mark.parametrize("s", [-1, 2.5, True, None])
def test_assess_refuses_bad_stock(s, normal):
    with pytest.raises((TypeError, ValueError)):
        sr.assess(u(10, 3), s, normal)


def test_history_validation():
    with pytest.raises(ValueError):
        sr.ShipmentHistory("A", "P", "Pl", "G", 3, 5, (EtaUpdate("B", 10, 0),))
    with pytest.raises(ValueError):
        hist(5, 3, [(5, 1), (10, 2)])                     # not earliest first
    with pytest.raises(ValueError):
        hist(5, 3, [(10, 1), (10, 2)])                    # two on one day
    with pytest.raises(ValueError):
        hist(5, 3, [(10, 1), (-6, 5)])                    # after the real arrival
    with pytest.raises(TypeError):
        sr.ShipmentHistory("A", "P", "Pl", "G", 3, 5, ((10, 1),))
    with pytest.raises(ValueError):
        hist(-1, 3, [(10, 0)])
    with pytest.raises(ValueError):
        hist(1, -3, [(10, 0)])
    assert hist(5, 3, []).updates == ()


@pytest.mark.parametrize("final,safety,stockout", [(5, 5, False), (6, 5, True),
                                                    (0, 0, False), (1, 0, True)])
def test_stockout_is_strictly_longer_than_stock(final, safety, stockout):
    assert hist(final, safety, []).stockout is stockout


# ---------------------------------------------------------------- invented histories

def test_synthetic_histories_are_well_formed_and_repeatable():
    a = sr.synthetic_histories(SMALL)
    b = sr.synthetic_histories(SMALL)
    assert a == b
    assert a != sr.synthetic_histories(replace(SMALL, seed=99))
    for h in a:
        leads = [x.days_before_scheduled_arrival for x in h.updates]
        assert leads[0] == SMALL.first_update_days or h.final_delay_days + 30 <= 0
        assert leads[-1] == -h.final_delay_days
        assert h.updates[-1].delay_days == h.final_delay_days
        assert all(x.delay_days >= 0 for x in h.updates)
        assert all(sr.horizon_days(x) >= 0 for x in h.updates)


def test_synthetic_on_time_share_follows_the_public_figure():
    hs = sr.synthetic_histories(sr.HistoryAssumptions(shipments=4000))
    share = sum(h.final_delay_days == 0 for h in hs) / len(hs)
    assert share == pytest.approx(Assumptions.on_time_share, abs=0.03)
    late = [h.final_delay_days for h in hs if h.final_delay_days > 0]
    assert sum(late) / len(late) == pytest.approx(Assumptions.mean_lateness_days, rel=0.1)


def test_noise_free_history_shown_from_the_start_is_exact():
    a = sr.HistoryAssumptions(shipments=200, noise_sd_per_sqrt_day=0.0,
                              mean_onset_days=40, onset_sd_days=0)
    for h in sr.synthetic_histories(a):
        assert {x.delay_days for x in h.updates} == {h.final_delay_days}


def test_delay_hidden_until_onset():
    a = sr.HistoryAssumptions(shipments=300, noise_sd_per_sqrt_day=0.0,
                              mean_onset_days=6, onset_sd_days=0)
    for h in sr.synthetic_histories(a):
        for x in h.updates:
            if x.days_before_scheduled_arrival > 6:
                assert x.delay_days == 0
            else:
                assert x.delay_days == h.final_delay_days


def test_all_on_time_history():
    hs = sr.synthetic_histories(sr.HistoryAssumptions(shipments=50, on_time_share=1.0,
                                                      mean_lateness_days=0))
    assert all(h.final_delay_days == 0 for h in hs)
    assert all(not h.stockout for h in hs)


def test_first_update_at_t_works():
    hs = sr.synthetic_histories(sr.HistoryAssumptions(shipments=50, first_update_days=0))
    for h in hs:
        assert h.updates[0].days_before_scheduled_arrival in (0, -h.final_delay_days)


@pytest.mark.parametrize("kw", [dict(shipments=0), dict(shipments=1.5), dict(on_time_share=1.2),
                                dict(on_time_share=-0.1), dict(mean_lateness_days=0),
                                dict(safety_stock_sd_days=-1), dict(first_update_days=-1),
                                dict(update_every_days=0), dict(noise_sd_per_sqrt_day=-0.1),
                                dict(mean_onset_days=math.nan), dict(onset_sd_days=-1),
                                dict(slip_per_day=math.inf), dict(seed=1.5),
                                dict(mean_safety_stock_days=-1)])
def test_history_assumptions_validate(kw):
    with pytest.raises((TypeError, ValueError)):
        sr.HistoryAssumptions(**kw)


# ---------------------------------------------------------------- comparison

def test_compare_counts_first_alerts_and_lead():
    hs = [hist(8, 3, [(12, 0), (9, 6), (6, 8), (-8, 8)], "S1"),     # stockout, rule at 9
          hist(2, 3, [(12, 5), (9, 2), (-2, 2)], "S2"),            # false alert at 12
          hist(0, 3, [(12, 0), (0, 0)], "S3"),                     # quiet
          hist(9, 2, [(12, 0), (6, 0), (3, 9), (-9, 9)], "S4")]    # stockout, late at 3
    rule = sr.compare(hs, (), min_lead_days=8)[0]
    assert rule.name.startswith("rule")
    assert (rule.stockouts, rule.alerts, rule.true_alerts, rule.false_alerts) == (2, 3, 2, 1)
    assert rule.in_time == 1 and rule.late_or_missed == 1
    assert rule.mean_true_lead_days == pytest.approx((9 + 3) / 2)
    assert rule.in_time_share == pytest.approx(0.5)
    assert rule.false_per_100_alerts == pytest.approx(100 / 3)
    # an alert exactly at the minimum lead counts as in time
    assert sr.compare(hs, (), min_lead_days=9)[0].in_time == 1
    assert sr.compare(hs, (), min_lead_days=10)[0].in_time == 0


def test_compare_rows_add_up(test_set, normal, empirical):
    rows = sr.compare(test_set, (normal, empirical))
    assert len(rows) == 1 + 2 * len(sr.DEFAULT_THRESHOLDS)
    for r in rows:
        assert r.true_alerts + r.false_alerts == r.alerts
        # the last update equals the final delay, so every stockout is alerted at the latest
        # on arrival, by the rule and by every model at any threshold up to 100%
        assert r.true_alerts == r.stockouts
        assert 0 <= r.in_time <= r.stockouts
    # a lower threshold never alerts later or less
    for name in ("normal", "empirical"):
        mine = [r for r in rows if r.name.startswith(name)]
        assert all(b.alerts <= a.alerts for a, b in zip(mine, mine[1:]))
        assert all(b.in_time <= a.in_time for a, b in zip(mine, mine[1:]))


def test_perfect_estimates_leave_nothing_for_a_model():
    a = sr.HistoryAssumptions(shipments=400, noise_sd_per_sqrt_day=0.0,
                              mean_onset_days=40, onset_sd_days=0)
    hs = sr.synthetic_histories(a)
    m = sr.fit(hs)
    assert m.bias_per_day == 0 and m.var_per_day == 0
    rows = sr.compare(hs, (m, sr.fit_empirical(hs)))
    for r in rows:
        assert r.false_alerts == 0 and r.in_time == r.stockouts
    cal = sr.calibration(hs, m)
    assert cal.brier_model == 0 and cal.brier_rule == 0


@pytest.mark.parametrize("t", [0, -0.1, 1.01, math.nan, "0.5"])
def test_compare_refuses_bad_thresholds(t, normal):
    with pytest.raises((TypeError, ValueError)):
        sr.compare([], (normal,), thresholds=(t,))


def test_compare_on_nothing():
    r = sr.compare([], ())[0]
    assert r.stockouts == 0 and r.in_time_share is None and r.false_per_100_alerts is None
    assert r.mean_true_lead_days is None


# ---------------------------------------------------------------- calibration

def test_calibration_bins_add_up(test_set, empirical):
    cal = sr.calibration(test_set, empirical)
    assert sum(c for _, _, c, _, _ in cal.bins) == cal.updates
    assert cal.updates == sum(len(h.updates) for h in test_set)
    assert 0 <= cal.brier_model <= 1 and 0 <= cal.brier_rule <= 1
    for lo, hi, c, mp, ob in cal.bins:
        if c:
            assert lo - 1e-12 <= mp <= hi + 1e-12
            assert 0 <= ob <= 1


def test_calibration_lead_filter(test_set, empirical):
    early = sr.calibration(test_set, empirical, min_lead_days=8)
    assert early.updates == sum(1 for h in test_set for x in h.updates
                                if x.days_before_scheduled_arrival >= 8)
    with pytest.raises(ValueError):
        sr.calibration(test_set, empirical, min_lead_days=10**5)
    with pytest.raises(ValueError):
        sr.calibration(test_set, empirical, bins=0)


@pytest.mark.parametrize("seed", [3, 11, 29, 47])
def test_empirical_beats_the_rule_on_brier_in_the_invented_history(seed):
    """A check of the invented setup, not a finding about real data."""
    a = sr.HistoryAssumptions(shipments=1500, seed=seed)
    m = sr.fit_empirical(sr.synthetic_histories(a))
    cal = sr.calibration(sr.synthetic_histories(replace(a, seed=seed + 1000)), m,
                         min_lead_days=8)
    assert cal.brier_model < cal.brier_rule
    # and it is roughly calibrated where it has many updates
    for lo, hi, c, mp, ob in cal.bins:
        if c >= 500:
            assert ob == pytest.approx(mp, abs=0.08)


# ---------------------------------------------------------------- risk board

def test_risk_board_takes_the_latest_known_update_and_the_riskiest_per_grade():
    m = sr.RevisionModel(0.0, 0.0)          # rule-like, so the board is easy to read
    k1, k2 = ("A", "PlA", "G1"), ("B", "PlB", "G2")
    hs = [hist(9, 3, [(20, 0), (12, 9), (-9, 9)], "X1", k1),
          hist(2, 3, [(20, 2), (-2, 2)], "X2", k1),
          hist(1, 5, [(20, 1), (8, 1), (-1, 1)], "X3", k2),
          hist(4, 1, [(5, 4), (-4, 4)], "X4", k2)]   # no update by T-10
    board = sr.risk_board(hs, m, 10)
    assert [key for key, _ in board] == [k1, k2]
    assert board[0][1].booking == "X1" and board[0][1].stockout_probability == 1.0
    assert board[1][1].booking == "X3" and board[1][1].lead_days == 20
    # seen at T-25 nothing is known yet
    assert sr.risk_board(hs, m, 25) == []


def test_risk_board_rejects_bad_day(normal):
    with pytest.raises(TypeError):
        sr.risk_board([], normal, 2.5)


# ---------------------------------------------------------------- report and command line

def test_report_is_labelled_and_repeatable():
    text = sr.report(sr.HistoryAssumptions(shipments=400))
    assert text.startswith("SIMULATED")
    assert "INVENTED" in text and "Not a result" in text
    assert "rule (warning.py)" in text and "empirical at 20%" in text
    assert "DATA_AUDIT.md row D" in text
    assert "\u2014" not in text                    # house rule: no em dashes
    assert text == sr.report(sr.HistoryAssumptions(shipments=400))


def test_main_runs(capsys):
    assert sr.main(["--shipments", "200", "--board-days", "12"]) == 0
    out = capsys.readouterr().out
    assert "Risk board at T-12" in out


@pytest.mark.parametrize("args", [["--shipments", "0"], ["--noise", "-1"],
                                  ["--onset", "nan"], ["--stock", "-2"]])
def test_main_refuses_bad_arguments(args):
    with pytest.raises(SystemExit) as e:
        sr.main(args)
    assert e.value.code == 2


def test_source_has_no_em_dash():
    assert "\u2014" not in open(sr.__file__, encoding="utf-8").read()
