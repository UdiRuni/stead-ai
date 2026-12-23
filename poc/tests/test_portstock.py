"""One late ship and the shared port stock on mock data: sizing, the draw, the refill, the cover."""
from dataclasses import replace

import pytest

from steadpoc import portstock as ps
from steadpoc.economics import DrawCase
from steadpoc.matching import Lot
from steadpoc.portstock import Draw, Plan, PortStock, Update, draw, plan, report, settle

CASE = DrawCase()


def flat(text):
    return " ".join(text.split())


# ---------- sizing ----------

@pytest.mark.parametrize("delay, stock, gap, tanks", [(26, 20, 6, 2), (20, 20, 0, 0), (21, 20, 1, 1), (60, 20, 40, 14),
                                                      (0, 0, 0, 0), (26, 12, 14, 5)])
def test_the_draw_fills_the_gap_in_whole_tanks(delay, stock, gap, tanks):
    c = DrawCase(delay_days=delay, stock_days=stock)
    assert (c.gap_days, c.tanks_needed) == (gap, tanks)
    assert c.days_covered(tanks) >= gap


def test_case_refuses_bad_input():
    for bad in (dict(foam_tonnes_a_year=0), dict(tdi_share=0), dict(delay_days=-1), dict(late_tanks=0), dict(tank_tonnes=0),
                dict(margin_rate=-0.1), dict(site_tonnes=-1), dict(downtime_low_usd=5, downtime_high_usd=1)):
        with pytest.raises(ValueError):
            DrawCase(**bad)
    for f in (CASE.days_covered, CASE.cost_of, CASE.value_of):
        with pytest.raises(ValueError):
            f(-1)


def test_cost_grows_with_the_tanks():
    assert [CASE.days_covered(n) for n in (0, 1, 2, 10)] == [0, 3, 6, 30]
    assert CASE.cost_of(0) == 0 and CASE.cost_of(4) == pytest.approx(2 * CASE.cost_of(2))
    assert CASE.margin_on(2) + CASE.handling_of(2) == pytest.approx(CASE.draw_cost_usd)


# ---------- the plan ----------

def test_plan_alerts_at_the_first_update_and_sizes_on_the_last():
    p = plan()
    assert isinstance(p, Plan) and (p.lead_days, p.case.delay_days, p.case.tanks_needed) == (4, 26, 2)
    thin = plan(DrawCase(stock_days=12))                  # alert at T-13 on 14 days, then 26 days late
    assert (thin.lead_days, thin.case.delay_days, thin.case.tanks_needed) == (13, 26, 5)


def test_no_plan_when_stock_covers_every_update_or_the_alert_clears():
    assert plan(DrawCase(stock_days=26)) is None
    assert plan(feed=()) is None
    cleared = (Update(12, 24, "missed connection"), Update(6, 9, "loaded on an earlier ship"))
    assert plan(feed=cleared) is None
    out = report(feed=cleared)
    assert "-> cleared: 20 days of stock cover it" in out and "no draw needed" in out


def test_other_stock_at_the_port_is_refused_with_a_reason():
    assert [r for _, r in plan().refused] == ["different grade code", "wrong port", "different producer"]
    same = plan(others=(Lot("Hub E", *ps.GOODS, 8),))
    assert same.refused[0][1] == "approved, but not in the shared stock"


@pytest.mark.parametrize("stock, words", [(PortStock(grade="TDI-65"), "different grade code"),
                                          (PortStock(producer="Producer B"), "different producer"),
                                          (PortStock(port="Antwerp"), "wrong port")])
def test_a_port_stock_the_plant_has_not_approved_is_an_error(stock, words):
    with pytest.raises(ValueError, match=words):
        plan(stock=stock)


@pytest.mark.parametrize("bad", [dict(tanks=0), dict(plants=0), dict(out=21), dict(out=-1), dict(tanks=2.5)])
def test_the_register_refuses_nonsense(bad):
    with pytest.raises(ValueError):
        PortStock(**bad)


# ---------- the draw ----------

@pytest.mark.parametrize("stock, latest, day", [(20, 20, 18), (2, 2, 0), (1, 1, 0), (0, 0, 0)])
def test_the_draw_waits_as_long_as_is_safe(stock, latest, day):
    c = DrawCase(stock_days=stock)
    assert (ps.latest_day(c), ps.draw_day(c)) == (latest, day)


def test_the_worked_case_never_stops_the_line():
    d = draw(plan(), 26)
    assert (d.tanks, d.short_tanks, d.covers_delay_of) == (2, 0, 26) and d.days_stopped(26) == 0
    assert d.cost_usd == pytest.approx(11_000)


@pytest.mark.parametrize("estimate, tanks", [(26, 2), (23, 1), (20, 0), (0, 0), (40, 7), (90, 16)])
def test_the_draw_is_sized_again_on_the_day(estimate, tanks):
    assert draw(plan(), estimate).tanks == tanks                    # 16 are free, never more


@pytest.mark.parametrize("bad", [-1, 2.5, True])
def test_draw_refuses_a_bad_estimate(bad):
    with pytest.raises(ValueError):
        draw(plan(), bad)


def test_every_stock_level_delay_and_register():
    for stock in range(0, 31, 3):
        for free in range(0, 21, 2):
            p = Plan(DrawCase(stock_days=stock), PortStock(out=20 - free), 4)
            for delay in range(0, 80, 3):
                d = draw(p, delay)
                assert 0 <= d.tanks <= free and d.short_tanks >= 0
                assert d.tanks + d.short_tanks == d.case.tanks_needed
                assert (d.days_stopped(delay) == 0) == (d.short_tanks == 0)
                s = settle(d, delay, 30_000)
                assert 0 <= s.days_paid <= min(10, s.days_stopped) and s.paid_usd == 30_000 * s.days_paid
                assert s.days_stopped == d.days_stopped(delay)
                if not d.short_tanks:
                    assert s.paid_usd == 0


# ---------- the cover ----------

def test_the_cover_pays_when_the_port_stock_is_empty():
    empty = draw(plan(stock=PortStock(out=20)), 26)
    s = settle(empty, 26, 30_000)
    assert (s.late_enough, s.days_stopped, s.days_paid, s.paid_usd) == (True, 6, 6, 180_000)
    assert settle(empty, 26, 60_000).paid_usd == 360_000


def test_it_pays_only_for_the_days_the_register_could_not_fill():
    one = draw(plan(stock=PortStock(out=19)), 26)
    s = settle(one, 26, 30_000)
    assert (one.tanks, one.short_tanks, s.days_stopped, s.paid_usd) == (1, 1, 3, 90_000)


def test_the_port_record_must_show_the_ship_late_enough():
    empty = draw(plan(stock=PortStock(out=20)), 26)
    for landed in (0, 19, 20):
        s = settle(empty, landed, 30_000)
        assert not s.late_enough and s.days_stopped == s.paid_usd == 0


def test_a_plant_that_did_not_draw_what_was_free_is_not_paid():
    d = draw(plan(), 26)                                            # took 2 of 16 free tanks
    s = settle(d, 30, 30_000)                                       # then the ship slips four more days
    assert (s.days_stopped, s.days_paid, s.paid_usd) == (4, 0, 0)


@pytest.mark.parametrize("used, paid", [(0, 6), (3, 6), (8, 2), (10, 0), (25, 0)])
def test_the_yearly_limit_of_a_plant(used, paid):
    empty = draw(plan(stock=PortStock(out=20)), 26)
    assert settle(empty, 26, 30_000, used).days_paid == paid


@pytest.mark.parametrize("bad", [dict(port_delay_days=-1), dict(port_delay_days=2.5), dict(agreed_usd=-1),
                                 dict(days_used=-1), dict(days_used=True)])
def test_settle_refuses_bad_input(bad):
    with pytest.raises(ValueError):
        settle(Draw(CASE, 0), **(dict(port_delay_days=26, agreed_usd=30_000) | bad))


# ---------- what is on screen ----------

def test_no_real_company_in_the_mock_data():
    out = report()
    for name in ("Covestro", "Wanhua", "BorsodChem", "BASF", "Polypreen", "Carpenter", "Breckle", "Brenntag", "LBC"):
        assert name not in out


def test_report_tells_the_whole_story_and_claims_nothing():
    out = flat(report())
    for words in ("MOCK DATA", "shared by 10 plants", "44 tonnes: 2 tanks", "DRAWN: 2 tanks", "Extra cost $11,000",
                  "$0 on this draw", "$180,000 to $360,000", "2 tanks back into the port stock", "NOTHING TO PAY",
                  "6 days x $30,000 = $180,000", ">> APPROVED BY THE GROUP", "committed today"):
        assert words in out
    assert "\u2014" not in out and "\u2014" not in ps.__doc__


EMPTY, ONE = PortStock(out=20), PortStock(out=19)


@pytest.mark.parametrize("kwargs, words", [
    (dict(stock=EMPTY), "THE PORT STOCK IS EMPTY: 2 tanks missing"),
    (dict(stock=EMPTY), "THE LINE STOPS 6 days. THE PROPOSED COVER WOULD PAY $180,000"),
    (dict(stock=EMPTY, agreed_usd=60_000), "WOULD PAY $360,000"),
    (dict(stock=EMPTY, days_used=8), "The yearly limit of 10 days a plant leaves 4 days with the plant"),
    (dict(stock=ONE), "THE PORT STOCK IS SHORT: 1 tank missing"),
    (dict(stock=ONE), "THE LINE STOPS 3 days. THE PROPOSED COVER WOULD PAY $90,000"),
    (dict(estimate=15), "the tanks landed on T+15 -> NOTHING DRAWN"),
    (dict(estimate=19), "still missing, but expected on T+19 -> NOTHING DRAWN"),
    (dict(estimate=19), "a draw can still leave until T+20"),
    (dict(estimate=23), "the gap is now 3 days, which needs 1 tank"),
    (dict(port_delay_days=19), "NOTHING TO PAY: the tanks came within the plant's own stock"),
    (dict(port_delay_days=30), "could have drawn again until T+26, so these days stay with it"),
    (dict(case=DrawCase(stock_days=26)), "no draw needed"),
    (dict(case=DrawCase(stock_days=10)), "10 days when a ship is due: all in its own tanks"),
])
def test_report_scenarios(kwargs, words):
    assert words in flat(report(**kwargs))


def test_nothing_drawn_costs_nothing():
    out = report(estimate=15)
    assert "Extra cost" not in out and "THE COVER" not in out and "THE REFILL" not in out


def test_port_record_cannot_contradict_the_draw():
    with pytest.raises(ValueError, match="still missing on T\\+18"):
        report(port_delay_days=17)
    assert "NOTHING TO PAY" in report(port_delay_days=18)


@pytest.mark.parametrize("stock_days", [0, 1, 2, 5, 12, 20, 26])
@pytest.mark.parametrize("kwargs", [dict(), dict(estimate=15), dict(estimate=23), dict(estimate=70), dict(port_delay_days=30),
                                    dict(port_delay_days=99), dict(stock=EMPTY), dict(stock=ONE),
                                    dict(stock=EMPTY, days_used=8), dict(stock=ONE, agreed_usd=60_000, days_used=9),
                                    dict(feed=(Update(20, 60, "ship arrested"),))])
def test_every_video_screen_fits_and_is_labelled(stock_days, kwargs):
    case = replace(CASE, stock_days=stock_days)
    screens = ps.video_screens(case, **kwargs)          # raises if a screen does not fit
    assert 1 <= len(screens) <= 4
    for k, screen in enumerate(screens, 1):
        assert screen[0].endswith(f"screen {k} of {len(screens)}") and screen[1] == ps.BANNER
    text = [flat(" ".join(s)) for s in screens]
    assert ps.NO_CAPACITY in text[-1] and not any(ps.NO_CAPACITY in t for t in text[:-1])
    full = report(case, **kwargs)                       # the video says exactly what the full page says
    assert all(line in full for screen in screens for line in screen[4:])


def test_cli(capsys):
    assert ps.main(["--free", "0"]) == 0
    assert "PROPOSED COVER WOULD PAY $180,000" in capsys.readouterr().out
    assert ps.main(["--video", "--no-pause"]) == 0
    assert "screen 4 of 4" in capsys.readouterr().out
    for bad in (["--port-delay", "-2"], ["--port-delay", "2"], ["--no-pause"], ["--stock-days", "-1"], ["--free", "21"],
                ["--free", "-1"], ["--agreed", "-5"]):
        with pytest.raises(SystemExit):
            ps.main(bad)
