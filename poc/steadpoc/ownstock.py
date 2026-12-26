"""Is a lot at the port cheaper than simply holding more stock? The finance director's test.

SIMULATED ON PUBLIC AVERAGES AND INVENTED COSTS. NOT A RESULT.

Why it exists (Udi in chat, 2026-12-23, passing on a critique). No finance director pays for
bridges and a cover when ten more days of stock cost less and stop almost every stoppage, and
no plant that can hold stock runs on 5 days of it. So nothing here is compared with a thin
stock. Every way of working is compared with the plant holding its own stock at the level that
costs it least, and each one is then allowed to pick its own best level too. `--most-stock` caps that level, for a
plant that cannot hold more. `Plant.site_tonnes` is the softer case: the site holds that much and
anything more waits in rented tank containers at the port, at a daily price.

Three ways to protect a plant, counted in days of its own use:

- alone: its own stock and nothing else;
- a lot at the port, refilled by sea: when a late ship has emptied its own stock, the plant
  buys what it needs from the lot day by day; the distributor replaces that weeks later;
- a lot at the port, sold back: the same purchase, but when the plant's own late boxes land it
  sells the same amount back, so the lot is full again within days.

Each lot is tried for one plant alone and shared by several that use the same exact grade (same
producer, same producing plant, same code) through the same port.

How a day runs. Boxes land and pay back the lot first. Orders go out: one lot every
`lot_days`, ordered `order_days` before it is due, sized to bring stock plus orders under way
back to the target. Then every plant uses one day of stock. A plant with none left takes a day
from the lot; if the lot is empty, its line stops for that day. The turn to go first moves by
one plant every day. `stock_days` is what the plant plans to have left when its next lot is due.

PUBLIC
- `global_world()`: monthly on-time share and mean delay of late ships,
  poc/data/schedule_reliability_monthly.csv (Sea-Intelligence press releases).
- `FAR_EAST_TO_EUROPE`: the four 2026 months for which Xeneta gives both figures (opened
  2026-12-23): February 18% to 19% on time and 4.9 days, August 6% and 8.2, September 4% and
  9.9, October 7% and 9.0, average across all vessels, so divided here by the late share.
  https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-february-2026-monthly-update
  https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-august-2026
  https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-september-2026
  https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-october-2026
  Rough months: April to June 2026 ran 39% on time on that lane, with no average delay given.
  https://xeneta.com/blog/xeneta-schedule-reliability-scorecard-q2-2026
- Loss ratio 52% (Lloyd's 2025: combined ratio 87.6% less expense ratio 35.6%).
  https://www.lloyds.com/insights/media-centre/press-releases/lloyds-announces-full-year-results-2025

ASSUMED, for plants, a distributor and underwriters to replace
- the plant uses 8,000 tonnes a year at $2,500 a tonne ($20M, the published bridge case), one
  lot a month, ordered 45 days ahead. $2,500 is far above polypropylene today: injection grade
  was EUR 1,225 to 1,235 a tonne in north-west Europe on 2 to 4 December 2026
  (https://www.chemportal.com.tr/markets/polymers.html), about $1,315 at the ECB rate of 1.0690
  on 22 December. `--usd-per-tonne 1315` runs that price;
- a tonne in stock costs 8% of its price a year for the money and $126 for storage (about $14 a
  pallet a month); the lot at the port costs the same, split by the plants that share it;
- a bridge costs what it does in the published case: a 6% margin and $99 a tonne for transport
  and extra storage ($24,000 on 96 tonnes), sold back or not. No price is taken for the sale
  back being at another price;
- stead.ai's flat $20,000 a plant a year; restocking by sea takes 56 days;
- delays are exponential around each month's mean, drawn lot by lot (`shape` 1; a gamma shape
  below 1 has a fatter tail, above 1 a thinner one, same mean). Three stresses put plants in
  trouble together: `shared_ship`, the share of lots that ride a ship the others also ride that
  week; `shared_weeks`, over how many weeks in a row those ships run late as one (a typhoon or a
  queue does not hit one sailing only); and port closures, when nothing lands for anyone;
- strikes (`strikes_a_year`, `strike_days`, see `strike_study`): nothing lands AND nobody can draw
  on the lot while one lasts, the worst case for a shared stock. A pilots' action that only stops
  ships is a closure instead. How often a strike would lock stock in is not known: none of the
  pages we read on Antwerp's ten-day pilots' action of October 2025 (about 150 ships blocked,
  https://www.brusselstimes.com/belgium/1794061/chaos-continues-as-belgian-port-strike-enters-10th-day/,
  read 2026-12-24) says whether goods in port warehouses could still leave by road. The grid of
  strikes is invented;
- two kinds of strike (`strike_lock_share`): a strike that locks the lot in, and one that stops
  ships while tanks still leave the terminal by road (it stops landings only, like a closure).
  Rotterdam, October 2025: the port authority said the land side carried on, and one terminal
  closed its gate over demonstrations (CEO log 2026-12-24, sources there), so "every strike locks
  the stock in" (share 1, the default) is the worst case. The real share is not known;
- the cover, proposed only: an agreed sum for each day a line stops because the lot is empty,
  never more than the plant's own loss.

HOW THE NUMBERS ARE KEPT HONEST. The best stock and lot are chosen on one set of ships and then
priced on a larger, fresh set, so a setup cannot win by luck. A second, separately written
day-by-day program (numpy, not in the repo) gave the same stops, bridges and stock on nine
setups on 2026-12-23.

What it leaves out: how many plants really use one grade through one port (nobody has told us),
whether a distributor would run such a lot, the legal form of the sale back, false alarms,
goods that age or change price, and rented storage near the plant, which a plant short of room
would look at first (`--storage 378` shows space at three times the price).

Run: (cd poc && python3 -m steadpoc.ownstock)              both sets of delays, a few minutes
     (cd poc && python3 -m steadpoc.ownstock --quick)      smaller sample, rougher numbers
     flags: --usd-per-tonne 1315, --lot-days 11, --stop-usd 30000, --fee 50000, --margin 0,
            --capital 6, --storage 60, --most-stock 21 (a plant that cannot hold more),
            --site-tonnes 92 (more waits at the port), --shared-ship 50, --closures 0.2, --shape 0.5
     (cd poc && python3 -m steadpoc.ownstock --strikes --shared-ship 100)   strikes that lock the lot in,
            setups fixed in advance (--alone-days 20, --share-days 12, --lot 40, --plants 10,
            --lock-share 50: half the strikes stop ships only)
"""
import argparse
import math
import random
from collections import defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache

from .backtest import load_months

ALONE, BY_SEA, SOLD_BACK = "alone", "by sea", "sold back"
REFILLS = (BY_SEA, SOLD_BACK)
LLOYDS_LOSS_RATIO_2025 = 0.876 - 0.356
DAYS_PER_MONTH = 365 / 12
NO_LIMIT = 10**9
SEED = 20261223


def _whole(name, value, least):
    if isinstance(value, bool) or not isinstance(value, int) or value < least:
        raise ValueError(f"{name} must be a whole number, {least} or more")


def _share(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1")


def _money(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value < float("inf"):
        raise ValueError(f"{name} must be a number, 0 or more")


@dataclass(frozen=True)
class World:
    """How late ships run. `months` holds (on-time share, mean days late of the late ones)."""
    name: str
    months: tuple
    shared_ship: float = 0.0
    closures_a_year: float = 0.0
    closure_days: int = 14
    shape: float = 1.0                          # of the delay tail: 1 is exponential
    shared_weeks: int = 1                       # shared ships due this many weeks in a row are late as one
    strikes_a_year: float = 0.0                 # strikes that lock the port stock in, as well as stop landings
    strike_days: int = 7
    strike_lock_share: float = 1.0              # of the strikes, the share that lock the lot in; the rest stop ships only

    def __post_init__(self):
        if not self.months:
            raise ValueError("needs at least one month")
        for on_time, mean_late in self.months:
            _share("on-time share", on_time)
            if not mean_late > 0:
                raise ValueError("mean days late must be above zero")
        _share("shared_ship", self.shared_ship)
        _money("closures_a_year", self.closures_a_year)
        _whole("closure_days", self.closure_days, 0)
        _whole("shared_weeks", self.shared_weeks, 1)
        _money("strikes_a_year", self.strikes_a_year)
        _whole("strike_days", self.strike_days, 0)
        _share("strike_lock_share", self.strike_lock_share)
        _money("shape", self.shape)
        if not self.shape:
            raise ValueError("shape must be above zero")


def global_world(**stress) -> World:
    return World("Global averages, 23 public months",
                 tuple((m.on_time_share, m.mean_lateness_days) for m in load_months() if m.usable),
                 **stress)


FAR_EAST_TO_EUROPE = World(
    "Far East to Europe, four 2026 months",
    tuple((on_time, over_all / (1 - on_time))
          for on_time, over_all in ((0.185, 4.9), (0.06, 8.2), (0.04, 9.9), (0.07, 9.0))))


@dataclass(frozen=True)
class Plant:
    """One plant. Assumptions, not data."""
    tonnes_a_year: float = 8_000
    usd_per_tonne: float = 2_500
    lot_days: int = 30
    order_days: int = 45
    capital_rate: float = 0.08
    storage_usd_per_tonne: float = 126          # a year
    stop_usd_per_day: float = 60_000
    site_tonnes: float | None = None            # what the site may hold; None is no limit
    port_storage_usd_per_tonne: float = 40 * 365 / 22   # a year: $40 a day for a 22 tonne tank container

    def __post_init__(self):
        for name in ("tonnes_a_year", "usd_per_tonne", "capital_rate", "storage_usd_per_tonne", "stop_usd_per_day",
                     "port_storage_usd_per_tonne"):
            _money(name, getattr(self, name))
        if self.site_tonnes is not None:
            _money("site_tonnes", self.site_tonnes)
        if not self.tonnes_a_year or not self.usd_per_tonne:
            raise ValueError("tonnes_a_year and usd_per_tonne must be above zero")
        _whole("lot_days", self.lot_days, 1)
        _whole("order_days", self.order_days, 1)

    @property
    def yearly_spend_usd(self) -> float:
        return self.tonnes_a_year * self.usd_per_tonne

    @property
    def tonnes_a_day(self) -> float:
        return self.tonnes_a_year / 365

    @property
    def site_days(self) -> int:
        """Whole days of use the site can hold."""
        return NO_LIMIT if self.site_tonnes is None else int(self.site_tonnes / self.tonnes_a_day + 1e-9)

    @property
    def stock_day_usd(self) -> float:
        """What holding one more day of stock costs for a year: at the port, once the site is full."""
        storage = self.storage_usd_per_tonne if self.site_tonnes is None else self.port_storage_usd_per_tonne
        return self.tonnes_a_day * (self.usd_per_tonne * self.capital_rate + storage)

    def own_stock_usd(self, outcome: "Outcome") -> float:
        """A year of the plant's own stock: money tied up, plus storage at the site and at the port."""
        at_port = outcome.port_days if self.site_tonnes is not None else 0.0
        return self.tonnes_a_day * (outcome.own_stock_days * self.usd_per_tonne * self.capital_rate
                                    + (outcome.own_stock_days - at_port) * self.storage_usd_per_tonne
                                    + at_port * self.port_storage_usd_per_tonne)


@dataclass(frozen=True)
class Lot:
    """Identical stock kept at the port. `days` is its size in days of ONE plant's use."""
    days: int
    plants: int = 10
    refill: str = SOLD_BACK
    restock_days: int = 56
    margin_rate: float = 14_500 / 240_000       # the published bridge case
    transport_usd_per_tonne: float = 9_500 / 96
    fee_usd: float = 20_000
    inland_days: int = 0                        # of `days`, the part kept at an inland depot
    reach_days: int = 1                         # from the depot to a plant, once a strike shuts the port
    trip_usd_per_tonne: float = 50              # INVENTED: the second truck trip to refill the depot

    def __post_init__(self):
        _whole("lot size", self.days, 0)
        _whole("plants", self.plants, 1)
        _whole("restock_days", self.restock_days, 1)
        _whole("inland_days", self.inland_days, 0)
        _whole("reach_days", self.reach_days, 0)
        if self.inland_days > self.days:
            raise ValueError("the inland part cannot be larger than the lot")
        if self.refill not in REFILLS:
            raise ValueError(f"refill must be one of {', '.join(REFILLS)}")
        for name in ("margin_rate", "transport_usd_per_tonne", "fee_usd", "trip_usd_per_tonne"):
            _money(name, getattr(self, name))

    @property
    def days_per_plant(self) -> float:
        return self.days / self.plants

    def bridge_usd(self, plant: Plant, days: float) -> float:
        """What taking this many days of use from the lot costs on top of the goods."""
        return days * plant.tonnes_a_day * (plant.usd_per_tonne * self.margin_rate + self.transport_usd_per_tonne)


@dataclass(frozen=True)
class Outcome:
    """Averages per plant and year. `group_years` holds, for every simulated year, the days
    stopped across all the plants that share the lot; `plant_years` the days each stopped plant
    lost in it (only when `simulate` is asked for detail). `port_days` is the part of the plant's
    own stock beyond what its site can hold."""
    stop_days: float
    stops: float
    bridged_days: float
    bridges: float
    own_stock_days: float
    group_years: tuple
    port_days: float = 0.0
    plant_years: tuple = ()
    locked_stop_days: float = 0.0               # days stopped while a strike locked the lot in
    inland_bridged_days: float = 0.0            # of `bridged_days`, those taken from the inland depot


def strike_windows(world: World, days: int, rng: random.Random) -> tuple:
    """Strikes as (first day, first day after), starting before `days`, in order. None if the
    world has no strikes. Drawn from their own random numbers, so adding strikes never changes
    the ships: a world with and without them is compared on the same luck."""
    _whole("days", days, 0)
    out, t = [], 0.0
    while world.strikes_a_year and world.strike_days:
        t += rng.expovariate(world.strikes_a_year / 365)
        if t >= days:
            break
        out.append((int(t), int(t) + world.strike_days))
    return tuple(out)


def split_strikes(world: World, windows: tuple, rng: random.Random) -> tuple:
    """Split strikes into (those that lock the lot in, those that stop ships only), each in the
    order given. Every strike takes one number from `rng`, whatever the share, and locks the lot in
    if that number is below `world.strike_lock_share`. So on the same luck a larger share locks in
    every strike a smaller share did, and more: shares are compared on equal ships and strikes."""
    locked, ships_only = [], []
    for w in windows:
        (locked if rng.random() < world.strike_lock_share else ships_only).append(tuple(w))
    return tuple(locked), tuple(ships_only)


def draw_lots(world: World, lot_days: int, plants: int, days: int, rng: random.Random,
              locked: tuple = ()) -> list:
    """For each plant, its lots as (day due, day landed). Lots due up to `days` + 90. Nothing
    lands in a port closure or during a strike (`locked`: every strike, of either kind, from
    `strike_windows`; only those from `split_strikes` that lock the lot in go on to `play`)."""
    def size_of_delay():
        """Mean 1; scaled by the month's mean delay."""
        return rng.expovariate(1.0) if world.shape == 1 else rng.gammavariate(world.shape, 1 / world.shape)

    first_month = rng.randrange(len(world.months))
    weeks = [(rng.random(), size_of_delay()) for _ in range(days // 7 + 20)]
    offset = rng.randrange(world.shared_weeks) if world.shared_weeks > 1 else 0
    shut, t = [], 0.0
    while world.closures_a_year and world.closure_days:
        t += rng.expovariate(world.closures_a_year / 365)
        if t >= days:
            break
        shut.append(int(t))
    windows = sorted([(start, start + world.closure_days) for start in shut] + [tuple(w) for w in locked])
    out = []
    for _ in range(plants):
        lots, due = [], rng.randrange(lot_days)
        while due < days + 90:
            on_time, mean_late = world.months[(int(due / DAYS_PER_MONTH) + first_month) % len(world.months)]
            chance, size, shares = rng.random(), size_of_delay(), rng.random()
            if shares < world.shared_ship:
                chance, size = weeks[(due // 7 + offset) // world.shared_weeks]
            lands = due + (max(1, round(size * mean_late)) if chance >= on_time else 0)
            for start, end in windows:                          # in order of start, so back to back works
                if start <= lands < end:
                    lands = end
            lots.append((due, lands))
            due += lot_days
        out.append(lots)
    return out


def _held(empty: int, first: int, last: int) -> int:
    """Stock left at the end of each day from `first` to `last` - 1, added up, for a plant
    whose own stock runs out on day `empty` if nothing lands."""
    top, low = empty - first - 1, max(0, empty - last)
    return (top + low) * (top - low + 1) // 2 if last > first and top > 0 else 0


def reachable_days(locked: tuple, reach_days: int, days: int) -> frozenset:
    """The locked days on which the inland depot can already feed a plant. A strike is not known
    before it starts, so a tank from the depot reaches the plant `reach_days` after the port shuts;
    strikes that overlap or follow on with no open day between count as one shut port."""
    _whole("reach_days", reach_days, 0)
    out, start, end = set(), None, None
    for s, e in sorted(tuple(w) for w in locked if w[1] > w[0]) + [(10**12, 10**12)]:
        if start is not None and s <= end:
            end = max(end, e)
            continue
        if start is not None:
            out.update(range(max(0, start + reach_days), min(days, end)))
        start, end = s, e
    return frozenset(out)


def play(schedule: list, stock_days: int, lot_days: int, order_days: int, lot: int, refill: str,
         restock_days: int, days: int, warm: int, site_days: int = NO_LIMIT, locked: tuple = (),
         inland: int = 0, reach_days: int = 0) -> dict:
    """Run every plant in `schedule` day by day. Totals from day `warm` on, all plants together.
    On a day inside a `locked` window (a strike) the lot is still there but nobody can take from
    it; `locked_stop_days` counts the days stopped on such days.

    `inland` of the `lot` days sit at an inland depot that a strike cannot lock in. A plant draws
    from the port first and from the depot when the port part is empty, both at once on an open
    day (the early warning gives time for the longer trip). On a locked day only the depot serves,
    and only from `reach_days` after the port shut (`reachable_days`). A plant whose tanks land
    pays back the depot first, then the port, so the strike reserve fills first; by sea, a tank
    goes back to where it was taken from. `inland_bridged` counts draws from the depot: each one
    brings a second truck trip when it is replaced."""
    n = len(schedule)
    _whole("inland", inland, 0)
    if inland > lot:
        raise ValueError("the inland part cannot be larger than the lot")
    shut_days = {t for start, end in locked for t in range(max(0, start), min(days, end))}
    far_days = reachable_days(locked, reach_days, days) if inland else frozenset()
    target = stock_days + order_days + lot_days
    landing, ordering, size = defaultdict(list), defaultdict(list), {}
    under_way, owed, empty, since = [0] * n, [0] * n, [stock_days] * n, [warm] * n
    for p, lots in enumerate(schedule):
        for k, (due, lands) in enumerate(lots):
            if due < order_days:                                # at sea when the clock starts
                size[p, k] = lot_days
                under_way[p] += lot_days
            else:
                ordering[due - order_days].append((p, k))
            landing[lands].append((p, k))
    free, coming, look = lot - inland, defaultdict(int), 0
    free_in, coming_in, owed_in = inland, defaultdict(int), [0] * n
    bridged_on, stopped_on = [-9] * n, [-9] * n
    stop_days = stops = bridged = bridges = held = at_port = locked_stop_days = inland_bridged = 0
    years = [defaultdict(int) for _ in range(max(1, (days - warm) // 365))]     # days stopped, by plant
    for t in range(days):
        free += coming.pop(t, 0)
        if inland:
            free_in += coming_in.pop(t, 0)
        for p, k in landing.get(t, ()):
            q = size.pop((p, k))
            under_way[p] -= q
            back_in = min(owed_in[p], q)                        # the depot first; 0 unless sold back
            owed_in[p] -= back_in
            free_in += back_in
            back = min(owed[p], q - back_in)
            owed[p] -= back
            free += back
            back += back_in
            if t > since[p]:
                held += _held(empty[p], since[p], t)
                at_port += _held(empty[p] - site_days, since[p], t)
                since[p] = t
            empty[p] = max(empty[p], t) + q - back
        for p, k in ordering.get(t, ()):
            q = max(0, target - max(0, empty[p] - t) - under_way[p] + owed[p] + owed_in[p])
            size[p, k] = q
            under_way[p] += q
        if t < look:
            continue
        is_locked = t in shut_days
        for i in range(n):
            p = (i + t) % n
            if empty[p] > t:
                continue
            if free > 0 and not is_locked:
                free -= 1
                if refill == SOLD_BACK:
                    owed[p] += 1
                else:
                    coming[t + restock_days] += 1
                if t >= warm:
                    bridged += 1
                    bridges += bridged_on[p] != t - 1
                bridged_on[p] = t
            elif free_in > 0 and (not is_locked or t in far_days):
                free_in -= 1
                if refill == SOLD_BACK:
                    owed_in[p] += 1
                else:
                    coming_in[t + restock_days] += 1
                if t >= warm:
                    bridged += 1
                    inland_bridged += 1
                    bridges += bridged_on[p] != t - 1
                bridged_on[p] = t
            else:
                if t >= warm:
                    stop_days += 1
                    locked_stop_days += is_locked
                    stops += stopped_on[p] != t - 1
                    years[min((t - warm) // 365, len(years) - 1)][p] += 1
                stopped_on[p] = t
        look = max(t + 1, min(empty))                           # nobody runs out before this day
    for p in range(n):
        held += _held(empty[p], since[p], days)
        at_port += _held(empty[p] - site_days, since[p], days)
    return dict(stop_days=stop_days, stops=stops, bridged=bridged, bridges=bridges, held=held,
                at_port=at_port, locked_stop_days=locked_stop_days, years=[tuple(sorted(y.values())) for y in years],
                free=free, owed=sum(owed), coming=sum(coming.values()), inland_bridged=inland_bridged,
                free_inland=free_in, owed_inland=sum(owed_in), coming_inland=sum(coming_in.values()))


@lru_cache(maxsize=12)
def _ships(world: World, lot_days: int, plants: int, days: int, groups: int, seed: int) -> tuple:
    """One set of ships, and the strikes that lock the lot in, for each group. Kept, because every
    setup is tried on the same ships. Every strike stops landings; only the share that lock the lot
    in (`split_strikes`, its own random numbers) keep plants from drawing."""
    out = []
    for g in range(groups):
        strikes = strike_windows(world, days, random.Random(f"strikes {seed} {g}"))
        locked, _ = split_strikes(world, strikes, random.Random(f"strike kinds {seed} {g}"))
        out.append((draw_lots(world, lot_days, plants, days, random.Random(seed * 100_003 + g), strikes), locked))
    return tuple(out)


@lru_cache(maxsize=4096)
def simulate(world: World, stock_days: int, lot_days: int = 30, order_days: int = 45,
             lot: int = 0, plants: int = 1, refill: str = SOLD_BACK, restock_days: int = 56,
             years: int = 6, groups: int = 60, seed: int = SEED, warm: int = 200,
             site_days: int = NO_LIMIT, detail: bool = False, inland: int = 0, reach_days: int = 0) -> Outcome:
    """Average year of one plant over `groups` groups of `plants` plants. The same seed gives the
    same ships whatever the stock or the lot, so setups are compared on equal luck. `inland` of
    the `lot` days sit at a depot a strike cannot lock in (see `play`)."""
    for name, value, least in (("stock_days", stock_days, 0), ("lot_days", lot_days, 1),
                               ("order_days", order_days, 1), ("lot", lot, 0), ("plants", plants, 1),
                               ("restock_days", restock_days, 1), ("years", years, 1),
                               ("groups", groups, 1), ("warm", warm, 0), ("site_days", site_days, 0),
                               ("inland", inland, 0), ("reach_days", reach_days, 0)):
        _whole(name, value, least)
    if inland > lot:
        raise ValueError("the inland part cannot be larger than the lot")
    if refill not in REFILLS:
        raise ValueError(f"refill must be one of {', '.join(REFILLS)}")
    days = warm + 365 * years
    total, group_years, plant_years = defaultdict(int), [], []
    for schedule, locked in _ships(world, lot_days, plants, days, groups, seed):
        r = play(schedule, stock_days, lot_days, order_days, lot, refill, restock_days, days, warm, site_days,
                 locked, inland, reach_days)
        group_years += [sum(y) for y in r["years"]]
        plant_years += r["years"] if detail else []
        for key in ("stop_days", "stops", "bridged", "bridges", "held", "at_port", "locked_stop_days",
                    "inland_bridged"):
            total[key] += r[key]
    per = groups * plants * years
    return Outcome(total["stop_days"] / per, total["stops"] / per, total["bridged"] / per,
                   total["bridges"] / per, total["held"] / per / 365, tuple(group_years),
                   total["at_port"] / per / 365, tuple(plant_years), total["locked_stop_days"] / per,
                   total["inland_bridged"] / per)


@dataclass(frozen=True)
class Cover:
    """Proposed only: an agreed sum for each day a line stops because the lot is empty, for up to
    `plant_days` a plant and `group_limit_usd` for the whole group in one year."""
    usd_per_day: float = 60_000
    group_limit_usd: float | None = None
    plant_days: int | None = None
    loss_ratio: float = LLOYDS_LOSS_RATIO_2025

    def __post_init__(self):
        _money("usd_per_day", self.usd_per_day)
        if self.group_limit_usd is not None:
            _money("group_limit_usd", self.group_limit_usd)
        if self.plant_days is not None:
            _whole("plant_days", self.plant_days, 0)
        if not 0 < self.loss_ratio <= 1:
            raise ValueError("the loss ratio must be above 0 and at most 1")

    def claims(self, plant: Plant, outcome: Outcome) -> list:
        """What the cover pays the whole group in each simulated year, smallest first."""
        rate = min(self.usd_per_day, plant.stop_usd_per_day)
        cap = float("inf") if self.group_limit_usd is None else self.group_limit_usd
        if self.plant_days is None:
            return sorted(min(d * rate, cap) for d in outcome.group_years)
        if outcome.stop_days and not outcome.plant_years:
            raise ValueError("a limit per plant needs simulate(detail=True)")
        return sorted(min(sum(min(d, self.plant_days) for d in y) * rate, cap) for y in outcome.plant_years)


@dataclass(frozen=True)
class Bill:
    """What protection costs one plant in an average year."""
    own_stock: float
    stops: float
    lot: float = 0.0
    bridges: float = 0.0
    fee: float = 0.0
    premium: float = 0.0
    claims: float = 0.0                        # paid back by the cover
    trips: float = 0.0                         # second truck trips to refill an inland depot

    @property
    def total(self) -> float:
        return (self.own_stock + self.stops + self.lot + self.bridges + self.fee + self.premium - self.claims
                + self.trips)


def bill(plant: Plant, outcome: Outcome, lot: Lot | None = None, cover: Cover | None = None) -> Bill:
    own = plant.own_stock_usd(outcome)
    stops = outcome.stop_days * plant.stop_usd_per_day
    if lot is None:
        if cover is not None:
            raise ValueError("the cover needs a lot: it pays when the lot is empty")
        return Bill(own, stops)
    claims = premium = 0.0
    if cover is not None:
        paid = cover.claims(plant, outcome)
        claims = sum(paid) / len(paid) / lot.plants
        premium = claims / cover.loss_ratio
    trips = outcome.inland_bridged_days * plant.tonnes_a_day * lot.trip_usd_per_tonne
    return Bill(own, stops, lot.days_per_plant * plant.stock_day_usd,
                lot.bridge_usd(plant, outcome.bridged_days), lot.fee_usd, premium, claims, trips)


@dataclass(frozen=True)
class Setup:
    stock_days: int
    lot: Lot | None
    outcome: Outcome
    bill: Bill


STOCKS = tuple(range(3, 61, 3))
LOT_SIZES = {1: (3, 6, 10, 15), 3: (6, 12, 20, 30), 5: (10, 20, 30, 45), 10: (20, 40, 70, 110)}


def _run(plant: Plant, world: World, stock: int, lot: Lot | None, plant_years: int, seed: int,
         years: int = 6) -> Outcome:
    """Every setup rests on the same number of plant years, whatever the size of the group."""
    n = lot.plants if lot else 1
    return simulate(world, stock, plant.lot_days, plant.order_days, lot.days if lot else 0, n,
                    lot.refill if lot else SOLD_BACK, lot.restock_days if lot else 56,
                    years, max(1, round(plant_years / n / years)), seed, site_days=plant.site_days,
                    inland=lot.inland_days if lot else 0, reach_days=lot.reach_days if lot and lot.inland_days else 0)


def _cheapest(plant, world, tries, cover, plant_years) -> Setup:
    """Chosen on one set of ships, then priced on a fresh set four times the size."""
    tries = list(tries)
    if not tries:
        raise ValueError("nothing to try")
    stock, lot = min(tries, key=lambda x: bill(plant, _run(plant, world, *x, plant_years, SEED), x[1], cover).total)
    o = _run(plant, world, stock, lot, 4 * plant_years, SEED + 1)
    return Setup(stock, lot, o, bill(plant, o, lot, cover))


def best_alone(plant: Plant, world: World, plant_years: int = 3000, stocks=STOCKS) -> Setup:
    """The plant's own cheapest stock level. This is what we have to beat."""
    return _cheapest(plant, world, ((s, None) for s in stocks), None, plant_years)


def best_with_lot(plant: Plant, world: World, plants: int, refill: str = SOLD_BACK,
                  cover: Cover | None = None, plant_years: int = 3000, stocks=STOCKS,
                  sizes=None, **terms) -> Setup:
    """The cheapest mix of own stock and lot. `terms` are `Lot` fields (fee_usd, margin_rate ...)."""
    sizes = sizes or LOT_SIZES.get(plants) or tuple(plants * k for k in (2, 4, 7, 11))
    lots = [Lot(size, plants, refill, **terms) for size in sizes]
    return _cheapest(plant, world, ((s, lot) for s in stocks for lot in lots), cover, plant_years)


def percentile(sorted_values, share: float) -> float:
    """The value that at least `share` of the years stay at or below."""
    if not sorted_values:
        raise ValueError("needs at least one value")
    _share("share", share)
    return sorted_values[max(0, math.ceil(len(sorted_values) * share - 1e-9) - 1)]


def _k(usd: float) -> str:
    return f"${usd / 1000:,.0f}k"


def report(plant: Plant, world: World, groups=(1, 3, 5, 10), stop_costs=(30_000, 60_000, 180_000),
           plant_years: int = 3000, cover: Cover = Cover(), stocks=STOCKS, **terms) -> str:
    lines = [f"{world.name}. One lot every {plant.lot_days} days, ${plant.yearly_spend_usd / 1e6:.0f}M a year. "
             f"One more day of stock costs ${plant.stock_day_usd:,.0f} a year."]
    for usd in stop_costs:
        p = replace(plant, stop_usd_per_day=usd)
        base = best_alone(p, world, plant_years, stocks)
        lines += ["", f"  A stopped day costs {_k(usd)}. Own stock only: {base.stock_days} days left when the next "
                      f"lot is due, {base.outcome.stops:.2f} stops and {_k(base.bill.total)} a year."]
        for refill in REFILLS:
            for n in groups:
                s = best_with_lot(p, world, n, refill, cover, plant_years, stocks, **terms)
                gain = base.bill.total - s.bill.total
                paid = cover.claims(p, s.outcome)
                lines.append(
                    f"    lot for {n:>2}, {refill:9}: {'saves' if gain >= 0 else 'COSTS'} {_k(abs(gain)):>4}"
                    f"{'     ' if gain >= 0 else ' more'} a plant | own stock {s.stock_days:>2} days, lot "
                    f"{s.lot.days_per_plant:.0f} days a plant, {s.outcome.bridges:.1f} bridges, "
                    f"{s.outcome.stops:.2f} stops | cover: premium {_k(s.bill.premium)} a plant, pays in "
                    f"{sum(x > 0 for x in paid) / len(paid):.0%} of years, {_k(percentile(paid, 0.99))} for the "
                    f"group in a 1 in 100 year")
    return "\n".join(lines)


@dataclass(frozen=True)
class StrikeRow:
    """One strike setting, one plant's average year, with the setups fixed in advance."""
    strikes_a_year: float
    strike_days: int
    alone: Outcome
    share: Outcome
    alone_bill: Bill
    share_bill: Bill
    claims: tuple                               # the group's claims in each simulated year, smallest first
    calm_claims: tuple                          # the same ships with no strike

    @property
    def saving(self) -> float:
        return self.alone_bill.total - self.share_bill.total

    @property
    def locked_share(self) -> float:
        """Of the days a sharing plant stops, the part that falls while a strike locks the lot in."""
        return self.share.locked_stop_days / self.share.stop_days if self.share.stop_days else 0.0

    @property
    def strike_claims_share(self) -> float:
        """Of the cover's expected claims, the part the strikes add (same ships, no strike, for the rest)."""
        now, calm = sum(self.claims), sum(self.calm_claims)
        return max(0.0, now - calm) / now if now else 0.0


STRIKE_GRID = ((0.0, 7), (0.2, 7), (0.2, 14), (1.0, 3), (1.0, 7), (2.0, 7))


def strike_study(plant: Plant, world: World, alone_days: int, share_days: int, lot: Lot,
                 cover: Cover = Cover(), grid=STRIKE_GRID, plant_years: int = 3000,
                 seed: int = SEED) -> list:
    """What a strike that locks the port stock in does to a plant alone and to a group that shares
    the lot. The setups (own stock alone, own stock and lot when sharing) are fixed before any
    strike, as a plant would choose them; every row runs on the same ships. A strike also stops
    landings, like a closure; the difference is that nobody can draw on the lot while it lasts."""
    _whole("alone_days", alone_days, 0)
    _whole("share_days", share_days, 0)
    _whole("plant_years", plant_years, 1)
    grid = tuple(grid)
    if not grid:
        raise ValueError("nothing to try")
    n, years = lot.plants, 6

    def run(w, days, with_lot):
        k = n if with_lot else 1
        return simulate(w, days, plant.lot_days, plant.order_days, lot.days if with_lot else 0, k, lot.refill,
                        lot.restock_days, years, max(1, round(plant_years / k / years)), seed,
                        site_days=plant.site_days, detail=cover.plant_days is not None)

    calm_world = replace(world, strikes_a_year=0.0)
    calm_claims = tuple(cover.claims(plant, run(calm_world, share_days, True)))
    rows = []
    for rate, days in grid:
        w = replace(world, strikes_a_year=rate, strike_days=days)
        alone, share = run(w, alone_days, False), run(w, share_days, True)
        rows.append(StrikeRow(rate, days, alone, share, bill(plant, alone), bill(plant, share, lot, cover),
                              tuple(cover.claims(plant, share)), calm_claims))
    return rows


def strike_report(rows: list, plant: Plant, lot: Lot, alone_days: int, share_days: int) -> str:
    lines = [f"Alone: {alone_days} days left when a ship is due. Sharing: {share_days} days, plus a lot of "
             f"{lot.days} days of one plant's use for {lot.plants} plants ({lot.refill}). "
             f"A stopped day costs {_k(plant.stop_usd_per_day)}.",
             "  strikes      | stopped days a plant | sharing saves | stopped days     | claims the "
             "| group claims",
             "  a year, days | alone    sharing     | a plant       | in a strike      | strikes add "
             "| 1 in 100 year"]
    for r in rows:
        lines.append(
            f"  {r.strikes_a_year:>4.1f} x {r.strike_days:>2}d  | {r.alone.stop_days:>6.2f}  {r.share.stop_days:>6.2f}"
            f"      | {'' if r.saving >= 0 else '-'}{_k(abs(r.saving)):>6}       | {r.locked_share:>6.0%} of them"
            f"   | {r.strike_claims_share:>6.0%}      | {_k(percentile(r.claims, 0.99))}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Is a lot at the port cheaper than more stock? Simulated.")
    ap.add_argument("--lot-days", type=int, default=30)
    ap.add_argument("--stop-usd", type=float, action="append")
    ap.add_argument("--usd-per-tonne", type=float, default=2_500)
    ap.add_argument("--margin", type=float, help="percent of the goods' price per bridge")
    ap.add_argument("--most-stock", type=int, default=60, help="the most days of stock the plant can hold")
    ap.add_argument("--site-tonnes", type=float, help="what the site may hold; the rest waits at the port")
    ap.add_argument("--shape", type=float, default=1, help="of the delay tail: below 1 is fatter")
    ap.add_argument("--fee", type=float, default=20_000)
    ap.add_argument("--capital", type=float, default=8)
    ap.add_argument("--storage", type=float, default=126, help="dollars a tonne a year")
    ap.add_argument("--shared-ship", type=float, default=0, help="percent of lots on a shared ship")
    ap.add_argument("--closures", type=float, default=0, help="port closures of 14 days a year")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--strikes", action="store_true",
                    help="what a strike that locks the lot in does, setups fixed in advance (see strike_study)")
    ap.add_argument("--alone-days", type=int, default=20, help="with --strikes: own stock when a ship is due, alone")
    ap.add_argument("--share-days", type=int, default=12, help="with --strikes: own stock when sharing")
    ap.add_argument("--lot", type=int, default=40, help="with --strikes: lot size in days of one plant's use")
    ap.add_argument("--plants", type=int, default=10, help="with --strikes: plants sharing the lot")
    ap.add_argument("--lock-share", type=float, default=100,
                    help="with --strikes: percent of strikes that lock the lot in; the rest stop ships only")
    a = ap.parse_args(argv)
    try:
        plant = Plant(usd_per_tonne=a.usd_per_tonne, lot_days=a.lot_days, capital_rate=a.capital / 100,
                      storage_usd_per_tonne=a.storage, site_tonnes=a.site_tonnes)
        terms = {"fee_usd": a.fee} | ({} if a.margin is None else {"margin_rate": a.margin / 100})
        stocks = STOCKS if a.most_stock >= 60 else tuple(sorted({*range(0, a.most_stock + 1, 3), a.most_stock}))
        stress = dict(shared_ship=a.shared_ship / 100, closures_a_year=a.closures, shape=a.shape,
                      strike_lock_share=a.lock_share / 100)
        worlds = (global_world(**stress), replace(FAR_EAST_TO_EUROPE, **stress))
        print("SIMULATED on public averages and invented costs. Not a result, not a quote. The cover is only proposed.")
        if a.strikes:
            lot = Lot(a.lot, a.plants, SOLD_BACK, **terms)
            cover = Cover(usd_per_day=60_000, plant_days=10, group_limit_usd=2_000_000)
            for world in worlds:
                for usd in a.stop_usd or (30_000, 60_000):
                    p = replace(plant, stop_usd_per_day=usd)
                    rows = strike_study(p, world, a.alone_days, a.share_days, lot, cover,
                                        plant_years=600 if a.quick else 3000)
                    print()
                    print(world.name)
                    print(strike_report(rows, p, lot, a.alone_days, a.share_days), flush=True)
            return 0
        for world in worlds:
            print()
            print(report(plant, world, stop_costs=tuple(a.stop_usd or (30_000, 60_000, 180_000)),
                         plant_years=600 if a.quick else 3000, stocks=stocks, **terms), flush=True)
    except ValueError as e:
        ap.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
