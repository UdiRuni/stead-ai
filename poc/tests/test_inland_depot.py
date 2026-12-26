"""Part of the shared port stock at an inland depot that a strike cannot lock in.

Tests for `ownstock.reachable_days`, the `inland` and `reach_days` arguments of `ownstock.play` and
`ownstock.simulate`, the new `Lot` and `Bill` fields, and `sharedstock.inland_stock`,
`depot_study` and `depot_report`. The engine is checked against the slow engine of test_ownstock.py,
which was given the same rules one unit and one day at a time, and against cases worked out by hand.
SIMULATED: the depot, its costs and the strike grid are invented."""
import random
from dataclasses import replace

import pytest

from steadpoc import ownstock as o
from steadpoc import sharedstock as s
from tests.test_ownstock import slow_play

ROUGH = o.World("rough", ((0.1, 9.0), (0.3, 5.0), (0.0, 12.0)))


# --- when the depot can feed a plant in a strike ------------------------------------------------------

def test_no_strike_means_no_reachable_day():
    assert o.reachable_days((), 1, 100) == frozenset()


def test_the_depot_serves_from_reach_days_after_the_port_shut():
    assert o.reachable_days(((10, 15),), 0, 100) == frozenset(range(10, 15))
    assert o.reachable_days(((10, 15),), 2, 100) == frozenset(range(12, 15))
    assert o.reachable_days(((10, 15),), 5, 100) == frozenset()          # the strike ends first
    assert o.reachable_days(((10, 15),), 9, 100) == frozenset()


def test_strikes_that_overlap_or_follow_on_count_as_one_shut_port():
    assert o.reachable_days(((10, 15), (13, 20)), 2, 100) == frozenset(range(12, 20))
    assert o.reachable_days(((10, 15), (15, 20)), 2, 100) == frozenset(range(12, 20))
    # an open day between them: the depot needs the trip again
    assert o.reachable_days(((10, 15), (16, 20)), 2, 100) == frozenset(range(12, 15)) | frozenset(range(18, 20))
    # order given does not matter
    assert o.reachable_days(((16, 20), (10, 15)), 2, 100) == o.reachable_days(((10, 15), (16, 20)), 2, 100)


def test_reachable_days_stay_inside_the_run_and_skip_empty_windows():
    assert o.reachable_days(((95, 110),), 1, 100) == frozenset(range(96, 100))
    assert o.reachable_days(((20, 20), (30, 25)), 0, 100) == frozenset()


@pytest.mark.parametrize("bad", (-1, 1.5, True, None))
def test_reach_days_must_be_a_whole_number(bad):
    with pytest.raises(ValueError):
        o.reachable_days(((1, 5),), bad, 10)


# --- the engine, by hand -----------------------------------------------------------------------------

ONE_SHIP = [[(2, 5)]]                  # one plant, its ship due day 2 and landing day 5


def _run(lot, inland, reach, locked=(), stock=2, days=8, refill=o.SOLD_BACK):
    return o.play(ONE_SHIP, stock, 30, 1, lot, refill, 56, days, 0, o.NO_LIMIT, locked, inland, reach)


def test_with_no_strike_the_port_serves_first_and_the_depot_only_once_it_is_empty():
    r = _run(10, 3, 1)
    assert r["bridged"] == 3 and r["inland_bridged"] == 0 and r["stop_days"] == 0
    r = _run(4, 3, 1)                  # one tank-day at the port, three at the depot
    assert r["bridged"] == 3 and r["inland_bridged"] == 2 and r["stop_days"] == 0


@pytest.mark.parametrize("reach, stopped", ((0, 0), (1, 1), (2, 2), (3, 3), (9, 3)))
def test_in_a_strike_the_depot_serves_after_its_trip(reach, stopped):
    """Strike over days 2 to 4 locks the port; the ship is held to day 5. Three days short."""
    r = _run(10, 10, reach, locked=((2, 5),))
    assert r["stop_days"] == stopped and r["locked_stop_days"] == stopped
    assert r["inland_bridged"] == 3 - stopped == r["bridged"]


def test_in_a_strike_the_port_part_cannot_be_drawn():
    r = _run(10, 1, 0, locked=((2, 5),))   # 9 at the port, 1 inland
    assert r["inland_bridged"] == 1 and r["bridged"] == 1 and r["stop_days"] == 2


def test_with_no_depot_a_locked_strike_stops_the_plant_as_before():
    assert _run(10, 0, 0, locked=((2, 5),)) == _run(10, 0, 5, locked=((2, 5),))
    assert _run(10, 0, 0, locked=((2, 5),))["stop_days"] == 3


def test_a_landing_pays_back_the_depot_first():
    """No stock; the plant draws two days from the port, then two from the depot, then stops two
    days; its 3 days land on day 6 and pay the depot 2, then the port 1."""
    r = o.play([[(0, 6)]], 0, 3, 1, 4, o.SOLD_BACK, 56, 6 + 1, 0, o.NO_LIMIT, (), 2, 0)
    assert r["inland_bridged"] == 2 and r["bridged"] == 5 and r["stop_days"] == 2
    assert r["free_inland"] == 2 and r["owed_inland"] == 0
    assert r["free"] == 0 and r["owed"] == 2       # day 6: it drew again from the port


def test_by_sea_a_tank_goes_back_where_it_was_taken():
    r = o.play([[(0, 60)]], 0, 3, 1, 4, o.BY_SEA, 3, 6, 0, o.NO_LIMIT, (), 2, 0)
    # days 0 and 1 from the port, day 2 from the depot; on day 3 the port tank taken on day 0 is back
    assert r["free"] + r["coming"] + r["free_inland"] + r["coming_inland"] == 4
    assert r == slow_play([[(0, 60)]], 0, 3, 1, 4, o.BY_SEA, 3, 6, 0, o.NO_LIMIT, (), 2, 0)


def test_the_inland_part_cannot_be_larger_than_the_lot():
    with pytest.raises(ValueError):
        _run(3, 4, 0)
    with pytest.raises(ValueError):
        _run(3, -1, 0)


# --- the engine against the slow one, and the stock kept whole ----------------------------------------

@pytest.mark.parametrize("seed", range(30))
def test_the_depot_matches_the_slow_engine_and_keeps_the_stock_whole(seed):
    rng = random.Random(seed)
    world = replace(ROUGH, strikes_a_year=rng.choice((0, 2, 6)), strike_days=rng.choice((1, 3, 14)),
                    strike_lock_share=rng.choice((0.0, 0.5, 1.0)), shared_ship=rng.choice((0, 1)),
                    closures_a_year=rng.choice((0, 2)))
    days, n = rng.choice((400, 700)), rng.randint(1, 6)
    lot = rng.choice((0, 1, 5, 20, 40))
    inland = rng.randint(0, lot)
    reach = rng.choice((0, 1, 2, 5))
    strikes = o.strike_windows(world, days, random.Random(seed + 50))
    locked, _ = o.split_strikes(world, strikes, random.Random(seed + 60))
    ships = o.draw_lots(world, rng.choice((7, 30)), n, days, random.Random(seed), strikes)
    for refill in o.REFILLS:
        args = (ships, rng.randint(0, 20), 30, rng.choice((1, 45)), lot, refill, rng.choice((1, 56)), days,
                rng.choice((0, 100)), rng.choice((o.NO_LIMIT, 5)), locked, inland, reach)
        r = o.play(*args)
        assert r == slow_play(*args)
        assert min(r["free"], r["free_inland"], r["owed"], r["owed_inland"]) >= 0
        assert r["inland_bridged"] <= r["bridged"]
        if refill == o.SOLD_BACK:
            assert r["free"] + r["owed"] == lot - inland and r["free_inland"] + r["owed_inland"] == inland
        else:
            assert r["free"] + r["coming"] == lot - inland and r["free_inland"] + r["coming_inland"] == inland


@pytest.mark.parametrize("seed", range(8))
def test_where_the_stock_sits_is_no_matter_when_no_strike_locks_it_in(seed):
    """With every strike stopping ships only, a depot changes the bill, never a stop."""
    rng = random.Random(seed)
    world = replace(ROUGH, strikes_a_year=3, strike_days=10, strike_lock_share=0.0, shared_ship=1)
    strikes = o.strike_windows(world, 800, random.Random(seed))
    locked, ships_only = o.split_strikes(world, strikes, random.Random(seed + 1))
    assert locked == () and ships_only
    ships = o.draw_lots(world, 30, 5, 800, random.Random(seed), strikes)
    lot = rng.choice((5, 20))
    for refill in o.REFILLS:
        base = o.play(ships, 6, 30, 45, lot, refill, 56, 800, 100, o.NO_LIMIT, locked)
        for inland in (1, lot // 2, lot):
            r = o.play(ships, 6, 30, 45, lot, refill, 56, 800, 100, o.NO_LIMIT, locked, inland, 2)
            for key in ("stop_days", "stops", "bridged", "years", "held"):
                assert r[key] == base[key], key


# --- simulate and the bill -----------------------------------------------------------------------------

STRUCK = replace(o.FAR_EAST_TO_EUROPE, shared_ship=1.0, strikes_a_year=1.0, strike_days=10)


def test_simulate_checks_the_inland_part():
    with pytest.raises(ValueError):
        o.simulate(STRUCK, 10, lot=10, plants=2, inland=11, groups=2)
    with pytest.raises(ValueError):
        o.simulate(STRUCK, 10, lot=10, plants=2, inland=-1, groups=2)
    with pytest.raises(ValueError):
        o.simulate(STRUCK, 10, lot=10, plants=2, inland=5, reach_days=-1, groups=2)


def test_simulate_with_no_depot_is_the_old_simulate():
    a = o.simulate(STRUCK, 10, lot=20, plants=4, groups=10)
    b = o.simulate(STRUCK, 10, lot=20, plants=4, groups=10, inland=0, reach_days=3)
    assert a == b and a.inland_bridged_days == 0


def test_a_depot_cuts_the_days_stopped_in_a_strike_and_a_longer_trip_cuts_fewer():
    port = o.simulate(STRUCK, 10, lot=40, plants=10, groups=30)
    near = o.simulate(STRUCK, 10, lot=40, plants=10, groups=30, inland=20, reach_days=0)
    far = o.simulate(STRUCK, 10, lot=40, plants=10, groups=30, inland=20, reach_days=3)
    assert port.locked_stop_days > 0
    assert near.locked_stop_days < far.locked_stop_days < port.locked_stop_days
    assert near.stop_days < port.stop_days and far.stop_days < port.stop_days
    assert 0 < near.inland_bridged_days <= near.bridged_days


def test_lot_checks_the_depot_fields():
    assert o.Lot(10).inland_days == 0 and o.Lot(10).trip_usd_per_tonne == 50
    o.Lot(10, inland_days=10, reach_days=0, trip_usd_per_tonne=0)
    for bad in (dict(inland_days=11), dict(inland_days=-1), dict(inland_days=2.5), dict(inland_days=True),
                dict(inland_days=5, reach_days=-1), dict(trip_usd_per_tonne=-1),
                dict(trip_usd_per_tonne=float("inf")), dict(trip_usd_per_tonne=True)):
        with pytest.raises(ValueError):
            o.Lot(10, **bad)


def test_the_bill_counts_one_second_trip_for_every_tank_day_taken_from_the_depot():
    plant = o.Plant()
    out = o.Outcome(0.5, 0.1, 6.0, 1.0, 20.0, (0, 5), inland_bridged_days=4.0)
    lot = o.Lot(30, 10, inland_days=10, trip_usd_per_tonne=80)
    b = o.bill(plant, out, lot)
    assert b.trips == pytest.approx(4.0 * plant.tonnes_a_day * 80)
    assert b.total == pytest.approx(b.own_stock + b.stops + b.lot + b.bridges + b.fee + b.trips)
    assert o.bill(plant, replace(out, inland_bridged_days=0.0), lot).trips == 0
    assert o.Bill(1, 2).total == 3                     # old bills are unchanged


# --- the study on the published case -------------------------------------------------------------------

def test_inland_stock_turns_tanks_into_days_and_never_exceeds_the_stock():
    lot = s.port_stock()
    assert lot.days == 60
    assert s.inland_stock(0, 1).inland_days == 0
    assert s.inland_stock(10, 1).inland_days == 30
    assert s.inland_stock(20, 2).inland_days == lot.days and s.inland_stock(20, 2).reach_days == 2
    assert s.inland_stock(500, 1).inland_days == lot.days
    assert s.inland_stock(5, 1, trip_usd_per_tonne=10).trip_usd_per_tonne == 10
    for bad in (-1, True, float("inf"), "5"):
        with pytest.raises(ValueError):
            s.inland_stock(bad, 1)
    with pytest.raises(ValueError):
        s.inland_stock(5, -1)


SMALL = dict(groups=12)


@pytest.fixture(scope="module")
def rows():
    return s.depot_study(tanks=(0, 10, 20), reach=(1, 3),
                         strikes=((0.0, 7, 1.0), (1.0, 7, 1.0), (1.0, 7, 0.0)), **SMALL)


def test_the_study_has_one_row_with_every_tank_at_the_port_and_each_split_for_each_reach(rows):
    assert len(rows) == 3 * (1 + 2 * 2)
    assert [(r.inland_tanks, r.reach_days) for r in rows[:5]] == [(0, 0), (10.0, 1), (10.0, 3), (20.0, 1), (20.0, 3)]


def test_with_no_strike_and_no_depot_the_study_is_the_published_case(rows):
    ways = s.three_ways(**SMALL)
    first = rows[0]
    assert first.share.outcome == ways[s.SHARE].outcome
    assert first.alone.outcome == ways[s.ALONE].outcome
    for d in (30_000, 60_000):
        assert first.cost(d) == ways[s.SHARE].bill(d).total and first.extra(d) == 0


def test_with_no_strike_a_depot_only_adds_its_trips(rows):
    calm = [r for r in rows if r.strikes_a_year == 0]
    for r in calm:
        assert r.share.outcome.stop_days == calm[0].share.outcome.stop_days
        assert r.share.claims(60_000) == calm[0].share.claims(60_000)
        assert r.extra(60_000) == pytest.approx(r.trips(60_000)) and r.trips(60_000) >= 0
    assert calm[-1].trips(60_000) > 0                  # all 20 inland: every draw needs a second trip


def test_when_no_strike_locks_the_port_the_depot_saves_nothing(rows):
    loose = [r for r in rows if r.strikes_a_year == 1.0 and r.lock_share == 0.0]
    for r in loose:
        assert r.share.outcome.stop_days == loose[0].share.outcome.stop_days
        assert r.extra(30_000) >= 0


def test_when_strikes_lock_the_port_a_depot_cuts_stops_and_premium(rows):
    locked = [r for r in rows if r.strikes_a_year == 1.0 and r.lock_share == 1.0]
    port = locked[0]
    assert port.inland_tanks == 0
    for r in locked[1:]:
        assert r.share.outcome.locked_stop_days < port.share.outcome.locked_stop_days
        assert r.premium(60_000) < port.premium(60_000)
        assert r.mean_claims(60_000) < port.mean_claims(60_000)
    by = {(r.inland_tanks, r.reach_days): r for r in locked}
    for t in (10.0, 20.0):                             # a longer trip leaves more days stopped
        assert by[t, 1].share.outcome.locked_stop_days <= by[t, 3].share.outcome.locked_stop_days


def test_rows_share_their_baselines(rows):
    for r in rows:
        same = [x for x in rows if (x.strikes_a_year, x.strike_days, x.lock_share) ==
                (r.strikes_a_year, r.strike_days, r.lock_share)]
        assert all(x.port is r.port and x.alone is r.alone for x in same)
        assert r.saving(30_000) == pytest.approx(r.alone.bill(30_000).total - r.cost(30_000))
        assert 0 <= r.at_limit(60_000) <= 1 and r.one_in_100(60_000) >= 0


@pytest.mark.parametrize("bad", (
    dict(tanks=()), dict(reach=()), dict(strikes=()),
    dict(reach=(-1,)), dict(reach=(1.5,)), dict(reach=(True,)),
    dict(strikes=((-1, 7, 1.0),)), dict(strikes=((1, -7, 1.0),)), dict(strikes=((1, 7.5, 1.0),)),
    dict(strikes=((1, 7, 1.5),)), dict(strikes=((1, 7, True),)), dict(tanks=(-2,))))
def test_the_study_refuses_bad_input(bad):
    with pytest.raises(ValueError):
        s.depot_study(groups=2, **bad)


def test_tanks_beyond_the_stock_are_shown_as_the_whole_stock():
    r = s.depot_study(tanks=(500,), reach=(1,), strikes=((0.0, 7, 1.0),), groups=2)
    assert r[-1].inland_tanks == pytest.approx(19.9) and r[-1].share.lot.inland_days == 60


def test_a_lot_given_with_a_depot_is_started_from_every_tank_at_the_port():
    lot = s.inland_stock(10, 1)
    a = s.depot_study(tanks=(0,), reach=(1,), strikes=((0.0, 7, 1.0),), lot=lot, groups=3)
    assert a[0].share.lot.inland_days == 0


def test_the_report_labels_what_is_invented_and_names_the_cheapest_split(rows):
    text = s.depot_report(rows)
    assert "INVENTED" in text and "No strike." in text
    assert "1.0 strikes a year of 7 days, 100% of them lock the port in." in text
    assert text.count("Cheapest at $30k a stopped day") == 3
    assert "Cheapest at $30k a stopped day: every tank at the port" in text     # no strike: the depot only costs
    assert "\u2014" not in text
    with pytest.raises(ValueError):
        s.depot_report([])


def test_the_command_line_runs_the_depot_study(monkeypatch, capsys):
    study = s.depot_study
    monkeypatch.setattr(s, "depot_study", lambda: study(tanks=(0, 10), reach=(1,), strikes=((0.0, 7, 1.0),), groups=3))
    assert s.main(["--depot"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED") and "inland" in out


@pytest.mark.parametrize("flags", (["--depot", "--strikes"], ["--depot", "--sensitivity"],
                                   ["--strikes", "--sensitivity"]))
def test_the_command_line_takes_one_study_at_a_time(flags):
    with pytest.raises(SystemExit):
        s.main(flags)
