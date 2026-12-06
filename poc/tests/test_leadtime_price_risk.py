"""Warning lead time, price risk on the swaps that only work by buying.

Backlog item "purchase route (f)", 2026-12-06. A plant that buys keeps its late
boxes as stock and carries the price move on one extra lot. The study reads the
public resin price proxy (pricemoves.py) over the holding period and reports the
expected price loss per purchase, per 100 delays, and whether purchases stay cheaper
than the stoppage if the largest past fall hits each. The classification itself and
the published strict table are unchanged.
"""
from dataclasses import replace

import pytest

from steadpoc import demo, leadtime as lt, pricemoves
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot, Need
from steadpoc.pricemoves import Move, Point
from steadpoc.purchase import PurchaseCase
from steadpoc.simulate import Assumptions

GRADE = ("SABIC", "Geleen", "PP 575P")
NEED = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=0)
LOT = SwapCase().notional_usd


def lot(days=0, teu=40):
    return Lot("Hub A", *GRADE, "Rotterdam", teu=teu, days_until_available=days)


def delay(stock=(lot(),), delay_days=11, safety=5):
    return lt.Delay(delay_days, safety, NEED, tuple(stock))


def series(*values, start=2020):
    return [Point(f"{start + i // 12}-{i % 12 + 1:02d}", v) for i, v in enumerate(values)]


def hand_study(delays, warnings=(3, 5, 8, 12), purchase=PurchaseCase(), until_stop=False):
    counts = lt.count(delays, warnings, purchase=purchase, until_stop=until_stop)
    return lt.Study((lt.MonthCounts("2025-01", len(delays), counts),), (), lt.Routes(),
                    tuple(warnings), until_stop)


def risk_with(worst_change, hold=30):
    worst = Move("2020-01", "2020-02", worst_change) if worst_change is not None else None
    falls = 1 if worst is not None else 0
    mean = -worst_change if worst is not None else None
    return lt.PriceRisk(hold, 1, "2020-01", "2020-03", 2, falls,
                        (mean or 0.0) / 2, mean, worst)


# price_risk on hand-made series
def test_price_risk_counts_falls_and_averages():
    r = lt.price_risk(series(100, 90, 99, 99), 30)
    assert (r.months, r.periods, r.falls) == (1, 3, 1)       # a 0 change is not a fall
    assert r.mean_loss == pytest.approx(0.10 / 3)
    assert r.mean_fall == pytest.approx(0.10)
    assert (r.worst.start, r.worst.end) == ("2020-01", "2020-02")
    assert r.worst.change == pytest.approx(-0.10)
    assert r.fall_share == pytest.approx(1 / 3)
    assert (r.first, r.last) == ("2020-01", "2020-04")


def test_rises_count_as_zero_not_as_gains():
    r = lt.price_risk(series(100, 90, 180), 30)              # -10%, then +100%
    assert r.mean_loss == pytest.approx(0.05)                # not negative
    assert r.mean_fall == pytest.approx(0.10)


def test_mean_loss_is_fall_share_times_mean_fall():
    r = lt.price_risk(series(100, 97, 95, 99, 90, 92, 91), 30)
    assert r.mean_loss == pytest.approx(r.fall_share * r.mean_fall)


def test_largest_fall_is_picked():
    r = lt.price_risk(series(100, 95, 100, 80, 82), 30)
    assert r.worst.change == pytest.approx(-0.20)
    assert (r.worst.start, r.worst.end) == ("2020-03", "2020-04")


def test_index_that_never_falls():
    r = lt.price_risk(series(100, 100, 101, 105), 30)
    assert r.falls == 0 and r.worst is None and r.mean_fall is None
    assert r.mean_loss == 0.0 and r.fall_share == 0.0


def test_ninety_days_reads_three_month_periods():
    r = lt.price_risk(series(100, 99, 98, 90, 95), 90)
    assert r.months == 3 and r.periods == 2
    assert r.worst.change == pytest.approx(-0.10)            # 100 -> 90


def test_zero_holding_days_needs_no_series():
    r = lt.price_risk([], 0)
    assert r.hold_days == 0 and r.periods == 0 and r.worst is None and r.mean_loss == 0.0
    assert r.fall_share is None


@pytest.mark.parametrize("bad", [-1, 1.5, True, "30", None])
def test_bad_holding_days_refused(bad):
    with pytest.raises(ValueError):
        lt.price_risk(series(100, 90), bad)


def test_series_too_short_for_the_hold():
    with pytest.raises(ValueError, match="too short"):
        lt.price_risk(series(100, 90, 95), 90)


@pytest.mark.parametrize("points", [
    [Point("2020-01", 100), Point("2020-03", 90)],           # gap
    [Point("2020-01", 100), Point("2020-02", 0)],            # value not above 0
    [Point("2020-01", 100)],                                 # one month
])
def test_broken_series_refused(points):
    with pytest.raises(ValueError, match="rejected"):
        lt.price_risk(points, 30)


# The stored public proxy
STORED = pricemoves.load_series()


def test_stored_series_thirty_days():
    r = lt.price_risk(STORED, 30)
    assert (r.periods, r.falls) == (93, 51)
    assert f"{r.mean_fall:.1%}" == "1.6%"
    assert f"{-r.worst.change:.1%}" == "6.6%"
    assert (r.worst.start, r.worst.end) == ("2026-06", "2026-07")
    assert 10_000 < LOT * r.mean_loss < 11_500                # about $10,848


def test_stored_series_ninety_days():
    r = lt.price_risk(STORED, 90)
    assert (r.periods, r.falls) == (91, 51)
    assert f"{r.mean_fall:.1%}" == "3.6%" and f"{-r.worst.change:.1%}" == "10.8%"


@pytest.mark.parametrize("days", [30, 90])
def test_agrees_with_the_demo_purchase_sheet(days):
    r = lt.price_risk(STORED, days)
    text = demo.price_risk_text(PurchaseCase(extra_holding_days=days), STORED)
    assert f"it fell in {r.falls} of {r.periods}" in text
    assert f"the average fall was {r.mean_fall:.1%}" in text
    assert f"the largest {-r.worst.change:.1%}" in text


# The stress: largest past fall on every purchase
def test_a_large_enough_fall_turns_a_purchase_into_not_worth_it():
    d = delay()                                             # 6 days stopped, $1,080,000
    ok = PurchaseCase(price_change=-0.85)                   # loss $1,020,000 + carry + fee
    too_much = PurchaseCase(price_change=-0.90)             # loss $1,080,000 + carry + fee
    assert lt.classify(d, 3, purchase=ok) == lt.PURCHASE_ONLY
    assert lt.classify(d, 3, purchase=too_much) == lt.NOT_WORTH_IT


def test_price_fall_never_touches_a_loan():
    d = delay()
    assert lt.classify(d, 8, purchase=PurchaseCase(price_change=-0.99)) == lt.LOAN_BINDS


MONTHS = [Month("2025-01", 0.5, 6.0, "https://example.org/x", "2026-12-06"),
          Month("2025-02", 0.4, 7.0, "https://example.org/x", "2026-12-06")]
SMALL = Assumptions(shipments=300)


def test_stressed_study_equals_study_with_the_fall_applied():
    r = risk_with(-0.5)
    got = lt.stressed_study(MONTHS, r, base=SMALL)
    want = lt.study(MONTHS, base=SMALL, purchase=PurchaseCase(price_change=-0.5))
    assert got.months == want.months


def test_stressed_study_only_moves_purchases_to_not_worth_it():
    plain = lt.study(MONTHS, base=SMALL)
    hard = lt.stressed_study(MONTHS, risk_with(-0.95), base=SMALL)
    assert hard.delays == plain.delays
    for w in plain.warnings:
        assert hard.total(w, lt.LOAN_BINDS) == plain.total(w, lt.LOAN_BINDS)
        assert hard.total(w, lt.NO_STOCK) == plain.total(w, lt.NO_STOCK)
        moved = plain.total(w, lt.PURCHASE_ONLY) - hard.total(w, lt.PURCHASE_ONLY)
        assert moved >= 0
        assert hard.total(w, lt.NOT_WORTH_IT) - plain.total(w, lt.NOT_WORTH_IT) == moved
    assert any(plain.total(w, lt.PURCHASE_ONLY) > hard.total(w, lt.PURCHASE_ONLY)
               for w in plain.warnings)


def test_stressed_study_with_no_fall_on_record_is_the_plain_study():
    got = lt.stressed_study(MONTHS, risk_with(None), base=SMALL)
    assert got.months == lt.study(MONTHS, base=SMALL).months


def test_stressed_study_keeps_the_view():
    got = lt.stressed_study(MONTHS, risk_with(-0.1), base=SMALL, until_stop=True)
    assert got.until_stop


# price_risk_lines
def text(*a, **kw):
    return "\n".join(lt.price_risk_lines(*a, **kw))


def test_lines_when_no_series():
    t = text(hand_study([delay()]), None, unavailable="file missing")
    assert "not available: file missing" in t
    assert "not available: no price series given" in text(hand_study([delay()]), None)


def test_lines_when_nothing_is_held():
    t = text(hand_study([delay()]), lt.price_risk([], 0))
    assert "none" in t and "0 holding days" in t


def test_lines_with_no_delays():
    s = hand_study([])
    t = text(s, lt.price_risk(series(100, 90, 99), 30))
    assert "no delays" in t


def test_lines_index_never_fell_has_no_stress_row():
    s = hand_study([delay()])
    t = text(s, lt.price_risk(series(100, 101, 102), 30), s)
    assert "did not fall in any of 2 periods" in t
    assert "about $0 on the $1,200,000 lot" in t
    assert "largest fall hits each" not in t


def test_lines_per_100_delays_and_stress_share():
    # two purchases at 3 days; the stress keeps one and loses one
    cheap = delay()                                          # 6 days stopped
    thin = delay(delay_days=6, safety=5)                     # 1 day stopped, $180,000
    s = hand_study([cheap, thin], warnings=(3, 8))
    stressed = hand_study([cheap, thin], warnings=(3, 8), purchase=PurchaseCase(price_change=-0.2))
    assert s.total(3, lt.PURCHASE_ONLY) == 2
    assert stressed.total(3, lt.PURCHASE_ONLY) == 1          # $240,000 loss > $180,000 stop
    r = lt.price_risk(series(100, 80, 80), 30)               # one fall of 20% in 2 periods
    t = text(s, r, stressed)
    assert "expected price loss per purchase, rises counted as 0: about $120,000" in t
    rows = {line.split("  ")[0].strip(): line for line in t.splitlines()}
    assert rows["purchases"].split()[1:] == ["100", "0"]
    assert rows["expected price loss"].split()[3:] == ["$12,000k", "$0k"]
    assert rows["share of purchases"].split()[3:] == ["50%", "n/a"]


def test_lines_refuse_mismatched_studies():
    s = hand_study([delay()])
    other = hand_study([delay(), delay()])
    with pytest.raises(ValueError):
        lt.price_risk_lines(s, lt.price_risk(series(100, 90, 95), 30), other)
    with pytest.raises(ValueError):
        lt.price_risk_lines(s, lt.price_risk(series(100, 90, 95), 30),
                            hand_study([delay()], until_stop=True))


def test_lines_are_honest():
    s = hand_study([delay()])
    t = text(s, lt.price_risk(STORED, 30), s)
    assert "floor" in t and "Not a forecast" in t and "public proxy" in t
    assert "assumption" in t and "\u2014" not in t
    assert "A loan leaves no price risk with the plant" in t


def test_lines_use_the_swap_lot():
    s = hand_study([delay()])
    t = text(s, lt.price_risk(series(100, 90), 30), swap=replace(SwapCase(), notional_usd=600_000))
    assert "about $60,000 on the $600,000 lot" in t


@pytest.mark.parametrize("x,want", [(0, "$0k"), (499, "$0k"), (748_612, "$749k"), (1_893_000, "$1,893k")])
def test_thousands(x, want):
    assert lt._thousands(x) == want


# report and the command
def test_report_without_price_is_unchanged():
    s = hand_study([delay()])
    assert lt.report(s) == lt.report(s, price=None) == lt.report(s, price=[])


def test_report_prints_price_before_the_read_note():
    s = hand_study([delay()])
    lines = lt.price_risk_lines(s, lt.price_risk(series(100, 90), 30), s)
    out = lt.report(s, price=lines)
    assert out.index("price risk on the swaps") < out.index("Read: with less than 8 days")
    assert out.replace("\n" + "\n".join(lines), "") == lt.report(s)


def test_main_prints_the_price_section(capsys):
    assert lt.main([]) == 0
    out = capsys.readouterr().out
    assert "price risk on the swaps that only work by buying" in out
    assert "the index fell in 51 of 93 (55%)" in out
    assert "share of purchases" in out


def test_main_zero_holding_days(capsys):
    assert lt.main(["--hold-days", "0"]) == 0
    assert "0 holding days" in capsys.readouterr().out


def test_main_negative_holding_days_refused():
    with pytest.raises(SystemExit):
        lt.main(["--hold-days", "-1"])


def test_main_missing_series_runs_on(capsys, tmp_path):
    assert lt.main(["--price-file", str(tmp_path / "none.csv")]) == 0
    out = capsys.readouterr().out
    assert "price risk" in out and "not available" in out and "Read: with less" in out


def test_main_series_that_never_falls(capsys, tmp_path):
    f = tmp_path / "flat.csv"
    f.write_text("month,index\n2020-01,100\n2020-02,100\n2020-03,101\n")
    assert lt.main(["--price-file", str(f)]) == 0
    out = capsys.readouterr().out
    assert "did not fall" in out and "share of purchases" not in out


def test_main_broken_series_runs_on(capsys, tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("month,index\n2020-01,100\n2020-03,90\n")
    assert lt.main(["--price-file", str(f)]) == 0
    assert "not available: price series rejected" in capsys.readouterr().out


# The published table and the recorded result (SIMULATED)
@pytest.fixture(scope="module")
def real():
    months = load_months()
    s = lt.study(months)
    r = lt.price_risk(STORED, 30)
    return months, s, r


def test_default_hold_keeps_the_published_table(real):
    months, s, _ = real
    assert lt.study(months, purchase=PurchaseCase(extra_holding_days=30)).months == s.months
    assert round(100 * s.share(3, lt.PURCHASE_ONLY)) == 69
    assert round(100 * s.share(5, lt.PURCHASE_ONLY)) == 78


def test_largest_past_fall_keeps_every_purchase_cheaper_than_the_stoppage(real):
    months, s, r = real
    hard = lt.stressed_study(months, r)
    for w in s.warnings:
        assert hard.total(w, lt.PURCHASE_ONLY) == s.total(w, lt.PURCHASE_ONLY)


def test_ninety_day_largest_fall_also_keeps_every_purchase(real):
    months, _, _ = real
    p = PurchaseCase(extra_holding_days=90)
    s = lt.study(months, purchase=p, warnings=(3, 5))
    hard = lt.stressed_study(months, lt.price_risk(STORED, 90), purchase=p, warnings=(3, 5))
    for w in (3, 5):
        assert hard.total(w, lt.PURCHASE_ONLY) == s.total(w, lt.PURCHASE_ONLY) > 0


def test_worked_case_unchanged():
    assert SwapCase().swap_cost_usd == 68_000
