"""Ten foam plants share one stock at the port: the yearly case behind the pitch.

SIMULATED ON PUBLIC AVERAGES, WITH OUR OWN COST ASSUMPTIONS. NOT A RESULT AND NOT A QUOTE.
No insurer, distributor, terminal or plant has agreed to any of it.

The problem. Foam plants run on TDI, a liquid the law treats as dangerous. In the EU a site that
holds 10 tonnes of it falls under the Seveso rules, and at 100 tonnes the stricter upper tier
starts (Directive 2012/18/EU, Annex I, part 2, row 26,
https://legislation.gov.uk/eudr/2012/18/annex/I/part/2). Two plants whose permits we read hold 92
and 79 tonnes, a third says "under 100". More stock has to wait in tank containers at the port,
at a daily price. An adviser's paper on the site of the foam makers' association says 4 to 6
weeks of cover used to be enough and at least 6 to 8 are needed since ships go round the Cape
(https://europur.org/wp-content/uploads/2026/05/EP_Middle_East_Updated_1st-May-2026.pdf).

Three ways to run one plant for a year, all with one ship a month from the Far East:

- `STAY`: five weeks of its own stock, the middle of the old 4 to 6;
- `ALONE`: seven weeks of its own stock, the middle of the new 6 to 8, waiting at the port;
- `SHARE`: five weeks of its own, plus one port stock of 20 tank containers shared by ten plants.
  A plant whose own stock runs out buys from it day by day, and sells the same amount back when
  its late tanks land. A proposed cover pays an agreed sum for each day a line stops because the
  port stock is empty.

"Weeks of stock" is the average a plant holds when its ships are on time: the days left when a
ship is due, plus half the month that ship brings.

THE HARSH ASSUMPTION. Plants that buy one product on one lane may share a ship. Here every lot
due in the same week shares one ship's delay, for all ten plants. A rule that no two plants of a
group load on one ship would do better; `sensitivity()` shows by how much.

The engine is `ownstock.py` (public delay figures, sources and checks there). Costs come from
`economics.DrawCase`, plus: money at 8% a year; $40 a day for a tank container kept at the port,
hire included; stead.ai's flat $20,000 a plant a year. Rotterdam's published tariff for a 20-foot
box of dangerous goods is EUR 40 a day from day 2 and EUR 70 from day 13, before hire (WEC Lines,
valid from 1 July 2025, https://weclines.com/wp-content/uploads/sheets/Rotterdam%20DnD.pdf), so
$40 is on the low side. A higher price makes sharing look better, and a lower one worse: at $20 a
day the saving is almost gone, and what is left is fewer stops.

The case rests on the storage limit. A plant that could keep it all on its own site would hold six
weeks when a ship is due, pay about $75,000 to $80,000 a year and not need us
(`if_the_site_could_hold_it_all`, before what it takes to get there).

Two free fixes beat it too. A plant that can spread its month's tanks over weekly ships does better
alone, at about $77,000 to $88,000 a year ("a ship every week" in `sensitivity`). And one that can
nearly always find approved TDI by road in time needs no port stock (`rush_buying_must_work`).

What it leaves out: whether ten plants would accept one producer's TDI, whether a terminal and a
distributor would run the stock, TDI that ages, false alarms, what a syndicate charges as a
minimum, and any stop caused by something else than a late ship.

STRIKES (`strike_prices`, asked by Udi via the CEO agent, 2026-12-24: strikes are in the proposed
cover). The published premium leaves strikes out. Here the published setups stay fixed (five weeks and
the shared port stock, seven weeks alone) and strikes are added on the same ships. Every strike stops
landings. Some also lock the port stock in, so nobody can draw on it (`strike_lock_share`); the rest
stop ships while tanks still leave by road. How often strikes come, how long they last and which kind
they are is not known: the grid is invented, and the premium is priced at Lloyd's 2025 claims to
premium of 52%, the same as the published one.

Run: (cd poc && python3 -m steadpoc.sharedstock)                 the published case, about 15 seconds
     (cd poc && python3 -m steadpoc.sharedstock --sensitivity)   what changes it, a few minutes
     (cd poc && python3 -m steadpoc.sharedstock --strikes)       the premium with strikes in, about two minutes
"""
import argparse
from dataclasses import dataclass, replace

from .economics import DrawCase
from .ownstock import (BY_SEA, FAR_EAST_TO_EUROPE, SOLD_BACK, Bill, Cover, Lot, Outcome, Plant, World, bill,
                       global_world, percentile, simulate)

# Published on 15 December 2026, after the case was built: Far East to Europe 4% on time in November, average
# delay down "from 9.0 to 7.5 days" (Xeneta, via FreightWaves,
# https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022).
NOVEMBER = (0.04, 7.5 / 0.96)

CASE = DrawCase()
FEE_USD = 20_000                              # stead.ai, flat, a plant a year
TANK_DAY_USD = 40                             # a tank container kept at the port, hire included
FIVE_WEEKS, SEVEN_WEEKS = 5, 7
PLANTS, TANKS_EACH = 10, 2
RUSH_PRICES = (500, 1_230)                    # our assumption; the rise of summer 2025, EUR 1,150 at 1.0690
FOAM_PLANTS = 109                             # EEA, Switzerland and UK (EUROPUR industry data)
SEED = 20261224

HARSH = replace(FAR_EAST_TO_EUROPE, shared_ship=1.0)
WITH_NOVEMBER = replace(HARSH, name="Far East to Europe, five 2026 months", months=HARSH.months + (NOVEMBER,))
# The four months are rough ones, the only months of 2026 for which Xeneta gives both figures on this
# route. April to June ran 39% on time (https://xeneta.com/blog/xeneta-schedule-reliability-scorecard-q2-2026),
# with no average delay published for the route; the world's 3.4 days of May and 3.6 of June stand in for it.
WITH_THE_BETTER_SPRING = replace(HARSH, name="Far East to Europe, 2026 with its better spring",
                                 months=HARSH.months + ((0.39, 3.5 / 0.61),) * 3)
PLANT = Plant(tonnes_a_year=CASE.tdi_tonnes_a_year, usd_per_tonne=CASE.usd_per_tonne, lot_days=30, order_days=45,
              capital_rate=0.08, storage_usd_per_tonne=0, site_tonnes=CASE.site_tonnes,
              port_storage_usd_per_tonne=TANK_DAY_USD * 365 / CASE.tank_tonnes)
COVER = Cover(usd_per_day=60_000, plant_days=10, group_limit_usd=2_000_000)


def days_left(weeks: float, lot_days: int = 30) -> int:
    """Stock left when a ship is due, for a plant that holds this many weeks on average."""
    if weeks <= 0:
        raise ValueError("weeks of stock must be above zero")
    return max(0, round(weeks * 7 - lot_days / 2))


def port_stock(plants: int = PLANTS, tanks_each: float = TANKS_EACH, refill: str = SOLD_BACK,
               plant: Plant = PLANT, fee_usd: float = FEE_USD) -> Lot:
    """The shared stock, in days of one plant's use."""
    if tanks_each < 0:
        raise ValueError("tanks cannot be negative")
    return Lot(int(plants * tanks_each * CASE.tank_tonnes / plant.tonnes_a_day), plants, refill,
               margin_rate=CASE.margin_rate, transport_usd_per_tonne=CASE.handling_usd_per_tonne, fee_usd=fee_usd)


@dataclass(frozen=True)
class Year:
    """An average year of one plant, run one way."""
    name: str
    outcome: Outcome
    lot: Lot | None
    plant: Plant
    cover: Cover | None

    def at(self, stop_usd: float) -> Plant:
        return replace(self.plant, stop_usd_per_day=stop_usd)

    def bill(self, stop_usd: float) -> Bill:
        return bill(self.at(stop_usd), self.outcome, self.lot, self.cover)

    @property
    def one_stop_in_years(self) -> float:
        return float("inf") if not self.outcome.stops else 1 / self.outcome.stops

    @property
    def tanks_at_port(self) -> float:
        """The plant's own tank containers waiting there, on average."""
        return self.outcome.port_days * self.plant.tonnes_a_day / CASE.tank_tonnes

    def claims(self, stop_usd: float) -> list:
        """What the cover pays the whole group in each simulated year, smallest first."""
        return self.cover.claims(self.at(stop_usd), self.outcome)


STAY, ALONE, SHARE = "stay at five weeks", "seven weeks alone", "five weeks and a shared port stock"


def three_ways(world: World = HARSH, plant: Plant = PLANT, lot: Lot | None = None, cover: Cover = COVER,
               groups: int = 500, seed: int = SEED) -> dict:
    """The same ships for all three."""
    lot = port_stock(plant=plant) if lot is None else lot
    out = {}
    for name, weeks, stock in ((STAY, FIVE_WEEKS, None), (ALONE, SEVEN_WEEKS, None), (SHARE, FIVE_WEEKS, lot)):
        o = simulate(world, days_left(weeks, plant.lot_days), plant.lot_days, plant.order_days,
                     stock.days if stock else 0, lot.plants, stock.refill if stock else SOLD_BACK,
                     lot.restock_days, 6, groups, seed, site_days=plant.site_days, detail=stock is not None)
        out[name] = Year(name, o, stock, plant, cover if stock else None)
    return out


def _k(usd: float) -> str:
    return f"${usd / 1000:,.0f}k"


def report(ways: dict, stop_costs=(CASE.downtime_low_usd, CASE.downtime_high_usd)) -> str:
    share = ways[SHARE]
    lines = [f"A plant uses {PLANT.tonnes_a_day:.1f} tonnes of TDI a day; its site holds {CASE.site_tonnes:.0f} tonnes, "
             f"{CASE.site_days:.1f} days.",
             f"Port stock: {share.lot.days * PLANT.tonnes_a_day / CASE.tank_tonnes:.0f} tank containers for "
             f"{share.lot.plants} plants.", ""]
    for name, y in ways.items():
        costs = " to ".join(_k(y.bill(d).total) for d in stop_costs)
        lines.append(f"  {name:35} {y.outcome.stops:.3f} stops a year (one in {y.one_stop_in_years:.0f} years), "
                     f"{y.tanks_at_port:.1f} own tanks at the port, {costs} a year")
    b = [share.bill(d) for d in stop_costs]
    lines += ["", "  Sharing, a plant a year: "
              + f"own stock {_k(b[0].own_stock)}, share of the port stock {_k(b[0].lot)}, "
              + f"{share.outcome.bridges:.1f} draws {_k(b[0].bridges)}, stead.ai {_k(b[0].fee)}, premium "
              + " to ".join(_k(x.premium) for x in b)]
    for d in stop_costs:
        paid = share.claims(d)
        mean = sum(paid) / len(paid)
        lines.append(f"  Proposed cover at {_k(d)} a day, {share.lot.plants} plants: pays in "
                     f"{sum(x > 0 for x in paid) / len(paid):.0%} of years, {_k(mean)} on average, premium "
                     f"{_k(mean / share.cover.loss_ratio)}, 1 in 100 year {_k(percentile(paid, 0.99))}, "
                     f"limit {_k(share.cover.group_limit_usd)}")
    return "\n".join(lines)


def best(world: World, plant: Plant, lot: Lot | None, stop_usd: float, plants: int = PLANTS, cover: Cover = COVER,
         stocks=tuple(range(3, 49, 3)), groups: int = 500) -> Year:
    """The cheapest own stock with this port stock (or none), chosen on one set of ships and
    priced on another, larger one."""
    def run(stock, n, seed):
        o = simulate(world, stock, plant.lot_days, plant.order_days, lot.days if lot else 0, plants,
                     lot.refill if lot else SOLD_BACK, lot.restock_days if lot else 56, 6, n, seed,
                     site_days=plant.site_days, detail=lot is not None)
        return Year(f"{stock} days", o, lot, plant, cover if lot else None)
    pick = min(stocks, key=lambda x: run(x, max(1, groups // 5), SEED + 1).bill(stop_usd).total)
    return run(pick, groups, SEED + 2)


def sensitivity(stop_costs=(CASE.downtime_low_usd, CASE.downtime_high_usd), groups: int = 1000) -> list:
    """What moves the answer. Each change lets the plant pick its best own stock twice, alone and
    with the shared port stock: (what changed, [(stop cost, alone, sharing), ...])."""
    apart = FAR_EAST_TO_EUROPE
    cases = (("the published costs and ships", HARSH, {}, 10, 2, SOLD_BACK),
             ("no two plants of a group on one ship", apart, {}, 10, 2, SOLD_BACK),
             ("five plants, no two on one ship", apart, {}, 5, 2, SOLD_BACK),
             ("five plants, ships shared", HARSH, {}, 5, 2, SOLD_BACK),
             ("three tanks a plant, not two", HARSH, {}, 10, 3, SOLD_BACK),
             ("restocked by sea, nothing sold back", HARSH, {}, 10, 2, BY_SEA),
             ("two weeks of ships late as one", replace(HARSH, shared_weeks=2), {}, 10, 2, SOLD_BACK),
             ("a month of ships late as one", replace(HARSH, shared_weeks=4), {}, 10, 2, SOLD_BACK),
             ("port shut two weeks, once in five years", replace(HARSH, closures_a_year=0.2), {}, 10, 2, SOLD_BACK),
             ("fatter delay tail (shape 0.5)", replace(HARSH, shape=0.5), {}, 10, 2, SOLD_BACK),
             ("thinner delay tail (shape 2)", replace(HARSH, shape=2), {}, 10, 2, SOLD_BACK),
             ("the better spring of 2026 added", WITH_THE_BETTER_SPRING, {}, 10, 2, SOLD_BACK),
             ("November 2026 added", WITH_NOVEMBER, {}, 10, 2, SOLD_BACK),
             ("the lane runs like the world average", global_world(shared_ship=1.0), {}, 10, 2, SOLD_BACK),
             ("a tank at the port at $20 a day", HARSH,
              dict(port_storage_usd_per_tonne=20 * 365 / CASE.tank_tonnes), 10, 2, SOLD_BACK),
             ("a tank at the port at $70 a day", HARSH,
              dict(port_storage_usd_per_tonne=70 * 365 / CASE.tank_tonnes), 10, 2, SOLD_BACK),
             ("a ship every two weeks", HARSH, dict(lot_days=15), 10, 2, SOLD_BACK),
             ("a ship every week", HARSH, dict(lot_days=7), 10, 1, SOLD_BACK))
    out = []
    for name, world, change, plants, each, refill in cases:
        plant = replace(PLANT, **change)
        lot = port_stock(plants, each, refill, plant)
        n = max(5, groups // plants)
        out.append((name, [(d, best(world, plant, None, d, plants, groups=n), best(world, plant, lot, d, plants, groups=n))
                           for d in stop_costs]))
    return out


def if_the_site_could_hold_it_all(stop_costs=(CASE.downtime_low_usd, CASE.downtime_high_usd), groups: int = 100) -> list:
    """The case against us: the same plant with no storage limit and no storage cost picks its best
    own stock and needs nobody. What a plant would have to spend to get there is not in here."""
    free = replace(PLANT, site_tonnes=None)
    return [(d, best(HARSH, free, None, d, groups=groups)) for d in stop_costs]


def one_common_stock(stop_usd: float, world: World = HARSH, plants: int = PLANTS, stocks=tuple(range(9, 46, 3)),
                     groups: int = 400) -> Year:
    """A FIRST LOOK AT ANOTHER DESIGN, not built and not in the deck: every tank of every plant lands in one
    common stock, and each plant draws what it uses. The group then gets a ship every `lot_days / plants`
    days, so it behaves like one plant with ten times the use. Days of stock are days of use of all plants
    together; when the stock is empty they all stop at once. `bill()` is for one plant, without our fee
    or a premium."""
    gap = max(1, PLANT.lot_days // plants)

    def run(stock, n, seed):
        o = simulate(world, stock, gap, PLANT.order_days, 0, 1, SOLD_BACK, 56, 6, n, seed, site_days=PLANT.site_days)
        return Year(f"{stock} days", o, None, PLANT, None)
    pick = min(stocks, key=lambda x: run(x, max(1, groups // 4), SEED + 1).bill(stop_usd).total)
    return run(pick, groups, SEED + 2)


def rush_buying_must_work(ways: dict, stop_usd: float, usd_above_price: float) -> float:
    """The other case against us: stay at five weeks and buy approved TDI by road each time a ship is too
    late. How often that must work, as a share, to cost no more than sharing. Above 1 it never does."""
    if not 0 <= usd_above_price < float("inf"):
        raise ValueError("usd_above_price must be a number, 0 or more")
    stay = ways[STAY]
    days = stay.outcome.stop_days                               # what the plant is short of in a year
    filled = days * PLANT.tonnes_a_day * (usd_above_price + CASE.handling_usd_per_tonne)
    lost = stay.bill(stop_usd).stops
    if filled >= lost:
        return float("inf")
    return (stay.bill(stop_usd).own_stock + lost - ways[SHARE].bill(stop_usd).total) / (lost - filled)


def first_market_premium(ways: dict, stop_usd: float, plants: int = FOAM_PLANTS) -> float:
    """A ceiling: every foam plant in a group, at the published premium."""
    share = ways[SHARE]
    return share.bill(stop_usd).premium * plants


# INVENTED: strikes a year and days each. No source gives how often a strike would stop this port. The one
# we read, Antwerp's pilots' action of October 2025, ran about ten days (see ownstock.py).
STRIKE_PRICE_GRID = ((0.1, 7), (0.2, 7), (0.2, 10), (0.2, 14), (0.5, 7), (1.0, 7))
LOCK_SHARES = (0.0, 0.25, 0.5, 0.75, 1.0)    # of the strikes, the share that lock the port stock in


def at_limit(year: Year, stop_usd: float) -> float:
    """The share of years in which the group's claims reach the cover's group limit (0 with no limit)."""
    cap = year.cover.group_limit_usd
    if cap is None:
        return 0.0
    paid = year.claims(stop_usd)
    return sum(x >= cap for x in paid) / len(paid)


@dataclass(frozen=True)
class StrikePrice:
    """The published setups, with one strike setting added. `calm` is the same ships with no strike."""
    strikes_a_year: float
    strike_days: int
    lock_share: float
    alone: Year
    share: Year
    calm: Year

    def premium(self, stop_usd: float) -> float:
        """A plant a year, at the cover's claims to premium."""
        return self.share.bill(stop_usd).premium

    def saving(self, stop_usd: float) -> float:
        """What sharing saves a plant a year against seven weeks alone. Negative: sharing costs more."""
        return self.alone.bill(stop_usd).total - self.share.bill(stop_usd).total

    def one_in_100(self, stop_usd: float) -> float:
        """What the cover pays the whole group in a 1 in 100 year."""
        return percentile(self.share.claims(stop_usd), 0.99)

    def pays_in(self, stop_usd: float) -> float:
        """The share of years in which the cover pays anything."""
        paid = self.share.claims(stop_usd)
        return sum(x > 0 for x in paid) / len(paid)

    def at_limit(self, stop_usd: float) -> float:
        """The share of years in which the group's claims reach the cover's group limit (0 with no limit)."""
        return at_limit(self.share, stop_usd)

    def strike_part(self, stop_usd: float) -> float:
        """Of the cover's expected claims, the part the strikes add (same ships, no strike, for the rest)."""
        now, calm = sum(self.share.claims(stop_usd)), sum(self.calm.claims(stop_usd))
        return max(0.0, now - calm) / now if now else 0.0

    @property
    def locked_part(self) -> float:
        """Of the days a sharing plant stops, the part that falls while a strike locks the stock in."""
        o = self.share.outcome
        return o.locked_stop_days / o.stop_days if o.stop_days else 0.0


def strike_prices(world: World = HARSH, grid=STRIKE_PRICE_GRID, lock_shares=LOCK_SHARES, plant: Plant = PLANT,
                  lot: Lot | None = None, cover: Cover = COVER, groups: int = 500, seed: int = SEED) -> list:
    """The published case with strikes in: one row for each strike setting and share that lock the
    stock in. The own stock is fixed at the published five and seven weeks, as a plant would set it
    before any strike, and every row runs on the ships of `three_ways`, so a row with no strike is the
    published case to the dollar. The world's own strikes are replaced by each row's."""
    grid, lock_shares = tuple(grid), tuple(lock_shares)
    if not grid or not lock_shares:
        raise ValueError("nothing to try")
    for rate, days in grid:
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not 0 <= rate < float("inf"):
            raise ValueError("strikes a year must be a number, 0 or more")
        if isinstance(days, bool) or not isinstance(days, int) or days < 0:
            raise ValueError("strike days must be a whole number, 0 or more")
    for x in lock_shares:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not 0 <= x <= 1:
            raise ValueError("a share that lock the stock in must be between 0 and 1")
    lot = port_stock(plant=plant) if lot is None else lot

    def year(w, name, weeks, stock):
        o = simulate(w, days_left(weeks, plant.lot_days), plant.lot_days, plant.order_days,
                     stock.days if stock else 0, lot.plants, stock.refill if stock else SOLD_BACK,
                     lot.restock_days, 6, groups, seed, site_days=plant.site_days, detail=stock is not None)
        return Year(name, o, stock, plant, cover if stock else None)

    calm_world = replace(world, strikes_a_year=0.0, strike_lock_share=1.0)
    calm = year(calm_world, SHARE, FIVE_WEEKS, lot)
    rows = []
    for rate, days in grid:
        struck = replace(world, strikes_a_year=float(rate), strike_days=days, strike_lock_share=1.0)
        alone = year(struck, ALONE, SEVEN_WEEKS, None)          # with no port stock, the kind of strike is no matter
        for share in lock_shares:
            rows.append(StrikePrice(float(rate), days, float(share), alone,
                                    year(replace(struck, strike_lock_share=float(share)), SHARE, FIVE_WEEKS, lot),
                                    calm))
    return rows


def strike_report(rows: list, stop_costs=(CASE.downtime_low_usd, CASE.downtime_high_usd)) -> str:
    """For each stop cost: the premium a plant, then what sharing saves, by strike setting and share
    that lock the stock in. Then the range across the grid."""
    if not rows:
        raise ValueError("needs at least one row")
    shares = sorted({r.lock_share for r in rows})
    settings = list(dict.fromkeys((r.strikes_a_year, r.strike_days) for r in rows))
    cell = {(r.strikes_a_year, r.strike_days, r.lock_share): r for r in rows}
    calm = rows[0].calm
    head = "  strikes a year x days | " + "".join(f"{s:>9.0%}" for s in shares)
    lines = ["The published setups, strikes added on the same ships. Strike grid INVENTED. "
             f"Claims to premium {calm.cover.loss_ratio:.0%}.",
             "Columns: of the strikes, the share that lock the port stock in (the rest stop ships only)."]
    for d in stop_costs:
        lines += ["", f"A stopped day costs {_k(d)}. With no strike: premium {_k(calm.bill(d).premium)} a plant."]
        for title, value in (("premium a plant a year", lambda r: _k(r.premium(d))),
                             ("sharing saves a plant a year, against seven weeks alone",
                              lambda r: _k(r.saving(d)).replace("$-", "-$")),
                             ("group claims in a 1 in 100 year", lambda r: _k(r.one_in_100(d)))):
            lines += [f" {title}", head]
            for rate, days in settings:
                lines.append(f"  {rate:>6.1f} x {days:>2} days      | " + "".join(
                    f"{value(cell[rate, days, s]) if (rate, days, s) in cell else '':>9}" for s in shares))
        premiums = [r.premium(d) for r in rows]
        lines.append(f" Premium across the grid: {_k(min(premiums))} to {_k(max(premiums))} a plant a year; "
                     f"strikes make up to {max(r.strike_part(d) for r in rows):.0%} of the claims; the group "
                     f"limit is reached in {min(r.at_limit(d) for r in rows):.1%} to "
                     f"{max(r.at_limit(d) for r in rows):.1%} of years ({at_limit(calm, d):.1%} with no strike).")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ten foam plants share one port stock. Simulated.")
    ap.add_argument("--sensitivity", action="store_true")
    ap.add_argument("--strikes", action="store_true", help="the premium with strikes in, on an invented strike grid")
    a = ap.parse_args(argv)
    print("SIMULATED on public averages and our own cost assumptions. Not a result, not a quote.\n")
    if a.sensitivity and a.strikes:
        ap.error("choose --sensitivity or --strikes")
    if a.strikes:
        print(strike_report(strike_prices()))
        return 0
    if not a.sensitivity:
        print(report(three_ways()))
        return 0
    print(f"{'':42}{'a stopped day':>14}{'alone':>8}{'sharing':>9}{'saves':>8}   stops a year, alone and sharing")
    for name, rows in sensitivity():
        for d, alone, share in rows:
            x, y = alone.bill(d).total, share.bill(d).total
            print(f"{name:42}{_k(d):>14}{_k(x):>8}{_k(y):>9}{_k(x - y).replace('$-', '-$'):>8}   "
                  f"{alone.outcome.stops:.3f} ({alone.name}), {share.outcome.stops:.3f} ({share.name})", flush=True)
            name = ""
    ways = three_ways()
    print("\nStaying at five weeks and buying approved TDI by road costs less than sharing if it works more often than:")
    for above in RUSH_PRICES:
        print(f"  ${above:,} a tonne above the usual price: " + ", ".join(
            f"{rush_buying_must_work(ways, d, above):.0%} at {_k(d)} a stopped day"
            for d in (CASE.downtime_low_usd, CASE.downtime_high_usd)))
    print("\nNot built, a first look: every tank lands in one common stock and every plant draws from it. With our fee, "
          "before a premium:")
    for d in (CASE.downtime_low_usd, CASE.downtime_high_usd):
        y = one_common_stock(d)
        print(f"  {_k(d)} a stopped day: {_k(y.bill(d).total + FEE_USD)} a plant a year, all ten stop once in "
              f"{y.one_stop_in_years:.0f} years")
    print("\nA plant that could keep it all on its own site would not need us:")
    for d, y in if_the_site_could_hold_it_all():
        print(f"  {_k(d)} a stopped day: {y.name} of stock, {_k(y.bill(d).total)} a year, one stop in "
              f"{y.one_stop_in_years:.0f} years")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
