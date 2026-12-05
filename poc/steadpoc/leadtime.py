"""Warning lead time: what still works with 3, 5, 8 or 12 days of notice?

SIMULATED. Asked by the CEO agent on 2026-11-28 (outside-reader question 1): the deck
targets an alert at T-12 and a bind at T-8, but carriers often flag a missed
connection only 48 to 72 hours before arrival. This module shows, for the delays
that outrun a plant's stock, the share where a loan still binds, the share where
only the purchase route still works, and the share where nothing works, at each
amount of warning.

What is public and what is not:

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases):
  the monthly on-time share and average delay of late vessel arrivals, global.

SIMULATED (steadpoc.simulate.Assumptions and the routes below): every shipment and
  its delay, the plant's safety stock, the distributors' stock, and how many days
  each route needs.

ASSUMPTIONS that drive the answer, not data:

- loan_min_lead_days 8: the loan must be bound by T-8 (the brief's timeline: alert
  T-12, match T-10, bind T-8; the same 8 days as `simulate.py` and the demo). The
  8 days cover the loan agreement, the collateral check and binding the long stop.
- purchase_min_lead_days 3: buying lots already bonded at the port needs no loan
  agreement, no collateral check and no long stop, only an order, payment and
  release. 3 days is not sourced; the report shows 1, 2, 3 and 5 days beside it.
- the plant has the cash and the room to buy (see `purchase.py`); without them the
  purchase route is closed and only the loan column counts.
- stock must be free by T, the original arrival date (as in `simulate.py`); a lot
  that frees later is "available too late". This is strict: a plant with 5 days of
  stock could take a lot a few days after T.
- second view (backlog item "warning lead time (b)", 2026-12-05): a lot that frees
  after T but no later than the day the line would stop (T plus the plant's safety
  stock days) also counts, because the plant runs on its own stock until then. The
  route deadlines still count back from T (loan bound by T-8, purchase 3 days before
  T), which is cautious: the plant really has until the stop date. The swap and
  purchase costs are kept as in the strict view (a later lot means a shorter loan,
  so this does not flatter the cost). Lots free on the stop date itself count; the
  handover on that day is assumed to be in time.

Each delay is drawn once (delay, stock days, grade, port, distributor snapshot) and
then judged at every amount of warning, so the columns differ only by the warning.

Run: (cd poc && python3 -m steadpoc.leadtime). Output is simulated, never a result.
"""
import argparse
import random
from dataclasses import dataclass, field, replace

from .backtest import Month, load_months
from .economics import SwapCase
from .matching import Need, find_match
from .purchase import PurchaseCase
from .simulate import GRADES, PORTS, Assumptions, _stock

WARNINGS = (3, 5, 8, 12)
PURCHASE_MIN_SENSITIVITY = (1, 2, 3, 5)
SENSITIVITY_WARNINGS = (2, 3, 5)      # 48 to 72 hours is 2 to 3 days

LOAN_BINDS = "loan binds"
PURCHASE_ONLY = "purchase only"
TOO_LITTLE_WARNING = "too little warning for either route"
NO_STOCK = "no identical stock free in time"
NOT_WORTH_IT = "costs more than the stoppage"
OUTCOMES = (LOAN_BINDS, PURCHASE_ONLY, TOO_LITTLE_WARNING, NO_STOCK, NOT_WORTH_IT)
LABELS = {LOAN_BINDS: "loan binds", PURCHASE_ONLY: "only the purchase works",
          TOO_LITTLE_WARNING: "too little warning", NO_STOCK: "no stock free by T",
          NOT_WORTH_IT: "costs more than stoppage"}


@dataclass(frozen=True)
class Routes:
    loan_min_lead_days: int = 8        # brief timeline, bind by T-8
    purchase_min_lead_days: int = 3    # ASSUMPTION, not sourced

    def __post_init__(self):
        for name in ("loan_min_lead_days", "purchase_min_lead_days"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(f"{name} must be a whole number of days, 0 or more")


@dataclass(frozen=True)
class Delay:
    """One delay that outruns the plant's stock, with the stock it could be matched to."""
    delay_days: int
    safety_stock_days: int
    need: Need                 # days_until_needed is set per warning
    stock: tuple

    @property
    def stockout_days(self) -> int:
        return self.delay_days - self.safety_stock_days


def days_stock_may_free(d: Delay, warning_days: int, until_stop: bool = False) -> int:
    """Latest day, counted from the alert, on which a lot may free and still count.

    Strict view: T, the original arrival date (warning_days). With until_stop, the
    day the line would stop: T plus the plant's safety stock days."""
    return warning_days + (d.safety_stock_days if until_stop else 0)


def classify(d: Delay, warning_days: int, routes: Routes = Routes(),
             swap: SwapCase = SwapCase(), purchase: PurchaseCase = PurchaseCase(),
             until_stop: bool = False) -> str:
    """Which route still works for this delay with this many days of warning.

    until_stop=False (default, as published): stock must be free by T.
    until_stop=True: stock that frees before the line stops also counts."""
    if not isinstance(warning_days, int) or isinstance(warning_days, bool) or warning_days < 0:
        raise ValueError("warning_days must be a whole number of days, 0 or more")
    if not isinstance(until_stop, bool):
        raise ValueError("until_stop must be True or False")
    if d.stockout_days <= 0:
        raise ValueError("only delays that outrun the stock are classified")
    if warning_days < min(routes.loan_min_lead_days, routes.purchase_min_lead_days):
        return TOO_LITTLE_WARNING
    match = find_match(replace(d.need, days_until_needed=days_stock_may_free(d, warning_days, until_stop)),
                       list(d.stock))
    if match is None:
        return NO_STOCK
    case = replace(swap, delay_days=d.delay_days, safety_stock_days=d.safety_stock_days)
    if warning_days >= routes.loan_min_lead_days and case.swap_is_worth_it:
        return LOAN_BINDS
    if (warning_days >= routes.purchase_min_lead_days
            and replace(purchase, swap=case).purchase_cost_usd < case.stoppage_cost_usd):
        return PURCHASE_ONLY
    if warning_days < routes.purchase_min_lead_days:
        return TOO_LITTLE_WARNING      # stock is there, but only the (closed) loan fits
    return NOT_WORTH_IT


def draw_delays(a: Assumptions) -> list:
    """The delays that outrun stock in one simulated month.

    Same delay, stock and distributor model as simulate.run, but its own random
    stream: every delay draws its grade and stock snapshot, so counts are close to,
    not equal to, the backtest's alerts."""
    rng = random.Random(a.seed)
    out = []
    for _ in range(a.shipments):
        if rng.random() < a.on_time_share:
            continue
        delay = max(1, round(rng.expovariate(1 / a.mean_lateness_days)))
        safety = max(0, round(rng.gauss(a.mean_safety_stock_days, 6)))
        if delay <= safety:
            continue
        producer, plant, grade = rng.choice(GRADES)
        need = Need(producer, plant, grade, rng.choice(PORTS), teu=rng.choice([20, 40]),
                    days_until_needed=0)
        out.append(Delay(delay, safety, need, tuple(_stock(rng, a))))
    return out


@dataclass(frozen=True)
class MonthCounts:
    month: str
    delays: int
    counts: dict = field(default_factory=dict)    # warning -> {outcome: n}


@dataclass(frozen=True)
class Study:
    months: tuple
    skipped: tuple
    routes: Routes
    warnings: tuple
    until_stop: bool = False

    @property
    def delays(self) -> int:
        return sum(m.delays for m in self.months)

    def total(self, warning: int, outcome: str) -> int:
        return sum(m.counts[warning][outcome] for m in self.months)

    def share(self, warning: int, outcome: str) -> float | None:
        return self.total(warning, outcome) / self.delays if self.delays else None

    def month_range(self, warning: int, outcome: str):
        """Lowest and highest monthly share, over months with at least one delay."""
        shares = [m.counts[warning][outcome] / m.delays for m in self.months if m.delays]
        return (min(shares), max(shares)) if shares else None


def count(delays, warnings=WARNINGS, routes: Routes = Routes(), swap: SwapCase = SwapCase(),
          purchase: PurchaseCase = PurchaseCase(), until_stop: bool = False) -> dict:
    out = {}
    for w in warnings:
        c = dict.fromkeys(OUTCOMES, 0)
        for d in delays:
            c[classify(d, w, routes, swap, purchase, until_stop)] += 1
        out[w] = c
    return out


def study(months, base: Assumptions = Assumptions(), routes: Routes = Routes(),
          warnings=WARNINGS, swap: SwapCase = SwapCase(),
          purchase: PurchaseCase = PurchaseCase(), until_stop: bool = False) -> Study:
    """Replay each usable public month (same seeds as backtest.py).

    until_stop=True judges the same draws, but lets stock that frees before the line
    stops count (see the module notes)."""
    warnings = tuple(warnings)
    if not warnings:
        raise ValueError("give at least one amount of warning")
    if len(set(warnings)) != len(warnings):
        raise ValueError("amounts of warning must be distinct")
    done, skipped = [], []
    for index, m in enumerate(months):
        if not isinstance(m, Month) or not m.usable:
            skipped.append(m)
            continue
        a = replace(base, on_time_share=m.on_time_share,
                    mean_lateness_days=m.mean_lateness_days, seed=base.seed + index)
        delays = draw_delays(a)
        done.append(MonthCounts(m.month, len(delays),
                                count(delays, warnings, routes, swap, purchase, until_stop)))
    return Study(tuple(done), tuple(skipped), routes, warnings, until_stop)


def _pct(x):
    return "  n/a" if x is None else f"{100 * x:4.0f}%"


def _range(lo_hi):
    if lo_hi is None:
        return "n/a"
    lo, hi = lo_hi
    return f"{100 * lo:.0f}-{100 * hi:.0f}%"


def _swap_share(s: Study, w: int) -> float | None:
    if not s.delays:
        return None
    return s.share(w, LOAN_BINDS) + s.share(w, PURCHASE_ONLY)


def until_stop_lines(strict: Study, late: Study) -> list:
    """Second view: the same delays, with stock that frees before the line stops."""
    if strict.warnings != late.warnings or strict.delays != late.delays or strict.routes != late.routes:
        raise ValueError("compare two studies of the same delays, routes and warnings")
    if strict.until_stop or not late.until_stop:
        raise ValueError("first study must be strict (free by T), second must count stock until the stop")
    lines = ["", "if a lot that frees after T but before the line stops also counts",
             "(T plus the plant's own stock days; deadlines still count back from T):",
             "share of those delays    " + "".join(f"  {w:>2d} days" for w in late.warnings)]
    if not late.delays:
        return lines + ["(no delays that outrun stock in the months replayed)"]
    for outcome, label in ((LOAN_BINDS, "loan binds"), (PURCHASE_ONLY, "only the purchase works"),
                           (NO_STOCK, "no stock before the stop")):
        lines.append(f"{label:<24} " + "".join(f"  {_pct(late.share(w, outcome)):>7}"
                                               for w in late.warnings))
    lines.append(f"{'a swap of some kind':<24} " + "".join(
        f"  {_pct(_swap_share(late, w)):>7}" for w in late.warnings))
    lines.append(f"{'gain over free by T':<24} " + "".join(
        f"  {_points(_swap_share(late, w) - _swap_share(strict, w)):>7}" for w in late.warnings))
    lines += ["The gain is lots that were only late for the strict rule. What is left under",
              "\"no stock\" is no single distributor holding enough of the identical grade at",
              "the port in time; more warning helps that only while lots are still freeing."]
    return lines


def _points(x: float) -> str:
    return f"{100 * x:+.0f} pt"


def report(s: Study, base: Assumptions = Assumptions(), sensitivity: dict | None = None,
           until_stop: Study | None = None) -> str:
    r = s.routes
    lines = [
        "SIMULATED. Warning lead time: what still works with less notice?",
        "Public: monthly on-time share and average delay of late vessel arrivals",
        "(global, Sea-Intelligence press releases). SIMULATED: each shipment, its delay,",
        "the safety stock and the distributor stock. Assumptions, not evidence.",
        f"Assumed: loan bound by T-{r.loan_min_lead_days} (brief timeline); purchase needs "
        f"{r.purchase_min_lead_days} days (not sourced);",
        "plant has cash and room to buy; stock must be free by T.",
        "",
    ]
    if not s.months or not s.delays:
        lines.append("(no delays that outrun stock in the months replayed)")
        return "\n".join(lines)
    lines += [
        f"months replayed: {len(s.months)} ({s.months[0].month} to {s.months[-1].month}), "
        f"{base.shipments} simulated shipments each",
        f"delays that outrun stock: {s.delays}",
        "",
        "share of those delays    " + "".join(f"  {w:>2d} days" for w in s.warnings),
    ]
    for outcome in OUTCOMES:
        if outcome == NOT_WORTH_IT and not any(s.total(w, outcome) for w in s.warnings):
            continue
        lines.append(f"{LABELS[outcome]:<24} " + "".join(f"  {_pct(s.share(w, outcome)):>7}"
                                                       for w in s.warnings))
    lines.append("")
    lines.append(f"{'a swap of some kind':<24} " + "".join(
        f"  {_pct(_swap_share(s, w)):>7}" for w in s.warnings))
    lines.append(f"{'loan binds, by month':<24} " + "".join(
        f"  {_range(s.month_range(w, LOAN_BINDS)):>7}" for w in s.warnings))
    if sensitivity:
        first = next(iter(sensitivity.values()))
        lines += ["", "only the purchase works, by the days a purchase needs (unsourced):",
                  f"{'warning':<24} " + "".join(f"  {w:>2d} days" for w in first.warnings)]
        for days, st in sensitivity.items():
            label = f"purchase needs {days} day{'s' if days != 1 else ''}"
            lines.append(f"{label:<24} " + "".join(
                f"  {_pct(st.share(w, PURCHASE_ONLY)):>7}" for w in st.warnings))
    if until_stop is not None:
        lines += until_stop_lines(s, until_stop)
    lines += [
        "",
        "Read: with less than 8 days of warning the loan cannot bind, so only the purchase",
        "route is left, and only for plants with cash and room. Fewer lots are free in time",
        "as warning shrinks; how many is set by the invented stock model in simulate.py",
        "(lots free now, in 5 or in 12 days). Simulated shares, not a forecast; the real warning a tracking",
        "provider gives on a rolled box is not measured here (DATA_AUDIT.md row D).",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.leadtime", description=__doc__.splitlines()[0])
    p.add_argument("--loan-min", type=int, default=Routes.loan_min_lead_days,
                   help="days of warning a loan needs (default: 8, the brief's T-8 bind)")
    p.add_argument("--purchase-min", type=int, default=Routes.purchase_min_lead_days,
                   help="days of warning a purchase needs (default: 3, an assumption)")
    args = p.parse_args(argv)
    try:
        routes = Routes(args.loan_min, args.purchase_min)
    except ValueError as e:
        p.error(str(e))
    months = load_months()
    s = study(months, routes=routes)
    sens = {d: study(months, routes=replace(routes, purchase_min_lead_days=d),
                     warnings=SENSITIVITY_WARNINGS)
            for d in PURCHASE_MIN_SENSITIVITY}
    late = study(months, routes=routes, until_stop=True)
    print(report(s, sensitivity=sens, until_stop=late))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
