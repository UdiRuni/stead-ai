"""How often a delay outruns stock (simulated shares by days of safety stock)."""
import csv
import math
import random

import pytest

from steadpoc import stockdays as sd
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.simulate import Assumptions
from steadpoc.warning import EtaUpdate, evaluate


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-11-30")


def exact_tail(stock, mean, upto=2000):
    """Brute-force P(max(1, round(X)) > stock) from the probability of each whole day."""
    return sum(sd._p_delay(k, mean) for k in range(max(1, stock + 1), upto))


# Ties to the rest of the POC
def test_default_stock_levels_are_the_ones_the_ceo_asked_for():
    assert sd.STOCK_DAYS == (5, 10, 15, 30)


def test_worked_case_stock_is_in_the_table():
    assert SwapCase().safety_stock_days in sd.STOCK_DAYS


def test_exponential_draw_is_the_same_as_simulate():
    mean = Assumptions().mean_lateness_days
    a, b = random.Random(7), random.Random(7)
    ours = [sd.draw_delay(a, mean) for _ in range(500)]
    theirs = [max(1, round(b.expovariate(1 / mean))) for _ in range(500)]
    assert ours == theirs


@pytest.mark.parametrize("delay,stock", [(5, 5), (6, 5), (4, 5), (1, 0), (30, 30), (31, 30)])
def test_stop_rule_matches_the_alert_rule(delay, stock):
    alert = evaluate(EtaUpdate("BK", 10, delay), stock)
    assert (alert is not None) == (delay > stock)


# The exact formula
@pytest.mark.parametrize("mean", [1.0, 4.68, 5.5, 6.65, 20.0])
@pytest.mark.parametrize("stock", [0, 1, 2, 5, 10, 15, 30])
def test_formula_equals_sum_of_whole_day_chances(stock, mean):
    assert sd.late_tail(stock, mean) == pytest.approx(exact_tail(stock, mean), rel=1e-9, abs=1e-15)


def test_whole_day_chances_sum_to_one():
    for mean in (0.3, 5.0, 40.0):
        assert sum(sd._p_delay(k, mean) for k in range(1, 5000)) == pytest.approx(1.0)
        assert all(sd._p_delay(k, mean) >= 0 for k in range(1, 200))


def test_zero_stock_means_every_late_shipment_stops():
    assert sd.late_tail(0, 6.65) == 1.0
    assert sd.stop_share(0, 0.506, 6.65) == pytest.approx(0.494)


def test_worked_values_september_2026():
    # 49.4% late, exp(-5.5 / 6.65) of them past 5 days
    assert sd.stop_share(5, 0.506, 6.65) == pytest.approx(0.494 * math.exp(-5.5 / 6.65))
    assert sd.stop_share(30, 0.506, 6.65) == pytest.approx(0.494 * math.exp(-30.5 / 6.65))


def test_all_on_time_means_no_stops():
    assert sd.stop_share(5, 1.0, 6.65) == 0.0


def test_all_late_is_just_the_tail():
    assert sd.stop_share(10, 0.0, 6.65) == sd.late_tail(10, 6.65)


def test_more_stock_never_stops_more_often():
    shares = [sd.stop_share(s, 0.5, 6.0) for s in range(0, 61)]
    assert all(a > b for a, b in zip(shares, shares[1:]))


def test_longer_delays_stop_more_often():
    assert sd.stop_share(10, 0.5, 4.0) < sd.stop_share(10, 0.5, 6.0) < sd.stop_share(10, 0.5, 9.0)


def test_lower_on_time_share_stops_more_often():
    assert sd.stop_share(10, 0.65, 6.0) < sd.stop_share(10, 0.50, 6.0)


def test_tiny_mean_and_large_stock_gives_a_tiny_share_not_an_error():
    assert 0.0 <= sd.stop_share(365, 0.5, 0.5) < 1e-300


# Validation
@pytest.mark.parametrize("bad", [-1, 2.5, "5", None, True])
def test_bad_stock_days_are_refused(bad):
    with pytest.raises(ValueError):
        sd.late_tail(bad, 6.0)
    with pytest.raises(ValueError):
        sd.study([month()], (bad,))


@pytest.mark.parametrize("on_time,late", [(-0.1, 6.0), (1.1, 6.0), (0.5, 0.0), (0.5, -3.0)])
def test_bad_month_values_are_refused(on_time, late):
    with pytest.raises(ValueError):
        sd.stop_share(5, on_time, late)


def test_empty_or_repeated_stock_levels_are_refused():
    with pytest.raises(ValueError):
        sd.study([month()], ())
    with pytest.raises(ValueError):
        sd.study([month()], (5, 5))


# Stop length
def test_stop_length_has_no_memory_under_the_exponential():
    mean = 6.0
    expected = 1 / (1 - math.exp(-1 / mean))
    for stock in (1, 5, 10, 30):
        assert sd.mean_stop_days(stock, mean) == pytest.approx(expected, rel=1e-9)


def test_stop_length_with_no_stock_is_the_mean_delay():
    mean = 6.0
    full = sum(k * sd._p_delay(k, mean) for k in range(1, 5000))
    assert sd.mean_stop_days(0, mean) == pytest.approx(full)


def test_stop_length_is_stable_far_in_the_tail():
    assert sd.mean_stop_days(365, 0.5) == pytest.approx(1 / (1 - math.exp(-2)))


def test_stop_length_closed_form_equals_brute_force_sum():
    for mean in (2.0, 6.65):
        for stock in (1, 5, 12):
            tail = exact_tail(stock, mean)
            brute = sum((k - stock) * sd._p_delay(k, mean) for k in range(stock + 1, 3000)) / tail
            assert sd.mean_stop_days(stock, mean) == pytest.approx(brute, rel=1e-6)


def test_stop_length_refuses_bad_inputs():
    with pytest.raises(ValueError):
        sd.mean_stop_days(-1, 6.0)
    with pytest.raises(ValueError):
        sd.mean_stop_days(5, 0.0)


# Study over months
def test_study_skips_unusable_and_foreign_rows():
    gap = Month("2025-02", 0.5, None, "https://example.org/x", "2026-11-30")
    s = sd.study([month("2025-01"), gap, "not a month", month("2025-03")])
    assert [m.month for m in s.months] == ["2025-01", "2025-03"]
    assert len(s.skipped) == 2


def test_average_is_plain_mean_of_months():
    s = sd.study([month("2025-01", 0.5, 4.0), month("2025-02", 0.6, 8.0)], (10,))
    want = (sd.stop_share(10, 0.5, 4.0) + sd.stop_share(10, 0.6, 8.0)) / 2
    assert s.average(10) == pytest.approx(want)
    lo, hi = s.month_range(10)
    assert lo.month == "2025-01" and hi.month == "2025-02"


def test_no_months_gives_none():
    s = sd.study([])
    assert s.average(5) is None and s.month_range(5) is None
    assert "(no usable months)" in sd.report(s)


def test_custom_stock_levels_keep_their_order():
    s = sd.study([month()], (30, 0, 7))
    assert s.stock_days == (30, 0, 7)
    assert list(s.months[0].shares) == [30, 0, 7]


# Monte Carlo check of the formula
def test_monte_carlo_confirms_the_formula_on_public_months():
    months = load_months()
    s = sd.study(months)
    mc = sd.monte_carlo(months, draws=20_000)
    for d in (5, 10, 15):
        assert mc[d] == pytest.approx(s.average(d), rel=0.05)
    assert mc[30] == pytest.approx(s.average(30), rel=0.35)      # rare tail, noisier


def test_monte_carlo_is_deterministic():
    months = [month(), month("2025-02", 0.6, 5.0)]
    assert sd.monte_carlo(months, draws=2000) == sd.monte_carlo(months, draws=2000)
    assert sd.monte_carlo(months, draws=2000, seed=1) != sd.monte_carlo(months, draws=2000, seed=2)


def test_monte_carlo_with_no_usable_months():
    assert sd.monte_carlo([], (5, 10)) == {5: None, 10: None}


@pytest.mark.parametrize("bad", [0, -5, 1.5, True])
def test_monte_carlo_refuses_bad_draws(bad):
    with pytest.raises(ValueError):
        sd.monte_carlo([month()], draws=bad)


@pytest.mark.parametrize("bad", [0, -1.0])
def test_draw_refuses_bad_shape(bad):
    with pytest.raises(ValueError):
        sd.draw_delay(random.Random(1), 6.0, bad)


def test_gamma_draws_keep_the_mean():
    rng = random.Random(3)
    for shape in sd.SHAPES:
        xs = [rng.gammavariate(shape, 6.0 / shape) for _ in range(40_000)]
        assert sum(xs) / len(xs) == pytest.approx(6.0, rel=0.03)


def test_heavier_tail_stops_more_often_at_30_days():
    sens = sd.shape_sensitivity(load_months(), stock_days=(30,), draws=10_000)
    assert sens[0.5][30] > sens[1.0][30] > sens[2.0][30]


# Report and CSV
def test_report_is_labelled_simulated_and_has_no_em_dash():
    months = load_months()
    text = sd.report(sd.study(months), sd.shape_sensitivity(months, draws=2000))
    assert text.startswith("SIMULATED")
    assert "not a market size" in text
    assert "—" not in text
    assert "Lodestar" not in text


def test_report_lists_every_usable_month_and_the_skip():
    months = load_months()
    s = sd.study(months)
    text = sd.report(s)
    for m in s.months:
        assert m.month in text
    assert f"skipped {len(s.skipped)}" in text


def test_report_read_line_uses_the_computed_numbers():
    s = sd.study(load_months())
    text = " ".join(sd.report(s).split())
    assert f"about {sd._one_in(s.average(5))} shipments" in text
    assert f"about {sd._one_in(s.average(30))}." in text


def test_formatting_helpers():
    assert sd._pct(None) == "n/a" and sd._pct(0) == "0%"
    assert sd._pct(0.15) == "15%" and sd._pct(0.02) == "2.0%" and sd._pct(0.00051) == "0.051%"
    assert sd._one_in(0.152) == "1 in 7"
    assert sd._one_in(0.0017) == "1 in 590" and sd._one_in(0) == "none"


def test_wrap_keeps_every_word_and_the_width():
    text = "word " * 50 + "end"
    lines = sd._wrap(text, 30)
    assert " ".join(lines).split() == text.split()
    assert all(len(line) <= 30 for line in lines)


def test_csv_has_a_row_per_month_and_the_simulated_note(tmp_path):
    s = sd.study(load_months())
    out = tmp_path / "stock.csv"
    sd.write_csv(s, out)
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert len(rows) == len(s.months)
    assert all(r["note"].startswith("SIMULATED") for r in rows)
    assert float(rows[-1]["stop_share_5d"]) == pytest.approx(s.months[-1].shares[5], abs=1e-6)


def test_main_runs_with_custom_stock(capsys, tmp_path):
    out = tmp_path / "x.csv"
    assert sd.main(["--stock", "3", "20", "--no-sensitivity", "--csv", str(out)]) == 0
    text = capsys.readouterr().out
    assert "3 days" in text and "20 days" in text and "tail shape" not in text
    assert out.exists()


def test_main_refuses_negative_stock():
    with pytest.raises(SystemExit):
        sd.main(["--stock", "-1"])


def test_main_default_shows_the_tail_check(capsys):
    assert sd.main([]) == 0
    assert "heavier (k=0.5)" in capsys.readouterr().out
