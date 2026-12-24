"""A strike that locks the port stock in: tests for the strike parts of steadpoc/ownstock.py.

SIMULATED. A strike stops landings, like a port closure, and also keeps anyone from drawing on
the lot while it lasts. The day-by-day engine is checked against the slow one in
test_ownstock.py, against a case worked out by hand, and against what must not change when
there are no strikes."""
import random
from dataclasses import replace

import pytest

from steadpoc import ownstock as o
from tests.test_ownstock import ALWAYS, slow_play

ROUGH = o.World("rough", ((0.3, 7.0), (0.6, 4.0)))


# --- the world -------------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [
    dict(strikes_a_year=-0.1), dict(strikes_a_year=True), dict(strikes_a_year="1"),
    dict(strikes_a_year=float("inf")), dict(strike_days=-1), dict(strike_days=2.5), dict(strike_days=True)])
def test_a_world_refuses_strikes_that_make_no_sense(bad):
    with pytest.raises(ValueError):
        o.World("x", ((0.5, 5.0),), **bad)


def test_a_world_has_no_strikes_unless_told():
    w = o.World("x", ((0.5, 5.0),))
    assert w.strikes_a_year == 0 and w.strike_days == 7
    assert o.global_world().strikes_a_year == 0 and o.FAR_EAST_TO_EUROPE.strikes_a_year == 0


# --- when strikes happen ---------------------------------------------------------------------

@pytest.mark.parametrize("rate,days", [(0.0, 7), (2.0, 0), (0.0, 0)])
def test_no_rate_or_no_length_means_no_strike(rate, days):
    w = replace(ROUGH, strikes_a_year=rate, strike_days=days)
    assert o.strike_windows(w, 10_000, random.Random(1)) == ()


def test_strike_windows_are_in_order_the_right_length_and_start_in_time():
    w = replace(ROUGH, strikes_a_year=3.0, strike_days=9)
    windows = o.strike_windows(w, 5_000, random.Random(4))
    assert windows and list(windows) == sorted(windows)
    assert all(end - start == 9 and 0 <= start < 5_000 for start, end in windows)


def test_strikes_come_as_often_as_asked():
    w = replace(ROUGH, strikes_a_year=1.5, strike_days=5)
    years = 4_000
    count = len(o.strike_windows(w, 365 * years, random.Random(7)))
    assert count / years == pytest.approx(1.5, rel=0.05)


def test_strike_windows_refuse_a_negative_horizon_and_handle_zero():
    w = replace(ROUGH, strikes_a_year=1.0)
    with pytest.raises(ValueError):
        o.strike_windows(w, -1, random.Random(1))
    assert o.strike_windows(w, 0, random.Random(1)) == ()


# --- ships during a strike -------------------------------------------------------------------

def test_no_lock_draws_exactly_the_ships_drawn_before():
    """The published numbers must not move: no `locked` is the old draw, number for number."""
    for seed in range(5):
        w = replace(ROUGH, shared_ship=0.5, closures_a_year=2.0)
        assert o.draw_lots(w, 11, 4, 900, random.Random(seed)) == \
            o.draw_lots(w, 11, 4, 900, random.Random(seed), ())


def test_nothing_lands_during_a_strike_and_lots_only_move_later():
    locked = ((100, 120), (120, 125), (400, 401), (700, 730))     # back to back, one day, long
    plain = o.draw_lots(ROUGH, 3, 5, 1_000, random.Random(2))
    struck = o.draw_lots(ROUGH, 3, 5, 1_000, random.Random(2), locked)
    moved = 0
    for a, b in zip(plain, struck):
        for (due_a, lands_a), (due_b, lands_b) in zip(a, b):
            assert due_a == due_b and lands_b >= lands_a
            assert not any(start <= lands_b < end for start, end in locked)
            moved += lands_b != lands_a
    assert moved > 0


def test_a_strike_inside_a_closure_or_overlapping_it_still_lets_nothing_land():
    w = o.World("shut", ((0.0, 3.0),), closures_a_year=8.0, closure_days=10)
    locked = o.strike_windows(replace(w, strikes_a_year=8.0, strike_days=6), 3_000, random.Random(5))
    lots = o.draw_lots(w, 2, 3, 3_000, random.Random(6), locked)
    assert not any(start <= lands < end for p in lots for _, lands in p for start, end in locked)


# --- the lot during a strike -----------------------------------------------------------------

def test_a_case_worked_by_hand():
    """One plant, 2 days of stock, its only lot lands on day 5, a lot of 10 at the port.
    Days 0 and 1 from its own stock; day 2 from the lot; days 3 and 4 the lot is locked in, so the
    line stops (one stop, two days); day 5 the lot lands. Without the strike: three days from the lot."""
    schedule = [[(0, 5)]]
    struck = o.play(schedule, 2, 30, 1, 10, o.SOLD_BACK, 56, 6, 0, locked=((3, 5),))
    assert (struck["bridged"], struck["bridges"], struck["stop_days"], struck["stops"],
            struck["locked_stop_days"]) == (1, 1, 2, 1, 2)
    calm = o.play(schedule, 2, 30, 1, 10, o.SOLD_BACK, 56, 6, 0)
    assert (calm["bridged"], calm["stop_days"], calm["locked_stop_days"]) == (3, 0, 0)
    assert struck == slow_play(schedule, 2, 30, 1, 10, o.SOLD_BACK, 56, 6, 0, o.NO_LIMIT, ((3, 5),))


@pytest.mark.parametrize("refill", o.REFILLS)
@pytest.mark.parametrize("seed", range(8))
def test_strikes_match_the_slow_engine_and_keep_the_lot_whole(refill, seed):
    rng = random.Random(seed)
    w = replace(ALWAYS, strikes_a_year=rng.choice((1.0, 4.0, 12.0)), strike_days=rng.choice((1, 5, 20)))
    days = 700
    locked = o.strike_windows(w, days, random.Random(seed + 50))
    ships = o.draw_lots(w, rng.choice((7, 30)), rng.randint(1, 5), days, random.Random(seed), locked)
    args = (ships, rng.randint(0, 10), 30, 45, rng.choice((0, 5, 30)), refill, 56, days, rng.choice((0, 100)),
            rng.choice((0, 5, o.NO_LIMIT)), locked)
    r = o.play(*args)
    assert r == slow_play(*args)
    assert 0 <= r["locked_stop_days"] <= r["stop_days"]
    assert r["free"] + (r["owed"] if refill == o.SOLD_BACK else r["coming"]) == args[4]


def test_a_lot_that_is_always_locked_is_no_lot():
    ships = o.draw_lots(ALWAYS, 30, 4, 800, random.Random(3))
    everything = ((0, 800),)
    locked = o.play(ships, 5, 30, 45, 50, o.SOLD_BACK, 56, 800, 100, locked=everything)
    none = o.play(ships, 5, 30, 45, 0, o.SOLD_BACK, 56, 800, 100)
    assert locked["stop_days"] == none["stop_days"] == locked["locked_stop_days"]
    assert locked["bridged"] == 0


def test_a_window_outside_the_run_changes_nothing():
    ships = o.draw_lots(ALWAYS, 30, 3, 600, random.Random(9))
    plain = o.play(ships, 5, 30, 45, 20, o.SOLD_BACK, 56, 600, 100)
    assert o.play(ships, 5, 30, 45, 20, o.SOLD_BACK, 56, 600, 100, locked=((900, 950), (-30, -1))) == plain


# --- the averages ----------------------------------------------------------------------------

def test_no_strike_leaves_every_average_as_it_was():
    o.simulate.cache_clear()
    o._ships.cache_clear()
    base = o.simulate(o.FAR_EAST_TO_EUROPE, 12, lot=40, plants=10, groups=20)
    zero = o.simulate(replace(o.FAR_EAST_TO_EUROPE, strike_days=14), 12, lot=40, plants=10, groups=20)
    assert base == zero and base.locked_stop_days == 0


def test_strikes_mean_more_days_stopped_and_some_of_them_in_a_strike():
    calm = o.simulate(o.global_world(), 10, lot=30, plants=10, groups=60)
    struck = o.simulate(o.global_world(strikes_a_year=2.0, strike_days=10), 10, lot=30, plants=10, groups=60)
    assert struck.stop_days > calm.stop_days
    assert 0 < struck.locked_stop_days <= struck.stop_days


# --- the study -------------------------------------------------------------------------------

PLANT = o.Plant()
LOT = o.Lot(40, 10)
COVER = o.Cover(usd_per_day=60_000, plant_days=10, group_limit_usd=2_000_000)


@pytest.fixture(scope="module")
def rows():
    return o.strike_study(PLANT, o.FAR_EAST_TO_EUROPE, 20, 12, LOT, COVER, plant_years=600)


def test_the_study_has_one_row_a_setting_and_the_calm_row_has_no_strike_in_it(rows):
    assert [(r.strikes_a_year, r.strike_days) for r in rows] == list(o.STRIKE_GRID)
    calm = rows[0]
    assert calm.strikes_a_year == 0
    assert calm.locked_share == 0 and calm.strike_claims_share == 0 and calm.claims == calm.calm_claims


def test_strikes_cut_what_sharing_saves_and_hit_the_sharing_plant_harder(rows):
    calm, worst = rows[0], rows[-1]
    assert worst.saving < calm.saving
    assert worst.share.stop_days - calm.share.stop_days > worst.alone.stop_days - calm.alone.stop_days
    assert 0 < worst.locked_share <= 1 and 0 < worst.strike_claims_share <= 1


def test_the_study_uses_the_setups_it_was_given(rows):
    r = rows[0]
    assert r.alone_bill.lot == 0 and r.share_bill.lot == pytest.approx(LOT.days_per_plant * PLANT.stock_day_usd)
    assert r.share_bill.fee == LOT.fee_usd and r.alone_bill.fee == 0


def test_the_study_without_a_limit_per_plant_needs_no_detail():
    rows = o.strike_study(PLANT, ROUGH, 20, 12, LOT, o.Cover(), grid=((0.0, 7), (1.0, 7)), plant_years=120)
    assert len(rows) == 2 and rows[1].share.stop_days >= rows[0].share.stop_days


@pytest.mark.parametrize("bad", [dict(alone_days=-1), dict(share_days=2.5), dict(plant_years=0), dict(grid=())])
def test_the_study_refuses_nonsense(bad):
    args = dict(plant=PLANT, world=ROUGH, alone_days=20, share_days=12, lot=LOT, plant_years=60) | bad
    with pytest.raises(ValueError):
        o.strike_study(**args)


def test_shares_are_zero_when_nothing_stops():
    nothing = o.Outcome(0, 0, 0, 0, 0, (0,))
    bill = o.Bill(0, 0)
    r = o.StrikeRow(1.0, 7, nothing, nothing, bill, bill, (0.0,), (0.0,))
    assert r.locked_share == 0 and r.strike_claims_share == 0 and r.saving == 0


def test_the_report_labels_columns_and_marks_a_loss(rows):
    text = o.strike_report(rows, PLANT, LOT, 20, 12)
    assert "sharing saves" in text and "in a strike" in text and "1 in 100 year" in text
    assert len(text.splitlines()) == 3 + len(rows)
    losing = replace(rows[0], alone_bill=o.Bill(0, 0))
    assert "-" in o.strike_report([losing], PLANT, LOT, 20, 12).splitlines()[-1].split("|")[2]


def test_the_command_runs_and_says_it_is_simulated(capsys):
    assert o.main(["--strikes", "--quick", "--stop-usd", "60000"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED") and out.count("1 in 100 year") == 2


def test_the_command_refuses_a_bad_strike_setup():
    with pytest.raises(SystemExit):
        o.main(["--strikes", "--quick", "--plants", "0"])
