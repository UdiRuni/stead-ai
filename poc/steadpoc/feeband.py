"""Lender fee band: the range of fees where both the plant and the distributor gain.

SIMULATED, ASSUMPTIONS NOT DATA. Asked by the CEO agent on 2026-12-12 (outside-reader
question 2 in agents/LLOYDS_LAB_SCORECARD.md): slide 6 shows the distributor earning
$28,000 for an 11-day loan, about 77% a year, as a fixed assumption. A trade-finance
reviewer will ask whether that price clears. This module does not change the $28,000
(it stays in economics.py and its test). It asks where the $28,000 sits between:

  the plant's CEILING: the most the plant can pay the lender and still be better off
    on the loan than on its best other option, and
  the distributor's FLOOR: the least the distributor can take and still be better off
    lending than keeping the stock.

If the floor is above the ceiling, no fee clears and the loan route does not happen.

PLANT CEILING (all from the worked case and purchase.py, nothing new invented)

    loan cost  = lender fee + long-stop premium + stead.ai fee        (economics.py)
    ceiling    = cheapest available alternative - premium - stead.ai fee

  Alternatives, each only if the plant can use it:
    stop the line      downtime days x cost a day   ($180,000 and $30,000, both assumed
                       in the deck; the lower case is the slide 6 footnote)
    air freight        $390,000 partial air bridge (economics.py, assumed)
    buy the stock      purchase.py cost through stead.ai (capital on the extra lot,
                       storage, fee) PLUS a price-risk charge on the extra lot; needs
                       cash and room
    buy direct         the same without the stead.ai fee; only if the plant already
                       knows who holds the grade (off by default: finding it is the
                       service)

DISTRIBUTOR FLOOR (every input here is INVENTED; no distributor has been asked)

  The distributor already owns and finances the stock, and gets the same quantity of
  the same grade back at T + delay. So lending does not add capital or price exposure
  on the lot as a whole. It costs only:
    handling           release from bond and re-entry of the returned boxes, per TEU
    admin              contract, checks and paperwork, per deal
    sales it misses    the share of the lot it would have sold to other customers
                       during the loan days ("sell-through"). Of that:
                         lost for good: it loses its gross margin
                         deferred:      it sells after the return, so it waits for its
                                        cash (cost of capital) and takes the price
                                        move over the wait (price-risk charge).
                                        The wait is taken as the whole loan, an upper
                                        bound (a sale due mid-loan waits less).
                       Sell-through is 0 when the distributor holds more of the grade
                       than its other customers will buy in the loan days.
  Not counted: the long stop failing to pay in full (deductible, delay to settle),
  grade or lot quality on the returned boxes, and any credit risk on the plant. Each
  would raise the floor; all are for counsel, underwriters and interviews.

PRICE-RISK CHARGE (public proxy, poc/data/ppi_thermoplastic_resins_monthly.csv)

  The adverse move that one-month changes of the US resin price index exceeded in only
  (1 - confidence) of months, nearest rank, 95% by default. Two biases pull opposite
  ways and neither is measured: the index moves less than one grade's spot price
  (charge too low), and one month is longer than an 11-day wait (charge too high).

Run `(cd poc && python3 -m steadpoc.feeband)`. Output is arithmetic on assumptions,
never a result, a quote or a market price.
"""
import argparse
import math
from dataclasses import dataclass, field, replace

from .economics import SwapCase
from .pricemoves import load_series, months_for_days, moves
from .purchase import PurchaseCase

PUBLISHED_FEE_USD = SwapCase().lender_yield_usd     # $28,000, the worked case
LOW_DOWNTIME_USD = 30_000                           # slide 6 footnote, assumed

STOP = "stop the line"
AIR = "air freight"
BUY = "buy the stock through stead.ai"
BUY_DIRECT = "buy the stock direct"

CLEARS = "clears"
NO_BAND = "no fee clears"
NO_NEED = "no action needed"


def _check_share(name, x):
    if not (isinstance(x, (int, float)) and math.isfinite(x) and 0 <= x <= 1):
        raise ValueError(f"{name} must be between 0 and 1")


def _check_nonneg(name, x):
    if not (isinstance(x, (int, float)) and math.isfinite(x) and x >= 0):
        raise ValueError(f"{name} cannot be negative")


def adverse_move(changes, confidence: float = 0.95) -> float:
    """Price fall (as a positive share) exceeded in only (1 - confidence) of periods.

    Nearest rank on the sorted changes, so the answer is always an observed move.
    A series whose bad tail is a rise still gives 0: a rise is no loss to a seller
    who waits. confidence 0 gives 0 (no charge)."""
    changes = sorted(changes)
    if not changes:
        raise ValueError("need at least one price change")
    if not (isinstance(confidence, (int, float)) and 0 <= confidence < 1):
        raise ValueError("confidence must be at least 0 and below 1")
    if confidence == 0:
        return 0.0
    rank = max(1, math.ceil((1 - confidence) * len(changes)))
    return max(0.0, -changes[rank - 1])


def resin_adverse_move(days: int, confidence: float = 0.95, points=None) -> float:
    """adverse_move on the resin index over `days`, read as whole months (at least 1)."""
    points = load_series() if points is None else points
    return adverse_move([m.change for m in moves(points, months_for_days(days))], confidence)


@dataclass(frozen=True)
class Distributor:
    """The lender's side. EVERY DEFAULT IS INVENTED; replace from an interview."""
    handling_usd_per_teu: float = 100.0      # invented: release and re-entry, per TEU
    admin_usd: float = 2_000.0               # invented: contract and checks, per deal
    sell_through: float = 0.25               # invented: share of the lot it would sell in the loan days
    lost_share: float = 0.5                  # invented: of those sales, share lost for good
    gross_margin: float = 0.06               # invented: distributor margin on a sale
    cost_of_capital: float = 0.08            # the plant's assumed 8% (purchase.py), reused

    def __post_init__(self):
        _check_nonneg("handling", self.handling_usd_per_teu)
        _check_nonneg("admin", self.admin_usd)
        _check_nonneg("cost of capital", self.cost_of_capital)
        _check_share("sell-through", self.sell_through)
        _check_share("lost share", self.lost_share)
        _check_share("gross margin", self.gross_margin)


@dataclass(frozen=True)
class Plant:
    """What the plant can do instead of borrowing."""
    downtime_cost_per_day_usd: float = SwapCase().downtime_cost_per_day_usd
    has_cash: bool = False                   # the loan is for plants that cannot buy
    has_room: bool = False
    knows_holder: bool = False               # could buy direct without stead.ai
    air_possible: bool = True

    def __post_init__(self):
        _check_nonneg("downtime cost a day", self.downtime_cost_per_day_usd)


@dataclass(frozen=True)
class FloorPart:
    label: str
    usd: float


@dataclass(frozen=True)
class Alternative:
    label: str
    cost_usd: float


@dataclass(frozen=True)
class FeeBand:
    swap: SwapCase = field(default_factory=SwapCase)
    plant: Plant = field(default_factory=Plant)
    distributor: Distributor = field(default_factory=Distributor)
    price_risk: float = 0.0        # distributor: adverse move over its wait (share, >= 0)
    plant_price_risk: float = 0.0  # plant: adverse move on its extra lot if it buys
    plant_hold_days: int = 30      # purchase.py's assumed days the plant carries the extra lot

    def __post_init__(self):
        s = self.swap
        if s.notional_usd <= 0 or s.teu <= 0:
            raise ValueError("notional and TEU must be above 0")
        if s.delay_days < 0 or s.safety_stock_days < 0:
            raise ValueError("delay and safety stock cannot be negative")
        _check_nonneg("premium", s.premium_usd)
        _check_nonneg("stead.ai fee rate", s.fee_rate)
        _check_nonneg("air freight cost", s.air_bridge_usd)
        _check_share("price risk", self.price_risk)
        _check_share("plant price risk", self.plant_price_risk)
        if self.plant_hold_days < 0:
            raise ValueError("holding days cannot be negative")

    # Distributor floor
    @property
    def _missed_sales_usd(self) -> float:
        return self.swap.notional_usd * self.distributor.sell_through

    @property
    def floor_parts(self) -> list:
        d, s = self.distributor, self.swap
        lost = self._missed_sales_usd * d.lost_share
        deferred = self._missed_sales_usd - lost
        return [
            FloorPart(f"handling ({s.teu} TEU x ${d.handling_usd_per_teu:,.0f})",
                      s.teu * d.handling_usd_per_teu),
            FloorPart("admin, per deal", d.admin_usd),
            FloorPart(f"margin on sales lost for good ({d.gross_margin:.0%} of ${lost:,.0f})",
                      lost * d.gross_margin),
            FloorPart(f"waiting for cash on deferred sales ({d.cost_of_capital:.0%} a year, "
                      f"{s.loan_days} days, ${deferred:,.0f})",
                      deferred * d.cost_of_capital * s.loan_days / 365),
            FloorPart(f"price risk on deferred sales ({self.price_risk:.1%} of ${deferred:,.0f})",
                      deferred * self.price_risk),
        ]

    @property
    def floor_usd(self) -> float:
        return sum(p.usd for p in self.floor_parts)

    # Plant ceiling
    @property
    def _purchase(self) -> PurchaseCase:
        return PurchaseCase(swap=self.swap, extra_holding_days=self.plant_hold_days,
                            has_cash=self.plant.has_cash, has_room=self.plant.has_room,
                            price_change=-self.plant_price_risk,
                            purchase_fee_rate=self.swap.fee_rate)

    @property
    def alternatives(self) -> list:
        s, p = self.swap, self.plant
        stop = s.downtime_days * p.downtime_cost_per_day_usd
        alts = [Alternative(STOP, stop)]
        if p.air_possible:
            alts.append(Alternative(AIR, s.air_bridge_usd))
        buy = self._purchase
        if not buy.purchase_blockers:
            alts.append(Alternative(BUY, buy.purchase_cost_usd))
            if p.knows_holder:
                direct = replace(buy, purchase_fee_rate=0.0)
                alts.append(Alternative(BUY_DIRECT, direct.purchase_cost_usd))
        return alts

    @property
    def best_alternative(self) -> Alternative:
        """Cheapest alternative; on a tie the first listed (stop, air, buy, direct)."""
        return min(self.alternatives, key=lambda a: a.cost_usd)

    @property
    def other_loan_costs_usd(self) -> float:
        return self.swap.premium_usd + self.swap.fee_usd

    @property
    def ceiling_usd(self) -> float:
        """Most the plant can pay the lender; negative means the loan never pays."""
        return self.best_alternative.cost_usd - self.other_loan_costs_usd

    # The band
    @property
    def status(self) -> str:
        if self.swap.downtime_days == 0:
            return NO_NEED
        return CLEARS if self.floor_usd <= self.ceiling_usd else NO_BAND

    def fee_clears(self, fee_usd: float) -> bool:
        """True if both sides gain (or break even) at this fee."""
        return self.status == CLEARS and self.floor_usd <= fee_usd <= self.ceiling_usd

    @property
    def width_usd(self) -> float:
        return self.ceiling_usd - self.floor_usd

    def annualized(self, fee_usd: float):
        """Simple annual yield on the lent stock, as economics.py; None if 0 loan days."""
        if self.swap.loan_days == 0:
            return None
        return fee_usd / self.swap.notional_usd * 365 / self.swap.loan_days

    def sell_through_breakeven(self, fee_usd: float):
        """Sell-through at which the floor reaches this fee, other inputs held.

        0 means the fee is at or below the fixed costs alone (no fee that low
        clears); None means the floor never reaches the fee, even at 100%."""
        fixed = replace(self, distributor=replace(self.distributor, sell_through=0.0)).floor_usd
        full = replace(self, distributor=replace(self.distributor, sell_through=1.0)).floor_usd
        if fee_usd <= fixed:
            return 0.0
        if full <= fixed or fee_usd > full:
            return None
        return (fee_usd - fixed) / (full - fixed)

    def split(self, fee_usd: float):
        """(plant gain, distributor gain) at this fee, in dollars; either may be negative."""
        return self.ceiling_usd - fee_usd, fee_usd - self.floor_usd


# Plant profiles shown in the report
# (label, plant, does the plant charge itself for price risk on an extra lot?)
PROFILES = [
    ("no cash or room, $180,000 a day", Plant(), True),
    ("no cash or room, $30,000 a day", Plant(downtime_cost_per_day_usd=LOW_DOWNTIME_USD), True),
    ("cash and room, prices the risk", Plant(has_cash=True, has_room=True), True),
    ("cash and room, ignores the risk", Plant(has_cash=True, has_room=True), False),
    ("cash, room, knows holder", Plant(has_cash=True, has_room=True, knows_holder=True), True),
]


def _usd(x) -> str:
    return f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}"


def _pct(x) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def floor_sensitivity(base: FeeBand, sell_through=(0.0, 0.1, 0.25, 0.5, 1.0),
                      margins=(0.03, 0.06, 0.10)):
    """Rows of (sell-through, margin, floor)."""
    rows = []
    for st in sell_through:
        for m in margins:
            d = replace(base.distributor, sell_through=st, gross_margin=m)
            rows.append((st, m, replace(base, distributor=d).floor_usd))
    return rows


def delay_sensitivity(base: FeeBand, delays=(6, 8, 11, 15, 20, 30), points=None,
                      confidence: float = 0.95):
    """Rows of (delay days, floor, ceiling, status, published fee clears?)."""
    rows = []
    for days in delays:
        swap = replace(base.swap, delay_days=days)
        risk = resin_adverse_move(max(days, 1), confidence, points) if confidence else 0.0
        b = replace(base, swap=swap, price_risk=risk)
        rows.append((days, b.floor_usd, b.ceiling_usd, b.status, b.fee_clears(PUBLISHED_FEE_USD)))
    return rows


def report(confidence: float = 0.95, distributor: Distributor = None, points=None) -> str:
    distributor = distributor or Distributor()
    points = load_series() if points is None else points
    swap = SwapCase()
    risk = resin_adverse_move(swap.loan_days, confidence, points) if confidence else 0.0
    plant_risk = resin_adverse_move(30, confidence, points) if confidence else 0.0
    base = FeeBand(swap=swap, distributor=distributor, price_risk=risk,
                   plant_price_risk=plant_risk)
    fee = PUBLISHED_FEE_USD
    lines = [
        "LENDER FEE BAND. SIMULATED: every distributor input is invented; plant inputs "
        "are the deck's assumptions.",
        f"Worked case: {swap.teu} TEU, {_usd(swap.notional_usd)}, {swap.delay_days} days late, "
        f"{swap.safety_stock_days} days of stock. Published lender fee {_usd(fee)} "
        f"({_pct(base.annualized(fee))} a year, simple). Not changed here.",
        f"Price-risk charge: {risk:.1%} (distributor's wait) and {plant_risk:.1%} (plant's "
        f"30-day extra lot), the resin index fall exceeded in {1 - confidence:.0%} of "
        f"periods (public proxy; see module notes).",
        "",
        "Distributor floor (least it can take and still gain by lending), INVENTED inputs:",
    ]
    for p in base.floor_parts:
        lines.append(f"  {p.label:<70} {_usd(p.usd):>9}")
    lines += [f"  {'floor':<70} {_usd(base.floor_usd):>9}  "
              f"({_pct(base.annualized(base.floor_usd))} a year)", ""]

    lines.append(f"Plant ceiling (most it can pay the lender), after premium and stead.ai fee "
                 f"of {_usd(base.other_loan_costs_usd)}:")
    for label, plant, prices_risk in PROFILES:
        b = replace(base, plant=plant, plant_price_risk=plant_risk if prices_risk else 0.0)
        alt = b.best_alternative
        if b.status == CLEARS:
            pg, dg = b.split(fee)
            at = (f"$28k {'clears' if b.fee_clears(fee) else 'outside band'}: "
                  f"plant gains {_usd(pg)}, distributor {_usd(dg)}")
        else:
            at = "the loan does not pay for this plant; it takes its alternative"
        lines.append(f"  {label:<34} best alternative {alt.label} {_usd(alt.cost_usd)}; "
                     f"ceiling {_usd(b.ceiling_usd)}; band {b.status}")
        lines.append(f"  {'':<34} {at}")
    be = base.sell_through_breakeven(fee)
    lines += [
        "",
        "Floor reaches $28k when the distributor would have sold "
        + ("any of the lot" if be == 0 else "more than 100%" if be is None else f"{be:.0%}")
        + " of the lot in the loan days (other inputs held).",
        "",
        "Floor by sell-through and distributor margin (other inputs held):",
        f"  {'sell-through':>12} {'margin':>7} {'floor':>9} {'a year':>7}",
    ]
    for st, m, fl in floor_sensitivity(base):
        lines.append(f"  {st:>12.0%} {m:>7.0%} {_usd(fl):>9} {_pct(base.annualized(fl)):>7}")
    lines += [
        "",
        "By delay (no cash or room, $180,000 a day; price charge re-read per delay):",
        f"  {'delay':>5} {'floor':>9} {'ceiling':>11}  band        $28k clears",
    ]
    for d, fl, ce, st, ok in delay_sensitivity(base, points=points, confidence=confidence):
        lines.append(f"  {d:>4}d {_usd(fl):>9} {_usd(ce):>11}  {st:<11} {'yes' if ok else 'no'}")
    lines += [
        "",
        "Read with care: the floor is built from invented inputs and a resin index proxy;",
        "only a distributor interview can set it. Fixed costs (handling, admin) are spread",
        "over few loan days, so any clearing fee looks large as an annual yield.",
        "Arithmetic on assumptions, not a market price or a quote.",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--confidence", type=float, default=0.95,
                    help="price-risk confidence, 0 for no charge")
    ap.add_argument("--handling", type=float, default=100.0, help="USD per TEU")
    ap.add_argument("--admin", type=float, default=2_000.0, help="USD per deal")
    ap.add_argument("--sell-through", type=float, default=0.25)
    ap.add_argument("--lost-share", type=float, default=0.5)
    ap.add_argument("--margin", type=float, default=0.06)
    a = ap.parse_args(argv)
    d = Distributor(handling_usd_per_teu=a.handling, admin_usd=a.admin,
                    sell_through=a.sell_through, lost_share=a.lost_share,
                    gross_margin=a.margin)
    print(report(a.confidence, d))


if __name__ == "__main__":
    main()
