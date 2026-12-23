"""One bridge on mock data: sizing, the reserve, the release, and who pays."""
import pytest

from steadpoc import bridge as br
from steadpoc.annualcover import Layer
from steadpoc.bridge import Bridge, Reserve, Update, plan, release, report, settle
from steadpoc.economics import BridgeCase

CASE = BridgeCase()


def flat(text):
    return " ".join(text.split())


# ---------- sizing ----------

@pytest.mark.parametrize("delay, stock, gap, teu", [(11, 5, 6, 8), (11, 11, 0, 0), (6, 5, 1, 2),
                                                    (40, 5, 35, 20), (0, 0, 0, 0)])
def test_bridge_covers_the_gap_and_never_more_than_the_lot(delay, stock, gap, teu):
    c = BridgeCase(delay_days=delay, safety_stock_days=stock)
    assert (c.gap_days, c.bridge_teu) == (gap, teu)
    assert c.teu_needed >= c.bridge_teu


def test_case_refuses_bad_input():
    for bad in (dict(late_teu=0), dict(delay_days=-1), dict(lot_lasts_days=0),
                dict(downtime_low_usd=5, downtime_high_usd=1)):
        with pytest.raises(ValueError):
            BridgeCase(**bad)
    with pytest.raises(ValueError):
        CASE.saving_vs(0)


def test_days_covered_and_cost_refuse_negative_containers():
    assert [CASE.days_covered(n) for n in (0, 1, 2, 4, 8, 20)] == [0, 0, 1, 3, 6, 15]
    assert CASE.cost_of(8) == pytest.approx(CASE.extra_cost_usd)
    for f in (CASE.days_covered, CASE.cost_of):
        with pytest.raises(ValueError):
            f(-1)


# ---------- the plan ----------

def test_plan_alerts_at_the_first_update_and_sizes_on_the_last():
    b = plan()
    assert isinstance(b, Bridge)
    assert (b.teu, b.lead_days, b.case.delay_days) == (8, 9, 11)
    thin = plan(BridgeCase(safety_stock_days=3))          # alert at T-13 on 4 days, then 11 days late
    assert (thin.lead_days, thin.case.delay_days, thin.case.bridge_teu) == (13, 11, 11)


def test_no_plan_when_stock_covers_every_update_or_the_alert_clears():
    assert plan(BridgeCase(safety_stock_days=11)) is None
    assert plan(feed=()) is None
    cleared = (Update(12, 9, "missed connection"), Update(6, 3, "loaded on an earlier ship"))
    assert plan(feed=cleared) is None
    out = report(feed=cleared)
    assert "-> cleared: 5 days of stock cover it" in out and "no bridge needed" in out


def test_every_other_lot_is_refused_with_a_reason():
    reasons = [r for _, r in plan().refused]
    assert reasons == ["different grade code", "wrong port", "different producing plant", "available too late"]


def test_an_identical_unreserved_lot_is_not_taken():
    from steadpoc.matching import Lot
    b = plan(others=(Lot("Hub E", *br.GOODS, 8),))
    assert b.refused[0][1] == "identical, not reserved"


@pytest.mark.parametrize("reserve, words", [(Reserve(grade="PP-90"), "different grade code"),
                                            (Reserve(plant="Site 2"), "different producing plant"),
                                            (Reserve(port="Antwerp"), "wrong port")])
def test_a_reserve_that_cannot_serve_is_an_error(reserve, words):
    with pytest.raises(ValueError, match=words):
        plan(reserve=reserve)


def test_reserve_needs_a_container():
    with pytest.raises(ValueError):
        Reserve(teu=0)


# ---------- the release ----------

@pytest.mark.parametrize("stock, latest, day", [(5, 5, 3), (2, 2, 0), (1, 1, 0), (0, 0, 0), (30, 30, 28)])
def test_release_waits_as_long_as_is_safe(stock, latest, day):
    """The trip from the port cancels out, so the last safe day is the stock days themselves."""
    c = BridgeCase(safety_stock_days=stock)
    assert (br.latest_release_day(c), br.release_day(c)) == (latest, day)


def test_worked_case_never_stops_the_line():
    """Own stock carries a delay of 5 days, the bridge 6 more: the late boxes land on day 11."""
    r = release(plan(), 11)
    assert r.covers_delay_of == CASE.delay_days == 11
    assert r.days_stopped(11) == 0


@pytest.mark.parametrize("estimate, teu, short, covers", [
    (11, 8, 0, 11),                   # as planned
    (8, 4, 0, 8), (6, 2, 0, 6),       # the boxes catch up a little: fewer containers go
    (5, 0, 0, 5), (0, 0, 0, 5),       # own stock covers it: nothing goes
    (14, 8, 4, 11),                   # the delay outlasts the reserve: a second purchase
    (40, 8, 12, 11),                  # never more than the late lot
])
def test_release_is_sized_again_on_the_day(estimate, teu, short, covers):
    r = release(plan(), estimate)
    assert (r.teu, r.short_teu, r.covers_delay_of) == (teu, short, covers)
    assert r.cost_usd == pytest.approx(3_000 * teu)
    assert r.days_stopped(estimate) == max(0, estimate - covers)


@pytest.mark.parametrize("bad", [-1, 2.5, True])
def test_release_refuses_a_bad_estimate(bad):
    with pytest.raises(ValueError):
        release(plan(), bad)


def test_line_never_stops_when_the_release_covers_the_gap():
    """Every delay up to 20 days, every stock level, every reserve size."""
    for stock in range(0, 11):
        for reserve in range(1, 21):
            b = Bridge(BridgeCase(safety_stock_days=stock), Reserve(teu=reserve), 9)
            for delay in range(0, 21):
                r = release(b, delay)
                assert 0 <= r.teu <= min(reserve, 20) and r.short_teu >= 0
                assert r.teu + r.short_teu == r.case.bridge_teu
                if r.short_teu == 0 and r.case.gap_days <= 15:      # 20 TEU last 15 days
                    assert r.days_stopped(delay) == 0
                elif r.short_teu:
                    assert r.days_stopped(delay) > 0


def test_a_reserve_that_is_too_small_still_buys_days():
    b = plan(reserve=Reserve(teu=6))
    assert (b.teu, b.case.bridge_teu) == (6, 8)
    r = release(b, 11)
    assert (r.teu, r.short_teu, r.covers_delay_of, r.days_stopped(11)) == (6, 2, 9, 2)
    out = flat(report(reserve=Reserve(teu=6)))
    assert "enough for a delay of up to 9 days. The warning leaves 18 days to line up 2 TEU more" in out


# ---------- who pays ----------

@pytest.mark.parametrize("so_far, who, paid", [(0, br.PLANT_PAYS, 0), (4, br.PLANT_PAYS, 0),
                                               (5, br.COVER_PAYS, 24_000), (9, br.COVER_PAYS, 24_000),
                                               (10, br.PLANT_PAYS, 0)])
def test_who_pays_by_bridge_number(so_far, who, paid):
    s = settle(CASE, 11, so_far)
    assert s.confirmed and s.number_this_year == so_far + 1
    assert s.who_pays == who and s.cover_pays_usd == pytest.approx(paid)


@pytest.mark.parametrize("port_delay", [0, 3, 5])
def test_a_bridge_the_port_does_not_confirm_never_counts(port_delay):
    s = settle(CASE, port_delay, bridges_so_far=7)
    assert not s.confirmed and s.number_this_year is None and s.cover_pays_usd == s.counted_teu == 0


@pytest.mark.parametrize("port_delay, counted", [(6, 2), (8, 4), (11, 8), (14, 8), (60, 8)])
def test_the_cover_pays_only_for_what_the_recorded_delay_needed(port_delay, counted):
    s = settle(CASE, port_delay, bridges_so_far=5, released_teu=8)
    assert (s.counted_teu, s.cover_pays_usd) == (counted, pytest.approx(3_000 * counted))


def test_cover_never_pays_above_the_cap_per_bridge():
    big = BridgeCase(delay_days=20)                      # a longer gap, a dearer bridge
    assert big.extra_cost_usd > 24_000
    assert settle(big, 20, 5).cover_pays_usd == 24_000
    assert settle(big, 20, 5, Layer(max_per_bridge_usd=10_000)).cover_pays_usd == 10_000


@pytest.mark.parametrize("bad", [dict(port_delay_days=-1), dict(port_delay_days=2.5),
                                 dict(port_delay_days=11, bridges_so_far=-1),
                                 dict(port_delay_days=11, bridges_so_far=True),
                                 dict(port_delay_days=11, released_teu=-1)])
def test_settle_refuses_bad_input(bad):
    with pytest.raises(ValueError):
        settle(CASE, **bad)


# ---------- what is on screen ----------

def test_no_real_company_or_grade_in_the_mock_data():
    out = report()
    for name in ("SABIC", "Jubail", "Geleen", "575P", "Ravago", "Brenntag"):
        assert name not in out


def test_report_tells_the_whole_story_and_claims_nothing():
    out = report()
    for words in ("MOCK DATA", "8 TEU ($240,000 of resin)", "Extra cost     $24,000", "RELEASED on T+3",
                  "$0 on this bridge", "$180,000 to $1,080,000", "THE PLANT PAYS: $24,000",
                  ">> RESERVED FOR THE PLANT", "committed today", "go straight to the line"):
        assert words in out
    assert "\u2014" not in out


@pytest.mark.parametrize("kwargs, words", [
    (dict(bridges_so_far=5), "THE PROPOSED COVER WOULD PAY: $24,000"),
    (dict(bridges_so_far=10), "Above the yearly limit of $120,000"),
    (dict(estimate=4), "still missing, but expected on T+4 -> NOT RELEASED"),
    (dict(estimate=4), "it can still go until T+5"),
    (dict(estimate=2), "the boxes landed on T+2 -> NOT RELEASED"),
    (dict(estimate=8), "the gap is now 3 days, which needs 4 TEU"),
    (dict(estimate=14), "A second purchase of 4 TEU must leave the port by T+11"),
    (dict(estimate=30), "25 days, which needs 34 TEU, more than the whole late lot"),
    (dict(estimate=30), "12 TEU must leave the port by T+11, to last until the next lot, due on T+15"),
    (dict(port_delay_days=4), "DOES NOT COUNT TOWARD THE YEAR"),
    (dict(port_delay_days=20), "Without a second purchase the line stops 9 days"),
    (dict(port_delay_days=8, bridges_so_far=5), "pays the other $12,000: the recorded delay needed 4 of the 8 TEU"),
    (dict(bridges_so_far=5, layer=Layer(max_per_bridge_usd=10_000)), "pays the other $14,000: the cap per bridge"),
    (dict(case=BridgeCase(safety_stock_days=11)), "no bridge needed"),
    (dict(case=BridgeCase(safety_stock_days=3)), "the gap is now 8 days"),
])
def test_report_scenarios(kwargs, words):
    assert words in flat(report(**kwargs))


def test_a_bridge_that_is_not_released_costs_nothing():
    assert "AFTER ARRIVAL" not in report(estimate=4) and "Extra cost" not in report(estimate=4)


def test_port_record_cannot_contradict_the_release():
    with pytest.raises(ValueError, match="still missing on T\\+3"):
        report(port_delay_days=2)
    assert "DOES NOT COUNT" in report(port_delay_days=3)          # landed later that same day


@pytest.mark.parametrize("stock", [0, 1, 2, 3, 5, 10, 11])
@pytest.mark.parametrize("kwargs", [dict(), dict(estimate=4), dict(estimate=14), dict(estimate=60),
                                    dict(port_delay_days=8), dict(port_delay_days=99), dict(bridges_so_far=5),
                                    dict(bridges_so_far=30), dict(reserve=Reserve(teu=1)),
                                    dict(bridges_so_far=5, layer=Layer(max_per_bridge_usd=1)),
                                    dict(feed=(Update(20, 60, "vessel arrested"),))])
def test_every_video_screen_fits_and_is_labelled(stock, kwargs):
    case = BridgeCase(safety_stock_days=stock)
    screens = br.video_screens(case, **kwargs)          # raises if a screen does not fit
    assert 1 <= len(screens) <= 4
    for k, screen in enumerate(screens, 1):
        assert screen[0].endswith(f"screen {k} of {len(screens)}") and screen[1] == br.BANNER
    text = [flat(" ".join(s)) for s in screens]
    assert br.NO_CAPACITY in text[-1] and not any(br.NO_CAPACITY in t for t in text[:-1])
    full = report(case, **kwargs)                       # the video says exactly what the full page says
    assert all(line in full for screen in screens for line in screen[4:])


def test_cli(capsys):
    assert br.main(["--bridges-so-far", "5"]) == 0
    assert "PROPOSED COVER WOULD PAY" in capsys.readouterr().out
    assert br.main(["--video", "--no-pause"]) == 0
    assert "screen 4 of 4" in capsys.readouterr().out
    for bad in (["--port-delay", "-2"], ["--port-delay", "2"], ["--no-pause"], ["--stock-days", "-1"]):
        with pytest.raises(SystemExit):
            br.main(bad)
