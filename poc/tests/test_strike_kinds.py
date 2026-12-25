"""Two kinds of strike, and the published premium with strikes in.

SIMULATED. Every strike stops landings. A strike that locks the port stock in also keeps anyone
from drawing on it; one that stops ships only lets tanks leave by road. `World.strike_lock_share`
is the share of strikes of the first kind (ownstock.py), and `strike_prices` in sharedstock.py
reprices the published case on an invented strike grid. These tests check the split itself, that
the engine still matches the slow one written apart, that nothing published moves when there is
no strike, and the edges: no strike, strikes of no length, an empty port stock, no group limit."""
import functools
import math
import random
from dataclasses import replace

import pytest

from steadpoc import ownstock as o
from steadpoc import sharedstock as ss
from tests.test_ownstock import slow_play

ROUGH = o.World("rough", ((0.3, 7.0), (0.6, 4.0)))


# --- the world -------------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [-0.01, 1.01, True, "0.5", math.nan, math.inf, None])
def test_a_world_refuses_a_share_that_lock_the_stock_in_outside_0_to_1(bad):
    with pytest.raises(ValueError):
        o.World("x", ((0.5, 5.0),), strike_lock_share=bad)


def test_every_strike_locks_the_stock_in_unless_told_otherwise():
    """1 is the worst case and keeps every result from before this field as it was."""
    assert o.World("x", ((0.5, 5.0),)).strike_lock_share == 1.0
    assert o.FAR_EAST_TO_EUROPE.strike_lock_share == 1.0 and ss.HARSH.strike_lock_share == 1.0


# --- the split ---------------------------------------------------------------------------------

WINDOWS = tuple((s, s + 7) for s in range(0, 7_000, 10))


@pytest.mark.parametrize("share", [0.0, 0.3, 0.5, 1.0])
def test_the_split_puts_every_strike_in_exactly_one_kind_and_keeps_the_order(share):
    locked, ships_only = o.split_strikes(replace(ROUGH, strike_lock_share=share), WINDOWS, random.Random(2))
    assert sorted(locked + ships_only) == list(WINDOWS)
    assert not set(locked) & set(ships_only)
    assert list(locked) == sorted(locked) and list(ships_only) == sorted(ships_only)


def test_share_0_locks_nothing_in_and_share_1_locks_everything_in():
    assert o.split_strikes(replace(ROUGH, strike_lock_share=0.0), WINDOWS, random.Random(3)) == ((), WINDOWS)
    assert o.split_strikes(replace(ROUGH, strike_lock_share=1.0), WINDOWS, random.Random(3)) == (WINDOWS, ())


def test_no_strike_splits_into_nothing():
    assert o.split_strikes(replace(ROUGH, strike_lock_share=0.5), (), random.Random(1)) == ((), ())


def test_the_split_takes_one_number_a_strike_whatever_the_share():
    """So the share cannot change any other draw made from the same numbers later."""
    for share in (0.0, 0.4, 1.0):
        rng, ref = random.Random(11), random.Random(11)
        o.split_strikes(replace(ROUGH, strike_lock_share=share), WINDOWS[:25], rng)
        for _ in range(25):
            ref.random()
        assert rng.random() == ref.random()


def test_on_the_same_luck_a_larger_share_locks_in_every_strike_a_smaller_one_did():
    before = set()
    for share in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
        locked, _ = o.split_strikes(replace(ROUGH, strike_lock_share=share), WINDOWS, random.Random(5))
        assert before <= set(locked)
        before = set(locked)


def test_the_share_locked_in_is_about_the_share_asked():
    locked, _ = o.split_strikes(replace(ROUGH, strike_lock_share=0.3), WINDOWS, random.Random(8))
    assert len(locked) / len(WINDOWS) == pytest.approx(0.3, abs=0.06)


def test_the_split_accepts_windows_as_lists():
    locked, ships_only = o.split_strikes(ROUGH, [[1, 4], [9, 12]], random.Random(1))
    assert locked == ((1, 4), (9, 12)) and ships_only == ()


# --- the engine --------------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(12))
def test_strikes_of_both_kinds_match_the_slow_engine_and_keep_the_stock_whole(seed):
    """Every strike stops landings; only those that lock the stock in stop draws."""
    rng = random.Random(seed)
    world = replace(ROUGH, strikes_a_year=rng.choice((2, 6)), strike_days=rng.choice((3, 14)),
                    strike_lock_share=rng.choice((0.0, 0.3, 0.7)), shared_ship=rng.choice((0, 1)))
    days, n, lot = 700, rng.randint(1, 6), rng.choice((0, 5, 20))
    strikes = o.strike_windows(world, days, random.Random(seed + 50))
    locked, _ = o.split_strikes(world, strikes, random.Random(seed + 60))
    ships = o.draw_lots(world, 30, n, days, random.Random(seed), strikes)
    for refill in o.REFILLS:
        args = (ships, rng.randint(0, 20), 30, 45, lot, refill, 56, days, 100, o.NO_LIMIT, locked)
        r = o.play(*args)
        assert r == slow_play(*args)
        assert r["free"] + (r["owed"] if refill == o.SOLD_BACK else r["coming"]) == lot


def test_a_strike_that_stops_ships_only_still_lets_a_plant_draw():
    """By hand: one plant, 2 days of stock, its ship due day 2 and held by a strike over days 2 to 5."""
    schedule = [[(2, 5)]]
    open_road = o.play(schedule, 2, 30, 1, 10, o.SOLD_BACK, 56, 8, 0, o.NO_LIMIT, ())
    shut = o.play(schedule, 2, 30, 1, 10, o.SOLD_BACK, 56, 8, 0, o.NO_LIMIT, ((2, 5),))
    assert open_road["stop_days"] == 0 and open_road["bridged"] == 3
    assert shut["stop_days"] == 3 and shut["locked_stop_days"] == 3 and shut["bridged"] == 0


def _clear():
    o.simulate.cache_clear()
    o._ships.cache_clear()


STRUCK = replace(o.FAR_EAST_TO_EUROPE, strikes_a_year=1.0, strike_days=10, shared_ship=1.0)


def test_without_a_port_stock_the_kind_of_strike_is_no_matter():
    _clear()
    outs = {s: o.simulate(replace(STRUCK, strike_lock_share=s), 12, lot=0, plants=4, groups=20)
            for s in (0.0, 0.5, 1.0)}
    same = {replace(x, locked_stop_days=0.0) for x in outs.values()}
    assert len(same) == 1                        # only the label of the days stopped in a strike differs
    assert outs[0.0].locked_stop_days == 0 < outs[1.0].locked_stop_days


def test_strikes_that_stop_ships_only_never_count_a_stop_as_locked_in():
    _clear()
    r = o.simulate(replace(STRUCK, strike_lock_share=0.0), 12, lot=40, plants=10, groups=30)
    assert r.locked_stop_days == 0 and r.stop_days > 0


def test_ships_and_strike_days_are_the_same_whatever_the_share():
    """The share only changes which strikes lock the stock in, never when ships land."""
    _clear()
    a = o._ships(replace(STRUCK, strike_lock_share=0.0), 30, 5, 2_000, 6, 1)
    b = o._ships(replace(STRUCK, strike_lock_share=1.0), 30, 5, 2_000, 6, 1)
    assert [x[0] for x in a] == [x[0] for x in b]
    assert all(lk == () for _, lk in a) and any(lk for _, lk in b)


def test_more_strikes_that_lock_the_stock_in_mean_more_stopped_days():
    _clear()
    days = [o.simulate(replace(STRUCK, strike_lock_share=s), 12, lot=40, plants=10, groups=60).stop_days
            for s in (0.0, 0.5, 1.0)]
    calm = o.simulate(replace(STRUCK, strikes_a_year=0.0), 12, lot=40, plants=10, groups=60).stop_days
    assert calm <= days[0] < days[1] < days[2]


def test_the_command_takes_a_share_and_refuses_a_bad_one(capsys):
    assert o.main(["--strikes", "--quick", "--stop-usd", "60000", "--lock-share", "50"]) == 0
    assert capsys.readouterr().out.startswith("SIMULATED")
    with pytest.raises(SystemExit):
        o.main(["--strikes", "--quick", "--lock-share", "150"])


# --- the published case with strikes in --------------------------------------------------------

GRID = ((0.2, 10), (1.0, 7))
SHARES = (0.0, 0.5, 1.0)


@pytest.fixture(scope="module")
def rows():
    return ss.strike_prices(grid=GRID, lock_shares=SHARES, groups=200)


def test_one_row_for_each_setting_and_share_in_order(rows):
    assert [(r.strikes_a_year, r.strike_days, r.lock_share) for r in rows] == \
        [(a, d, s) for a, d in GRID for s in SHARES]


def test_with_no_strike_the_published_case_comes_back_to_the_dollar():
    """The ships of `three_ways`, the published setups, the published cover: $12k and $20k."""
    ways = ss.three_ways()
    rows = ss.strike_prices(grid=((0.0, 7), (2.0, 0)), lock_shares=(0.0, 1.0))
    for r in rows:
        assert r.share.outcome == ways[ss.SHARE].outcome and r.alone.outcome == ways[ss.ALONE].outcome
        for d in (30_000, 60_000):
            assert r.premium(d) == ways[ss.SHARE].bill(d).premium
            assert r.saving(d) == ways[ss.ALONE].bill(d).total - ways[ss.SHARE].bill(d).total
            assert r.strike_part(d) == 0 and r.locked_part == 0
    assert round(rows[0].premium(30_000), -3) == 12_000 and round(rows[0].premium(60_000), -3) == 20_000


def test_the_worlds_own_strikes_are_replaced_by_each_rows():
    a = ss.strike_prices(world=replace(ss.HARSH, strikes_a_year=5.0, strike_lock_share=0.2), grid=((0.0, 7),),
                         lock_shares=(1.0,), groups=40)
    b = ss.strike_prices(grid=((0.0, 7),), lock_shares=(1.0,), groups=40)
    assert a[0].share.outcome == b[0].share.outcome and a[0].alone.outcome == b[0].alone.outcome


def test_a_plant_alone_is_the_same_for_every_share(rows):
    for a, d in GRID:
        alone = {id(r.alone) for r in rows if (r.strikes_a_year, r.strike_days) == (a, d)}
        assert len(alone) == 1


@pytest.mark.parametrize("stop_usd", [30_000, 60_000])
def test_the_premium_rises_and_the_saving_falls_as_more_strikes_lock_the_stock_in(rows, stop_usd):
    for a, d in GRID:
        line = [r for r in rows if (r.strikes_a_year, r.strike_days) == (a, d)]
        premiums = [r.premium(stop_usd) for r in line]
        savings = [r.saving(stop_usd) for r in line]
        assert premiums == sorted(premiums) and premiums[0] < premiums[-1]
        assert savings == sorted(savings, reverse=True) and savings[0] > savings[-1]
        assert line[0].premium(stop_usd) >= line[0].calm.bill(stop_usd).premium


def test_strikes_that_stop_ships_only_add_little_to_the_premium(rows):
    """The port stock is what bridges a ship held by a strike, as long as tanks can leave by road."""
    calm = rows[0].calm.bill(30_000).premium
    ships_only = [r for r in rows if r.lock_share == 0.0]
    locked_in = [r for r in rows if r.lock_share == 1.0]
    for a, b in zip(ships_only, locked_in):
        assert a.premium(30_000) - calm < (b.premium(30_000) - calm) / 3


def test_parts_and_shares_are_between_0_and_1(rows):
    for r in rows:
        for d in (30_000, 60_000):
            assert 0 <= r.strike_part(d) <= 1 and 0 <= r.pays_in(d) <= 1 and 0 <= r.at_limit(d) <= 1
            assert r.one_in_100(d) <= ss.COVER.group_limit_usd
        assert 0 <= r.locked_part <= 1
        assert (r.locked_part == 0) == (r.lock_share == 0)


def test_with_no_group_limit_the_limit_is_never_reached():
    r = ss.strike_prices(grid=((1.0, 7),), lock_shares=(1.0,), cover=replace(ss.COVER, group_limit_usd=None),
                         groups=40)[0]
    assert r.at_limit(60_000) == 0 and r.one_in_100(60_000) > 0


def test_an_empty_port_stock_makes_the_kind_of_strike_no_matter():
    rows = ss.strike_prices(grid=((1.0, 7),), lock_shares=(0.0, 1.0), lot=ss.port_stock(tanks_each=0), groups=40)
    assert replace(rows[0].share.outcome, locked_stop_days=0.0) == replace(rows[1].share.outcome, locked_stop_days=0.0)
    assert rows[0].premium(30_000) == rows[1].premium(30_000) > 0


@pytest.mark.parametrize("bad", [
    dict(grid=()), dict(lock_shares=()), dict(lock_shares=(1.5,)), dict(lock_shares=(-0.1,)),
    dict(lock_shares=(True,)), dict(lock_shares=("0.5",)), dict(grid=((-1.0, 7),)), dict(grid=((1.0, 2.5),)),
    dict(grid=((math.inf, 7),)), dict(grid=((True, 7),)), dict(grid=((1.0, -1),)), dict(grid=((1.0, True),))])
def test_strike_prices_refuse_nonsense(bad):
    with pytest.raises(ValueError):
        ss.strike_prices(**({"groups": 5} | bad))


def test_the_report_names_what_is_invented_and_gives_the_range(rows):
    text = ss.strike_report(rows)
    assert "INVENTED" in text and "52%" in text and "lock the port stock in" in text
    assert text.count("premium a plant a year") == 2 and text.count("Premium across the grid") == 2
    assert text.count("1 in 100 year") == 2 and "group limit is reached" in text
    head = next(line for line in text.splitlines() if "strikes a year x days" in line)
    assert head.split("|")[1].split() == ["0%", "50%", "100%"]


def test_the_report_marks_a_loss_and_refuses_nothing():
    worst = ss.strike_prices(grid=((3.0, 14),), lock_shares=(1.0,), groups=40)
    assert worst[0].saving(60_000) < 0
    assert "-$" in ss.strike_report(worst)
    with pytest.raises(ValueError):
        ss.strike_report([])


def test_the_report_leaves_a_gap_where_a_row_is_missing(rows):
    text = ss.strike_report(rows[:-1])                 # the last setting has no 100% row
    assert text.count("Premium across the grid") == 2


def test_the_command_prints_the_strikes_and_says_it_is_simulated(capsys, monkeypatch):
    small = functools.partial(ss.strike_prices, grid=((0.2, 7),), lock_shares=(0.0, 1.0), groups=20)
    monkeypatch.setattr(ss, "strike_prices", small)
    assert ss.main(["--strikes"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED") and "INVENTED" in out


def test_the_command_refuses_both_studies_at_once():
    with pytest.raises(SystemExit):
        ss.main(["--strikes", "--sensitivity"])
