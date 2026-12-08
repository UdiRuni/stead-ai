"""Demo with a paid hold on port stock (`python3 -m steadpoc.demo --hold`), for the video.

ILLUSTRATIVE. Backlog item "paid hold on port stock", slice (c). The simulation in
`steadpoc.holds` says a hold placed on an early "likely late" signal saves swaps on
short warning, because it keeps stock that would otherwise be gone by the time the
delay is certain. This module walks that story on the demo's one booking, so a
viewer sees it happen once, with the cost, and sees what happens without the hold.

What happens, in order (T is the late shipment's scheduled arrival):

1. T-12 (HoldTerms.hold_lead_days, the deck's design target): an early signal
   estimates the delay. If the estimate outruns the plant's stock (less the
   margin), stead.ai asks the distributor to set identical stock aside, free by T,
   for a fee (0.25% of the held value, invented; no distributor has quoted one).
   No identical stock, no hold, no fee.
2. T-7 (MARKET_SALE_DAY): an INVENTED market event. Another buyer takes the lots
   the hold would set aside, unless they are on hold for this plant. Decisions made
   on or after that day see them gone without a hold. With the brief's timeline
   (match by T-10, bind by T-8) every decision comes before it, so the published
   demo cannot change.
3. The decisive ETA update (`--warning N` days before T, default 12) and the demo
   as before (`steadpoc.demo.build_demo`): loan from 8 days, purchase from 3 days,
   nothing below. A converted hold changes which stock is there, never the
   paperwork: a plant that cannot buy still needs 8 days for the loan, as in
   `steadpoc.holds` (its default; "loan papers during the hold" is not used here).
4. The hold ends: converted if the swap or purchase uses the held lots, released
   otherwise (boxes caught up, too little warning, no cash or room, another lot
   chosen). The fee is paid either way.

The same booking is also run without the hold, with the same market event, and
the screen shows both results side by side.

The hold uses the demo's invented stock; it cannot read a stock feed, because a
feed is one snapshot and the hold needs the stock at T-12 and again later.
Every signal, lot, buyer and fee here is invented. Not an offer; no distributor
has agreed to hold stock.
"""
from dataclasses import dataclass, replace
from html import escape

from .accumulation import Limits
from .demo import (BANNER, COLLATERAL_CASES, LONG_STOP_DAY, NEED_GOODS, ROUTES, CollateralCase, Demo,
                   _days, build_demo, day, demo_stock, render_html, render_text, usd)
from .economics import SwapCase
from .holds import HoldTerms, Shipment, hold_fee_usd, hold_triggered
from .leadtime import Routes
from .matching import Lot, Match, Need, find_match
from .purchase import PurchaseCase

MARKET_SALE_DAY = -7          # INVENTED: another buyer takes the unheld lots on T-7
OTHER_BUYER = "another buyer"

NOT_NEEDED = "not needed"                 # the alert came on or before the early signal
NO_SIGNAL = "not triggered"               # the early estimate stayed inside the stock
NOTHING_TO_HOLD = "no identical stock to hold"
CONVERTED = "converted"
RELEASED = "released"
STATUSES = (NOT_NEEDED, NO_SIGNAL, NOTHING_TO_HOLD, CONVERTED, RELEASED)
FEE_PAID = (CONVERTED, RELEASED)

HOLD_TITLE = "HOLD ON PORT STOCK (invented signal, stock, buyer and fee)"


@dataclass(frozen=True)
class HoldDemo:
    """One booking run with the hold policy, and again without it."""
    case: SwapCase
    terms: HoldTerms
    estimate_days: int              # the early signal's delay estimate at T-12
    sale_day: int                   # the invented market event, days from T
    status: str                     # one of STATUSES
    held: Match | None              # lots set aside at the signal (days counted from the signal)
    taken: tuple[Lot, ...]          # lots the other buyer wants (what a hold would set aside)
    fee_usd: float                  # paid when a hold is placed, converted or released
    reason: str                     # one plain sentence on why the hold ended as it did
    with_hold: Demo                 # the demo as it runs with the hold policy
    without_hold: Demo              # same booking, same market event, no hold

    @property
    def signal_day(self) -> int:
        return -self.terms.hold_lead_days

    @property
    def saved_with(self) -> bool:
        return _goes_ahead(self.with_hold)

    @property
    def saved_without(self) -> bool:
        return _goes_ahead(self.without_hold)

    @property
    def route_cost_usd(self) -> float | None:
        """Cost of the swap or purchase that went ahead with the hold policy, fee excluded."""
        return _route_cost(self.with_hold)

    @property
    def total_cost_usd(self) -> float:
        """Everything the plant pays with the hold policy: route (if any) plus the fee."""
        return (self.route_cost_usd or 0.0) + self.fee_usd


def _goes_ahead(d: Demo) -> bool:
    return d.term_sheet is not None or d.purchase_sheet is not None


def _route_cost(d: Demo) -> float | None:
    if d.term_sheet is not None:
        return d.term_sheet.case.swap_cost_usd
    if d.purchase_sheet is not None:
        return d.purchase_sheet.purchase.purchase_cost_usd
    return None


def _chosen(d: Demo) -> tuple[Lot, ...]:
    if d.term_sheet is not None:
        return d.term_sheet.lots
    if d.purchase_sheet is not None:
        return d.purchase_sheet.lots
    return ()


def decision_day_for(alert_lead: int | None, routes: Routes = ROUTES, match_day: int = -10) -> int | None:
    """Day (from T) on which stock is matched for an alert this many days before T, as
    build_demo decides it: the brief's T-10, or the alert day if later; for a purchase
    the alert day; None when no route is open (or no alert)."""
    if alert_lead is None or alert_lead < routes.purchase_min_lead_days:
        return None
    if alert_lead >= routes.loan_min_lead_days:
        return max(-alert_lead, match_day)
    return -alert_lead


def _shift(lot: Lot, days: int) -> Lot:
    """The same lot seen `days` later: it frees that much sooner (never below 0)."""
    return replace(lot, days_until_available=max(0, lot.days_until_available - days))


def _without(stock: list[Lot], drop: tuple[Lot, ...]) -> list[Lot]:
    """Stock minus these lots, by identity, so two equal-looking lots stay separate."""
    gone = {id(lot) for lot in drop}
    return [lot for lot in stock if id(lot) not in gone]


def build_hold_demo(case: SwapCase = SwapCase(), estimate_days: int | None = None,
                    terms: HoldTerms = HoldTerms(), warning_days: int | None = None,
                    stock: list[Lot] | None = None, sale_day: int = MARKET_SALE_DAY,
                    purchase: PurchaseCase | None = None,
                    collateral: CollateralCase = COLLATERAL_CASES["clean"],
                    arrival=None, long_stop_day: int = LONG_STOP_DAY, limits: Limits = Limits(),
                    other_on_vessel_usd: float = 0.0, routes: Routes = ROUTES) -> HoldDemo:
    """Run the booking with the hold policy and without it. `estimate_days` is the early
    signal's delay estimate (default: the actual delay, a signal that is right).
    `stock` is read at the signal and again at the decision (the demo's convention:
    days count from the day the stock is read); default the demo's invented stock."""
    if estimate_days is None:
        estimate_days = case.delay_days
    if isinstance(estimate_days, bool) or not isinstance(estimate_days, int) or estimate_days < 0:
        raise ValueError("the early estimate must be a whole number of days, 0 or more")
    if isinstance(sale_day, bool) or not isinstance(sale_day, int):
        raise ValueError("the market event day must be a whole number of days from T")
    signal_day = -terms.hold_lead_days
    if not signal_day < sale_day <= 0:
        raise ValueError(f"the market event must fall after the early signal ({day(signal_day)}) "
                         f"and no later than T")
    stock = demo_stock() if stock is None else list(stock)

    def run(lots):
        return build_demo(case, stock=lots, arrival=arrival, long_stop_day=long_stop_day,
                          limits=limits, other_on_vessel_usd=other_on_vessel_usd,
                          purchase=purchase, collateral=collateral, warning_days=warning_days,
                          routes=routes)

    probe = run(stock)                 # validates everything; the alert does not depend on stock
    alert_lead = probe.alert.lead_days if probe.alert else None
    producer, plant, grade, port = NEED_GOODS
    need_at_signal = Need(producer, plant, grade, port, case.teu,
                          days_until_needed=terms.hold_lead_days)       # free by T
    would_hold = find_match(need_at_signal, stock)
    taken = would_hold.lots if would_hold else ()
    decided = decision_day_for(alert_lead, routes)
    after_sale = decided is not None and decided >= sale_day
    without = run(_without(stock, taken) if after_sale else stock)

    def result(status, reason, held=None, fee=0.0, with_hold=without):
        return HoldDemo(case, terms, estimate_days, sale_day, status, held, taken, fee, reason,
                        with_hold, without)

    if alert_lead is not None and alert_lead >= terms.hold_lead_days:
        return result(NOT_NEEDED, f"The delay was certain at {day(-alert_lead)}, on or before the early "
                                  f"signal, so the normal timeline runs and no hold is placed.")
    ship = Shipment(case.delay_days, case.safety_stock_days, estimate_days, need_at_signal, tuple(stock))
    if not hold_triggered(ship, terms):
        return result(NO_SIGNAL, f"The early estimate ({_days(estimate_days)}) stayed inside the plant's "
                                 f"{_days(case.safety_stock_days)} of stock, so no hold was placed and "
                                 f"no fee paid.")
    if would_hold is None:
        return result(NOTHING_TO_HOLD, "No single distributor held enough identical stock free by T at "
                                       "the early signal, so there was nothing to hold and no fee.")
    fee = hold_fee_usd(need_at_signal, terms, case)
    if alert_lead is None:
        return result(RELEASED, "The boxes caught up: the delay stayed inside the plant's stock, so the "
                                "hold was released. The fee is the price of acting on a likely delay.",
                      would_hold, fee)
    if decided is None:
        return result(RELEASED, f"The delay was certain only {_days(alert_lead)} before T, too late for "
                                f"any route, so the hold was released. A hold keeps stock, not time.",
                      would_hold, fee)
    # the held lots stay set aside for this plant; seen on the decision day they free sooner
    kept = tuple(_shift(lot, decided - signal_day) for lot in would_hold.lots)
    # the originals of the held lots are replaced by their held copies, sale or not
    with_hold = run(list(kept) + _without(stock, taken))
    chosen = {id(lot) for lot in _chosen(with_hold)}
    if chosen and chosen <= {id(lot) for lot in kept}:
        how = "a loan" if with_hold.term_sheet is not None else "a purchase"
        return result(CONVERTED, f"The held lots became {how} at {day(decided)}; the fee is paid on top.",
                      would_hold, fee, with_hold)
    if chosen:
        return result(RELEASED, "Other lots covered the need on the day, so the hold was released.",
                      would_hold, fee, with_hold)
    paper = (f" A hold keeps the stock, not the paperwork: the loan still needs "
             f"{_days(routes.loan_min_lead_days)} (assumption)."
             if alert_lead < routes.loan_min_lead_days else "")
    return result(RELEASED, "The stock was kept, but no swap went ahead, so the hold was released." + paper,
                  would_hold, fee, with_hold)


# ---------- rendering ----------

def _lots_text(lots) -> str:
    return "; ".join(f"{lot.distributor}: {lot.teu} TEU, "
                     + ("in bond now" if lot.days_until_available == 0
                        else f"free in {_days(lot.days_until_available)}") for lot in lots)


def _short_outcome(d: Demo) -> str:
    if d.term_sheet is not None:
        return f"swap offered, loan from {d.term_sheet.lender}"
    if d.purchase_sheet is not None:
        return f"plant buys the lots from {d.purchase_sheet.seller}"
    return "no swap. " + d.outcome


def difference_text(h: HoldDemo) -> str:
    """One honest line: did the hold save the swap, cost a fee for nothing, or neither?"""
    if h.saved_with and not h.saved_without:
        return (f"Saved the swap: without it the stock was gone by the decision day. "
                f"Avoids a {usd(h.case.stoppage_cost_usd)} stoppage (assumption)")
    if h.saved_without and not h.saved_with:
        return "Lost the swap the plant would have had without it"   # a guard; tests say it never shows
    why = ("the same stock was still free when the swap was decided" if h.saved_with
           else "no swap either way")
    if h.status in FEE_PAID:
        return f"Cost {usd(h.fee_usd)} and changed nothing: {why}"
    return f"Changed nothing: {why}"


def hold_rows(h: HoldDemo) -> list[tuple[str, str]]:
    """The hold story as (label, value) rows; text and HTML both render this."""
    arrival = h.with_hold.arrival
    c, t = h.case, h.terms
    rows = []
    signal = (f"{day(h.signal_day, arrival)}: early signal estimates {_days(h.estimate_days)} late "
              f"against {_days(c.safety_stock_days)} of stock (signal invented)")
    if h.status == NOT_NEEDED:
        rows.append(("Early signal", f"{day(h.signal_day, arrival)}: not used, the delay was already certain"))
    else:
        rows.append(("Early signal", signal))
    if h.held is not None:
        rows.append(("Hold placed", f"{_lots_text(h.held.lots)}, free by T, set aside for the plant"))
        rows.append(("Hold fee", f"{usd(h.fee_usd)}: {100 * t.hold_fee_rate:.2f}% of the held value "
                                 f"(invented; no distributor has quoted a fee)"))
    if h.taken:
        rows.append(("Market event", f"{day(h.sale_day, arrival)}: {OTHER_BUYER} wants the same stock "
                                     f"({_lots_text(h.taken)}) and gets it unless it is on hold (invented)"))
    rows.append(("Hold", f"{h.status.capitalize()}. {h.reason}"))
    rows.append(("With the hold", _short_outcome(h.with_hold)))
    rows.append(("Without the hold", _short_outcome(h.without_hold)))
    rows.append(("What the hold did", difference_text(h)))
    if h.status in FEE_PAID:
        route = h.route_cost_usd
        if route is not None:
            rows.append(("Cost to the plant", f"{usd(route)} route + {usd(h.fee_usd)} hold fee = "
                                              f"{usd(h.total_cost_usd)}, against a {usd(c.stoppage_cost_usd)} "
                                              f"stoppage (assumptions)"))
        else:
            rows.append(("Cost to the plant", f"{usd(h.fee_usd)} hold fee, for a hold not used"))
    return rows


def render_hold_text(h: HoldDemo) -> str:
    """The demo's text with the hold story right after the banner."""
    body = render_text(h.with_hold).split("\n")
    block = ["", f"0. {HOLD_TITLE}"] + [f"   {label:<18} {value}" for label, value in hold_rows(h)]
    if body and body[0] == BANNER:
        return "\n".join([body[0]] + block + body[1:])
    return "\n".join(block[1:] + [""] + body)


def render_hold_html(h: HoldDemo) -> str:
    """The demo's HTML page with the hold story as a section after the banner."""
    page = render_html(h.with_hold)
    rows = "".join(f"<tr><td>{escape(label)}</td><td>{escape(value)}</td></tr>"
                   for label, value in hold_rows(h))
    section = f'<h2>0. {escape(HOLD_TITLE.capitalize())}</h2><div class="sheet"><table>{rows}</table></div>'
    marker = f'<p class="banner">{escape(BANNER)}</p>'
    if marker in page:
        return page.replace(marker, marker + "\n" + section, 1)
    return page.replace("<main>", "<main>" + section, 1)
