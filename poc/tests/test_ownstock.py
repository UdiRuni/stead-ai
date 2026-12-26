"""Is a lot at the port cheaper than more stock? Tests for steadpoc/ownstock.py.

The engine is checked against a second, slower one written here from the rules in the module's
docstring, against the exact per-shipment formula of stockdays.py, and against cases that can be
worked out by hand."""
import random

import pytest

from steadpoc import ownstock as o
from steadpoc.backtest import load_months
from steadpoc.stockdays import mean_stop_days, stop_share

ON_TIME = o.World("never late", ((1.0, 5.0),))
ALWAYS = o.World("always late", ((0.0, 8.0),))


def slow_play(schedule, stock_days, lot_days, order_days, lot, refill, restock_days, days, warm, site_days,
              locked=(), inland=0, reach_days=0):
    """The same rules, one unit and one day at a time, with nothing clever in it. `inland` units
    sit at a depot that serves on a locked day only once the port has been shut for `reach_days`
    days in a row; on an open day it serves once the port part is empty."""
    n = len(schedule)
    hand, owed, owed_in = [stock_days] * n, [0] * n, [0] * n
    boxes = [[[due, lands, lot_days if due < order_days else None] for due, lands in lots] for lots in schedule]
    free, restock, free_in, restock_in = lot - inland, [], inland, []
    out = dict(stop_days=0, stops=0, bridged=0, bridges=0, held=0, at_port=0, locked_stop_days=0, inland_bridged=0)

    def shut(day):
        return any(start <= day < end for start, end in locked)

    def shut_for(day):
        """How many days in a row the port was shut just before `day`."""
        k = 0
        while day - k - 1 >= 0 and shut(day - k - 1):
            k += 1
        return k
    years = [[0] * n for _ in range(max(1, (days - warm) // 365))]
    was = [None] * n                                     # what each plant did yesterday
    for t in range(days):
        free += sum(1 for day in restock if day == t)
        restock = [day for day in restock if day != t]
        free_in += sum(1 for day in restock_in if day == t)
        restock_in = [day for day in restock_in if day != t]
        for p in range(n):
            for box in boxes[p]:
                if box[1] == t:
                    for _ in range(box[2]):
                        if owed_in[p] > 0:
                            owed_in[p] -= 1
                            free_in += 1
                        elif owed[p] > 0:
                            owed[p] -= 1
                            free += 1
                        else:
                            hand[p] += 1
        for p in range(n):
            for box in boxes[p]:
                if box[0] - order_days == t:
                    under_way = sum(b[2] for b in boxes[p] if b[2] is not None and b[1] > t)
                    box[2] = max(0, stock_days + order_days + lot_days - (hand[p] + under_way - owed[p] - owed_in[p]))
        for i in range(n):
            p = (i + t) % n
            if hand[p] > 0:
                hand[p] -= 1
                now = "own"
            elif free > 0 and not shut(t):
                free -= 1
                now = "lot"
                if refill == o.SOLD_BACK:
                    owed[p] += 1
                else:
                    restock.append(t + restock_days)
            elif free_in > 0 and (not shut(t) or shut_for(t) >= reach_days):
                free_in -= 1
                now = "lot"
                if t >= warm:
                    out["inland_bridged"] += 1
                if refill == o.SOLD_BACK:
                    owed_in[p] += 1
                else:
                    restock_in.append(t + restock_days)
            else:
                now = "stop"
            if t >= warm:
                out["held"] += hand[p]
                out["at_port"] += max(0, hand[p] - site_days)
                out["bridged"] += now == "lot"
                out["bridges"] += now == "lot" and was[p] != "lot"
                out["stop_days"] += now == "stop"
                out["locked_stop_days"] += now == "stop" and any(start <= t < end for start, end in locked)
                out["stops"] += now == "stop" and was[p] != "stop"
                if now == "stop":
                    years[min((t - warm) // 365, len(years) - 1)][p] += 1
            was[p] = now
    stopped = [tuple(sorted(d for d in y if d)) for y in years]
    return out | dict(years=stopped, free=free, owed=sum(owed), coming=len(restock), free_inland=free_in,
                      owed_inland=sum(owed_in), coming_inland=len(restock_in))


@pytest.mark.parametrize("seed", range(24))
def test_the_engine_matches_a_slow_one_written_apart(seed):
    rng = random.Random(seed)
    world = o.World("rough", tuple((rng.random() * 0.8, rng.uniform(2, 14)) for _ in range(4)),
                    shared_ship=rng.choice((0, 0.5, 1)), closures_a_year=rng.choice((0, 1, 4)),
                    shape=rng.choice((0.5, 1, 2)), shared_weeks=1 + seed % 3,
                    strikes_a_year=rng.choice((0, 2, 6)), strike_days=rng.choice((0, 3, 14)))
    n, lot_days, order_days = rng.randint(1, 6), rng.choice((1, 7, 11, 30)), rng.choice((1, 20, 45))
    stock, lot = rng.randint(0, 25), rng.choice((0, 1, 5, 20, 60))
    warm, days = rng.choice((0, 50, 200)), 565
    locked = o.strike_windows(world, days, random.Random(seed + 1000))
    ships = o.draw_lots(world, lot_days, n, days, random.Random(seed), locked)
    for refill in o.REFILLS:
        args = (ships, stock, lot_days, order_days, lot, refill, rng.choice((1, 56)), days, warm,
                rng.choice((0, 3, 12)), locked)
        assert o.play(*args) == slow_play(*args)


@pytest.mark.parametrize("refill", o.REFILLS)
@pytest.mark.parametrize("seed", range(6))
def test_the_lot_never_gains_or_loses_stock(refill, seed):
    ships = o.draw_lots(ALWAYS, 30, 5, 900, random.Random(seed))
    r = o.play(ships, 4, 30, 45, 25, refill, 56, 900, 100)
    assert r["free"] >= 0 and r["owed"] >= 0
    assert r["free"] + (r["owed"] if refill == o.SOLD_BACK else r["coming"]) == 25
    assert r["bridged"] > 0


@pytest.mark.parametrize("stock,lot_days", [(0, 1), (0, 30), (5, 11), (18, 30), (40, 7)])
def test_ships_on_time_mean_no_stop_and_the_planned_stock(stock, lot_days):
    r = o.simulate(ON_TIME, stock, lot_days, groups=3, years=2)
    assert r.stop_days == r.stops == r.bridges == r.bridged_days == 0
    # after each day's use the stock runs from the plan plus a lot, less one, down to the plan
    assert r.own_stock_days == pytest.approx(stock + (lot_days - 1) / 2, abs=0.2)


def test_held_adds_up_the_stock_left_each_evening():
    for empty in range(0, 12):
        for first in range(0, 10):
            for last in range(0, 14):
                want = sum(max(0, empty - day - 1) for day in range(first, last))
                assert o._held(empty, first, last) == want


def test_a_lot_of_nothing_is_no_lot():
    alone = o.simulate(ALWAYS, 6, plants=4, groups=20, years=2)
    for refill in o.REFILLS:
        assert o.simulate(ALWAYS, 6, lot=0, plants=4, refill=refill, groups=20, years=2) == alone
    assert alone.bridges == 0 and alone.stops > 0


def test_an_endless_lot_ends_every_stop():
    for refill in o.REFILLS:
        r = o.simulate(ALWAYS, 0, lot=10**6, plants=3, refill=refill, groups=20, years=2)
        assert r.stops == r.stop_days == 0 and sum(r.group_years) == 0
        assert r.bridges > 0


def test_more_stock_or_a_bigger_lot_never_means_more_days_stopped():
    by_stock = [o.simulate(o.global_world(), s, plants=1, groups=300, years=3).stop_days for s in (0, 5, 10, 20, 40)]
    by_lot = [o.simulate(ALWAYS, 5, lot=x, plants=5, groups=60, years=3).stop_days for x in (0, 5, 15, 40, 90)]
    assert by_stock == sorted(by_stock, reverse=True) and by_stock[0] > by_stock[-1]
    assert by_lot == sorted(by_lot, reverse=True) and by_lot[0] > by_lot[-1]


def test_far_apart_lots_agree_with_the_exact_formula():
    """One lot a month and 15 days of stock: a second late lot hardly matters, so the day by day
    count must come close to the per-shipment formula used for the published numbers."""
    world, stock = o.global_world(), 15
    months = [m for m in load_months() if m.usable]
    lots = 365 / 30 / len(months)
    stops = lots * sum(stop_share(stock, m.on_time_share, m.mean_lateness_days) for m in months)
    days = lots * sum(stop_share(stock, m.on_time_share, m.mean_lateness_days)
                      * mean_stop_days(stock, m.mean_lateness_days) for m in months)
    r = o.simulate(world, stock, groups=2500)
    assert r.stops == pytest.approx(stops, rel=0.12)
    assert r.stop_days == pytest.approx(days, rel=0.18)


def test_same_seed_same_answer_and_seeds_differ():
    o.simulate.cache_clear()
    first = o.simulate(ALWAYS, 5, lot=10, plants=2, groups=10, years=2, seed=1)
    o.simulate.cache_clear()
    o._ships.cache_clear()
    assert o.simulate(ALWAYS, 5, lot=10, plants=2, groups=10, years=2, seed=1) == first
    assert o.simulate(ALWAYS, 5, lot=10, plants=2, groups=10, years=2, seed=2) != first


def test_ships_shared_or_ports_shut_put_plants_in_trouble_together():
    apart = o.simulate(o.global_world(), 9, lot=20, plants=10, groups=150)
    ship = o.simulate(o.global_world(shared_ship=1.0), 9, lot=20, plants=10, groups=150)
    shut = o.simulate(o.global_world(closures_a_year=3.0), 9, lot=20, plants=10, groups=150)
    assert ship.stop_days > 1.5 * apart.stop_days and shut.stop_days > apart.stop_days


@pytest.mark.parametrize("weeks", [1, 2, 4])
def test_ships_of_several_weeks_can_be_late_as_one(weeks):
    """Every lot due in one block of weeks has one delay, whatever the plant; the mean stays."""
    world = o.World("w", ((0.25, 6.0),), shared_ship=1.0, shared_weeks=weeks)
    ships = o.draw_lots(world, 3, 12, 3000, random.Random(8))

    def one_delay_a_block(size, offset):
        seen = {}
        return all(seen.setdefault((due // 7 + offset) // size, lands - due) == lands - due
                   for lots in ships for due, lands in lots)
    assert any(one_delay_a_block(weeks, offset) for offset in range(weeks))
    assert not any(one_delay_a_block(2 * weeks, offset) for offset in range(2 * weeks))
    long = o.draw_lots(world, 1, 1, 60_000 * weeks, random.Random(9))[0]
    late = [lands - due for due, lands in long if lands > due]
    assert len(late) / len(long) == pytest.approx(0.75, abs=0.02)
    assert sum(late) / len(late) == pytest.approx(6.0, rel=0.05)


def test_weeks_late_as_one_undo_part_of_what_sharing_saves():
    week, month = (o.simulate(o.World("w", o.FAR_EAST_TO_EUROPE.months, shared_ship=1.0, shared_weeks=w), 20, lot=60,
                              plants=10, groups=200) for w in (1, 4))
    assert month.stop_days > 2 * week.stop_days


def test_nothing_lands_while_the_port_is_shut():
    world = o.World("shut", ((0.5, 6.0),), closures_a_year=6.0, closure_days=20)
    rng = random.Random(3)
    with_shut = o.draw_lots(world, 7, 3, 700, rng)
    plain = o.draw_lots(o.World("open", world.months), 7, 3, 700, random.Random(3))
    moved = sum(a != b for x, y in zip(with_shut, plain) for a, b in zip(x, y))
    assert moved > 0
    assert all(lands >= due for lots in with_shut for due, lands in lots)


def test_the_delays_follow_the_months_given():
    lots = [x for p in o.draw_lots(o.World("w", ((0.25, 6.0),)), 1, 40, 3000, random.Random(5)) for x in p]
    late = [lands - due for due, lands in lots if lands > due]
    assert len(late) / len(lots) == pytest.approx(0.75, abs=0.01)
    assert sum(late) / len(late) == pytest.approx(6.0, rel=0.03)
    assert min(late) == 1


@pytest.mark.parametrize("shape", [0.5, 2])
def test_the_tail_changes_shape_and_keeps_its_mean(shape):
    lots = [x for p in o.draw_lots(o.World("w", ((0.0, 9.0),), shape=shape), 1, 40, 3000, random.Random(6)) for x in p]
    late = [lands - due for due, lands in lots]
    assert sum(late) / len(late) == pytest.approx(9.0, rel=0.04)
    long = sum(d > 27 for d in late) / len(late)                    # three times the mean
    assert long > 0.075 if shape < 1 else long < 0.025              # 5% when exponential


def test_the_public_figures_are_the_published_ones():
    assert o.global_world().months == tuple((m.on_time_share, m.mean_lateness_days)
                                            for m in load_months() if m.usable)
    assert len(o.global_world().months) == 23
    for (on_time, late_only), (share, over_all) in zip(o.FAR_EAST_TO_EUROPE.months,
                                                       ((0.185, 4.9), (0.06, 8.2), (0.04, 9.9), (0.07, 9.0))):
        assert on_time == share and late_only * (1 - on_time) == pytest.approx(over_all)
    assert o.LLOYDS_LOSS_RATIO_2025 == pytest.approx(0.52)


# ---------- money ----------

def test_the_published_plant_and_bridge():
    p = o.Plant()
    assert p.yearly_spend_usd == 20_000_000
    assert p.stock_day_usd == pytest.approx(8_000 / 365 * (2_500 * 0.08 + 126))
    assert round(p.stock_day_usd, -1) == 7_150
    days = 96 / p.tonnes_a_day                           # 8 TEU of 12 tonnes, the published bridge
    assert o.Lot(6, 1).bridge_usd(p, days) == pytest.approx(24_000)


def test_the_bill_adds_up():
    p, lot = o.Plant(stop_usd_per_day=100_000), o.Lot(40, 10)
    outcome = o.Outcome(0.2, 0.05, 3.0, 0.5, 20.0, (0, 0, 0, 8))
    alone = o.bill(p, outcome)
    assert alone.total == pytest.approx(20 * p.stock_day_usd + 20_000)
    b = o.bill(p, outcome, lot, o.Cover(60_000))
    assert b.lot == pytest.approx(4 * p.stock_day_usd) and b.fee == 20_000
    assert b.bridges == pytest.approx(lot.bridge_usd(p, 3.0))
    assert b.claims == pytest.approx(8 * 60_000 / 4 / 10)      # four group years, ten plants
    assert b.premium == pytest.approx(b.claims / 0.52)
    assert b.total == pytest.approx(b.own_stock + b.stops + b.lot + b.bridges + b.fee + b.premium - b.claims)
    with pytest.raises(ValueError):
        o.bill(p, outcome, None, o.Cover())


def test_what_the_site_cannot_hold_costs_the_port_price():
    free, tight = o.Plant(), o.Plant(site_tonnes=92, storage_usd_per_tonne=0)
    assert free.site_days == o.NO_LIMIT and tight.site_days == 4         # 92 tonnes at 21.9 a day
    outcome = o.Outcome(0, 0, 0, 0, 30.0, (0,), port_days=18.0)
    assert free.own_stock_usd(outcome) == pytest.approx(30 * free.stock_day_usd)
    day = tight.tonnes_a_day
    assert tight.own_stock_usd(outcome) == pytest.approx(day * (30 * 200 + 18 * 40 * 365 / 22))
    assert tight.stock_day_usd == pytest.approx(day * (200 + 40 * 365 / 22))
    assert o.bill(tight, outcome).own_stock == tight.own_stock_usd(outcome)


def test_the_port_holds_what_is_left_over():
    """On time, 18 days planned, a lot a month: the stock runs from 47 days down to 18 each month."""
    r = o.simulate(ON_TIME, 18, 30, groups=3, years=2, site_days=12)
    assert r.port_days == pytest.approx(r.own_stock_days - 12)
    assert o.simulate(ON_TIME, 18, 30, groups=3, years=2).port_days == 0
    low = o.simulate(ON_TIME, 0, 30, groups=3, years=2, site_days=12)
    assert low.port_days == pytest.approx(sum(max(0, 29 - k - 12) for k in range(30)) / 30, abs=0.2)


def test_limits_by_plant_and_by_group():
    plant = o.Plant(stop_usd_per_day=50_000)
    outcome = o.Outcome(1, 1, 1, 1, 1, (30, 0, 6), plant_years=((4, 26), (), (6,)))
    assert o.Cover(60_000, plant_days=10).claims(plant, outcome) == [0, 300_000, 700_000]
    assert o.Cover(60_000, 500_000, 10).claims(plant, outcome) == [0, 300_000, 500_000]
    with pytest.raises(ValueError):
        o.Cover(plant_days=10).claims(plant, o.Outcome(1, 1, 1, 1, 1, (30,)))
    r = o.simulate(ALWAYS, 5, lot=10, plants=4, groups=20, years=2, detail=True)
    assert [sum(y) for y in r.plant_years] == list(r.group_years)


def test_the_cover_never_pays_more_than_the_loss_or_its_limit():
    outcome = o.Outcome(1, 1, 1, 1, 1, (30, 0, 2))
    assert o.Cover(60_000).claims(o.Plant(stop_usd_per_day=25_000), outcome) == [0, 50_000, 750_000]
    assert o.Cover(60_000).claims(o.Plant(stop_usd_per_day=180_000), outcome) == [0, 120_000, 1_800_000]
    assert o.Cover(60_000, 500_000).claims(o.Plant(stop_usd_per_day=180_000), outcome) == [0, 120_000, 500_000]
    assert o.Cover(0).claims(o.Plant(), outcome) == [0, 0, 0]


def test_percentile():
    values = list(range(1, 101))
    assert [o.percentile(values, q) for q in (0, 0.5, 0.99, 1)] == [1, 50, 99, 100]
    assert o.percentile([7], 0.99) == 7
    with pytest.raises(ValueError):
        o.percentile([], 0.5)


# ---------- what it says, on a small sample ----------

SMALL = dict(plant_years=600, stocks=(3, 9, 15, 21, 27, 33, 39, 45))


@pytest.mark.parametrize("world", [o.global_world(), o.FAR_EAST_TO_EUROPE], ids=["global", "lane"])
@pytest.mark.parametrize("stop_usd", [30_000, 180_000])
def test_only_sharing_beats_the_plants_own_stock(world, stop_usd):
    """The finding behind the log entry of 2026-12-23. A lot kept for one plant costs at least most of
    our fee more than its own stock; ten plants sharing one pay less than each on its own."""
    p = o.Plant(stop_usd_per_day=stop_usd)
    alone = o.best_alone(p, world, **SMALL).bill.total
    for refill in o.REFILLS:
        assert o.best_with_lot(p, world, 1, refill, o.Cover(), **SMALL).bill.total > alone + 10_000
    assert o.best_with_lot(p, world, 10, o.SOLD_BACK, o.Cover(), **SMALL).bill.total < alone


def test_a_plant_that_cannot_hold_more_is_where_it_pays():
    """Far East to Europe, at most 21 days left when the next lot is due: the line stops about once a
    year, and a lot pays even for one plant alone, more when it is shared."""
    p, world = o.Plant(stop_usd_per_day=60_000), o.FAR_EAST_TO_EUROPE
    stuck = SMALL | dict(stocks=(9, 15, 21))
    alone = o.best_alone(p, world, **stuck)
    assert alone.stock_days == 21 and 0.7 < alone.outcome.stops < 1.1
    one = o.best_with_lot(p, world, 1, o.BY_SEA, o.Cover(), **stuck).bill.total
    ten = o.best_with_lot(p, world, 10, o.BY_SEA, o.Cover(), **stuck).bill.total
    assert ten < one - 50_000 and one < alone.bill.total - 100_000


def test_no_sensible_plant_runs_on_five_days():
    for world in (o.global_world(), o.FAR_EAST_TO_EUROPE):
        for lot_days in (11, 30):
            best = o.best_alone(o.Plant(lot_days=lot_days, stop_usd_per_day=30_000), world, **SMALL)
            assert best.stock_days >= 12


def test_frequent_lots_leave_little_to_save():
    gain = {}
    for lot_days in (11, 30):
        p = o.Plant(lot_days=lot_days, stop_usd_per_day=180_000)
        gain[lot_days] = (o.best_alone(p, o.global_world(), **SMALL).bill.total
                          - o.best_with_lot(p, o.global_world(), 10, o.SOLD_BACK, o.Cover(), **SMALL).bill.total)
    assert gain[11] < gain[30]


def test_the_price_is_taken_on_fresh_ships():
    p, world = o.Plant(), o.global_world()
    s = o.best_alone(p, world, 300, (12, 21))
    assert s.outcome == o._run(p, world, s.stock_days, None, 1200, o.SEED + 1)
    with pytest.raises(ValueError):
        o.best_alone(p, world, 300, ())


# ---------- bad input ----------

@pytest.mark.parametrize("make", [
    lambda: o.Plant(tonnes_a_year=0), lambda: o.Plant(usd_per_tonne=-1), lambda: o.Plant(lot_days=0),
    lambda: o.Plant(lot_days=7.5), lambda: o.Plant(order_days=True), lambda: o.Plant(capital_rate=float("nan")),
    lambda: o.Plant(stop_usd_per_day=-5), lambda: o.Plant(storage_usd_per_tonne="126"),
    lambda: o.Lot(-1), lambda: o.Lot(5, 0), lambda: o.Lot(5, 1, "by air"), lambda: o.Lot(5, restock_days=0),
    lambda: o.Lot(5, fee_usd=-1), lambda: o.Lot(5, margin_rate=float("inf")),
    lambda: o.World("x", ()), lambda: o.World("x", ((1.2, 5),)), lambda: o.World("x", ((0.5, 0),)),
    lambda: o.World("x", ((0.5, 5),), shared_ship=2), lambda: o.World("x", ((0.5, 5),), closures_a_year=-1),
    lambda: o.World("x", ((0.5, 5),), shared_weeks=0), lambda: o.World("x", ((0.5, 5),), shared_weeks=1.5),
    lambda: o.Cover(-1), lambda: o.Cover(loss_ratio=0), lambda: o.Cover(group_limit_usd=-1),
    lambda: o.Cover(plant_days=1.5), lambda: o.Plant(site_tonnes=-1), lambda: o.World("x", ((0.5, 5),), shape=0),
    lambda: o.simulate(ON_TIME, 5, site_days=-1),
    lambda: o.simulate(ON_TIME, -1), lambda: o.simulate(ON_TIME, 5, groups=0),
    lambda: o.simulate(ON_TIME, 5, refill="by air"), lambda: o.simulate(ON_TIME, 5, lot=2.5),
])
def test_bad_input_is_refused(make):
    with pytest.raises(ValueError):
        make()


# ---------- the command ----------

def test_the_report_says_what_it_is(capsys, monkeypatch):
    real = o.report
    monkeypatch.setattr(o, "report", lambda plant, world, **k: real(
        plant, world, groups=(1, 10), stop_costs=k["stop_costs"], plant_years=60, stocks=(0, 9, 21),
        fee_usd=k["fee_usd"]))
    assert o.main(["--quick", "--stop-usd", "60000", "--fee", "15000"]) == 0
    text = capsys.readouterr().out
    assert text.startswith("SIMULATED") and "only proposed" in text
    assert "Global averages" in text and "Far East to Europe" in text
    assert "\u2014" not in text and "\u2014" not in o.__doc__


@pytest.mark.parametrize("flags", [["--lot-days", "0"], ["--shared-ship", "200"], ["--usd-per-tonne", "0"],
                                   ["--fee", "-1"], ["--most-stock", "-3"]])
def test_the_command_refuses_bad_flags(flags, capsys):
    with pytest.raises(SystemExit):
        o.main(["--quick", *flags])
    assert "error" in capsys.readouterr().err
