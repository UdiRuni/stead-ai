"""War-year delay buffer (simulated): days of stock that cover delay, calm against war."""
import math
import random

import pytest

from steadpoc import stockdays as sd
from steadpoc import warbuffer as wb
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase


def m(label="2025-01", on_time=0.5, late=6.0):
    return (label, on_time, late)


def brute_buffer(a, months, shape=1.0, upto=400):
    """Smallest whole stock with pooled exceed share <= 1 - a, by plain scan."""
    for s in range(upto):
        if wb.exceed_share(s, months, shape) <= 1 - a:
            return s
    raise AssertionError("not found")


# ------------------------------------------------------------- gamma tail maths
@pytest.mark.parametrize("x", [0.01, 0.3, 1, 2.5, 5, 10, 40, 200])
def test_gamma_q_matches_closed_forms(x):
    assert wb.gamma_q(1.0, x) == pytest.approx(math.exp(-x), rel=1e-12)
    assert wb.gamma_q(2.0, x) == pytest.approx(math.exp(-x) * (1 + x), rel=1e-12)
    assert wb.gamma_q(0.5, x) == pytest.approx(math.erfc(math.sqrt(x)), rel=1e-10)
    assert wb.gamma_q(3.0, x) == pytest.approx(math.exp(-x) * (1 + x + x * x / 2), rel=1e-12)


def test_gamma_q_edges_and_monotone():
    assert wb.gamma_q(0.5, 0) == 1.0
    assert wb.gamma_q(2.0, -3) == 1.0
    assert 0 <= wb.gamma_q(0.5, 700) < 1e-300 or wb.gamma_q(0.5, 700) == 0.0
    xs = [0.1 * i for i in range(1, 400)]
    for k in (0.5, 1.0, 2.0, 7.5):
        vals = [wb.gamma_q(k, x) for x in xs]
        assert all(a >= b for a, b in zip(vals, vals[1:]))
        assert all(0 <= v <= 1 for v in vals)


@pytest.mark.parametrize("k", [0, -1, float("nan"), float("inf"), True, "1"])
def test_gamma_q_rejects_bad_shape(k):
    with pytest.raises(ValueError):
        wb.gamma_q(k, 1.0)


def test_gamma_q_against_monte_carlo():
    rng = random.Random(18)
    draws = [rng.gammavariate(0.5, 1.0) for _ in range(200_000)]
    share = sum(d >= 1.5 for d in draws) / len(draws)
    assert wb.gamma_q(0.5, 1.5) == pytest.approx(share, abs=0.003)


# ------------------------------------------------------------- late tail
def test_exponential_tail_is_the_same_as_stockdays():
    for s in (0, 1, 5, 10, 30):
        for mean in (1.0, 4.83, 6.65):
            assert wb.late_tail(s, mean) == pytest.approx(sd.late_tail(s, mean))
            assert wb.late_tail(s, mean, 1.0) == pytest.approx(
                wb.gamma_q(1.0, (s + 0.5) / mean) if s else 1.0)


def test_tail_matches_the_rounded_draw_of_stockdays():
    """Exact tail agrees with stockdays' Monte Carlo draw for every shape."""
    for k in (0.5, 2.0):
        rng = random.Random(7)
        d = [sd.draw_delay(rng, 6.0, k) for _ in range(100_000)]
        for s in (3, 10, 20):
            assert wb.late_tail(s, 6.0, k) == pytest.approx(sum(x > s for x in d) / len(d), abs=0.004)


def test_zero_stock_means_every_late_shipment_waits():
    for k in wb.SHAPES:
        assert wb.late_tail(0, 6.0, k) == 1.0


def test_heavier_tail_has_more_long_delays_far_out():
    for s in (20, 30, 40):
        assert wb.late_tail(s, 6.0, 0.5) > wb.late_tail(s, 6.0, 1.0) > wb.late_tail(s, 6.0, 2.0)


@pytest.mark.parametrize("bad", [-1, 1.5, True, "3", None])
def test_late_tail_rejects_bad_stock(bad):
    with pytest.raises(ValueError):
        wb.late_tail(bad, 6.0)


@pytest.mark.parametrize("bad", [0, -2, float("nan"), float("inf")])
def test_late_tail_rejects_bad_mean(bad):
    with pytest.raises(ValueError):
        wb.late_tail(5, bad)


# ------------------------------------------------------------- buffer days
@pytest.mark.parametrize("a", [0.5, 0.9, 0.95, 0.99, 0.999])
@pytest.mark.parametrize("k", wb.SHAPES)
def test_buffer_is_the_smallest_whole_day_that_works(a, k):
    months = (m("a", 0.62, 4.83), m("b", 0.47, 6.8), m("c", 0.55, 5.4))
    b = wb.buffer_days(a, months, k)
    assert b == brute_buffer(a, months, k)
    assert wb.exceed_share(b, months, k) <= 1 - a
    if b:
        assert wb.exceed_share(b - 1, months, k) > 1 - a


def test_single_month_exponential_buffer_has_a_closed_form():
    for on_time, late in ((0.621, 4.83), (0.506, 6.65), (0.466, 6.34), (0.3, 12.0)):
        for a in (0.9, 0.95, 0.99):
            x = late * math.log((1 - on_time) / (1 - a)) - 0.5
            assert wb.buffer_days(a, (m("x", on_time, late),)) == max(0, math.ceil(x - 1e-12))


def test_buffer_rises_with_confidence_lateness_and_late_share():
    base = (m("x", 0.6, 5.0),)
    assert wb.buffer_days(0.9, base) <= wb.buffer_days(0.95, base) <= wb.buffer_days(0.99, base)
    assert wb.buffer_days(0.99, (m("x", 0.6, 7.0),)) > wb.buffer_days(0.99, base)
    assert wb.buffer_days(0.99, (m("x", 0.4, 5.0),)) > wb.buffer_days(0.99, base)


def test_no_buffer_needed_when_few_shipments_are_late():
    assert wb.buffer_days(0.9, (m("x", 0.95, 6.0),)) == 0      # 5% late < 10% allowed
    assert wb.buffer_days(0.95, (m("x", 0.95, 6.0),)) == 0     # exactly at the limit
    assert wb.buffer_days(0.99, (m("x", 1.0, 6.0),)) == 0      # all on time


def test_everything_late_still_gives_a_finite_buffer():
    assert 0 < wb.buffer_days(0.99, (m("x", 0.0, 6.0),)) < 40


def test_pooled_buffer_lies_between_best_and_worst_month():
    calm, rough = m("calm", 0.65, 4.8), m("rough", 0.45, 7.0)
    pooled = wb.buffer_days(0.99, (calm, rough))
    assert wb.buffer_days(0.99, (calm,)) <= pooled <= wb.buffer_days(0.99, (rough,))
    assert wb.worst_month_buffer(0.99, (calm, rough)) == (wb.buffer_days(0.99, (rough,)), "rough")


def test_pooling_months_needs_more_than_averaging_them():
    """The tail is set by bad months: pooled months need at least the average-month buffer."""
    months = (m("a", 0.65, 4.5), m("b", 0.45, 7.5))
    avg = (m("avg", 0.55, 6.0),)
    assert wb.buffer_days(0.99, months) >= wb.buffer_days(0.99, avg)


def test_month_order_does_not_matter():
    months = [m("a", 0.62, 4.8), m("b", 0.5, 6.6), m("c", 0.55, 5.0)]
    assert wb.buffer_days(0.99, months) == wb.buffer_days(0.99, list(reversed(months)))


def test_worst_month_tie_takes_the_first():
    months = (m("a", 0.5, 6.0), m("b", 0.5, 6.0))
    assert wb.worst_month_buffer(0.95, months)[1] == "a"


@pytest.mark.parametrize("a", [0, 1, -0.1, 1.2, True, "0.9", None])
def test_confidence_must_be_strictly_between_0_and_1(a):
    with pytest.raises(ValueError):
        wb.buffer_days(a, (m(),))


def test_bad_inputs_are_refused():
    with pytest.raises(ValueError):
        wb.buffer_days(0.9, ())
    with pytest.raises(ValueError):
        wb.worst_month_buffer(0.9, ())
    with pytest.raises(ValueError):
        wb.exceed_share(5, (m("x", 1.2, 5.0),))
    with pytest.raises(ValueError):
        wb.exceed_share(5, (m("x", 0.5, 0.0),))
    with pytest.raises(ValueError):
        wb.buffer_days(0.9, (m(),), shape=0)


def test_absurd_inputs_hit_the_search_cap():
    with pytest.raises(ValueError, match="beyond"):
        wb.buffer_days(0.999999, (m("x", 0.0, 2000.0),))


# ------------------------------------------------------------- note formula, release, cash
def test_note_formula_reproduces_the_note_table():
    assert wb.note_formula(0.99, 0.621, 4.83) == pytest.approx(17.6, abs=0.05)
    assert wb.note_formula(0.95, 0.621, 4.83) == pytest.approx(9.8, abs=0.05)
    assert wb.note_formula(0.99, 0.506, 6.65) == pytest.approx(25.9, abs=0.05)
    assert wb.note_formula(0.99, 0.75, 3.5) == pytest.approx(11.3, abs=0.05)   # before Covid row
    assert wb.note_formula(0.9, 0.95, 6.0) == 0.0


def test_note_comparison_reproduces_every_note_figure_and_poc_is_within_a_day():
    comp = wb.note_comparison(load_months())
    assert {c[0] for c in comp} == set(wb.NOTE_FIGURES)
    for key, (n95, n99), (r95, r99), (p95, p99) in comp:
        assert r95 == pytest.approx(n95, abs=0.051) and r99 == pytest.approx(n99, abs=0.051), key
        assert abs(p95 - r95) < 1 and abs(p99 - r99) < 1, key


def test_note_comparison_skips_keys_without_input():
    comp = wb.note_comparison([])          # no monthly rows: 2026-09 has no input
    assert "2026-09" not in {c[0] for c in comp}
    assert "2023" in {c[0] for c in comp}


def test_released_days_is_the_gap_between_hold_and_full():
    months = (m("x", 0.5, 6.65),)
    assert wb.released_days(months) == wb.buffer_days(0.99, months) - wb.buffer_days(0.9, months)
    assert wb.released_days(months) > 0
    assert wb.released_days((m("x", 1.0, 6.0),)) == 0
    with pytest.raises(ValueError):
        wb.released_days(months, hold=0.99, full=0.9)
    with pytest.raises(ValueError):
        wb.released_days(months, hold=0.95, full=0.95)


def test_cash_released_matches_the_note_arithmetic():
    cash, carry = wb.cash_released(15)
    assert cash == pytest.approx(10_000_000 * 15 / 365)
    assert carry == pytest.approx(cash * 0.08)
    assert round(cash, -4) == 410_000 and round(carry, -3) == 33_000    # note: ~$410,000, ~$33,000
    assert wb.cash_released(0) == (0.0, 0.0)
    with pytest.raises(ValueError):
        wb.cash_released(-1)


# ------------------------------------------------------------- periods from the data
def test_period_inputs_have_https_sources_and_who_read_them():
    for p in wb.PERIOD_INPUTS.values():
        assert p.source_url.startswith("https://")
        assert p.read_by
        assert 0 < p.on_time_share < 1 and p.mean_late_days > 0


def test_unverified_inputs_say_so():
    assert "not re-opened" in wb.PERIOD_INPUTS["2024-01"].read_by
    assert "not checked" in wb.PERIOD_INPUTS["2026-10"].read_by
    assert "opened 2026-12-16" in wb.PERIOD_INPUTS["2023"].read_by


def test_build_periods_on_the_real_file():
    periods = wb.build_periods(load_months())
    names = [p.name for p in periods]
    assert len(names) == 6 and len(set(names)) == 6
    by = {p.name.split(" (")[0]: p for p in periods}
    assert [x[0] for x in by["Jul to Sep 2026"].months] == ["2026-07", "2026-08", "2026-09"]
    assert [x[0] for x in by["Sep to Oct 2026"].months] == ["2026-09", "2026-10"]
    assert len(by["Jun to Dec 2024"].months) == 7
    assert sum(p.calm for p in periods) == 2
    for p in periods:
        assert p.sources and all(isinstance(s, str) and s for s in p.sources)


def test_build_periods_skips_months_without_a_published_delay():
    rows = [Month("2025-07", 0.65, None, "https://x.org", "d"), Month("2025-08", 0.65, 4.8, "https://x.org", "d")]
    lull = [p for p in wb.build_periods(rows) if p.name.startswith("Jul 2025")][0]
    assert [x[0] for x in lull.months] == ["2025-08"]
    assert any("skipped 2025-07" in s for s in lull.sources)


def test_build_periods_with_no_monthly_rows_keeps_the_point_periods():
    names = [p.name for p in wb.build_periods([])]
    assert names == ["2023 full year (last calm year)", "Jan 2024 (Red Sea)"]


def test_analyse_rejects_bad_settings():
    periods = wb.build_periods([])
    with pytest.raises(ValueError):
        wb.analyse(periods, ())
    with pytest.raises(ValueError):
        wb.analyse(periods, (0.9, 1.0))
    with pytest.raises(ValueError):
        wb.analyse(periods, shapes=(0,))


# ------------------------------------------------------------- headline checks (simulated)
@pytest.fixture(scope="module")
def rows():
    data = load_months()
    return wb.analyse(wb.build_periods(data)), data


def test_war_periods_need_more_stock_than_calm_ones(rows):
    r, _ = rows
    calm = max(x.pooled[0.99] for x in r if x.period.calm)
    for x in r:
        if not x.period.calm:
            assert x.pooled[0.99] > calm, x.period.name


def test_claims_in_the_read_paragraph_hold(rows):
    r, _ = rows
    war = [x for x in r if not x.period.calm]
    calm = [x for x in r if x.period.calm]
    war_effect = max(x.pooled[0.99] for x in war) - min(x.pooled[0.99] for x in calm)
    shape_spread = max(max(x.shapes.values()) for x in war) - min(min(x.shapes.values()) for x in war)
    assert shape_spread > war_effect            # "tail shape matters more than the war"
    for x in war:                                # pooled or worst month adds up to about 2 days
        assert -1 < x.worst[0.99][0] - x.note[0.99] <= 2.5
        assert x.worst[0.99][0] >= x.pooled[0.99]


def test_release_is_larger_in_war_and_with_a_heavier_tail(rows):
    r, _ = rows
    for x in r:
        assert x.released[0.5] > x.released[1.0] > x.released[2.0]
    calm_rel = max(x.released[1.0] for x in r if x.period.calm)
    assert all(x.released[1.0] >= calm_rel for x in r if not x.period.calm)


def test_worked_case_is_untouched():
    c = SwapCase()
    assert c.safety_stock_days == 5


# ------------------------------------------------------------- report and CLI
def test_report_is_labelled_simulated_and_honest(rows):
    r, data = rows
    raw = wb.report(r, month_rows=data)
    assert raw.startswith("SIMULATED")
    text = " ".join(raw.split())
    for must in ("not per lane", "Not evidence", "never a result", "Illustrative only",
                 "not fitted", "Sources", "worked case is unchanged", "nobody has"):
        assert must in text
    assert "\u2014" not in raw                   # house rule: no em dashes
    assert "Lodestar" not in text
    for p in wb.PERIOD_INPUTS.values():
        assert p.source_url in raw


def test_report_without_calm_or_war_rows_still_renders():
    one = wb.analyse(wb.build_periods([])[:1])
    text = wb.report(one, month_rows=[])
    assert "Read:" not in text and "SIMULATED" in text


def test_cli_runs(capsys):
    assert wb.main([]) == 0
    out = capsys.readouterr().out
    assert "War-year delay buffer" in out and "note 99%" in out


def test_cli_custom_confidence(capsys):
    assert wb.main(["--confidence", "0.8", "0.99"]) == 0
    out = capsys.readouterr().out
    assert "POC 80%" in out and "Read:" in out


@pytest.mark.parametrize("bad", [["--confidence", "1.0"], ["--confidence", "0"],
                                 ["--confidence", "0.9", "0.9"]])
def test_cli_rejects_bad_confidence(bad):
    with pytest.raises(SystemExit):
        wb.main(bad)


def test_cli_without_99_still_gives_the_read(capsys):
    assert wb.main(["--confidence", "0.9", "0.95"]) == 0
    assert "Read:" in capsys.readouterr().out
