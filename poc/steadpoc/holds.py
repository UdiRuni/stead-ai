"""Paid hold on port stock: does acting on a likely delay save more swaps?

SIMULATED. Asked by Udi via the CEO agent on 2026-11-29 (Product ask "paid hold on
port stock"; slide 8 and the product framework describe it as a direction, not
built). When an early signal says a delay looks likely, the plant pays a small fee
for the distributor to set identical stock aside. When the delay becomes certain
(the decisive ETA update, N days before T), the hold becomes a swap; if the boxes
catch up instead, the hold is released and only the fee is paid.

This module answers the backlog question: swaps saved at 3, 5, 8 and 12 days of
warning with and without holds, and the hold fees paid on holds that were released.

What is public and what is not:

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases):
  the monthly on-time share and average delay of late vessel arrivals, global.

SIMULATED: every shipment and its delay, the safety stock, the distributor stock
  (same models as `simulate.py` and `leadtime.py`), and the early signal.

ASSUMPTIONS that drive the answer, not data (all in `HoldTerms` and `Routes`):

- hold_lead_days 12: the early "likely late" signal comes 12 days before T, the
  deck's design target for an alert. Not measured (DATA_AUDIT.md row D).
- signal_error_sd_days 3: the early signal's estimate of the delay is off by a
  normal error with this spread, in days. Invented; the report shows 0, 2, 3 and 5.
- trigger_margin_days 0: a hold is placed when the estimated delay is more than the
  safety stock minus this margin. A larger margin holds more often.
- hold_fee_rate 0.25%: the fee for one hold, a share of the held stock's value at
  the worked case's $30,000 a TEU. Invented; no distributor has quoted one.
- the stock snapshot: as in `leadtime.py`, a lot counts if it is free by T as seen
  from the moment we act. A hold looks at T-12, so lots freeing in 5 or 12 days
  count; without a hold we look at T-N. The held lot stays set aside until release.
- converting a hold needs the same days as acting without one: a loan by T-8, a
  purchase 3 days. A hold changes which stock is there, not the paperwork. The
  report adds one labelled row where the loan papers are prepared during the hold,
  so a converted hold can bind as a loan on short warning (an assumption to test
  with underwriters and counsel, not a fact).
- two plant types: one with cash and room to buy (both routes), one without (loan
  only), because a hold matters most where only the loan is open.

A hold placed later than the certainty update adds nothing; at 12 days of warning
the hold and no-hold columns are equal by construction (a check, not a finding).

Run: (cd poc && python3 -m steadpoc.holds). Output is simulated, never a result.
"""
import argparse
import random
from dataclasses import dataclass, field, replace

from .backtest import Month, load_months
from .economics import SwapCase
from .leadtime import (LOAN_BINDS, NO_STOCK, NOT_WORTH_IT, PURCHASE_ONLY,
                       TOO_LITTLE_WARNING, Delay, Routes)
from .matching import Need, find_match
from .purchase import PurchaseCase
from .simulate import GRADES, PORTS, Assumptions, _stock

WARNINGS = (3, 5, 8, 12)
SIGNAL_SD_SENSITIVITY = (0, 2, 3, 5)
SAVED = (LOAN_BINDS, PURCHASE_ONLY)


@dataclass(frozen=True)
class HoldTerms:
    hold_lead_days: int = 12          # ASSUMPTION: deck design target, not measured
    signal_error_sd_days: float = 3.0  # ASSUMPTION, invented
    trigger_margin_days: int = 0       # ASSUMPTION
    hold_fee_rate: float = 0.0025      # ASSUMPTION, share of held value, invented
    loan_papers_during_hold: bool = False   # ASSUMPTION, off by default

    def __post_init__(self):
        for name in ("hold_lead_days", "trigger_margin_days"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{name} must be a whole number of days")
        if self.hold_lead_days < 0:
            raise ValueError("hold_lead_days must be 0 or more")
        if isinstance(self.signal_error_sd_days, bool) or self.signal_error_sd_days < 0:
            raise ValueError("signal_error_sd_days must be 0 or more")
        if isinstance(self.hold_fee_rate, bool) or not 0 <= self.hold_fee_rate < 1:
            raise ValueError("hold_fee_rate must be from 0 up to (not including) 1")


@dataclass(frozen=True)
class Shipment:
    """One simulated shipment, late or not, with what the early signal said."""
    delay_days: int                  # 0 = on time
    safety_stock_days: int
    estimated_delay_days: int        # the early signal's estimate, at hold time
    need: Need
    stock: tuple

    def __post_init__(self):
        if self.delay_days < 0 or self.safety_stock_days < 0:
            raise ValueError("delay and safety stock cannot be negative")

    @property
    def outruns_stock(self) -> bool:
        return self.delay_days > self.safety_stock_days

    def as_delay(self) -> Delay:
        return Delay(self.delay_days, self.safety_stock_days, self.need, self.stock)


def held_value_usd(need: Need, swap: SwapCase = SwapCase()) -> float:
    return swap.notional_usd / swap.teu * need.teu


def hold_fee_usd(need: Need, terms: HoldTerms = HoldTerms(), swap: SwapCase = SwapCase()) -> float:
    return held_value_usd(need, swap) * terms.hold_fee_rate


def hold_triggered(s: Shipment, terms: HoldTerms = HoldTerms()) -> bool:
    """The early signal says the delay will outrun the stock (less the margin)."""
    return s.estimated_delay_days > s.safety_stock_days - terms.trigger_margin_days


def _check_warning(warning_days):
    if not isinstance(warning_days, int) or isinstance(warning_days, bool) or warning_days < 0:
        raise ValueError("warning_days must be a whole number of days, 0 or more")


def route_for(d: Delay, warning_days: int, match, loan_ready: bool, can_buy: bool,
              routes: Routes = Routes(), swap: SwapCase = SwapCase(),
              purchase: PurchaseCase = PurchaseCase()) -> str:
    """Which route works for a delay that outruns stock, given the stock found.

    With no hold, `match` is the match seen at T-N and `loan_ready` is N >= the
    loan minimum, and for a plant that can buy this agrees with leadtime.classify
    (a test checks it)."""
    _check_warning(warning_days)
    if d.stockout_days <= 0:
        raise ValueError("only delays that outrun the stock have a route")
    loan_open = loan_ready
    buy_open = can_buy and warning_days >= routes.purchase_min_lead_days
    if not loan_open and not buy_open:
        return TOO_LITTLE_WARNING
    if match is None:
        return NO_STOCK
    case = replace(swap, delay_days=d.delay_days, safety_stock_days=d.safety_stock_days)
    if loan_open and case.swap_is_worth_it:
        return LOAN_BINDS
    if buy_open and replace(purchase, swap=case).purchase_cost_usd < case.stoppage_cost_usd:
        return PURCHASE_ONLY
    return NOT_WORTH_IT


@dataclass(frozen=True)
class Judged:
    """One shipment judged at one amount of warning."""
    without_hold: str | None   # route without a hold (None: did not outrun stock)
    with_hold: str | None      # route with the hold policy
    hold_placed: bool
    hold_released: bool
    fee_usd: float             # paid if a hold was placed, converted or released
    stoppage_usd: float = 0.0  # stoppage cost with no action (worked-case day rate)


def judge(s: Shipment, warning_days: int, can_buy: bool, terms: HoldTerms = HoldTerms(),
          routes: Routes = Routes(), swap: SwapCase = SwapCase(),
          purchase: PurchaseCase = PurchaseCase()) -> Judged:
    _check_warning(warning_days)
    early = terms.hold_lead_days > warning_days
    placed = False
    held = None
    if early and hold_triggered(s, terms):
        held = find_match(replace(s.need, days_until_needed=terms.hold_lead_days), list(s.stock))
        placed = held is not None       # no identical stock, no hold, no fee
    fee = hold_fee_usd(s.need, terms, swap) if placed else 0.0
    if not s.outruns_stock:
        return Judged(None, None, placed, placed, fee)
    d = s.as_delay()
    loan_ready_now = warning_days >= routes.loan_min_lead_days
    seen_now = find_match(replace(s.need, days_until_needed=warning_days), list(s.stock))
    without = route_for(d, warning_days, seen_now, loan_ready_now, can_buy, routes, swap, purchase)
    if placed:
        loan_ready = loan_ready_now or (terms.loan_papers_during_hold
                                        and terms.hold_lead_days >= routes.loan_min_lead_days)
        with_hold = route_for(d, warning_days, held, loan_ready, can_buy, routes, swap, purchase)
    else:
        with_hold = without
    stoppage = replace(swap, delay_days=d.delay_days,
                       safety_stock_days=d.safety_stock_days).stoppage_cost_usd
    return Judged(without, with_hold, placed, False, fee, stoppage)


def draw_shipments(a: Assumptions, terms: HoldTerms = HoldTerms()) -> list:
    """Every simulated shipment in one month, on time or late.

    Same delay, stock and distributor model as simulate.py; its own random stream.
    The stream draws the same numbers whatever the terms, so changing the signal
    error changes only the estimates, not the shipments."""
    rng = random.Random(a.seed)
    out = []
    for _ in range(a.shipments):
        late = rng.random() >= a.on_time_share
        expo = rng.expovariate(1 / a.mean_lateness_days)
        delay = max(1, round(expo)) if late else 0
        safety = max(0, round(rng.gauss(a.mean_safety_stock_days, 6)))
        z = rng.gauss(0, 1)
        estimate = max(0, delay + round(terms.signal_error_sd_days * z))
        producer, plant, grade = rng.choice(GRADES)
        need = Need(producer, plant, grade, rng.choice(PORTS), teu=rng.choice([20, 40]),
                    days_until_needed=0)
        out.append(Shipment(delay, safety, estimate, need, tuple(_stock(rng, a))))
    return out


@dataclass
class Tally:
    shipments: int = 0
    delays: int = 0                 # outrun stock
    saved_without: int = 0
    saved_with: int = 0
    holds: int = 0
    released: int = 0
    fees_released_usd: float = 0.0
    fees_converted_usd: float = 0.0
    extra_stoppage_avoided_usd: float = 0.0
    outcomes_without: dict = field(default_factory=dict)
    outcomes_with: dict = field(default_factory=dict)

    def add(self, j: Judged):
        self.shipments += 1
        self.holds += j.hold_placed
        if j.hold_released:
            self.released += 1
            self.fees_released_usd += j.fee_usd
        elif j.hold_placed:
            self.fees_converted_usd += j.fee_usd
        if j.without_hold is None:
            return
        self.delays += 1
        self.saved_without += j.without_hold in SAVED
        self.saved_with += j.with_hold in SAVED
        if j.with_hold in SAVED and j.without_hold not in SAVED:
            self.extra_stoppage_avoided_usd += j.stoppage_usd
        elif j.without_hold in SAVED and j.with_hold not in SAVED:
            self.extra_stoppage_avoided_usd -= j.stoppage_usd
        self.outcomes_without[j.without_hold] = self.outcomes_without.get(j.without_hold, 0) + 1
        self.outcomes_with[j.with_hold] = self.outcomes_with.get(j.with_hold, 0) + 1

    def merge(self, other: "Tally"):
        for name in ("shipments", "delays", "saved_without", "saved_with", "holds",
                     "released", "fees_released_usd", "fees_converted_usd",
                     "extra_stoppage_avoided_usd"):
            setattr(self, name, getattr(self, name) + getattr(other, name))
        for mine, theirs in ((self.outcomes_without, other.outcomes_without),
                             (self.outcomes_with, other.outcomes_with)):
            for k, v in theirs.items():
                mine[k] = mine.get(k, 0) + v

    @property
    def extra_swaps(self) -> int:
        return self.saved_with - self.saved_without

    @property
    def fees_per_extra_swap_usd(self) -> float | None:
        if self.extra_swaps <= 0:
            return None
        return (self.fees_released_usd + self.fees_converted_usd) / self.extra_swaps

    @property
    def stoppage_avoided_per_extra_swap_usd(self) -> float | None:
        if self.extra_swaps <= 0:
            return None
        return self.extra_stoppage_avoided_usd / self.extra_swaps


def tally(shipments, warning_days: int, can_buy: bool, terms: HoldTerms = HoldTerms(),
          routes: Routes = Routes(), swap: SwapCase = SwapCase(),
          purchase: PurchaseCase = PurchaseCase()) -> Tally:
    t = Tally()
    for s in shipments:
        t.add(judge(s, warning_days, can_buy, terms, routes, swap, purchase))
    return t


@dataclass(frozen=True)
class Study:
    months: tuple            # month labels replayed
    skipped: int
    terms: HoldTerms
    warnings: tuple
    shipments: int
    results: dict            # (warning, can_buy) -> Tally


def study(months, base: Assumptions = Assumptions(), terms: HoldTerms = HoldTerms(),
          routes: Routes = Routes(), warnings=WARNINGS, swap: SwapCase = SwapCase(),
          purchase: PurchaseCase = PurchaseCase()) -> Study:
    """Replay each usable public month (same seeds as backtest.py and leadtime.py)."""
    warnings = tuple(warnings)
    if not warnings:
        raise ValueError("give at least one amount of warning")
    if len(set(warnings)) != len(warnings):
        raise ValueError("amounts of warning must be distinct")
    for w in warnings:
        _check_warning(w)
    results = {(w, cb): Tally() for w in warnings for cb in (True, False)}
    done, skipped, total = [], 0, 0
    for index, m in enumerate(months):
        if not isinstance(m, Month) or not m.usable:
            skipped += 1
            continue
        a = replace(base, on_time_share=m.on_time_share,
                    mean_lateness_days=m.mean_lateness_days, seed=base.seed + index)
        ships = draw_shipments(a, terms)
        total += len(ships)
        for key in results:
            results[key].merge(tally(ships, key[0], key[1], terms, routes, swap, purchase))
        done.append(m.month)
    return Study(tuple(done), skipped, terms, warnings, total, results)


def _pct(n, d):
    return "  n/a" if not d else f"{100 * n / d:4.0f}%"


def _usd(x):
    if x is None:
        return "n/a"
    return f"${x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"${x:,.0f}"


def report(s: Study, papers: Study | None = None, sensitivity: dict | None = None,
           routes: Routes = Routes()) -> str:
    t = s.terms
    lines = [
        "SIMULATED. Paid hold on port stock: swaps saved with and without holds",
        "Public: monthly on-time share and average delay of late vessel arrivals (global,",
        "Sea-Intelligence press releases). SIMULATED: each shipment, its delay, the safety",
        "stock, the distributor stock and the early signal. Assumptions, not evidence.",
        f"Assumed: early signal at T-{t.hold_lead_days}, its delay estimate off by a normal "
        f"error of sd {t.signal_error_sd_days:g} days;",
        f"hold when the estimate passes the safety stock less {t.trigger_margin_days} days; "
        f"fee {100 * t.hold_fee_rate:.2f}% of the held value",
        f"($30,000 a TEU); loan bound by T-{routes.loan_min_lead_days}, purchase needs "
        f"{routes.purchase_min_lead_days} days (not sourced), with or without a hold.",
        "",
    ]
    first = s.results[(s.warnings[0], True)]
    if not s.months or not first.delays:
        lines.append("(no delays that outrun stock in the months replayed)")
        return "\n".join(lines)
    lines += [
        f"months replayed: {len(s.months)} ({s.months[0]} to {s.months[-1]}), "
        f"{s.shipments:,} simulated shipments",
        f"delays that outrun stock: {first.delays:,}",
        "",
        f"{'share of those delays saved by a swap':<40}" + "".join(f"{str(w) + ' days':>11}" for w in s.warnings),
    ]

    def row(label, values):
        return f"{label:<40}" + "".join(f"{v:>11}" for v in values)

    for can_buy, who in ((True, "plant can buy (cash, room)"), (False, "plant cannot buy (loan only)")):
        lines.append(who)
        lines.append(row("  no hold", [_pct(s.results[(w, can_buy)].saved_without,
                                            s.results[(w, can_buy)].delays) for w in s.warnings]))
        lines.append(row("  with holds", [_pct(s.results[(w, can_buy)].saved_with,
                                               s.results[(w, can_buy)].delays) for w in s.warnings]))
        if papers is not None:
            lines.append(row("  with holds, loan papers in the hold", [
                _pct(papers.results[(w, can_buy)].saved_with, papers.results[(w, can_buy)].delays)
                for w in papers.warnings]))
    lines += ["", f"{'holds, per 100 delays that outrun stock':<40}" + "".join(f"{str(w) + ' days':>11}" for w in s.warnings)]
    tb = [s.results[(w, True)] for w in s.warnings]
    lines.append(row("  holds placed", [f"{100 * x.holds / x.delays:.0f}" for x in tb]))
    lines.append(row("  released (boxes caught up)", [f"{100 * x.released / x.delays:.0f}" for x in tb]))
    lines.append(row("  fees on released holds, per delay",
                     [_usd(x.fees_released_usd / x.delays) for x in tb]))
    lines.append(row("  all hold fees, per extra swap (buy)", [_usd(x.fees_per_extra_swap_usd) for x in tb]))
    lines.append(row("  stoppage avoided, per extra swap (buy)",
                     [_usd(x.stoppage_avoided_per_extra_swap_usd) for x in tb]))
    if sensitivity:
        lines += ["", "early signal error (invented), plant can buy, extra swaps per 100 delays"
                  " / released holds per 100 delays:"]
        w0 = next(iter(sensitivity.values())).warnings
        lines.append(f"{'warning':<40}" + "".join(f"{str(w) + ' days':>11}" for w in w0))
        for sd, st in sensitivity.items():
            vals = []
            for w in st.warnings:
                x = st.results[(w, True)]
                vals.append(f"{100 * x.extra_swaps / x.delays:.0f}/{100 * x.released / x.delays:.0f}"
                            if x.delays else "n/a")
            lines.append(row(f"  sd {sd:g} days", vals))
    lines += [
        "",
        "Read: a hold set aside at T-12 keeps lots that are no longer free by T when the",
        "delay is only certain days later, so it turns some 'no stock' cases into swaps.",
        "It does not shorten the paperwork: unless the loan papers are done during the",
        "hold (an assumption, last row), a plant that cannot buy still needs 8 days.",
        "Released holds are the price of acting on a probability; their number is set by",
        "the invented signal error. Stoppage avoided uses the worked case's assumed",
        "$180,000 a day. At 12 days the columns match by construction.",
        "Equal 5 and 8 day columns are an artefact of the invented stock model (lots free",
        "now, in 5 or in 12 days). Holds per 100 delays can pass 100: they include holds on",
        "shipments that never outran stock. Simulated shares, not a forecast;",
        "no distributor has agreed to hold stock or quoted a fee.",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.holds", description=__doc__.splitlines()[0])
    p.add_argument("--hold-lead", type=int, default=HoldTerms.hold_lead_days,
                   help="days before T the early signal comes (default: 12, the deck's target)")
    p.add_argument("--signal-sd", type=float, default=HoldTerms.signal_error_sd_days,
                   help="spread of the early signal's error, days (default: 3, invented)")
    p.add_argument("--margin", type=int, default=HoldTerms.trigger_margin_days,
                   help="hold when the estimate passes the stock less this many days (default: 0)")
    p.add_argument("--fee-rate", type=float, default=HoldTerms.hold_fee_rate,
                   help="hold fee as a share of held value (default: 0.0025, invented)")
    args = p.parse_args(argv)
    try:
        terms = HoldTerms(args.hold_lead, args.signal_sd, args.margin, args.fee_rate)
    except ValueError as e:
        p.error(str(e))
    months = load_months()
    s = study(months, terms=terms)
    papers = study(months, terms=replace(terms, loan_papers_during_hold=True))
    sens = {sd: study(months, terms=replace(terms, signal_error_sd_days=sd))
            for sd in SIGNAL_SD_SENSITIVITY}
    print(report(s, papers, sens))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
