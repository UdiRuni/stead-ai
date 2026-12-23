"""Re-shop a paid hold before the bind: move it when identical stock is cheaper or nearer.

SIMULATED. Asked by Udi via the CEO agent on 2026-11-29 (Product ask "re-shop the hold
before the bind"): once a hold is placed on the early signal, keep reading the other
distributors' bonded stock and move the hold if an identical grade is cheaper or
nearer, until the bind. It is the analogue of rebooking a hotel before the free-cancel
date, and it shows the matching engine keeps working after the first match.

How it works (`reshop`):

- Feeds are read once a day, from the hold day (T-12) to the bind day (T-8 for a
  loan). Each read is a `Snapshot`: the lots of one grade at one port and each
  distributor's `Price` (its charge per TEU and the truck cost per TEU from its
  warehouse to the plant). Lots and the same-grade rule come from `matching.py`;
  one swap still has one counterparty, so lots are never combined across
  distributors.
- The first read places the hold with the lowest cost offer (charge plus haul, on the
  plant's TEU). The held price is locked at the hold.
- Each later read, up to the last day a move is allowed, looks for the best offer from
  any other distributor. The hold moves only if the saving beats a new hold fee plus a
  minimum saving, and only up to a maximum number of moves. A tie keeps the hold.
- If no stock was found on the hold day, a later read may place a late hold.
- On the bind day the held lot binds. With no hold, the plant binds whatever the bind
  day's feed offers, if anything (the "no hold" route of `holds.py`).

What is public and what is not: nothing here is public. Every feed, price, haul cost
and market move is invented. No distributor has quoted a price, a haul cost or a hold
fee, and no distributor feed exists.

ASSUMPTIONS that drive the answer, not data (in `ReshopTerms` and `Market`):

- hold_lead_days 12 and bind_lead_days 8: the deck's alert target and the brief's bind
  by T-8 for a loan (the purchase route could bind later; set --bind 3 to see it).
- freeze_days 1: the last move is 1 day before the bind, so the collateral check and
  the deal pack can be redone for the new lot (0 allows a move on the bind day
  itself). A hold is never first placed on the bind day. Invented.
- hold_fee_rate 0.25% of the held value at $30,000 a TEU, as in `holds.py`; every move
  pays a new fee and the old fee is not refunded. Invented.
- min_saving_usd $500 and max_moves 2: stop the hold moving for small gains and
  stop it bouncing. Invented.
- the held price is locked at the hold; a held lot stays set aside until the bind or a
  move; the plant pays for its own TEU even when the held lots hold more (a
  distributor splits a lot). All three are questions for a distributor interview.
- the market (`Market`): distributors, lots, prices, daily price moves, lots sold and
  lots arriving. All invented. Two presets: the purchase route (the plant pays a
  price per TEU) and the loan route (the plant pays a lender's fee per TEU, the
  worked case's $28,000 on 40 TEU).

Because the held price is locked and a move needs a saving above its own fee, a move
can never lose money against keeping the hold. That is by construction, not a finding.
The finding the study measures is how often the saving clears the fee, and by how much.

Run: (cd poc && python3 -m steadpoc.reshop). Output is simulated, never a result.
"""
import argparse
import math
import random
from dataclasses import dataclass, field, replace

from .economics import SwapCase
from .holds import HoldTerms, hold_fee_usd
from .matching import Lot, Match, Need, find_match

HOLD = "hold"
LATE_HOLD = "late hold"
MOVE = "move"
KEEP = "keep"
BIND = "bind"
BIND_NO_HOLD = "bind without a hold"
NO_STOCK = "no stock"
FROZEN = "frozen"


def _whole(name, value, low=0):
    if not isinstance(value, int) or isinstance(value, bool) or value < low:
        raise ValueError(f"{name} must be a whole number, {low} or more")


def _money(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite amount, 0 or more")


@dataclass(frozen=True)
class Price:
    """One distributor's quote in one feed, for the grade and port asked."""
    distributor: str
    charge_per_teu_usd: float          # purchase price or loan fee per TEU
    haul_per_teu_usd: float = 0.0      # truck from its warehouse to the plant

    def __post_init__(self):
        if not isinstance(self.distributor, str) or not self.distributor.strip():
            raise ValueError("a price needs a distributor name")
        _money("charge_per_teu_usd", self.charge_per_teu_usd)
        _money("haul_per_teu_usd", self.haul_per_teu_usd)

    @property
    def per_teu_usd(self) -> float:
        return self.charge_per_teu_usd + self.haul_per_teu_usd


@dataclass(frozen=True)
class Snapshot:
    """The feeds as read `day` days before T. Lot availability counts from that day."""
    day: int
    lots: tuple = ()
    prices: tuple = ()

    def __post_init__(self):
        _whole("day", self.day)
        for p in self.prices:
            if not isinstance(p, Price):
                raise ValueError("prices must be Price records")
        names = [p.distributor for p in self.prices]
        if len(set(names)) != len(names):
            raise ValueError(f"two prices for one distributor in the feed of T-{self.day}")
        for lot in self.lots:
            if not isinstance(lot, Lot):
                raise ValueError("lots must be Lot records")

    def price_of(self, distributor: str) -> Price | None:
        for p in self.prices:
            if p.distributor == distributor:
                return p
        return None


@dataclass(frozen=True)
class Offer:
    day: int
    match: Match
    price: Price
    teu: int                          # the plant's TEU, which it pays for

    @property
    def distributor(self) -> str:
        return self.match.distributor

    @property
    def cost_usd(self) -> float:
        return self.teu * self.price.per_teu_usd

    @property
    def latest_lot_day(self) -> int:
        return max(lot.days_until_available for lot in self.match.lots)


def _rank(o: Offer):
    # lowest cost, then fewest lots, then stock already free, then name: never random
    return (round(o.cost_usd, 6), len(o.match.lots), o.latest_lot_day, o.distributor)


def offers(need: Need, snap: Snapshot, exclude=()) -> tuple:
    """Every distributor's full-cover offer in one feed, best first, and the
    distributors whose stock fits but who gave no price (skipped, reported)."""
    if need.teu <= 0:
        raise ValueError("need.teu must be positive")
    asked = replace(need, days_until_needed=snap.day)
    distributors = sorted({lot.distributor for lot in snap.lots} - set(exclude))
    found, unpriced = [], []
    for d in distributors:
        match = find_match(asked, [lot for lot in snap.lots if lot.distributor == d])
        if match is None:
            continue
        price = snap.price_of(d)
        if price is None:
            unpriced.append(d)
            continue
        found.append(Offer(snap.day, match, price, need.teu))
    return tuple(sorted(found, key=_rank)), tuple(unpriced)


def best_offer(need: Need, snap: Snapshot, exclude=()) -> Offer | None:
    found, _ = offers(need, snap, exclude)
    return found[0] if found else None


@dataclass(frozen=True)
class ReshopTerms:
    hold_lead_days: int = 12          # ASSUMPTION: deck design target, as in holds.py
    bind_lead_days: int = 8           # brief's timeline for a loan
    freeze_days: int = 1              # ASSUMPTION: last move this many days before bind
    hold_fee_rate: float = HoldTerms.hold_fee_rate   # ASSUMPTION, invented
    min_saving_usd: float = 500.0     # ASSUMPTION, invented
    max_moves: int = 2                # ASSUMPTION, invented

    def __post_init__(self):
        _whole("hold_lead_days", self.hold_lead_days)
        _whole("bind_lead_days", self.bind_lead_days)
        _whole("freeze_days", self.freeze_days)
        _whole("max_moves", self.max_moves)
        if self.hold_lead_days < self.bind_lead_days:
            raise ValueError("the hold must come on or before the bind day")
        if isinstance(self.hold_fee_rate, bool) or not 0 <= self.hold_fee_rate < 1:
            raise ValueError("hold_fee_rate must be from 0 up to (not including) 1")
        _money("min_saving_usd", self.min_saving_usd)

    @property
    def last_move_day(self) -> int:
        return self.bind_lead_days + self.freeze_days

    def fee_usd(self, need: Need, swap: SwapCase = SwapCase()) -> float:
        return hold_fee_usd(need, HoldTerms(hold_fee_rate=self.hold_fee_rate), swap)


@dataclass(frozen=True)
class Event:
    day: int
    action: str
    distributor: str = ""
    cost_usd: float = 0.0
    note: str = ""


@dataclass(frozen=True)
class Outcome:
    first: Offer | None               # the hold placed on the hold day, if any
    final: Offer | None               # what binds (held, or found on the bind day)
    held: bool                        # final came through a hold
    moves: int
    fees_usd: float
    events: tuple
    ignored_snapshots: int            # outside the hold-to-bind window
    unpriced: tuple                   # distributors with fitting stock but no price
    hold_fee_usd: float = 0.0         # the fee for one hold (each move pays one more)

    @property
    def gross_saving_usd(self) -> float:
        """Cost of the first hold less cost of what binds, before extra fees."""
        if self.first is None or self.final is None or not self.held:
            return 0.0
        return self.first.cost_usd - self.final.cost_usd

    @property
    def extra_fees_usd(self) -> float:
        """Fees paid for moves, on top of the fee for the hold itself."""
        return self.moves * self.hold_fee_usd

    @property
    def net_saving_usd(self) -> float:
        return self.gross_saving_usd - self.extra_fees_usd


def reshop(need: Need, snapshots, terms: ReshopTerms = ReshopTerms(),
           swap: SwapCase = SwapCase()) -> Outcome:
    """Place a hold on the first read, re-shop it each read until the freeze, bind."""
    if need.teu <= 0:
        raise ValueError("need.teu must be positive")
    snaps = list(snapshots)
    days = [s.day for s in snaps]
    if len(set(days)) != len(days):
        raise ValueError("two feeds for the same day")
    window = sorted((s for s in snaps if terms.bind_lead_days <= s.day <= terms.hold_lead_days),
                    key=lambda s: -s.day)
    ignored = len(snaps) - len(window)
    fee = terms.fee_usd(need, swap)
    events, unpriced = [], set()
    first = current = None
    moves, fees = 0, 0.0
    for snap in window:
        at_bind = snap.day == terms.bind_lead_days
        found, skipped = offers(need, snap, exclude=(current.distributor,) if current else ())
        unpriced.update(skipped)
        best = found[0] if found else None
        if at_bind and current is None:
            break                     # no point holding on the bind day: bind directly below
        if snap.day < terms.last_move_day:
            if not at_bind:
                if current is None:
                    events.append(Event(snap.day, FROZEN, note="no hold; papers cannot be done in time"))
                else:
                    events.append(Event(snap.day, FROZEN, current.distributor, current.cost_usd,
                                        "no move this close to the bind"))
                continue
            break
        if current is None:
            if best is None:
                events.append(Event(snap.day, NO_STOCK))
                continue
            current = best
            fees += fee
            if snap is window[0] and snap.day == terms.hold_lead_days:
                first = best
                events.append(Event(snap.day, HOLD, best.distributor, best.cost_usd))
            else:
                events.append(Event(snap.day, LATE_HOLD, best.distributor, best.cost_usd,
                                    "no stock on the hold day"))
            continue
        if best is None:
            events.append(Event(snap.day, KEEP, current.distributor, current.cost_usd,
                                "no other distributor has the full lot"))
        else:
            saving = current.cost_usd - best.cost_usd
            worth_it = saving > fee + terms.min_saving_usd
            if worth_it and moves < terms.max_moves:
                events.append(Event(snap.day, MOVE, best.distributor, best.cost_usd,
                                    f"from {current.distributor}, saves ${saving:,.0f} "
                                    f"for a new fee of ${fee:,.0f}"))
                current = best
                moves += 1
                fees += fee
            else:
                why = (f"move limit reached; {best.distributor} would save ${saving:,.0f}" if worth_it
                       else f"best other is {best.distributor}, saving ${saving:,.0f} "
                            f"does not beat fee plus minimum ${fee + terms.min_saving_usd:,.0f}")
                events.append(Event(snap.day, KEEP, current.distributor, current.cost_usd, why))
        if at_bind:
            break
    # the bind
    bind_snap = next((s for s in window if s.day == terms.bind_lead_days), None)
    if current is not None:
        note = "" if bind_snap is not None else "no feed on the bind day; the held lot binds"
        events.append(Event(terms.bind_lead_days, BIND, current.distributor, current.cost_usd, note))
        return Outcome(first, current, True, moves, fees, tuple(events), ignored,
                       tuple(sorted(unpriced)), fee)
    direct = best_offer(need, bind_snap) if bind_snap is not None else None
    if bind_snap is not None:
        unpriced.update(offers(need, bind_snap)[1])
    if direct is None:
        events.append(Event(terms.bind_lead_days, NO_STOCK, note="nothing to bind"))
    else:
        events.append(Event(terms.bind_lead_days, BIND_NO_HOLD, direct.distributor, direct.cost_usd))
    return Outcome(None, direct, False, 0, 0.0, tuple(events), ignored, tuple(sorted(unpriced)), fee)


def bind_without_hold(need: Need, snapshots, terms: ReshopTerms = ReshopTerms()) -> Offer | None:
    """The plant waits and binds whatever the bind day's feed offers (no hold, no fee)."""
    snap = next((s for s in snapshots if s.day == terms.bind_lead_days), None)
    return best_offer(need, snap) if snap is not None else None


# ---------------------------------------------------------------- the simulated market

@dataclass(frozen=True)
class Market:
    """Invented feed dynamics for one grade at one port, day by day. Not data."""
    distributors: tuple = ("Hub A", "Hub B", "Hub C", "Hub D")
    lots_per_distributor: float = 1.0       # mean lots of the grade each holds at T-12
    teu_choices: tuple = (10, 20, 40, 60)   # as simulate.py
    availability_choices: tuple = (0, 0, 0, 5, 12)   # as simulate.py
    charge_per_teu_usd: float = 30_000.0    # worked case value per TEU
    price_spread_sd: float = 0.02           # between distributors, share of charge
    daily_price_sd: float = 0.005           # each day, share of charge
    haul_low_usd: float = 150.0             # truck per TEU, warehouse to plant
    haul_high_usd: float = 600.0
    daily_sell_prob: float = 0.10           # an unheld lot is sold that day
    daily_new_lot_prob: float = 0.10        # a distributor lists a new lot that day
    no_price_prob: float = 0.0              # a distributor gives no price that day

    def __post_init__(self):
        if not self.distributors or len(set(self.distributors)) != len(self.distributors):
            raise ValueError("give at least one distributor, each named once")
        for name in ("lots_per_distributor", "charge_per_teu_usd", "price_spread_sd",
                     "daily_price_sd", "haul_low_usd", "haul_high_usd"):
            _money(name, getattr(self, name))
        if self.haul_high_usd < self.haul_low_usd:
            raise ValueError("haul_high_usd must be at least haul_low_usd")
        for name in ("daily_sell_prob", "daily_new_lot_prob", "no_price_prob"):
            v = getattr(self, name)
            if isinstance(v, bool) or not 0 <= v <= 1:
                raise ValueError(f"{name} must be from 0 to 1")
        if not self.teu_choices or any(t <= 0 for t in self.teu_choices):
            raise ValueError("teu_choices must be positive")
        if not self.availability_choices or any(d < 0 for d in self.availability_choices):
            raise ValueError("availability_choices cannot be negative")


PURCHASE_MARKET = Market()
# the loan route: the plant pays the lender's fee, $28,000 on 40 TEU in the worked case;
# the spread between lenders' fees is wider than between prices (invented)
LOAN_MARKET = Market(charge_per_teu_usd=SwapCase().lender_yield_usd / SwapCase().teu,
                     price_spread_sd=0.15, daily_price_sd=0.02)


def _poisson(rng: random.Random, mean: float) -> int:
    if mean <= 0:
        return 0
    limit, k, p = math.exp(-mean), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def draw_feeds(rng: random.Random, need: Need, market: Market = PURCHASE_MARKET,
               first_day: int = 12, last_day: int = 8) -> list:
    """Daily snapshots from first_day down to last_day for one need. Only the needed
    grade and port are drawn: other lots cannot match and change nothing."""
    _whole("first_day", first_day)
    _whole("last_day", last_day)
    if first_day < last_day:
        raise ValueError("first_day must be on or after last_day")
    m = market
    level = {d: m.charge_per_teu_usd * max(0.0, 1 + rng.gauss(0, m.price_spread_sd))
             for d in m.distributors}
    haul = {d: rng.uniform(m.haul_low_usd, m.haul_high_usd) for d in m.distributors}
    serial = 0

    def new_lot(d):
        nonlocal serial
        serial += 1
        return Lot(d, need.producer, need.plant, need.grade, need.port,
                   teu=rng.choice(m.teu_choices),
                   days_until_available=rng.choice(m.availability_choices),
                   lot_id=f"{d}-{serial}")

    lots = [new_lot(d) for d in m.distributors for _ in range(_poisson(rng, m.lots_per_distributor))]
    out = []
    for day in range(first_day, last_day - 1, -1):
        if day < first_day:
            lots = [replace(l, days_until_available=max(0, l.days_until_available - 1))
                    for l in lots if rng.random() >= m.daily_sell_prob]
            lots += [new_lot(d) for d in m.distributors if rng.random() < m.daily_new_lot_prob]
            for d in m.distributors:
                level[d] = level[d] * max(0.0, 1 + rng.gauss(0, m.daily_price_sd))
        prices = tuple(Price(d, round(level[d], 2), round(haul[d], 2)) for d in m.distributors
                       if rng.random() >= m.no_price_prob)
        out.append(Snapshot(day, tuple(lots), prices))
    return out


@dataclass
class StudyTally:
    situations: int = 0
    held_on_time: int = 0             # hold placed on the hold day
    late_holds: int = 0
    moved: int = 0                    # holds moved at least once
    moves: int = 0
    no_stock_at_all: int = 0          # nothing bound, with or without a hold
    net_saving_usd: float = 0.0       # over all holds placed on the hold day
    best_net_saving_usd: float = 0.0
    extra_fees_usd: float = 0.0
    first_hold_cost_usd: float = 0.0  # over holds placed on the hold day
    no_hold_lost: int = 0             # held on time, but nothing to bind without a hold
    no_hold_cheaper_usd: float = 0.0  # re-shopped hold plus all its fees less no-hold bind, summed
    both_bound: int = 0

    def add(self, o: Outcome, no_hold: Offer | None):
        self.situations += 1
        if o.final is None:
            self.no_stock_at_all += 1
        if o.first is not None:
            self.held_on_time += 1
            self.net_saving_usd += o.net_saving_usd
            self.best_net_saving_usd = max(self.best_net_saving_usd, o.net_saving_usd)
            self.extra_fees_usd += o.extra_fees_usd
            self.first_hold_cost_usd += o.first.cost_usd
            self.moved += o.moves > 0
            self.moves += o.moves
            if no_hold is None:
                self.no_hold_lost += 1
            else:
                self.both_bound += 1
                self.no_hold_cheaper_usd += o.final.cost_usd + o.fees_usd - no_hold.cost_usd
        elif o.held:
            self.late_holds += 1

    def share(self, n) -> float:
        return n / self.held_on_time if self.held_on_time else 0.0


def study(market: Market = PURCHASE_MARKET, terms: ReshopTerms = ReshopTerms(),
          situations: int = 2000, seed: int = 7, swap: SwapCase = SwapCase()) -> StudyTally:
    """Re-shop against keeping the first hold and against no hold at all, on the same
    simulated feeds. `no hold` binds whatever the bind day's feed offers."""
    _whole("situations", situations, low=1)
    rng = random.Random(seed)
    t = StudyTally()
    for _ in range(situations):
        need = Need("SABIC", "Geleen", "PP 575P", "Rotterdam", teu=rng.choice([20, 40]),
                    days_until_needed=0)
        feeds = draw_feeds(rng, need, market, terms.hold_lead_days, terms.bind_lead_days)
        t.add(reshop(need, feeds, terms, swap), bind_without_hold(need, feeds, terms))
    return t


def example() -> tuple:
    """A small invented story for the demo or the video: one hold, one move, one keep."""
    need = Need("SABIC", "Geleen", "PP 575P", "Rotterdam", teu=40, days_until_needed=0)

    def lot(d, teu=40, days=0, ref=""):
        return Lot(d, *("SABIC", "Geleen", "PP 575P"), "Rotterdam", teu, days, ref or f"{d}-1")

    feeds = [
        Snapshot(12, (lot("Hub A"), lot("Hub B", 20)),
                 (Price("Hub A", 30_300, 500), Price("Hub B", 29_500, 200))),
        Snapshot(11, (lot("Hub A"), lot("Hub B", 20)),
                 (Price("Hub A", 30_300, 500), Price("Hub B", 29_500, 200))),
        Snapshot(10, (lot("Hub A"), lot("Hub C", 40, 5)),
                 (Price("Hub A", 30_300, 500), Price("Hub C", 29_800, 250))),
        Snapshot(9, (lot("Hub A"), lot("Hub C", 40, 4), lot("Hub D", 60)),
                 (Price("Hub A", 30_250, 500), Price("Hub C", 29_800, 250),
                  Price("Hub D", 29_750, 250))),
        Snapshot(8, (lot("Hub A"), lot("Hub C", 40, 3), lot("Hub D", 60)),
                 (Price("Hub A", 30_250, 500), Price("Hub C", 29_800, 250),
                  Price("Hub D", 29_000, 250))),
    ]
    return need, feeds


def _usd(x: float) -> str:
    return f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}"


def report_example(terms: ReshopTerms = ReshopTerms()) -> str:
    need, feeds = example()
    o = reshop(need, feeds, terms)
    lines = [f"Example (invented feeds), {need.teu} TEU of {need.grade} at {need.port}:"]
    for e in o.events:
        cost = f" {_usd(e.cost_usd)}" if e.distributor else ""
        note = f" ({e.note})" if e.note else ""
        lines.append(f"  T-{e.day:<3} {e.action:<20} {e.distributor}{cost}{note}")
    lines.append(f"  first hold {_usd(o.first.cost_usd)}, binds {_usd(o.final.cost_usd)}, "
                 f"{o.moves} move(s), extra fees {_usd(o.extra_fees_usd)}, "
                 f"net saving {_usd(o.net_saving_usd)}")
    return "\n".join(lines)


def report(results: dict, terms: ReshopTerms, situations: int,
           sensitivity: dict | None = None) -> str:
    t = terms
    lines = [
        "SIMULATED. Re-shop the hold before the bind: move it when identical stock is cheaper",
        "or nearer. Every feed, price, haul cost and market move is INVENTED; no distributor",
        "feed or quote exists. Assumptions, not evidence.",
        f"Assumed: hold at T-{t.hold_lead_days}, bind at T-{t.bind_lead_days}, last move "
        f"{t.freeze_days} day(s) before the bind; each move pays a new hold fee",
        f"of {100 * t.hold_fee_rate:.2f}% of the held value ($30,000 a TEU), not refunded; "
        f"move only if the saving beats that fee plus ${t.min_saving_usd:,.0f};",
        f"at most {t.max_moves} moves; the held price is locked at the hold.",
        "",
        report_example(terms),
        "",
        f"{situations:,} simulated hold situations per route, one grade at one port.",
    ]

    def row(label, values):
        return f"{label:<46}" + "".join(f"{v:>16}" for v in values)

    names = list(results)
    lines.append(row("", names))
    get = [results[n] for n in names]
    lines.append(row("hold placed on the hold day", [f"{100 * x.held_on_time / x.situations:.0f}%" for x in get]))
    lines.append(row("of those, moved at least once", [f"{100 * x.share(x.moved):.0f}%" for x in get]))
    lines.append(row("moves per 100 holds", [f"{100 * x.share(x.moves):.0f}" for x in get]))
    lines.append(row("net saving per hold, all holds", [_usd(x.share(x.net_saving_usd)) for x in get]))
    lines.append(row("net saving per moved hold",
                     [_usd(x.net_saving_usd / x.moved) if x.moved else "n/a" for x in get]))
    lines.append(row("  as a share of the first hold's cost",
                     [f"{100 * x.net_saving_usd / x.first_hold_cost_usd:.2f}%"
                      if x.first_hold_cost_usd else "n/a" for x in get]))
    lines.append(row("largest net saving on one hold", [_usd(x.best_net_saving_usd) for x in get]))
    lines.append(row("late holds (no stock on the hold day)", [f"{x.late_holds}" for x in get]))
    lines.append(row("held, but no stock left at bind without a hold",
                     [f"{100 * x.share(x.no_hold_lost):.0f}%" for x in get]))
    lines.append(row("hold plus all fees, less no-hold bind, per pair",
                     [_usd(x.no_hold_cheaper_usd / x.both_bound) if x.both_bound else "n/a" for x in get]))
    if sensitivity:
        lines += ["", "hold fee (invented): share of holds moved / net saving per hold"]
        lines.append(row("", names))
        for rate, by_route in sensitivity.items():
            lines.append(row(f"  fee {100 * rate:.2f}% of held value",
                             [f"{100 * by_route[n].share(by_route[n].moved):.0f}% / "
                              f"{_usd(by_route[n].share(by_route[n].net_saving_usd))}" for n in names]))
    lines += [
        "",
        "Read: a move can never lose money against keeping the first hold, because the held",
        "price is locked and a move needs a saving above its own fee (by construction). What",
        "the rows measure is how often that happens on invented markets. On the purchase",
        "route the plant pays the price of the lot, so a small spread between distributors",
        "beats the fee; on the loan route it pays only the lender's fee, so the fee eats",
        "most gaps and re-shopping matters less. The no-hold row is the reason for the hold:",
        "it shows how often the stock is gone by the bind without one. A negative last row",
        "means the hold costs more than waiting, in the cases where waiting still finds stock.",
        "Simulated shares, not a forecast; no distributor has quoted a price, haul or fee.",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.reshop", description=__doc__.splitlines()[0])
    p.add_argument("--hold-lead", type=int, default=ReshopTerms.hold_lead_days,
                   help="days before T the hold is placed (default: 12)")
    p.add_argument("--bind", type=int, default=ReshopTerms.bind_lead_days,
                   help="days before T the swap binds (default: 8, the brief's loan timeline)")
    p.add_argument("--freeze", type=int, default=ReshopTerms.freeze_days,
                   help="days before the bind with no move (default: 1, invented)")
    p.add_argument("--fee-rate", type=float, default=ReshopTerms.hold_fee_rate,
                   help="hold fee as a share of held value (default: 0.0025, invented)")
    p.add_argument("--min-saving", type=float, default=ReshopTerms.min_saving_usd,
                   help="smallest saving above the fee that moves the hold, USD (default: 500)")
    p.add_argument("--max-moves", type=int, default=ReshopTerms.max_moves,
                   help="most moves per hold (default: 2, invented)")
    p.add_argument("--situations", type=int, default=2000, help="simulated situations per route")
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    try:
        terms = ReshopTerms(args.hold_lead, args.bind, args.freeze, args.fee_rate,
                            args.min_saving, args.max_moves)
        if args.situations < 1:
            raise ValueError("situations must be 1 or more")
    except ValueError as e:
        p.error(str(e))
    routes = {"purchase route": PURCHASE_MARKET, "loan route": LOAN_MARKET}
    results = {n: study(m, terms, args.situations, args.seed) for n, m in routes.items()}
    sens = {rate: {n: study(m, replace(terms, hold_fee_rate=rate), args.situations, args.seed)
                   for n, m in routes.items()}
            for rate in (0.001, 0.0025, 0.005)}
    print(report(results, terms, args.situations, sens))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
