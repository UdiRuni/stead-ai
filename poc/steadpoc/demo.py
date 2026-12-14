"""Demo: one swap, start to finish, on the worked case of the deck and the brief.

ETA updates come in, the alert fires when the delay outruns the plant's stock, the
matcher looks for identical stock at the destination port, and a one-page term
sheet says who lends what, when, and what each party is paid.

ILLUSTRATIVE. The ETA updates and the distributor stock below are invented for
the demo. The money comes from steadpoc.economics.SwapCase, which is the worked
case published in the deck and the brief: assumptions, not data. The long-stop
cover is proposed, its premium is a placeholder, and no insurer is committed.

The term sheet also shows the long-stop date, the pricing method priced by delay
cause from steadpoc.longstopcause (an estimate on assumptions and a public proxy,
shown beside the placeholder, never in the total; the same method and figures as
slide 5 and the brief: a roll prices lower than a delay of unknown cause) and the
per-vessel limit check from steadpoc.accumulation. The long-stop date, the limit,
the vessel and any other exposure on it are assumptions for underwriters to set.
The demo's decisive ETA update says the boxes were rolled to a later ship, so the
roll is priced first; with a feed that names no cause only the cause-unknown figure
shows.

`--video` shows the same demo as four short screens for a screen recording
(steadpoc.demo_video): warning, match, collateral check, short term sheet.

Run:  (cd poc && python3 -m steadpoc.demo)
      (cd poc && python3 -m steadpoc.demo --html out/demo.html)
      (cd poc && python3 -m steadpoc.demo --delay 4)          no alert
      (cd poc && python3 -m steadpoc.demo --arrival 2027-03-01)  calendar dates
      (cd poc && python3 -m steadpoc.demo --long-stop 21)     earlier long stop
      (cd poc && python3 -m steadpoc.demo --vessel-exposure 2500000)  vessel limit full
      (cd poc && python3 -m steadpoc.demo --stock-feed data/sample_stock_feed.csv)
                                              stock read from a feed file (steadpoc.stockfeed)
      (cd poc && python3 -m steadpoc.demo --no-cash)          purchase route blocked
      (cd poc && python3 -m steadpoc.demo --price-change -0.05 --hold-days 60)
      (cd poc && python3 -m steadpoc.demo --collateral pledged)   loan does not bind
      (cd poc && python3 -m steadpoc.demo --warning 3)        3 days of warning: purchase route
      (cd poc && python3 -m steadpoc.demo --hold --warning 3) paid hold placed at T-12 (steadpoc.demo_hold)
      (cd poc && python3 -m steadpoc.demo --video)            four screens, Enter to advance

Before the swap binds, the demo runs the collateral check of steadpoc.collateral
on MOCK documents for the late boxes: the document matches the order, the plant
holds the original, no other lender holds it as security, one lot backs one swap.
`--collateral` picks a mock case (clean, pledged, mismatch, bank-holds,
second-swap, released, and split shipments: split, split-pledged, split-short,
where the late boxes travel under two bills of lading checked together). Every document, bank and pledge is invented; it is a
proposed check, and no register, bank or document system is connected.

The term sheet also sets the loan against buying the same lots outright
(steadpoc.purchase): cost to the plant, what stead.ai earns, and when the loan wins.
Every purchase input (8% a year cost of capital, 30 days held, own room, no spot
premium, no price move, 2% fee) is an assumption, not data. Beside the break-evens,
the row "Past price falls" says how often a public resin price index
(steadpoc.pricemoves, BLS PPI WPU06621201) fell past the price break-even over the
same holding period. It is a proxy for one grade's spot price and a floor, not a
forecast; if the series cannot be read, the row says so and the demo carries on.
On the short-warning purchase sheet there is no loan to compare, so the row
"Price risk" says how often the same index fell over the holding period, and what
the average and the largest past fall would cost on this lot, set against the
stoppage the purchase avoids. Same proxy, same floor, not a forecast.

`--warning N` sets how many days before T the decisive ETA update arrives (default
12, the brief's design target). The routes follow steadpoc.leadtime.Routes, so the
demo and the lead time study agree: with 8 days or more the loan binds as before
(match and bind move up to the alert when it comes later than T-12); with fewer
than 8 the loan cannot bind, and if a purchase still fits (3 days, an assumption,
not sourced) the demo shows a purchase sheet instead: the plant buys the same lots
outright, needs no collateral check and no long stop, and the lots must be free by
T. With less than 3 days nothing is offered. Earlier updates in the invented feed
may alert first when the plant's stock is very thin; the actual alert day is what
counts.
"""
import argparse
import sys
import textwrap
from dataclasses import dataclass, replace
from datetime import date, timedelta
from html import escape
from pathlib import Path

from .accumulation import Book, Decision, Limits, Swap
from .collateral import (CollateralResult, LotRegister, Order, SecurityInterest, TransportDoc,
                         check_collateral, check_split)
from .economics import SwapCase
from .leadtime import Routes
from .longstop import LongStop
from .purchase import PURCHASE, PurchaseCase
from . import longstopcause, pricemoves
from .backtest import load_months
from .matching import Lot, Match, Need, find_match, why_not
from .stockfeed import FeedError, load_feed
from .warning import Alert, EtaUpdate, evaluate

BANNER = "ILLUSTRATIVE CASE: assumptions, not data. Not an offer of insurance."
NO_CAPACITY = ("The long-stop cover is proposed. Its premium is a placeholder, not a price. "
               "No Lloyd's capacity, insurer, distributor or customer is committed today.")
BOOKING = "BK-DEMO-001"
TEMPORARY_STORAGE_LIMIT_DAYS = 90     # customs limit quoted in the brief
VESSEL = "MV DEMO"                    # invented vessel carrying the late boxes
NEED_GOODS = ("SABIC", "Geleen", "PP 575P", "Rotterdam")
LONG_STOP_DAY = LongStop().long_stop_day   # T+30, assumption, as in longstop.py
ROUTES = Routes()                     # loan binds by T-8; a purchase needs 3 days (ASSUMPTION)

# ---------- collateral check before bind (MOCK documents, all invented) ----------

PLANT = "Demo Plant BV"               # invented consignee, as in steadpoc.collateral
DOC_REF = "BL-DEMO-001"               # invented bill of lading for the late boxes
SWAP_ID = "SW-" + BOOKING
TONNES_PER_TEU = 24                   # mock, as steadpoc.collateral (960 t on 40 TEU); not data
OTHER_BANK = "Demo Bank"              # invented


@dataclass(frozen=True)
class CollateralCase:
    """Mock documents for the late boxes, checked before the swap binds. Invented.

    The document starts as a clean copy of the order and these fields change it."""
    note: str
    holder: str | None = None              # who holds the original; None = the plant
    grade: str | None = None               # grade code on the document; None = as ordered
    tonnes_short: float = 0.0              # tonnes missing on the document against the order
    interests: tuple[SecurityInterest, ...] = ()
    earlier_swap: str | None = None        # a live swap already tied to this lot
    parts: int = 1                         # bills of lading the shipment travels under
    offered_parts: int | None = None       # how many of them the plant offers; None = all

    def __post_init__(self):
        if self.tonnes_short < 0:
            raise ValueError("tonnes_short cannot be negative")
        if isinstance(self.parts, bool) or not isinstance(self.parts, int) or self.parts < 1:
            raise ValueError("parts must be a whole number of at least 1")
        if self.offered_parts is not None and not 1 <= self.offered_parts <= self.parts:
            raise ValueError("offered_parts must be between 1 and parts")


def split_ref(i: int) -> str:
    """Invented reference of part i (0 = first) of a split shipment: BL-DEMO-001A, ...B."""
    return f"{DOC_REF}{chr(ord('A') + i)}"


COLLATERAL_CASES = {
    "clean": CollateralCase("the plant holds a clean bill of lading for the late boxes"),
    "pledged": CollateralCase("a bank already holds a pledge over the late boxes",
                              interests=(SecurityInterest(DOC_REF, OTHER_BANK, "bank pledge"),)),
    "mismatch": CollateralCase("the document shows another grade and fewer tonnes",
                               grade="PP 571P", tonnes_short=60),
    "bank-holds": CollateralCase("a bank holds the originals under a letter of credit",
                                 holder=OTHER_BANK,
                                 interests=(SecurityInterest(DOC_REF, OTHER_BANK, "letter of credit"),)),
    "second-swap": CollateralCase("the same lot already backs another live swap",
                                  earlier_swap="SW-EARLIER"),
    "released": CollateralCase("an earlier bank pledge was released at T-20, before the bind",
                               interests=(SecurityInterest(DOC_REF, OTHER_BANK, "bank pledge",
                                                           released_on=-20),)),
    "split": CollateralCase("the late boxes travel under two clean bills of lading, checked together",
                            parts=2),
    "split-pledged": CollateralCase("two bills of lading; a bank holds a pledge over the second",
                                    parts=2, interests=(SecurityInterest(split_ref(1), OTHER_BANK,
                                                                         "bank pledge"),)),
    "split-short": CollateralCase("two bills of lading, but the plant offers only the first",
                                  parts=2, offered_parts=1),
}


def collateral_order(case: SwapCase) -> Order:
    """The plant's order for the late shipment, from the demo's goods. Mock tonnes."""
    producer, plant, grade, _ = NEED_GOODS
    return Order(BOOKING, PLANT, producer, plant, grade, case.teu, case.teu * TONNES_PER_TEU)


def collateral_doc(case: SwapCase, cc: CollateralCase) -> TransportDoc:
    order = collateral_order(case)
    if cc.tonnes_short >= order.tonnes:
        raise ValueError("tonnes_short must leave some tonnes on the document")
    return TransportDoc(DOC_REF, "bill of lading", BOOKING, PLANT, cc.holder or PLANT,
                        order.producer, order.plant, cc.grade or order.grade, order.teu,
                        order.tonnes - cc.tonnes_short, VESSEL)


def split_teu(teu: int, parts: int) -> list[int]:
    """TEU per bill of lading, as even as whole boxes allow, larger parts first."""
    if parts > teu:
        raise ValueError(f"cannot split {teu} TEU over {parts} bills of lading")
    base, extra = divmod(teu, parts)
    return [base + (1 if i < extra else 0) for i in range(parts)]


def collateral_docs(case: SwapCase, cc: CollateralCase) -> list[TransportDoc]:
    """The documents the plant offers for the late boxes. One, unless the case is split."""
    if cc.parts == 1:
        return [collateral_doc(case, cc)]
    order = collateral_order(case)
    sizes = split_teu(order.teu, cc.parts)
    docs = []
    for i, teu in enumerate(sizes):
        last = i == len(sizes) - 1
        tonnes = teu * TONNES_PER_TEU - (cc.tonnes_short if last else 0)
        if tonnes <= 0:
            raise ValueError("tonnes_short must leave some tonnes on the document")
        docs.append(TransportDoc(split_ref(i), "bill of lading", BOOKING, PLANT, cc.holder or PLANT,
                                 order.producer, order.plant, cc.grade or order.grade, teu,
                                 tonnes, VESSEL))
    return docs[:cc.offered_parts or cc.parts]


def run_collateral(case: SwapCase, cc: CollateralCase, bind_day: int) -> CollateralResult:
    """All four checks, on a fresh mock register, as they would run at the bind day."""
    register = LotRegister()
    docs = collateral_docs(case, cc)
    if cc.earlier_swap:
        register.tie(docs[0].doc_ref, cc.earlier_swap)
    if cc.parts == 1:
        return check_collateral(SWAP_ID, collateral_order(case), docs[0], register,
                                list(cc.interests), bind_day)
    return check_split(SWAP_ID, collateral_order(case), docs, register, list(cc.interests), bind_day)


@dataclass(frozen=True)
class Cover:
    """The long-stop terms and the accumulation check for one swap. Assumptions."""
    pricing: LongStop
    vessel: str
    limits: Limits
    other_on_vessel_usd: float        # agreed value of other swaps already on the vessel
    decision: Decision

    @property
    def on_vessel_usd(self) -> float:
        return self.other_on_vessel_usd + self.pricing.agreed_value_usd


def cover_for(case: SwapCase, long_stop_day: int = LONG_STOP_DAY, vessel: str = VESSEL,
              limits: Limits = Limits(), other_on_vessel_usd: float = 0.0) -> Cover:
    """Price the long stop and check the per-vessel limit. Raises ValueError if the
    long stop does not fall after the expected return, or inputs are negative."""
    if other_on_vessel_usd < 0:
        raise ValueError("other exposure on the vessel cannot be negative")
    pricing = LongStop(agreed_value_usd=case.notional_usd, expected_delay_days=case.delay_days,
                       long_stop_day=long_stop_day)
    book = Book(limits=limits)
    if other_on_vessel_usd > 0:
        # the swaps already on this vessel wait for the same boxes' arrival
        book.swaps.append(Swap("OTHER", vessel, other_on_vessel_usd, case.delay_days, long_stop_day))
    swap = Swap(BOOKING, vessel, case.notional_usd, case.delay_days, long_stop_day)
    return Cover(pricing, vessel, limits, other_on_vessel_usd, book.check(swap))


@dataclass(frozen=True)
class Schedule:
    """Days relative to T, the late shipment's scheduled arrival. From the brief."""
    alert: int = -12
    match: int = -10
    bind: int = -8

    def __post_init__(self):
        if not self.alert <= self.match <= self.bind <= 0:
            raise ValueError("schedule must run alert, match, bind, then release at T")


def schedule_for(warning_days: int, base: Schedule = Schedule()) -> Schedule | None:
    """Loan timeline for an alert this many days before T. With the base lead or more,
    match and bind stay where the base puts them (T-10, T-8); with less, the match moves
    up to the alert day and the bind stays. Below the bind lead no loan timeline exists
    and None is returned."""
    if isinstance(warning_days, bool) or not isinstance(warning_days, int) or warning_days < 0:
        raise ValueError("warning_days must be a whole number of days, 0 or more")
    if warning_days < -base.bind:
        return None
    alert = -warning_days
    return Schedule(alert, max(alert, base.match), base.bind)


def decision_day(warning_days: int | None = None) -> int:
    """Day, relative to T, on which stock is matched: the brief's T-10, or the alert
    day when the warning is shorter (a later match, or a purchase decided at the alert)."""
    if warning_days is None:
        return Schedule().match
    schedule = schedule_for(warning_days)
    return schedule.match if schedule else -warning_days


@dataclass(frozen=True)
class PurchaseSheet:
    """The plant buys the matched lots outright because the warning is too short for
    the loan. Assumptions throughout; the release time is not sourced."""
    booking: str
    seller: str
    goods: str
    port: str
    teu: int
    lots: tuple[Lot, ...]
    purchase: PurchaseCase
    warning_days: int          # days before T the alert came
    loan_bind_days: int        # the loan needed this many days
    purchase_days: int         # a purchase needs this many days (assumption)

    @property
    def case(self) -> SwapCase:
        return self.purchase.swap


ROLLED = "rolled"     # delay cause: the boxes were rolled to a later sailing


@dataclass(frozen=True)
class Feed:
    """One ETA update as the tracking provider would send it, plus a note for the screen.
    `cause` is the delay cause the update states, when it states one (ROLLED); None
    means the cause is unknown, and the long stop is then priced as cause unknown."""
    update: EtaUpdate
    note: str
    cause: str | None = None

    def __post_init__(self):
        if self.cause not in (None, ROLLED):
            raise ValueError(f"unknown delay cause {self.cause!r}; known: {ROLLED!r} or None")


@dataclass(frozen=True)
class Step:
    feed: Feed
    alert: Alert | None


@dataclass(frozen=True)
class LotVerdict:
    lot: Lot
    verdict: str            # "chosen", "fits, not chosen" or the reason it does not fit


@dataclass(frozen=True)
class TermSheet:
    booking: str
    lender: str
    goods: str
    port: str
    teu: int
    lots: tuple[Lot, ...]
    case: SwapCase
    schedule: Schedule
    cover: Cover
    purchase: PurchaseCase | None = None    # the same lots bought outright; assumptions
    collateral: CollateralResult | None = None   # check on mock documents before bind
    delay_cause: str | None = None          # from the alerting ETA update; None = unknown

    @property
    def return_day(self) -> int:
        return self.case.delay_days


@dataclass(frozen=True)
class Demo:
    case: SwapCase
    schedule: Schedule
    need: Need
    steps: tuple[Step, ...]
    alert: Alert | None
    verdicts: tuple[LotVerdict, ...]
    match: Match | None
    term_sheet: TermSheet | None
    outcome: str
    arrival: date | None = None
    collateral: CollateralResult | None = None   # set once the check has run (mock documents)
    purchase_sheet: PurchaseSheet | None = None  # short warning: the lots bought outright
    warning_days: int | None = None              # as asked; None = the brief's timeline


def demo_feed(case: SwapCase, schedule: Schedule, lead: int | None = None) -> tuple[Feed, ...]:
    """Three invented ETA updates that end at the case's delay, known at the alert day
    (or `lead` days before T, when given)."""
    lead = -schedule.alert if lead is None else lead
    early, mid = min(2, case.delay_days), min(4, case.delay_days)
    return (
        Feed(EtaUpdate(BOOKING, lead + 8, early), "congestion at the transhipment port"),
        Feed(EtaUpdate(BOOKING, lead + 3, mid), "vessel leaves the transhipment port late"),
        Feed(EtaUpdate(BOOKING, lead, case.delay_days), "boxes rolled to a later ship", ROLLED),
    )


def demo_stock() -> list[Lot]:
    """Invented distributor stock: one clean match and the near misses a matcher must refuse.
    Each lot carries an invented distributor reference (DEMO-...), so the deal pack of
    the default demo has every field it needs; a real feed supplies real references."""
    producer, plant, grade, port = NEED_GOODS
    return [
        Lot("Hub A", producer, plant, "PP 571P", port, 40, lot_id="DEMO-A1"),
        Lot("Hub A", producer, plant, grade, "Antwerp", 40, lot_id="DEMO-A2"),
        Lot("Hub B", producer, plant, grade, port, 40, lot_id="DEMO-B1"),
        Lot("Hub C", producer, "Al Jubail", grade, port, 40, lot_id="DEMO-C1"),
        Lot("Hub C", producer, plant, grade, port, 20, lot_id="DEMO-C2"),
        Lot("Hub D", producer, plant, grade, port, 20, lot_id="DEMO-D1"),
        Lot("Hub D", producer, plant, grade, port, 40, days_until_available=14, lot_id="DEMO-D2"),
    ]


def _verdict(lot: Lot, need: Need, match: Match | None, stock: list[Lot]) -> str:
    reason = why_not(lot, need)
    if reason:
        return reason
    if match and any(lot is chosen for chosen in match.lots):
        return "chosen"
    if match and lot.distributor == match.distributor:
        return "fits, not needed"
    held = sum(l.teu for l in stock if l.distributor == lot.distributor and why_not(l, need) is None)
    if held < need.teu:
        return "too small alone; lots are never combined across distributors"
    return "fits; another distributor covers the need in as few or fewer lots"


def build_demo(case: SwapCase = SwapCase(), schedule: Schedule = Schedule(),
               stock: list[Lot] | None = None, feed: tuple[Feed, ...] | None = None,
               arrival: date | None = None, long_stop_day: int = LONG_STOP_DAY,
               limits: Limits = Limits(), other_on_vessel_usd: float = 0.0,
               purchase: PurchaseCase | None = None,
               collateral: CollateralCase = COLLATERAL_CASES["clean"],
               warning_days: int | None = None, routes: Routes = ROUTES) -> Demo:
    """`purchase` holds the purchase-route assumptions; its `swap` is always replaced
    by `case`, so both routes price the same shipment. `collateral` holds the mock
    documents for the late boxes; the check runs last, just before the swap would bind,
    so a swap already refused for another reason is never checked.

    `warning_days` puts the decisive ETA update that many days before T and sets the
    loan timeline from the day the alert actually fires (`schedule_for`). An alert
    later than the bind day falls to the purchase route when `routes` allows it."""
    if case.delay_days < 0 or case.safety_stock_days < 0:
        raise ValueError("delay_days and safety_stock_days must be non-negative")
    if case.teu <= 0:
        raise ValueError("teu must be positive")
    if long_stop_day <= 0:
        raise ValueError("the long-stop date must fall after T")
    if other_on_vessel_usd < 0:
        raise ValueError("other exposure on the vessel cannot be negative")
    if warning_days is not None:
        schedule_for(warning_days)     # validates
    stock = demo_stock() if stock is None else stock
    if feed is None:
        feed = demo_feed(case, schedule, warning_days)
    producer, plant, grade, port = NEED_GOODS

    steps, alert = [], None
    for item in feed:
        found = evaluate(item.update, case.safety_stock_days)
        steps.append(Step(item, found))
        if found is not None:
            alert = found
            break                      # the first alert starts the search; later updates wait

    if warning_days is not None and alert is not None:
        schedule = schedule_for(alert.lead_days, schedule) or schedule
    # the match is made at schedule.match, so stock must be free within that many days
    need = Need(producer, plant, grade, port, case.teu, days_until_needed=-schedule.match)

    def done(outcome, verdicts=(), match=None, sheet=None, checked=None, bought=None, needed=None):
        return Demo(case, schedule, needed or need, tuple(steps), alert, tuple(verdicts), match,
                    sheet, outcome, arrival, checked, bought, warning_days)

    if alert is None:
        return done("No alert: the plant's stock covers the delay, so nothing is offered.")
    if alert.lead_days < -schedule.bind:
        return _short_warning(case, schedule, routes, alert, need, stock, purchase, done)
    match = find_match(need, stock)
    verdicts = [LotVerdict(lot, _verdict(lot, need, match, stock)) for lot in stock]
    if match is None:
        return done("No swap: no single distributor holds enough identical stock at the port "
                    "in time. The plant is told at once, with the days left to act.", verdicts)
    if not case.swap_is_worth_it:
        return done("No swap: it would cost more than the stoppage it avoids.", verdicts, match)
    if long_stop_day <= case.delay_days:
        return done(f"No swap: the late boxes are expected at T+{case.delay_days}, on or after the "
                    f"long-stop date T+{long_stop_day}, so the return leg cannot be covered.",
                    verdicts, match)
    cover = cover_for(case, long_stop_day, VESSEL, limits, other_on_vessel_usd)
    if not cover.decision.accepted:
        return done("No swap: " + "; ".join(cover.decision.reasons) + ". The assumed limit is "
                    "full, so the cover could not be bound.", verdicts, match)
    checked = run_collateral(case, collateral, schedule.bind)
    if not checked.binds:
        return done("No swap: the late boxes cannot secure the loan, so it does not bind ("
                    + "; ".join(checked.reasons) + "). Buying the lots outright needs no "
                    "such security, so that route stays open if the plant has the cash and "
                    "the room.", verdicts, match, checked=checked)
    purchase = replace(purchase or PurchaseCase(), swap=case)
    cause = steps[-1].feed.cause          # the update that raised the alert
    sheet = TermSheet(BOOKING, match.distributor, f"{producer} {grade}, produced at {plant}",
                      port, case.teu, match.lots, case, schedule, cover, purchase, checked, cause)
    return done("Swap offered: the term sheet below goes to the plant, the distributor and "
                "the underwriter.", verdicts, match, sheet, checked)


def _short_warning(case, schedule, routes, alert, need, stock, purchase, done) -> Demo:
    """The alert came after the loan's bind day. Buying the same lots outright may still
    work: no loan agreement, no collateral check, no long stop; the lots must be free by T."""
    lead = alert.lead_days
    late = (f"Alert came {_days(lead)} before arrival, too late to bind a loan by T{schedule.bind}")
    if lead < routes.purchase_min_lead_days:
        return done(f"{late}, and too late to buy the stock outright (a purchase is assumed to need "
                    f"{_days(routes.purchase_min_lead_days)}). No swap is offered; the plant is told at once.")
    bought_need = replace(need, days_until_needed=lead)     # free by T
    match = find_match(bought_need, stock)
    verdicts = [LotVerdict(lot, _verdict(lot, bought_need, match, stock)) for lot in stock]
    if match is None:
        return done(f"{late}. Nothing to buy either: no single distributor holds enough identical "
                    f"stock at the port free by T. The plant is told at once.", verdicts,
                    needed=bought_need)
    p = replace(purchase or PurchaseCase(), swap=case)
    if p.purchase_blockers:
        return done(f"{late}. Buying the lots outright would be in time, but "
                    + "; ".join(p.purchase_blockers) + ". No swap is offered.", verdicts, match,
                    needed=bought_need)
    if p.purchase_cost_usd >= case.stoppage_cost_usd:
        return done(f"{late}. Buying the lots outright would cost more than the stoppage it avoids. "
                    f"No swap is offered.", verdicts, match, needed=bought_need)
    producer, plant, grade, port = NEED_GOODS
    sheet = PurchaseSheet(BOOKING, match.distributor, f"{producer} {grade}, produced at {plant}",
                          port, case.teu, match.lots, p, lead, -schedule.bind,
                          routes.purchase_min_lead_days)
    return done(f"{late}. The purchase route still works: the plant buys the same lots outright, "
                f"and the purchase sheet below goes to the plant and the distributor.", verdicts,
                match, needed=bought_need, bought=sheet)


# ---------- rendering ----------

def usd(amount: float) -> str:
    return f"${amount:,.0f}"


def day(offset: int, arrival: date | None = None) -> str:
    label = "T" if offset == 0 else f"T{offset:+d}"
    if arrival is None:
        return label
    return f"{label} ({(arrival + timedelta(days=offset)).strftime('%d %b %Y')})"


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def _when_loan_wins(p: PurchaseCase) -> str:
    """Plain list of the break-evens, other inputs held."""
    if p.purchase_blockers:
        return "Here: buying is not possible"
    if p.cheaper_route != PURCHASE:
        fall = p.breakeven_price_fall
        why = (f"the price fall of {-p.price_change:.1%} passes the {fall:.1%} break-even"
               if p.price_change < 0 and fall > 0 else "even with no price move")
        return f"Here, on these assumptions: {why}"
    parts = [f"the price of the extra lot falls more than {p.breakeven_price_fall:.1%} while held"]
    hold = p.breakeven_holding_days
    if hold is not None:
        parts.append(f"it is held longer than {hold:,.0f} days")
    store = p.breakeven_storage_usd_per_teu_day
    if store is not None:
        parts.append(f"outside storage costs more than {usd(store)} per TEU per day")
    parts.append("the plant has no cash or no room for double stock")
    return "If " + ", or ".join(parts) + " (other inputs held)"


PRICE_HISTORY_LABEL = "Past price falls"
_PRICE_SERIES_CACHE: dict = {}


def _price_series():
    """The public resin price series, read once. Returns (points, None) or (None, reason)."""
    if "v" not in _PRICE_SERIES_CACHE:
        try:
            _PRICE_SERIES_CACHE["v"] = (pricemoves.load_series(), None)
        except (OSError, ValueError) as e:
            _PRICE_SERIES_CACHE["v"] = (None, str(e) or type(e).__name__)
    return _PRICE_SERIES_CACHE["v"]


def price_history_text(p: PurchaseCase, points=None) -> str | None:
    """How often the public proxy index fell past this case's price break-even over the
    same holding period. None when it does not apply (no stoppage, buying not possible).
    `points` replaces the stored series (tests); otherwise the repo's file is read."""
    if p.swap.downtime_days == 0 or p.purchase_blockers:
        return None
    fall = p.breakeven_price_fall
    if fall <= 0:
        return ("Not needed here: the loan is cheaper even with no price move, "
                "so a price fall only widens the gap")
    if points is None:
        points, why = _price_series()
        if points is None:
            return f"Not available: the public price series could not be read ({why})"
    try:
        months = pricemoves.months_for_days(p.extra_holding_days)
        ms = pricemoves.moves(points, months)
    except ValueError as e:
        return f"Not available: {e}"
    if not ms:
        return (f"Not available: the series ({len(points)} months) is too short for a "
                f"{_days(p.extra_holding_days)} hold")
    hit = pricemoves.falls_beyond(ms, fall)
    worst = min(ms, key=lambda m: m.change)
    return (f"US thermoplastic resin price index (BLS PPI WPU06621201), "
            f"{points[0].month} to {points[-1].month}: fell more than the {fall:.1%} break-even "
            f"in {len(hit)} of {len(ms)} {months}-month periods ({pricemoves.share(hit, ms):.0%}); "
            f"largest fall {-worst.change:.1%} ({worst.start} to {worst.end}). "
            f"One grade's spot price swings more, so read this as a floor. Not a forecast")


PRICE_RISK_LABEL = "Price risk"


def price_risk_text(p: PurchaseCase, points=None) -> str:
    """The plant's price risk on the extra lot when it must buy (short warning, no loan
    to compare): how the public proxy index moved over the same holding period, and what
    the average and the largest past fall would cost on this lot. `points` replaces the
    stored series (tests). Never raises on a missing or broken series."""
    base = "The plant carries the price of the extra lot while it holds it"
    days = p.extra_holding_days
    if days == 0:
        return base + ": none here, the extra lot is assumed to be used at once (0 holding days)"
    base += f" (about {_days(days)}, assumption)"
    if points is None:
        points, why = _price_series()
        if points is None:
            return f"{base}. Past price moves not available: the public price series could not be read ({why})"
    try:
        months = pricemoves.months_for_days(days)
        ms = pricemoves.moves(points, months)
    except ValueError as e:
        return f"{base}. Past price moves not available: {e}"
    if not ms:
        return (f"{base}. Past price moves not available: the series ({len(points)} months) "
                f"is too short for a {_days(days)} hold")
    lot = p.swap.notional_usd
    head = (f"{base}. US thermoplastic resin price index (BLS PPI WPU06621201), "
            f"{points[0].month} to {points[-1].month}, {months}-month periods: ")
    tail = ". One grade's spot price swings more, so read this as a floor. Not a forecast"
    falls = pricemoves.falls_beyond(ms, 0.0)
    if not falls:
        return head + f"it did not fall in any of {len(ms)} periods" + tail
    avg = sum(-m.change for m in falls) / len(falls)
    worst = min(falls, key=lambda m: m.change)
    worst_usd = lot * -worst.change
    stop = p.swap.stoppage_cost_usd
    if worst_usd < stop:
        against = f"Even the largest is less than the {usd(stop)} stoppage the purchase avoids"
    else:
        against = f"The largest would cost more than the {usd(stop)} stoppage the purchase avoids"
    return (head + f"it fell in {len(falls)} of {len(ms)} ({pricemoves.share(falls, ms):.0%}); "
            f"the average fall was {avg:.1%} (about {usd(lot * avg)} on this {usd(lot)} lot), "
            f"the largest {-worst.change:.1%} ({worst.start} to {worst.end}, about {usd(worst_usd)}). "
            + against + tail)


METHOD_LABEL = "Method estimate"
_MONTHS_CACHE: dict = {}


def _public_months():
    """The public schedule reliability months, read once. Returns (months, None) or (None, reason)."""
    if "v" not in _MONTHS_CACHE:
        try:
            _MONTHS_CACHE["v"] = (load_months(), None)
        except (OSError, ValueError) as e:
            _MONTHS_CACHE["v"] = (None, str(e) or type(e).__name__)
    return _MONTHS_CACHE["v"]


@dataclass(frozen=True)
class CausePrice:
    """The long stop priced for one delay cause by steadpoc.longstopcause. Not a quote."""
    cause: str                 # ROLLED or "unknown"
    chance: float              # chance the boxes pass the long-stop date
    premium_usd: float         # method premium; 0 when the long stop cannot be passed
    declined: bool             # chance over the invented appetite: the rule declines it
    max_chance: float

    def phrase(self) -> str:
        who = "rolled to a later ship, as here" if self.cause == ROLLED else "cause unknown"
        if self.declined:
            return (f"declined if {who} ({self.chance:.1%} chance the boxes pass the long stop, "
                    f"over the {self.max_chance:.0%} appetite, invented)")
        return f"{usd(self.premium_usd)} if {who} ({self.chance:.1%} chance the boxes pass the long stop)"

    def short(self) -> str:
        who = "rolled, as here" if self.cause == ROLLED else "cause unknown"
        return f"declined ({who})" if self.declined else f"{usd(self.premium_usd)} ({who})"


@dataclass(frozen=True)
class MethodEstimate:
    """The long stop priced by delay cause, beside the published placeholder. When the
    public inputs cannot be read, `prices` is empty and `unavailable` says why; the
    demo carries on and the placeholder stands."""
    prices: tuple[CausePrice, ...]
    month: str = ""            # the public reliability month the roll uses
    unavailable: str = ""

    def text(self) -> str:
        if not self.prices:
            return (f"Not available: {self.unavailable}. The placeholder above stands; "
                    f"not in the total")
        src = f"Sea-Intelligence reliability {self.month}" if self.month else "public reliability data"
        return ("; ".join(p.phrase() for p in self.prices)
                + f". Method of longstopcause.py on {src} and a resin price index proxy. "
                  f"Assumptions, not a quote; not in the total")

    def short(self) -> str:
        if not self.prices:
            return "method estimate not available"
        return "method estimate " + ", ".join(p.short() for p in self.prices)


def _cause_price(cause_name, cause, case, long_stop_day, terms, points, max_chance) -> CausePrice:
    chance = longstopcause.chance_of_passing(cause, case.delay_days, long_stop_day)
    if chance <= 0:
        return CausePrice(cause_name, 0.0, 0.0, False, max_chance)
    sev = longstopcause.severity(cause, points, terms, case.delay_days, long_stop_day)
    decision = longstopcause.decide(sev, max_chance)
    return CausePrice(cause_name, sev.chance, sev.premium_usd, decision.declined, max_chance)


def method_estimate(case: SwapCase, long_stop_day: int, bind_lead_days: int,
                    cause: str | None = None, points=None, months=None,
                    max_chance: float = longstopcause.DEFAULT_MAX_CHANCE) -> MethodEstimate:
    """Price the long stop by delay cause (steadpoc.longstopcause), for the term sheet
    and the deal pack. A roll is priced first when the alerting update says the boxes
    were rolled; the cause-unknown figure always shows, so a reader sees the spread.
    `points` and `months` replace the stored public series (tests). Never raises on
    a missing or broken public file; bad case inputs still raise ValueError upstream."""
    if points is None:
        points, why = _price_series()
        if points is None:
            return MethodEstimate((), unavailable=f"the public price series could not be read ({why})")
    if months is None:
        months, why = _public_months()
        if months is None:
            return MethodEstimate((), unavailable=f"the public reliability file could not be read ({why})")
    try:
        rolled = longstopcause.latest_rolled(months)
        terms = longstopcause.SalvageTerms(agreed_value_usd=case.notional_usd, teu=case.teu,
                                           bind_lead_days=bind_lead_days)
        prices = []
        if cause == ROLLED:
            prices.append(_cause_price(ROLLED, rolled, case, long_stop_day, terms, points, max_chance))
        prices.append(_cause_price("unknown", longstopcause.Unknown(rolled.mean_lateness_days),
                                   case, long_stop_day, terms, points, max_chance))
    except ValueError as e:
        return MethodEstimate((), unavailable=str(e) or "the method could not run")
    return MethodEstimate(tuple(prices), rolled.month)


def purchase_cost_text(p: PurchaseCase) -> str:
    """Cost to the plant of buying the lots outright, with each part. Assumptions."""
    move = (usd(p.price_loss_usd) if p.price_loss_usd >= 0
            else f"a gain of {usd(-p.price_loss_usd)}")
    total = (usd(p.purchase_cost_usd) if p.purchase_cost_usd >= 0
             else f"A net gain of {usd(-p.purchase_cost_usd)}")
    return (f"{total}: capital on the extra lot at "
            f"{p.cost_of_capital:.0%} a year for {_days(p.extra_holding_days)} ({usd(p.capital_usd)}), "
            f"storage {usd(p.storage_usd)}, spot premium {usd(p.spot_premium_usd)}, "
            f"price move {move}, stead.ai fee {p.purchase_fee_rate:.1%} "
            f"({usd(p.purchase_fee_usd)}). All assumptions")


def purchase_rows(p: PurchaseCase) -> list[tuple[str, str]]:
    """Rows comparing the loan with buying the same lots outright. Assumptions."""
    if p.swap.downtime_days == 0:
        return [("Route", "No action needed: the plant's stock covers the delay")]
    cost = purchase_cost_text(p)
    if p.purchase_blockers:
        verdict = "Not possible: " + "; ".join(p.purchase_blockers) + ". The loan is the route"
    elif p.cheaper_route == PURCHASE:
        verdict = (f"Buying is cheaper than the {usd(p.loan_cost_usd)} loan on these assumptions; "
                   f"the plant keeps the late boxes as stock and takes the price risk on them")
    else:
        verdict = (f"The {usd(p.loan_cost_usd)} loan is cheaper on these assumptions; "
                   f"buying would cost {usd(p.purchase_cost_usd - p.loan_cost_usd)} more")
    return [
        ("Same lots, bought", "The plant buys the lots and keeps the late boxes as stock; no loan, no long stop"),
        ("Cost to the plant", cost),
        ("Against the loan", verdict),
        ("The loan wins", _when_loan_wins(p)),
    ] + ([(PRICE_HISTORY_LABEL, history)] if (history := price_history_text(p)) else []) + [
        ("stead.ai earns", f"{usd(p.stead_on_loan_usd)} on the loan, {usd(p.stead_on_purchase_usd)} on the purchase"),
    ]


COLLATERAL_SECTION = "Collateral, checked before the swap binds (mock documents)"
COLLATERAL_LABELS = {          # short term-sheet labels for the four checks
    "document matches the order": "Document",
    "plant holds the documents": "Holder",
    "no other lender holds it as security": "Security",
    "lot backs one swap only": "One lot",
}


def collateral_rows(result: CollateralResult, bind_day: int,
                    arrival: date | None = None) -> list[tuple[str, str]]:
    rows = [(COLLATERAL_LABELS[f.check], f"{'Pass' if f.passed else 'FAIL'}: {f.detail}")
            for f in result.findings]
    rows.append(("Checked", f"At {day(bind_day, arrival)}, before bind. A proposed check on "
                            f"invented documents; no register, bank or document system is connected"))
    return rows


def collateral_lines(d: Demo) -> list[str]:
    """The four checks as the screen shows them, step 3 of the demo."""
    r = d.collateral
    head = "LOAN MAY BIND" if r.binds else "LOAN DOES NOT BIND"
    out = [f"3. COLLATERAL CHECK at {day(d.schedule.bind, d.arrival)}, before bind "
           f"(MOCK DOCUMENTS, a proposed check): {head}"]
    out += [f"   [{'pass' if f.passed else 'FAIL'}] {f.check}: {f.detail}" for f in r.findings]
    return out


def term_sheet_rows(sheet: TermSheet, arrival: date | None = None) -> list[tuple[str, list[tuple[str, str]]]]:
    """The term sheet as sections of (label, value) rows; text and HTML both render this."""
    c, s, cv = sheet.case, sheet.schedule, sheet.cover
    ls = cv.pricing
    lots = "; ".join(f"{lot.teu} TEU, " + ("in bond at the port now" if lot.days_until_available == 0
                     else f"free in {lot.days_until_available} days") for lot in sheet.lots)
    return [
        ("Parties", [
            ("Lender", f"{sheet.lender}, a distributor holding bonded stock in {sheet.port}"),
            ("Borrower", "The insured plant. It stays consignee on the late shipment"),
            ("Long-stop cover", "Proposed. No insurer is committed"),
            ("Arranger", "stead.ai, which would act under a broker or coverholder"),
        ]),
        ("Goods", [
            ("Stock lent", f"{sheet.teu} TEU of {sheet.goods}"),
            ("Repaid with", f"The late shipment, booking {sheet.booking}: same producer, plant and grade code"),
            ("Value", f"{usd(c.notional_usd)} (assumption)"),
            ("Lots", lots),
        ]),
    ] + ([(COLLATERAL_SECTION, collateral_rows(sheet.collateral, s.bind, arrival))]
         if sheet.collateral is not None else []) + [
        ("Dates (T is the late shipment's scheduled arrival)", [
            ("Alert", f"{day(s.alert, arrival)}: delay of {c.delay_days} days against "
                      f"{c.safety_stock_days} days of stock"),
            ("Match", day(s.match, arrival)),
            ("Swap bound", day(s.bind, arrival)),
            ("Stock released", f"{day(0, arrival)}: the plant clears it in its own name and pays duty and VAT once"),
            ("Loan repaid", f"{day(sheet.return_day, arrival)}: the late boxes go to the lender's customs "
                            f"warehouse under customs transit (T1), not cleared by the plant"),
            ("Loan length", f"{c.loan_days} days"),
            ("Long-stop date", f"{day(ls.long_stop_day, arrival)}: {_days(ls.long_stop_day - sheet.return_day)} "
                               f"after the expected return (assumption, to be set with underwriters)"),
        ]),
        ("Cost of the swap", [
            ("Lender's yield", f"{usd(c.lender_yield_usd)}, about {c.lender_annualized_yield:.0%} "
                               f"annualised (simple, on {c.loan_days} days)"),
            ("Long-stop premium", f"{usd(c.premium_usd)}, PLACEHOLDER, not yet priced"),
            (METHOD_LABEL, method_estimate(c, ls.long_stop_day, -s.bind, sheet.delay_cause).text()),
            ("stead.ai fee", f"{usd(c.fee_usd)}, {c.fee_rate:.1%} of value"),
            ("Total", usd(c.swap_cost_usd)),
        ]),
        ("Against the alternatives", [
            ("No action", f"Line stops {c.downtime_days} days: {usd(c.stoppage_cost_usd)} at "
                          f"{usd(c.downtime_cost_per_day_usd)} a day (assumption)"),
            ("Partial air freight", f"{usd(c.air_bridge_usd)} (assumption), moves only part of the stock"),
            ("Swap", f"Line stops 0 days: {usd(c.swap_cost_usd)}, "
                     f"{c.loss_reduction_vs(c.air_bridge_usd):.0%} to "
                     f"{c.loss_reduction_vs(c.stoppage_cost_usd):.0%} below the two rows above"),
        ]),
    ] + ([("Or the plant buys the stock outright (assumptions)", purchase_rows(sheet.purchase))]
         if sheet.purchase is not None else []) + [
        ("What makes the return leg safe", [
            ("Boxes lost", "Existing cover: the plant's cargo policy, with the lender named loss payee"),
            ("General Average", "Existing practice: the plant's cargo insurer issues the average guarantee"),
            ("Boxes far later", "New and proposed: pays an agreed value if the late boxes pass the long-stop date"),
            ("Vessel limit", f"{usd(cv.on_vessel_usd)} on {cv.vessel} with this swap, within the "
                             f"{usd(cv.limits.per_vessel_usd)} per-vessel limit (assumption)"),
            ("Customs", f"The late boxes may wait up to {TEMPORARY_STORAGE_LIMIT_DAYS} days in temporary "
                        f"storage before the T1 move; duty and VAT stay suspended"),
            ("Not covered", "Plant default is credit risk: it needs a pledge over the late cargo or trade credit cover"),
        ]),
    ]


PURCHASE_SHEET_TITLE = "PURCHASE SHEET (too little warning for the loan)"


def purchase_sheet_rows(sheet: PurchaseSheet, arrival: date | None = None) -> list[tuple[str, list[tuple[str, str]]]]:
    """The purchase sheet as sections of (label, value) rows; text and HTML both render this."""
    p, c, w = sheet.purchase, sheet.case, sheet.warning_days
    lots = "; ".join(f"{lot.teu} TEU, " + ("in bond at the port now" if lot.days_until_available == 0
                     else f"free in {lot.days_until_available} days") for lot in sheet.lots)
    return [
        ("Route", [
            ("Why not the loan", f"The loan must bind by T-{sheet.loan_bind_days} (loan agreement, collateral "
                                 f"check, long stop). The alert came at {day(-w, arrival)}, {_days(w)} before T"),
            ("Instead", "The plant buys the same lots outright and keeps the late boxes as extra stock "
                        "when they arrive. No loan, no collateral check, no long-stop cover"),
        ]),
        ("Parties", [
            ("Seller", f"{sheet.seller}, a distributor holding bonded stock in {sheet.port}"),
            ("Buyer", "The plant, which needs the cash and the room for double stock"),
            ("Arranger", "stead.ai, paid a fee on the purchase"),
        ]),
        ("Goods", [
            ("Stock bought", f"{sheet.teu} TEU of {sheet.goods}"),
            ("Value", f"{usd(c.notional_usd)} (assumption)"),
            ("Lots", lots),
        ]),
        ("Dates (T is the late shipment's scheduled arrival)", [
            ("Alert and order", f"{day(-w, arrival)}: delay of {c.delay_days} days against "
                                f"{c.safety_stock_days} days of stock"),
            ("Stock released", f"{day(0, arrival)} at the latest: the plant clears it in its own name. "
                               f"A purchase is assumed to need {_days(sheet.purchase_days)} from order "
                               f"to release (not sourced; to ask a distributor)"),
            ("Late boxes", f"{day(c.delay_days, arrival)}: cleared by the plant as extra stock, held about "
                           f"{_days(p.extra_holding_days)} (assumption)"),
        ]),
        ("Cost to the plant (assumptions)", [
            ("Purchase", purchase_cost_text(p)),
            ("Cash tied up", f"{usd(c.notional_usd)} paid for the lots at {day(-w, arrival)}. It comes back "
                             f"as stock: the extra lot is used up about {_days(p.extra_holding_days)} after "
                             f"the late boxes arrive (assumption)"),
            ("stead.ai earns", usd(p.stead_on_purchase_usd)),
            (PRICE_RISK_LABEL, price_risk_text(p)),
        ]),
        ("Against the alternatives", [
            ("No action", f"Line stops {c.downtime_days} days: {usd(c.stoppage_cost_usd)} at "
                          f"{usd(c.downtime_cost_per_day_usd)} a day (assumption)"),
            ("The loan", f"Not possible with {_days(w)} of warning"),
            ("Purchase", f"Line stops 0 days: {usd(p.purchase_cost_usd)}"),
        ]),
    ]


def _lot_line(v: LotVerdict) -> tuple[str, str, str, str]:
    lot = v.lot
    when = "now" if lot.days_until_available == 0 else f"in {lot.days_until_available} days"
    return (lot.distributor, f"{lot.producer} {lot.grade} ({lot.plant}), {lot.port}",
            f"{lot.teu} TEU, {when}", v.verdict)


def _step_line(step: Step, d: Demo) -> tuple[str, str, str]:
    u = step.feed.update
    if step.alert:
        verdict = f"ALERT: line would stop {step.alert.stockout_days} days"
    else:
        verdict = f"no alert: {d.case.safety_stock_days} days of stock cover it"
    return (day(-u.days_before_scheduled_arrival, d.arrival),
            f"ETA now {u.delay_days} days late ({step.feed.note})", verdict)


def render_text(d: Demo) -> str:
    c = d.case
    out = [BANNER, "",
           f"stead.ai demo: one stock swap, booking {BOOKING}",
           f"{c.teu} TEU of {d.need.producer} {d.need.grade} arriving at {d.need.port}. "
           f"The plant holds {c.safety_stock_days} days of stock.", "",
           "1. EARLY WARNING (tracking is bought in; we only decide when a change matters)"]
    for step in d.steps:
        when, what, verdict = _step_line(step, d)
        out.append(f"   {when:<6} {what}")
        out.append(f"          -> {verdict}")
    if d.verdicts:
        out += ["", f"2. MATCH: {d.need.teu} TEU, same producer, plant and grade code, in "
                    f"{d.need.port}, free within {d.need.days_until_needed} days, one distributor"]
        for v in d.verdicts:
            who, what, size, verdict = _lot_line(v)
            out.append(f"   {who:<6} {what:<38} {size:<19} {verdict}")
    if d.collateral:
        out += [""] + collateral_lines(d)
    out += ["", f"RESULT: {d.outcome}"]
    if d.purchase_sheet:
        out += ["", "3. " + PURCHASE_SHEET_TITLE, "=" * 78]
        for title, rows in purchase_sheet_rows(d.purchase_sheet, d.arrival):
            out.append(title.upper())
            out += [f"   {label:<20} {value}" for label, value in rows]
            out.append("")
        out.append("=" * 78)
    if d.term_sheet:
        out += ["", "4. TERM SHEET", "=" * 78]
        for title, rows in term_sheet_rows(d.term_sheet, d.arrival):
            out.append(title.upper())
            out += [f"   {label:<20} {value}" for label, value in rows]
            out.append("")
        out.append("=" * 78)
    out += ["", NO_CAPACITY]
    return "\n".join(out)


_CSS = """
body{font:15px/1.45 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#16233a;background:#f4f5f7;margin:0;padding:24px}
main{max-width:860px;margin:0 auto}
.banner{background:#fff4e5;border:1px solid #e8a23d;color:#6b4300;padding:8px 12px;border-radius:6px;font-weight:600}
h1{font-size:24px;margin:18px 0 4px} h2{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#c2570c;margin:26px 0 8px}
h3{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#5b6780;margin:16px 0 4px}
table{border-collapse:collapse;width:100%;background:#fff} td,th{padding:6px 10px;border-bottom:1px solid #e3e6ec;text-align:left;vertical-align:top}
th{font-size:12px;color:#5b6780} .alert td{background:#fdecea;font-weight:600} .chosen td{background:#e8f5ec;font-weight:600}
.result{background:#16233a;color:#fff;padding:10px 14px;border-radius:6px;margin-top:18px}
.sheet{background:#fff;border:1px solid #cfd5e0;border-radius:8px;padding:6px 20px 16px;margin-top:10px}
.sheet td:first-child{width:170px;color:#5b6780} .total td{font-weight:700;border-top:2px solid #16233a}
.foot{font-size:13px;color:#5b6780;margin-top:18px}
@media print{body{background:#fff;padding:0}.sheet{break-before:page;border:0}}
"""


def render_html(d: Demo) -> str:
    """One self-contained page: no scripts, no external files."""
    e, c = escape, d.case
    h = ["<!doctype html>", '<html lang="en"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>stead.ai demo: one stock swap</title>", f"<style>{_CSS}</style></head><body><main>",
         f'<p class="banner">{e(BANNER)}</p>',
         f"<h1>One stock swap, booking {e(BOOKING)}</h1>",
         f"<p>{c.teu} TEU of {e(d.need.producer)} {e(d.need.grade)} arriving at "
         f"{e(d.need.port)}. The plant holds {c.safety_stock_days} days of stock.</p>",
         "<h2>1. Early warning</h2>",
         "<table><tr><th>Day</th><th>ETA update</th><th>Decision</th></tr>"]
    for step in d.steps:
        cls = ' class="alert"' if step.alert else ""
        h.append(f"<tr{cls}>" + "".join(f"<td>{e(x)}</td>" for x in _step_line(step, d)) + "</tr>")
    h.append("</table>")
    if d.verdicts:
        h += [f"<h2>2. Match</h2><p>Needed: {d.need.teu} TEU, same producer, plant and grade code, in "
              f"{e(d.need.port)}, free within {d.need.days_until_needed} days, from one distributor.</p>",
              "<table><tr><th>Distributor</th><th>Stock</th><th>Size, free</th><th>Verdict</th></tr>"]
        for v in d.verdicts:
            cls = ' class="chosen"' if v.verdict == "chosen" else ""
            h.append(f"<tr{cls}>" + "".join(f"<td>{e(x)}</td>" for x in _lot_line(v)) + "</tr>")
        h.append("</table>")
    if d.collateral:
        r = d.collateral
        h += [f"<h2>3. Collateral check</h2><p>At {e(day(d.schedule.bind, d.arrival))}, before bind. "
              f"Mock documents, a proposed check: "
              f"<strong>{'loan may bind' if r.binds else 'loan does not bind'}</strong>.</p>",
              "<table><tr><th>Check</th><th>Result</th><th>Detail</th></tr>"]
        for f in r.findings:
            cls = "" if f.passed else ' class="alert"'
            h.append(f"<tr{cls}><td>{e(f.check)}</td><td>{'pass' if f.passed else 'FAIL'}</td>"
                     f"<td>{e(f.detail)}</td></tr>")
        h.append("</table>")
    h.append(f'<p class="result">{e(d.outcome)}</p>')
    if d.purchase_sheet:
        h.append(f'<h2>3. {e(PURCHASE_SHEET_TITLE.capitalize())}</h2><div class="sheet">')
        for title, rows in purchase_sheet_rows(d.purchase_sheet, d.arrival):
            h.append(f"<h3>{e(title)}</h3><table>")
            h += [f"<tr><td>{e(label)}</td><td>{e(value)}</td></tr>" for label, value in rows]
            h.append("</table>")
        h.append("</div>")
    if d.term_sheet:
        h.append('<h2>4. Term sheet</h2><div class="sheet">')
        for title, rows in term_sheet_rows(d.term_sheet, d.arrival):
            h.append(f"<h3>{e(title)}</h3><table>")
            for label, value in rows:
                cls = ' class="total"' if label == "Total" else ""
                h.append(f"<tr{cls}><td>{e(label)}</td><td>{e(value)}</td></tr>")
            h.append("</table>")
        h.append("</div>")
    h.append(f'<p class="foot">{e(NO_CAPACITY)}</p></main></body></html>')
    return "\n".join(h)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m steadpoc.demo", description="Walk one stock swap on screen.")
    p.add_argument("--delay", type=int, help="days late (default: the worked case, 11)")
    p.add_argument("--stock-days", type=int, help="plant safety stock in days (default: 5)")
    p.add_argument("--arrival", type=date.fromisoformat, help="scheduled arrival, YYYY-MM-DD, to show calendar dates")
    p.add_argument("--long-stop", type=int, default=LONG_STOP_DAY,
                   help=f"long-stop date in days after T (default: {LONG_STOP_DAY}, an assumption)")
    p.add_argument("--vessel-exposure", type=float, default=0.0,
                   help="agreed value of other swaps already on the same vessel, USD (default: 0)")
    p.add_argument("--stock-feed", type=Path,
                   help="read distributor stock from this CSV (format: poc/STOCK_FEED.md); "
                        "days are counted from the match day of --arrival (T-10, or the alert day when "
                        "--warning is under 10), else the feed's snapshot date")
    p.add_argument("--hold-days", type=int, default=30,
                   help="purchase route: days the extra lot is held (default: 30, an assumption)")
    p.add_argument("--price-change", type=float, default=0.0,
                   help="purchase route: price move on the extra lot while held, -0.05 is a 5%% fall (default: 0)")
    p.add_argument("--storage", type=float, default=0.0,
                   help="purchase route: outside storage, USD per TEU per day (default: 0, own room)")
    p.add_argument("--no-cash", action="store_true", help="purchase route: the plant has no cash or credit for it")
    p.add_argument("--no-room", action="store_true", help="purchase route: the plant has no room for double stock")
    p.add_argument("--collateral", choices=list(COLLATERAL_CASES), default="clean",
                   help="mock documents for the late boxes, checked before bind (default: clean)")
    p.add_argument("--warning", type=int,
                   help="days before arrival the decisive ETA update comes (default: 12, the brief's "
                        "target); under 8 the loan cannot bind and the purchase route is tried")
    p.add_argument("--hold", action="store_true",
                   help="paid hold on port stock (steadpoc.demo_hold): an early signal at T-12 sets "
                        "identical stock aside; an invented buyer takes unheld stock at T-7. Use with "
                        "--warning under 8 to see it matter")
    p.add_argument("--hold-estimate", type=int,
                   help="with --hold: the early signal's delay estimate in days (default: the actual delay)")
    p.add_argument("--html", type=Path, help="also write a self-contained HTML page to this path")
    p.add_argument("--video", action="store_true",
                   help="for a screen recording: the same demo as up to four short screens "
                        "(80 columns, 24 lines each), Enter to advance (steadpoc.demo_video)")
    p.add_argument("--no-pause", action="store_true",
                   help="with --video: print every screen at once, without waiting for Enter")
    args = p.parse_args(argv)
    if args.no_pause and not args.video:
        p.error("--no-pause needs --video")
    if args.video and args.hold:
        p.error("--video shows the main demo; it cannot show the paid hold (--hold)")
    if args.hold_estimate is not None and not args.hold:
        p.error("--hold-estimate needs --hold")
    if args.hold and args.stock_feed:
        p.error("--hold uses the demo's invented stock at T-12 and again later; "
                "it cannot read a one-snapshot --stock-feed")
    case = SwapCase()
    if args.delay is not None:
        case = replace(case, delay_days=args.delay)
    if args.stock_days is not None:
        case = replace(case, safety_stock_days=args.stock_days)
    stock, feed_note = None, None
    if args.stock_feed:
        match_date = (args.arrival + timedelta(days=decision_day(args.warning))
                      if args.arrival else None)
        try:
            report = load_feed(args.stock_feed, match_date)
        except FeedError as err:
            print(f"error: {args.stock_feed}:", file=sys.stderr)
            for problem in err.report.errors:
                print(f"   {problem}", file=sys.stderr)
            return 2
        except (OSError, UnicodeDecodeError) as err:
            print(f"error: cannot read {args.stock_feed}: {err}", file=sys.stderr)
            return 2
        for problem in report.warnings:
            print(f"warning: {args.stock_feed}: {problem}", file=sys.stderr)
        stock = report.lots
        feed_note = (f"Stock read from {args.stock_feed} (snapshot {report.snapshot_date}, "
                     f"counted from {report.match_date}, {len(stock)} lots).")
    try:
        purchase = PurchaseCase(swap=case, extra_holding_days=args.hold_days,
                                price_change=args.price_change, storage_usd_per_teu_day=args.storage,
                                has_cash=not args.no_cash, has_room=not args.no_room)
        if args.hold:
            from . import demo_hold        # imported here: demo_hold builds on this module
            held = demo_hold.build_hold_demo(
                case, estimate_days=args.hold_estimate, warning_days=args.warning,
                purchase=purchase, collateral=COLLATERAL_CASES[args.collateral], arrival=args.arrival,
                long_stop_day=args.long_stop, other_on_vessel_usd=args.vessel_exposure)
            text, page = demo_hold.render_hold_text(held), lambda: demo_hold.render_hold_html(held)
        else:
            demo = build_demo(case, stock=stock, arrival=args.arrival, long_stop_day=args.long_stop,
                              other_on_vessel_usd=args.vessel_exposure, purchase=purchase,
                              collateral=COLLATERAL_CASES[args.collateral], warning_days=args.warning)
            text, page = render_text(demo), lambda: render_html(demo)
            if args.video:
                from . import demo_video     # imported here: demo_video builds on this module
                screens = demo_video.video_screens(demo)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    if args.video:
        pause = not args.no_pause and sys.stdin.isatty()
        demo_video.play(screens, sys.stdout, pause, clear=pause and sys.stdout.isatty())
    else:
        print(text)
    if feed_note:
        print("\n".join(textwrap.wrap(feed_note, 80)) if args.video else feed_note)
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(page(), encoding="utf-8")
        print(f"\nHTML page written to {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
