"""Shared hold across plants: one hold for a group against one hold per plant.

SIMULATED. Asked by Udi via the CEO agent on 2026-11-29 (Product ask "shared hold
across plants", from the Mize comparison; the product framework lists it as a
direction for co-design, not built). Several plants wait for the same grade
(same producer, producing plant and grade code) at the same port, each on its own
vessel. Instead of each plant keeping its whole need set aside, the group shares one
hold sized to expected need. This module counts, on simulated shipments, the stock
held and the delays covered with one shared hold against one hold per plant, and
the cases where two delays land together and the shared hold runs short.

What is public and what is not:

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases):
  the monthly on-time share and average delay of late vessel arrivals, global.

SIMULATED: every shipment, its arrival day and delay, and each plant's safety stock
  (same delay and stock model as `simulate.py`, `holds.py` and `leadtime.py`).

ASSUMPTIONS that drive the answer, not data (all in `PoolTerms`):

- the hold here is a standing hold: stock set aside for a whole hold period
  (window_days 30), not the signal-triggered hold of `holds.py`. A shared hold only
  pools anything if it is held ahead of need, so this is the like-for-like
  comparison: one standing hold per plant (every plant's whole need, the sum of
  maximum needs) against one standing hold for the group. A shared triggered hold
  is a later slice.
- plants 4: plants in a group, all needing one identical grade at one port. Each has
  one shipment in the period, on its own vessel, arriving on a day drawn evenly over
  the period. Need 20 or 40 TEU, as everywhere in the POC, known when the hold is set.
- the shared hold is sized as the needs of the group's k largest plants ("covers k
  plants"); k equal to the group size is one hold per plant by another name, so it
  can never be short (a check, not a finding).
- vessels slip independently (different vessels), the delay drawn from the month's
  public figures as in `holds.py`. `common_shock` (default 0) is the chance that one
  event delays every vessel in the group by the same number of days; the report
  shows 10% and 25%, both invented. `same_vessel` puts every plant on one vessel
  (same arrival day, same delay): the contrast that shows why plants on one vessel
  never share (backlog; see `accumulation.py`).
- a plant draws on the hold when its delay outruns its stock and a swap is worth
  it (`economics.SwapCase`). It takes its whole need at T (the original arrival
  date) and, on the loan route, its late boxes put the same quantity back at
  T plus the delay (`refill_on_return`, as in `SwapCase.loan_days`). Boxes in and
  stock out on the same day: the return is counted first. On the purchase route the
  stock is gone for the period; the report shows that as its own row.
- first come, first served by arrival day, ties in the group's order; a need is
  never split, so a hold with less free stock than a plant's need is short for that
  plant (one swap, one counterparty, whole need, as in `matching.py`). With first
  come, first served a bigger hold can, in a rare group, cover fewer draws (it lends
  to an early large need and is then empty), so rows need not rise one by one.
- sizing rule: the smallest k whose shared hold is short on at most 1% of the draws
  (`short_target`, an invented service level).
- fee: 0.25% of the held value per hold period, at the worked case's $30,000 a
  TEU, the same invented rate as `holds.py`; no distributor has quoted one.

A delay covered by held stock is not yet a closed swap: the loan still needs its
paperwork in time (`holds.py` and `leadtime.py` show that), so the table counts
delays the held stock covers, not swaps bound.

Run: (cd poc && python3 -m steadpoc.sharedhold). Output is simulated, never a result.
"""
import argparse
import heapq
import math
import random
from dataclasses import dataclass, replace

from .backtest import Month, load_months
from .economics import SwapCase
from .simulate import Assumptions

NEED_CHOICES = (20, 40)
GROUP_SIZES = (2, 4, 8)
THIN_STOCK_DAYS = 5.0            # the worked case's thin-stock plant
COMMON_SHOCKS = (0.10, 0.25)     # invented, shown as sensitivity
SAFETY_STOCK_SD_DAYS = 6         # as in simulate.py


def _whole(name, value, minimum):
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise ValueError(f"{name} must be a whole number, {minimum} or more")


def _share(name, value, top_open=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or math.isnan(value):
        raise ValueError(f"{name} must be a number")
    if value < 0 or value > 1 or (top_open and value == 1):
        raise ValueError(f"{name} must be from 0 to {'(not including) ' if top_open else ''}1")


@dataclass(frozen=True)
class PoolTerms:
    plants: int = 4                   # ASSUMPTION
    window_days: int = 30             # ASSUMPTION: one standing hold period
    hold_fee_rate: float = 0.0025     # ASSUMPTION, invented, per period, as holds.py
    refill_on_return: bool = True     # loan route: late boxes repay in kind
    common_shock: float = 0.0         # ASSUMPTION: chance one event delays all alike
    same_vessel: bool = False         # contrast only: every plant on one vessel
    short_target: float = 0.01        # ASSUMPTION: invented service level

    def __post_init__(self):
        _whole("plants", self.plants, 1)
        _whole("window_days", self.window_days, 1)
        _share("hold_fee_rate", self.hold_fee_rate, top_open=True)
        _share("common_shock", self.common_shock)
        _share("short_target", self.short_target)
        for name in ("refill_on_return", "same_vessel"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be True or False")

    @property
    def cover_counts(self) -> tuple:
        """Shared hold sizes tried: the needs of the 1, 2, ... largest plants."""
        return tuple(range(1, self.plants + 1))


@dataclass(frozen=True)
class PlantShipment:
    """One plant's shipment in one hold period."""
    need_teu: int
    arrival_day: int          # T, day of the period, 0 = first day
    delay_days: int           # 0 = on time
    safety_stock_days: int

    def __post_init__(self):
        _whole("need_teu", self.need_teu, 1)
        _whole("arrival_day", self.arrival_day, 0)
        _whole("delay_days", self.delay_days, 0)
        _whole("safety_stock_days", self.safety_stock_days, 0)

    @property
    def draws(self) -> bool:
        """The delay outruns the stock and a swap costs less than the stoppage."""
        if self.delay_days <= self.safety_stock_days:
            return False
        return SwapCase(delay_days=self.delay_days,
                        safety_stock_days=self.safety_stock_days).swap_is_worth_it

    @property
    def return_day(self) -> int:
        """Day the late boxes put the stock back (stock out at T, back at T + delay)."""
        return self.arrival_day + self.delay_days


def pool_teu_for(group, cover: int) -> int:
    """TEU a shared hold covering the `cover` largest needs of the group sets aside."""
    _whole("cover", cover, 0)
    return sum(sorted((p.need_teu for p in group), reverse=True)[:cover])


@dataclass(frozen=True)
class Served:
    """What a shared hold of one size did for one group in one period."""
    draws: int
    covered: int
    short: int
    overlapped: int           # draws made while another plant's draw was still out

    @property
    def any_short(self) -> bool:
        return self.short > 0


def serve(group, pool_teu: int, refill: bool = True) -> Served:
    """Run one period of a shared hold of pool_teu TEU, first come, first served.

    Ties on the arrival day go in the group's own order (sorted() is stable).
    Overlap is counted on all draws, served or not: it describes the delays, not
    the hold."""
    _whole("pool_teu", pool_teu, 0)
    if not isinstance(refill, bool):
        raise ValueError("refill must be True or False")
    order = sorted((p for p in group if p.draws), key=lambda p: p.arrival_day)
    free = pool_teu
    out = []          # heap of (return_day, teu) for draws the hold served
    earlier = []      # return days of every earlier draw, served or not
    covered = short = overlapped = 0
    for p in order:
        if refill:
            while out and out[0][0] <= p.arrival_day:
                free += heapq.heappop(out)[1]
        if any(day > p.arrival_day for day in earlier):
            overlapped += 1
        earlier.append(p.return_day)
        if free >= p.need_teu:
            free -= p.need_teu
            covered += 1
            heapq.heappush(out, (p.return_day, p.need_teu))
        else:
            short += 1
    return Served(len(order), covered, short, overlapped)


def draw_group(rng: random.Random, a: Assumptions, terms: PoolTerms) -> tuple:
    """One group's shipments in one period.

    The stream draws the same numbers whatever common_shock and same_vessel are, so
    those settings change which draws are used, not the draws."""
    shock_u = rng.random()
    group_late = rng.random() >= a.on_time_share
    group_expo = rng.expovariate(1 / a.mean_lateness_days)
    group_day = rng.randrange(terms.window_days)
    group_delay = max(1, round(group_expo)) if group_late else 0
    shared = terms.same_vessel or shock_u < terms.common_shock
    plants = []
    for _ in range(terms.plants):
        need = rng.choice(NEED_CHOICES)
        day = rng.randrange(terms.window_days)
        late = rng.random() >= a.on_time_share
        expo = rng.expovariate(1 / a.mean_lateness_days)
        safety = max(0, round(rng.gauss(a.mean_safety_stock_days, SAFETY_STOCK_SD_DAYS)))
        delay = group_delay if shared else (max(1, round(expo)) if late else 0)
        plants.append(PlantShipment(need, group_day if terms.same_vessel else day, delay, safety))
    return tuple(plants)


@dataclass
class PoolTally:
    """One shared hold size (covers k plants) over many groups."""
    cover: int
    groups: int = 0
    held_teu: int = 0
    draws: int = 0
    covered: int = 0
    short: int = 0
    groups_short: int = 0

    def add(self, held: int, s: Served):
        self.groups += 1
        self.held_teu += held
        self.draws += s.draws
        self.covered += s.covered
        self.short += s.short
        self.groups_short += s.any_short

    @property
    def held_mean_teu(self) -> float:
        return self.held_teu / self.groups if self.groups else 0.0

    @property
    def short_share(self) -> float:
        return self.short / self.draws if self.draws else 0.0

    @property
    def covered_share(self) -> float | None:
        return self.covered / self.draws if self.draws else None


@dataclass(frozen=True)
class Study:
    months: tuple             # month labels replayed
    skipped: int
    terms: PoolTerms
    base: Assumptions
    groups: int
    plant_periods: int
    draws: int
    overlapped: int           # draws that land while another plant's draw is out
    pools: tuple              # PoolTally per cover count, 1 first, all plants last

    @property
    def per_plant(self) -> PoolTally:
        """One hold per plant: the shared hold that covers every plant."""
        return self.pools[-1]

    def pool(self, cover: int) -> PoolTally:
        for p in self.pools:
            if p.cover == cover:
                return p
        raise KeyError(cover)

    @property
    def sized(self) -> PoolTally | None:
        """Smallest shared hold short on at most short_target of the draws."""
        if not self.draws:
            return None
        for p in self.pools:
            if p.short_share <= self.terms.short_target:
                return p
        return None   # cannot happen: covering every plant is never short

    def share_of_per_plant(self, p: PoolTally) -> float | None:
        if not self.per_plant.held_teu:
            return None
        return p.held_teu / self.per_plant.held_teu


def held_value_usd(teu: float, swap: SwapCase = SwapCase()) -> float:
    return swap.notional_usd / swap.teu * teu


def fee_per_plant_usd(held_teu: float, terms: PoolTerms, swap: SwapCase = SwapCase()) -> float:
    """Hold fee per plant per period when the group holds held_teu in all."""
    return held_value_usd(held_teu, swap) * terms.hold_fee_rate / terms.plants


def study(months, base: Assumptions = Assumptions(), terms: PoolTerms = PoolTerms(),
          groups_per_month: int = 400) -> Study:
    """Replay each usable public month (seeds as in backtest.py and holds.py)."""
    _whole("groups_per_month", groups_per_month, 1)
    pools = [PoolTally(k) for k in terms.cover_counts]
    done, skipped = [], 0
    groups = draws = overlapped = 0
    for index, m in enumerate(months):
        if not isinstance(m, Month) or not m.usable:
            skipped += 1
            continue
        a = replace(base, on_time_share=m.on_time_share,
                    mean_lateness_days=m.mean_lateness_days, seed=base.seed + index)
        rng = random.Random(a.seed)
        for _ in range(groups_per_month):
            g = draw_group(rng, a, terms)
            groups += 1
            for i, tally in enumerate(pools):
                held = pool_teu_for(g, tally.cover)
                s = serve(g, held, terms.refill_on_return)
                tally.add(held, s)
                if i == 0:      # draws and overlap do not depend on the hold size
                    draws += s.draws
                    overlapped += s.overlapped
        done.append(m.month)
    return Study(tuple(done), skipped, terms, base, groups, groups * terms.plants,
                 draws, overlapped, tuple(pools))


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def _usd(x):
    return f"${x:,.0f}"


def _sized_cell(s: Study) -> str:
    if s.draws == 0:
        return "no draws"
    p = s.sized
    return f"{p.cover} ({100 * s.share_of_per_plant(p):.0f}%)"


def _cover_label(p: PoolTally, plants: int) -> str:
    if p.cover == plants:
        return "one per plant (all)"
    return f"shared, covers {p.cover}"


def report(s: Study, grid: dict | None = None) -> str:
    t = s.terms
    lines = [
        "SIMULATED. Shared hold across plants: one hold for a group against one per plant",
        "Public: monthly on-time share and average delay of late vessel arrivals (global,",
        "Sea-Intelligence press releases). SIMULATED: each shipment, its arrival day and",
        "delay, and each plant's safety stock. Assumptions, not evidence.",
        f"Assumed: {t.plants} plants need one identical grade at one port, one shipment each per "
        f"{t.window_days}-day",
        "standing hold, each on its own vessel; vessels slip independently; a plant whose delay",
        "outruns its stock takes its whole need from the hold at T and its late boxes put it",
        "back at T plus the delay (loan route); first come, first served; need never split;",
        "a shared hold that 'covers k' sets aside the needs of the group's k largest plants;",
        f"fee {100 * t.hold_fee_rate:.2f}% of held value per period ($30,000 a TEU), invented; "
        f"mean safety stock {s.base.mean_safety_stock_days:g} days.",
        "",
    ]
    if not s.months or not s.groups:
        lines.append("(no months replayed)")
        return "\n".join(lines)
    lines += [
        f"months replayed: {len(s.months)} ({s.months[0]} to {s.months[-1]}), "
        f"{s.groups:,} groups, {s.plant_periods:,} plant shipments",
        f"draws on the hold (delay outruns stock): {s.draws:,}, "
        f"{100 * s.draws / s.plant_periods:.1f} per 100 plant shipments",
        f"draws that land while another plant's stock is still out: {s.overlapped:,}"
        + (f" ({100 * s.overlapped / s.draws:.1f}% of draws)" if s.draws else ""),
        "",
        f"{'hold':<24}{'TEU held':>10}{'fee/plant':>12}{'covered':>10}{'short':>8}{'groups short':>14}",
    ]
    for p in s.pools:
        lines.append(f"{_cover_label(p, t.plants):<24}{p.held_mean_teu:>10.0f}"
                     f"{_usd(fee_per_plant_usd(p.held_mean_teu, t)):>12}{_pct(p.covered_share):>10}"
                     f"{p.short:>8,}{p.groups_short:>14,}")
    lines.append("")
    sized = s.sized
    per = s.per_plant
    if sized is None:
        lines.append(f"smallest shared hold short on at most {100 * t.short_target:g}% of draws: "
                     "n/a (no draws)")
    else:
        lines.append(f"smallest shared hold short on at most {100 * t.short_target:g}% of draws "
                     f"(invented service level): covers {sized.cover},")
        lines.append(f"  {sized.held_mean_teu:.0f} TEU on average, {100 * s.share_of_per_plant(sized):.0f}% "
                     f"of the {per.held_mean_teu:.0f} TEU one hold per plant sets aside;")
        lines.append(f"  fee per plant {_usd(fee_per_plant_usd(sized.held_mean_teu, t))} against "
                     f"{_usd(fee_per_plant_usd(per.held_mean_teu, t))}")
    if grid:
        cols = list(next(iter(grid.values())).keys())
        lines += ["",
                  f"smallest shared hold short on at most {100 * t.short_target:g}% of draws: plants "
                  "covered (TEU held as a",
                  "share of one hold per plant)",
                  f"{'':<34}" + "".join(f"{c:>13}" for c in cols)]
        for label, row in grid.items():
            lines.append(f"{label:<34}" + "".join(f"{_sized_cell(row[c]):>13}" for c in cols))
    lines += [
        "",
        "Read: a delay that outruns a plant's stock is uncommon in a month, and two at once",
        "in one group rarer still, so a group can hold the needs of fewer plants than it",
        "has. That holds only while the vessels slip independently: if one event delays",
        "them all (invented 10% and 25% rows) the shared hold must grow, and on one vessel",
        "it saves least, which is why plants on the same vessel never share. With no",
        "refill (purchase route) stock bought is gone for the period. Thin stock (5 days)",
        "means more draws. Covered means held stock was there, not that a swap was bound;",
        "the loan still needs 8 days of paperwork. One shipment per plant per period, the",
        "event chance and the 1% service level are invented, and the 1% line sits close",
        "to the simulation's noise, so read the sizes as rough. Simulated shares, not a",
        "forecast; no distributor has agreed to hold stock or quoted a fee, and no plant",
        "has said it would share one.",
    ]
    return "\n".join(lines)


def grid_studies(months, base: Assumptions = Assumptions(), terms: PoolTerms = PoolTerms(),
                 groups_per_month: int = 400, group_sizes=GROUP_SIZES) -> dict:
    """The sizing rule across group sizes, stock depth and the vessel assumption."""
    group_sizes = tuple(group_sizes)
    if not group_sizes:
        raise ValueError("give at least one group size")
    thin = replace(base, mean_safety_stock_days=THIN_STOCK_DAYS)
    columns = [(f"{n} plants", base, n) for n in group_sizes]
    columns.append((f"{terms.plants}, thin", thin, terms.plants))
    plain = {"common_shock": 0.0, "same_vessel": False, "refill_on_return": True}
    variants = [("vessels independent (loan)", plain)]
    variants.append(("no refill (purchase route)", {**plain, "refill_on_return": False}))
    for c in COMMON_SHOCKS:
        variants.append((f"one event delays all, {100 * c:.0f}%", {**plain, "common_shock": c}))
    variants.append(("all on one vessel (never shared)", {**plain, "same_vessel": True}))
    out = {}
    for label, change in variants:
        out[label] = {col: study(months, b, replace(terms, plants=n, **change), groups_per_month)
                      for col, b, n in columns}
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.sharedhold", description=__doc__.splitlines()[0])
    p.add_argument("--plants", type=int, default=PoolTerms.plants,
                   help="plants in a group (default: 4, assumption)")
    p.add_argument("--window", type=int, default=PoolTerms.window_days,
                   help="days in one standing hold period (default: 30, assumption)")
    p.add_argument("--fee-rate", type=float, default=PoolTerms.hold_fee_rate,
                   help="hold fee per period, share of held value (default: 0.0025, invented)")
    p.add_argument("--target", type=float, default=PoolTerms.short_target,
                   help="largest share of draws a sized hold may be short on (default: 0.01)")
    p.add_argument("--common-shock", type=float, default=PoolTerms.common_shock,
                   help="chance one event delays every vessel alike (default: 0)")
    p.add_argument("--stock", type=float, default=Assumptions.mean_safety_stock_days,
                   help="mean safety stock days (default: 12, as simulate.py)")
    p.add_argument("--groups", type=int, default=400,
                   help="simulated groups per public month (default: 400)")
    p.add_argument("--no-grid", action="store_true", help="skip the sizing grid")
    args = p.parse_args(argv)
    try:
        terms = PoolTerms(plants=args.plants, window_days=args.window,
                          hold_fee_rate=args.fee_rate, short_target=args.target,
                          common_shock=args.common_shock)
        if math.isnan(args.stock) or args.stock < 0:
            raise ValueError("--stock must be 0 or more")
        _whole("--groups", args.groups, 1)
    except ValueError as e:
        p.error(str(e))
    base = replace(Assumptions(), mean_safety_stock_days=args.stock)
    months = load_months()
    s = study(months, base, terms, args.groups)
    grid = None if args.no_grid else grid_studies(months, base, terms, args.groups)
    print(report(s, grid))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
