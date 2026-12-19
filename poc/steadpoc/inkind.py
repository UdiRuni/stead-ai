"""Settle the long stop in kind: when is replacing the stock cheaper than paying cash?

ASSUMPTIONS AND A PUBLIC PROXY, NOT A QUOTE OR A RESULT. Asked by Udi via the CEO
agent on 2026-11-29 (backlog, from the Mize comparison): when the late boxes miss
the long-stop date, compare a cash claim with buying the same stock for the lender
at market price, and report how often in kind costs less, and by how much. Why it
matters to a Lab reviewer: a lower expected claim cost is a direct reason for a
syndicate to write the long stop, and how a claim is settled is a topic to co-design
with claims teams. Nothing here is agreed with any insurer, lender or distributor.

The two ways to settle, on the cover as `longstopcause.py` proposes it:

  Cash:     the insurer pays the lender the agreed value V (fixed at bind, T-8),
            takes title to the late boxes, and sells them when they arrive.
  In kind:  at the long stop the insurer buys the same grade (same producer,
            plant and grade code, the matching rule of `matching.py`) from another
            holder at the port and delivers it to the lender, then takes title to
            the late boxes and sells them, exactly as in cash.

The late boxes are sold the same way in both, so their sale price, resale
discount and storage cancel out of the comparison. What differs is what the
insurer pays at the long stop, and the carry on it until the late boxes are sold:

    replacement R    = V x (1 + index move from bind to long stop) x (1 + spot premium)
                       + TEU x sourcing cost per TEU
    saving of kind   = (V - R) x (1 + cost of capital x (days after the long stop
                       the boxes arrive + sale lag) / 365)

A positive saving means in kind is cheaper. The carry factor uses the expected
arrival day; that is exact because the saving is linear in the day and the
arrival tail is taken as independent of the price index (an assumption).

Three settlement rules are compared, each over every past window of the index:

  1. cash only (the design in `longstopcause.py`);
  2. in kind whenever replacement stock is at the port (else cash);
  3. the insurer's option: in kind only when it is cheaper AND stock is at the port.

Rule 3 can never cost more than cash, by construction; whether a lender would sign
a cover that lets the insurer choose is a question for lenders and counsel. The
option only has value because V is FIXED at bind: if the agreed value were reset to
the market at the long stop, R would equal V x (1 + spot premium) plus sourcing,
never less than V, so in kind would never be cheaper (shown in the report).

Who gains: when the index has fallen, cash pays the lender more than its stock is
now worth; in kind gives the lender back the same quantity of the same grade it
lent. So most of the insurer's saving is the lender's windfall under cash, not new
value. The report states that amount separately so nobody reads it as free money.

PUBLIC: the resin price index (BLS PPI WPU06621201 via `pricemoves.py`; all
thermoplastic resins, US, monthly; a proxy that moves less than one grade's spot
price, which here cuts both ways: fewer deep falls, so a lower share of in-kind
wins, but also smaller rises, so a milder stress on rule 2), and the month's
on-time share and lateness (Sea-Intelligence, via `longstopcause.py`).
INVENTED: spot premium (3%), sourcing cost ($150 per TEU), the chance that
identical stock is at the port at the long stop (75%), and everything
`longstopcause.py` marks invented. In a port-wide disruption, stock is least likely
to be free exactly when the long stop pays; the availability grid shows that.

Run `(cd poc && python3 -m steadpoc.inkind)`.
"""
import argparse
import math
import statistics
from dataclasses import dataclass
from pathlib import Path

from . import longstopcause as lc
from . import pricemoves

DEFAULT_SPOT_PREMIUM = 0.03          # invented: a quick spot buy above the index
DEFAULT_SOURCING_PER_TEU = 150.0     # invented: release, haulage to the lender, handling
DEFAULT_AVAILABILITY = 0.75          # invented: identical stock free at the long stop
AVAILABILITY_GRID = (0.25, 0.50, 0.75, 1.00)
SPOT_PREMIUM_GRID = (0.0, 0.03, 0.06)
MAX_LISTED = 6


def _finite(name, x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number")


@dataclass(frozen=True)
class InKindTerms:
    spot_premium: float = DEFAULT_SPOT_PREMIUM
    sourcing_usd_per_teu: float = DEFAULT_SOURCING_PER_TEU
    availability: float = DEFAULT_AVAILABILITY

    def __post_init__(self):
        _finite("spot_premium", self.spot_premium)
        _finite("sourcing_usd_per_teu", self.sourcing_usd_per_teu)
        _finite("availability", self.availability)
        if not 0 <= self.spot_premium < 1:
            raise ValueError("spot premium must be at least 0 and below 1 (100%)")
        if self.sourcing_usd_per_teu < 0:
            raise ValueError("sourcing cost cannot be negative")
        if not 0 <= self.availability <= 1:
            raise ValueError("availability must be between 0 and 1")


# ---------------------------------------------------------------- arithmetic
def _check_change(price_change):
    _finite("price_change", price_change)
    if price_change <= -1:
        raise ValueError("price change must be above -100%")


def _check_days(days_after):
    _finite("days_after_long_stop", days_after)
    if days_after < 0:
        raise ValueError("days after the long stop cannot be negative")


def replacement_cost(salvage: lc.SalvageTerms, terms: InKindTerms, price_change: float) -> float:
    """What the insurer pays at the long stop to give the lender the same stock."""
    _check_change(price_change)
    return (salvage.agreed_value_usd * (1 + price_change) * (1 + terms.spot_premium)
            + salvage.teu * terms.sourcing_usd_per_teu)


def carry_factor(salvage: lc.SalvageTerms, days_after_long_stop: float) -> float:
    """1 + carry on a sum paid at the long stop until the late boxes are sold."""
    _check_days(days_after_long_stop)
    return 1 + salvage.cost_of_capital * (days_after_long_stop + salvage.sale_lag_days) / 365


def saving(salvage: lc.SalvageTerms, terms: InKindTerms, price_change: float,
           days_after_long_stop: float) -> float:
    """Cash net loss minus in-kind net loss, for one claim (positive = in kind cheaper)."""
    r = replacement_cost(salvage, terms, price_change)
    return (salvage.agreed_value_usd - r) * carry_factor(salvage, days_after_long_stop)


def breakeven_change(salvage: lc.SalvageTerms, terms: InKindTerms):
    """Index move from bind to long stop below which in kind is cheaper (e.g. -0.04
    means the index must fall by more than 4%). None if in kind can never be
    cheaper (sourcing alone costs at least the agreed value)."""
    fixed = salvage.teu * terms.sourcing_usd_per_teu / salvage.agreed_value_usd
    if fixed >= 1:
        return None
    return (1 - fixed) / (1 + terms.spot_premium) - 1


def floating_value_saving(salvage: lc.SalvageTerms, terms: InKindTerms, price_change: float,
                          days_after_long_stop: float) -> float:
    """Saving of in kind if the agreed value were reset to the market at the long
    stop instead of fixed at bind. Never above 0 (spot premium and sourcing >= 0)."""
    reset_value = salvage.agreed_value_usd * (1 + price_change)
    r = replacement_cost(salvage, terms, price_change)
    return (reset_value - r) * carry_factor(salvage, days_after_long_stop)


def window_months(salvage: lc.SalvageTerms, long_stop_day: int) -> int:
    """Months of the index from bind (value fixed) to the long stop (in kind bought)."""
    return pricemoves.months_for_days(salvage.bind_lead_days + long_stop_day)


# ---------------------------------------------------------------- comparison
@dataclass(frozen=True)
class Comparison:
    cause: object
    delay_days: int
    long_stop_day: int
    chance: float                     # chance the long stop pays (longstopcause)
    cash_usd: float                   # expected net loss if it pays, cash only
    mean_days_after: float            # expected arrival after the long stop
    months: int                       # index window used (bind to long stop)
    windows_capped: bool              # window longer than the series
    changes: tuple                    # index moves over that window, every past start
    savings: tuple                    # saving of in kind per move (before availability)
    breakeven: object                 # index move below which in kind is cheaper, or None
    salvage: lc.SalvageTerms
    terms: InKindTerms

    @property
    def n(self) -> int:
        return len(self.changes)

    @property
    def share_cheaper(self) -> float:
        """Share of past windows in which in kind cost less than cash."""
        return sum(1 for s in self.savings if s > 0) / self.n

    @property
    def mean_saving_always(self) -> float:
        """Expected saving of rule 2 (in kind whenever stock is free); can be negative."""
        return self.terms.availability * statistics.fmean(self.savings)

    @property
    def mean_saving_option(self) -> float:
        """Expected saving of rule 3 (insurer's option); never negative."""
        return self.terms.availability * statistics.fmean(max(0.0, s) for s in self.savings)

    @property
    def always_usd(self) -> float:
        return self.cash_usd - self.mean_saving_always

    @property
    def option_usd(self) -> float:
        return self.cash_usd - self.mean_saving_option

    @property
    def option_share_of_cash(self) -> float:
        return self.mean_saving_option / self.cash_usd if self.cash_usd > 0 else 0.0

    @property
    def mean_saving_when_cheaper(self) -> float:
        wins = [s for s in self.savings if s > 0]
        return statistics.fmean(wins) if wins else 0.0

    @property
    def worst_always_usd(self) -> float:
        """Extra cost of rule 2 over cash in the worst past window, stock free (<= 0 means cheaper)."""
        return -min(self.savings)

    @property
    def worst_change(self) -> float:
        return max(self.changes)

    @property
    def lender_windfall_forgone_usd(self) -> float:
        """Expected cash the lender would have got above its stock's market value at
        the long stop, in the windows where the option settles in kind."""
        v = self.salvage.agreed_value_usd
        return self.terms.availability * statistics.fmean(
            max(0.0, -v * c) if s > 0 else 0.0 for c, s in zip(self.changes, self.savings))

    def premium(self, net_loss_usd: float) -> float:
        return self.chance * net_loss_usd / self.salvage.target_loss_ratio

    @property
    def premium_cash(self) -> float:
        return self.premium(self.cash_usd)

    @property
    def premium_option(self) -> float:
        return self.premium(self.option_usd)


def compare(cause, points, salvage: lc.SalvageTerms = lc.SalvageTerms(),
            terms: InKindTerms = InKindTerms(), delay_days: int = lc.DEFAULT_DELAY,
            long_stop_day: int = lc.DEFAULT_LONG_STOP) -> Comparison:
    """Cash against in kind for one cause. Raises ValueError if the long stop can
    never be passed for this cause (nothing to settle) or the series is bad."""
    points = pricemoves.validate(points)
    sev = lc.severity(cause, points, salvage, delay_days, long_stop_day)
    months = window_months(salvage, long_stop_day)
    longest = len(points) - 1
    use = min(months, longest)
    changes = tuple(mv.change for mv in pricemoves.moves(points, use))
    savings = tuple(saving(salvage, terms, c, sev.mean_days_after) for c in changes)
    return Comparison(cause, delay_days, long_stop_day, sev.chance, sev.expected.total_usd,
                      sev.mean_days_after, months, months > longest, changes, savings,
                      breakeven_change(salvage, terms), salvage, terms)


# ---------------------------------------------------------------- report
def _money(x: float) -> str:
    return f"-${-x:,.0f}" if x < -0.5 else f"${x:,.0f}"


def _breakeven_line(be) -> str:
    if be is None:
        return "In kind is never cheaper: sourcing alone costs at least the agreed value."
    if be < 0:
        return f"In kind is cheaper when the index falls by more than {-be:.1%} from bind to the long stop."
    return "In kind is cheaper whenever the index falls at all (no spot premium or sourcing cost)."


def report(points=None, months=None, salvage: lc.SalvageTerms = lc.SalvageTerms(),
           terms: InKindTerms = InKindTerms(), disruption: lc.Disruption = lc.Disruption(),
           delay_days: int = lc.DEFAULT_DELAY, long_stop_day: int = lc.DEFAULT_LONG_STOP,
           price_error: str = "") -> str:
    head = ["SETTLE THE LONG STOP IN KIND OR IN CASH. ASSUMPTIONS AND A PUBLIC PROXY, "
            "NOT A QUOTE OR A RESULT."]
    if points is None:
        return "\n".join(head + ["Not available: " + (price_error or "no price series") +
                                 ". The comparison needs the resin price index."])
    points = pricemoves.validate(points)
    rolled = lc.latest_rolled(months)
    v = salvage.agreed_value_usd
    be = breakeven_change(salvage, terms)
    m = window_months(salvage, long_stop_day)
    L = head + [
        f"Public: resin price index ({pricemoves.SERIES_LABEL}), {points[0].month} to "
        f"{points[-1].month}; on-time share and lateness (Sea-Intelligence, {rolled.month}).",
        f"Invented: spot premium {terms.spot_premium:.0%}, sourcing ${terms.sourcing_usd_per_teu:,.0f}/TEU, "
        f"identical stock free at the long stop {terms.availability:.0%} of the time; "
        "and the invented inputs of longstopcause.py.",
        "",
        f"Agreed value ${v:,.0f} for {salvage.teu} TEU, fixed at bind T-{salvage.bind_lead_days}. "
        f"Long stop T+{long_stop_day}: in kind buys at the market {salvage.bind_lead_days + long_stop_day} "
        f"days after bind, read as {m} month(s) of the index.",
        "The late boxes are taken and sold the same way under both rules, so only the",
        "payment at the long stop and its carry differ.",
        _breakeven_line(be),
        "",
        "PART 1. Expected net loss if the long stop pays, by settlement rule, by cause",
        "cause                                  chance  cash only  in kind if free  insurer's option  saving",
    ]
    comps = []
    for c in lc.causes(rolled, disruption):
        try:
            comps.append(compare(c, points, salvage, terms, delay_days, long_stop_day))
        except ValueError as e:
            if "never passed" not in str(e):
                raise
            L.append(f"{lc._label(c):<39}never passes the long stop; nothing to settle")
    for k in comps:
        L.append(f"{lc._label(k.cause):<39}{k.chance:>5.1%}  {_money(k.cash_usd):>9}  "
                 f"{_money(k.always_usd):>15}  {_money(k.option_usd):>16}  {k.option_share_of_cash:>6.1%}")
    if comps:
        k = comps[0]
        cheaper = [ch for ch, s in zip(k.changes, k.savings) if s > 0]
        L += ["",
              f"Past {k.months}-month windows of the index: {k.n}. In kind was cheaper in "
              f"{sum(1 for s in k.savings if s > 0)} ({k.share_cheaper:.0%}), by "
              f"{_money(k.mean_saving_when_cheaper)} on average when it was "
              f"({k.mean_saving_when_cheaper / v:.1%} of value), before availability.",
              f"Largest index rise over the window {k.worst_change:+.1%}: settling in kind "
              f"regardless would have cost {_money(k.worst_always_usd)} more than cash on that claim."]
        if cheaper:
            L.append(f"Deepest fall {min(cheaper):+.1%}: in kind saved "
                     f"{_money(max(k.savings))} ({max(k.savings) / v:.1%} of value) on that claim.")
        if any(x.windows_capped for x in comps):
            L.append("Note: the window is longer than the series; the longest available was used.")
        L += ["",
              f"Who gains: in the windows where the option settles in kind, cash would have paid the",
              f"lender {_money(k.lender_windfall_forgone_usd)} per claim on average (after availability) above",
              f"what its stock was then worth. In kind returns the same {salvage.teu} TEU it lent. The",
              f"insurer's {_money(k.mean_saving_option)} saving is that windfall less the spot premium and",
              f"sourcing, plus the carry on the smaller payment: a transfer from the lender, not new value."]
        fl = max(floating_value_saving(salvage, terms, ch, k.mean_days_after) for ch in k.changes)
        L.append(f"If the agreed value floated with the market at the long stop, in kind would never be"
                 f" cheaper (best case {_money(fl)}): the option needs a value fixed at bind.")

    L += ["", f"PART 2. Premium at a {salvage.target_loss_ratio:.0%} target loss ratio, cash only "
          "against the insurer's option (method, not a quote)",
          "cause                                  cash only   option   change"]
    for k in comps:
        ch = (k.premium_option / k.premium_cash - 1) if k.premium_cash > 0 else 0.0
        L.append(f"{lc._label(k.cause):<39}{_money(k.premium_cash):>9}  {_money(k.premium_option):>8}  {ch:>+6.1%}")
    for k in comps:
        if k.chance > lc.DEFAULT_MAX_CHANCE:
            L.append(f"{lc._label(k.cause)}: declined at T+{long_stop_day} by the invented "
                     f"{lc.DEFAULT_MAX_CHANCE:.0%} appetite in longstopcause.py; shown for comparison.")

    base = next((k for k in comps if isinstance(k.cause, lc.Rolled)), comps[0] if comps else None)
    if base is not None:
        L += ["", f"PART 3. Saving of the insurer's option as a share of the cash net loss, "
              f"{lc._label(base.cause)}",
              "identical stock free at the long stop:  " + "".join(f"{a:>7.0%}" for a in AVAILABILITY_GRID)]
        for sp in SPOT_PREMIUM_GRID:
            cells = []
            for a in AVAILABILITY_GRID:
                t = InKindTerms(sp, terms.sourcing_usd_per_teu, a)
                cells.append(f"{compare(base.cause, points, salvage, t, delay_days, long_stop_day).option_share_of_cash:>7.1%}")
            L.append(f"spot premium {sp:>3.0%}                      " + "".join(cells))
        L.append("by long stop (spot premium and availability as above):")
        for d in lc.LONG_STOP_DAYS:
            if d <= delay_days:
                continue
            k = compare(base.cause, points, salvage, terms, delay_days, d)
            L.append(f"  T+{d}: {k.months}-month window, in kind cheaper in {k.share_cheaper:.0%} of "
                     f"windows, option saves {k.option_share_of_cash:.1%} of the cash net loss")

    L += ["",
          "Read with care: the spot premium, sourcing cost and availability are invented, and in",
          "a port-wide event identical stock is least likely to be free when the long stop pays.",
          "The index is a proxy for one grade: a grade's spot price swings more, which would make",
          "in kind win more often and lose more when it is forced. Whether a lender accepts the",
          "insurer's choice of cash or kind is for lenders, counsel and claims teams.",
          "Simulated arithmetic, not a quote, not a result."]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="steadpoc.inkind", description=__doc__.splitlines()[0])
    ap.add_argument("--delay", type=int, default=lc.DEFAULT_DELAY, help="expected delay, days (default 11)")
    ap.add_argument("--long-stop", type=int, default=lc.DEFAULT_LONG_STOP, help="long-stop day after T (default 30)")
    ap.add_argument("--spot-premium", type=float, default=DEFAULT_SPOT_PREMIUM,
                    help="replacement bought above the index (invented, 0.03)")
    ap.add_argument("--sourcing", type=float, default=DEFAULT_SOURCING_PER_TEU,
                    help="USD per TEU to release and deliver replacement stock (invented, 150)")
    ap.add_argument("--availability", type=float, default=DEFAULT_AVAILABILITY,
                    help="chance identical stock is free at the long stop (invented, 0.75)")
    ap.add_argument("--price-file", type=Path, default=pricemoves.DATA_FILE)
    a = ap.parse_args(argv)
    try:
        terms = InKindTerms(a.spot_premium, a.sourcing, a.availability)
        lc._check_dates(a.delay, a.long_stop)
    except ValueError as e:
        ap.error(str(e))
    try:
        points = pricemoves.load_series(a.price_file)
    except (OSError, ValueError) as e:
        print(report(None, price_error=str(e)))
        return 1
    print(report(points, None, lc.SalvageTerms(), terms, lc.Disruption(), a.delay, a.long_stop))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
