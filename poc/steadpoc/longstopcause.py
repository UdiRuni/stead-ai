"""Long stop priced by delay cause, with net salvage when the long stop pays.

ASSUMPTIONS AND A PUBLIC PROXY, NOT A QUOTE. Asked by the CEO agent on 2026-12-09
(backlog, from docs/application/underwriter_qa.md questions 2 and 3, PR 10): an
underwriter will say "at T-12 the box is already late, so you insure a burning
house", and "if you pay on day 31 and the ship docks on day 35, who owns the cargo,
and what do you lose?". This module answers both with arithmetic an underwriter can
replace input by input. Do not quote any output as a price or a result. The
published worked case keeps its $16,000 placeholder (`economics.py`).

What is insured is the tail, not the known delay. At bind the plant expects its
boxes at T + delay (11 days in the worked case). The long stop pays only if they
have still not arrived by the long-stop date (T+30, assumption). So the question is
the chance of a FURTHER slip of (long stop - delay) days, and that depends on why
the boxes are late:

1. Rolled to the next sailing (`Rolled`). The new date is the next vessel's
   schedule; the open risk is that vessel's own lateness. PUBLIC inputs: the
   month's on-time share and the average delay of late vessels (Sea-Intelligence,
   poc/data/schedule_reliability_monthly.csv). MODEL ASSUMPTION: on time with the
   on-time share, else late by an exponential amount with the month's mean, the
   same shape `simulate.py` uses. A roll is known at bind from the new booking.

2. Disruption: vessel casualty, arrest, strike, rerouting (`Disruption`). No
   public figure we can store gives the spread of such delays, so the shape is
   INVENTED: a Lomax (Pareto II) tail, which is fat (the longer it has run, the
   longer it is expected to run), with a shape and a mean extra delay. The report
   shows a grid, never one number, and the four sub-causes share one model because
   we have no data to tell them apart.

3. Cause unknown (`Unknown`): the method in `longstop.py` (exponential with the
   month's mean, no on-time share), for comparison.

Underwriting rule, proposed: decline a cause whose chance of passing the long stop
is over `max_chance` (10%, an invented appetite); the plant can still buy the stock
outright (`purchase.py`), which needs no long stop.

Net salvage, proposed design (underwriter_qa.md question 2): when the long stop
pays the agreed value, title to the late boxes passes to the insurer, which sells
them when they arrive. Total loss of the boxes is not this cover's risk (the plant's
cargo policy pays it, the lender as loss payee). So the insurer's net loss is

    agreed value - what the boxes fetch + storage until sold + carry on the claim

    what the boxes fetch = agreed value x (1 + price move) x (1 - resale discount)
    price move           = resin price index from bind (T-8) to sale, PUBLIC PROXY
                           (BLS PPI WPU06621201 via `pricemoves.py`; all
                           thermoplastic resins, US, monthly; a floor, since one
                           grade's spot price swings more)
    storage              = TEU x rate x days from arrival to sale     (assumptions)
    carry                = agreed value x cost of capital x days from payment to sale

By default a price RISE is not credited to the insurer (conservative; who keeps
an upside is for counsel and underwriters to word). `credit_rises=True` shows the
other choice. The arrival day after the long stop is spread by the cause's own
tail, so a fat tail costs twice: it passes the long stop more often and, when it
does, the boxes come later, so carry and the price window are longer.

    premium = chance of passing x expected net loss if it passes / target loss ratio

Run `(cd poc && python3 -m steadpoc.longstopcause)`. Assumptions in `SalvageTerms`
and the cause classes. Output is arithmetic on assumptions and a proxy, not a quote.
"""
import argparse
import math
import statistics
from dataclasses import dataclass
from pathlib import Path

from . import pricemoves
from .backtest import load_months
from .economics import SwapCase
from .longstop import LongStop

DEFAULT_LONG_STOP = LongStop().long_stop_day          # T+30, assumption
DEFAULT_DELAY = SwapCase().delay_days                  # 11, worked case
DEFAULT_MAX_CHANCE = 0.10                              # invented appetite
EXCESS_CAP_DAYS = 365        # arrival spread is followed this far past the long stop
LONG_STOP_DAYS = (30, 45, 60)
DISRUPTION_SHAPES = (1.5, 2.0, 3.0)
DISRUPTION_MEANS = (7.0, 14.0, 28.0)


def _finite(name, x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number")


# ---------------------------------------------------------------- delay causes
@dataclass(frozen=True)
class Rolled:
    """Box rolled to the next sailing; the open risk is that vessel's lateness."""
    on_time_share: float            # public, 0 to 1
    mean_lateness_days: float       # public, average delay of late vessels
    month: str = ""                 # data month, for the report

    name = "rolled to next sailing"

    def __post_init__(self):
        _finite("on_time_share", self.on_time_share)
        _finite("mean_lateness_days", self.mean_lateness_days)
        if not 0 <= self.on_time_share <= 1:
            raise ValueError("on_time_share must be between 0 and 1")
        if self.mean_lateness_days <= 0:
            raise ValueError("mean_lateness_days must be above 0")

    def survival(self, extra_days: float) -> float:
        """P(the boxes slip MORE than `extra_days` beyond the expected date)."""
        if extra_days < 0:
            return 1.0
        return (1 - self.on_time_share) * math.exp(-extra_days / self.mean_lateness_days)


@dataclass(frozen=True)
class Disruption:
    """Casualty, arrest, strike or rerouting: a fat (Lomax) tail. INVENTED shape."""
    shape: float = 2.0              # invented; lower = fatter; must be above 1
    mean_extra_days: float = 14.0   # invented; mean further slip from the expected date

    name = "disruption"

    def __post_init__(self):
        _finite("shape", self.shape)
        _finite("mean_extra_days", self.mean_extra_days)
        if self.shape <= 1:
            raise ValueError("shape must be above 1 (at 1 or below the mean is infinite)")
        if self.mean_extra_days <= 0:
            raise ValueError("mean_extra_days must be above 0")

    @property
    def scale(self) -> float:
        return self.mean_extra_days * (self.shape - 1)

    def survival(self, extra_days: float) -> float:
        if extra_days < 0:
            return 1.0
        return (1 + extra_days / self.scale) ** -self.shape


@dataclass(frozen=True)
class Unknown:
    """Cause unknown: the `longstop.py` method (exponential, no on-time share)."""
    mean_lateness_days: float
    tail_stretch: float = 1.0

    name = "cause unknown (longstop.py)"

    def __post_init__(self):
        _finite("mean_lateness_days", self.mean_lateness_days)
        _finite("tail_stretch", self.tail_stretch)
        if self.mean_lateness_days <= 0 or self.tail_stretch <= 0:
            raise ValueError("mean_lateness_days and tail_stretch must be above 0")

    def survival(self, extra_days: float) -> float:
        if extra_days < 0:
            return 1.0
        return math.exp(-extra_days / (self.mean_lateness_days * self.tail_stretch))


def _check_dates(delay_days, long_stop_day):
    for n, v in (("delay_days", delay_days), ("long_stop_day", long_stop_day)):
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError(f"{n} must be a whole number of days")
    if delay_days < 0:
        raise ValueError("delay_days cannot be negative")
    if long_stop_day <= delay_days:
        raise ValueError("the long stop must fall after the expected return date")


def chance_of_passing(cause, delay_days: int = DEFAULT_DELAY,
                      long_stop_day: int = DEFAULT_LONG_STOP) -> float:
    """P(boxes expected at T+delay are still not in by T+long stop)."""
    _check_dates(delay_days, long_stop_day)
    return cause.survival(long_stop_day - delay_days)


def excess_after_long_stop(cause, delay_days: int = DEFAULT_DELAY,
                           long_stop_day: int = DEFAULT_LONG_STOP,
                           cap_days: int = EXCESS_CAP_DAYS) -> list:
    """Given the long stop is passed: [(whole days after the long stop the boxes
    arrive, probability)], days 1 to cap. Day k holds arrivals in (k-1, k], counted
    at k (the later end, so carry is not understated). Whatever lies beyond the cap
    is put on the cap day. Empty if the long stop cannot be passed."""
    _check_dates(delay_days, long_stop_day)
    if isinstance(cap_days, bool) or not isinstance(cap_days, int) or cap_days < 1:
        raise ValueError("cap_days must be a whole number of at least 1")
    gap = long_stop_day - delay_days
    s0 = cause.survival(gap)
    if s0 <= 0:
        return []
    out, prev = [], s0
    for k in range(1, cap_days + 1):
        s = cause.survival(gap + k) if k < cap_days else 0.0
        out.append((k, max(0.0, (prev - s) / s0)))
        prev = s
    return out


def tail_beyond(cause, delay_days, long_stop_day, cap_days=EXCESS_CAP_DAYS) -> float:
    """Share of passing cases that arrive more than `cap_days` after the long stop."""
    gap = long_stop_day - delay_days
    s0 = cause.survival(gap)
    return cause.survival(gap + cap_days - 1) / s0 if s0 > 0 else 0.0


# ---------------------------------------------------------------- salvage
@dataclass(frozen=True)
class SalvageTerms:
    agreed_value_usd: float = SwapCase().notional_usd   # worked case, $1.2M
    teu: int = SwapCase().teu                            # 40
    bind_lead_days: int = 8          # agreed value fixed at bind, T-8 (brief)
    sale_lag_days: int = 14          # invented: arrival to sale
    storage_usd_per_teu_day: float = 10.0   # invented
    cost_of_capital: float = 0.08    # assumption, as purchase.py
    resale_discount: float = 0.02    # invented: quick sale to a distributor
    credit_rises: bool = False       # conservative default
    target_loss_ratio: float = LongStop().target_loss_ratio   # 60%, assumption

    def __post_init__(self):
        _finite("agreed_value_usd", self.agreed_value_usd)
        if self.agreed_value_usd <= 0:
            raise ValueError("agreed value must be above 0")
        for n in ("teu", "bind_lead_days", "sale_lag_days"):
            v = getattr(self, n)
            if isinstance(v, bool) or not isinstance(v, int):
                raise ValueError(f"{n} must be a whole number")
        if self.teu <= 0:
            raise ValueError("teu must be above 0")
        if self.bind_lead_days < 0 or self.sale_lag_days < 0:
            raise ValueError("days cannot be negative")
        for n in ("storage_usd_per_teu_day", "cost_of_capital", "resale_discount",
                  "target_loss_ratio"):
            _finite(n, getattr(self, n))
        if self.storage_usd_per_teu_day < 0 or self.cost_of_capital < 0:
            raise ValueError("storage and cost of capital cannot be negative")
        if not 0 <= self.resale_discount < 1:
            raise ValueError("resale discount must be at least 0 and below 1")
        if not 0 < self.target_loss_ratio <= 1:
            raise ValueError("target loss ratio must be above 0 and at most 1")

    def price_window_days(self, long_stop_day: int, days_after_long_stop: int) -> int:
        """Days from bind (agreed value fixed) to sale."""
        return self.bind_lead_days + long_stop_day + days_after_long_stop + self.sale_lag_days


@dataclass(frozen=True)
class NetLoss:
    price_usd: float      # loss from the price move (negative = gain, if credited)
    discount_usd: float
    storage_usd: float
    carry_usd: float

    @property
    def total_usd(self) -> float:
        return self.price_usd + self.discount_usd + self.storage_usd + self.carry_usd


def net_loss(terms: SalvageTerms, price_change: float, days_after_long_stop: int) -> NetLoss:
    """Insurer's loss on one claim: it pays the agreed value at the long stop, the
    boxes arrive `days_after_long_stop` later and are sold `sale_lag_days` after."""
    _finite("price_change", price_change)
    if price_change <= -1:
        raise ValueError("price change must be above -100%")
    if days_after_long_stop < 0:
        raise ValueError("days after the long stop cannot be negative")
    v, d = terms.agreed_value_usd, terms.resale_discount
    move = price_change if terms.credit_rises else min(price_change, 0.0)
    return NetLoss(
        price_usd=-v * move * (1 - d) + 0.0,
        discount_usd=v * d,
        storage_usd=terms.teu * terms.storage_usd_per_teu_day * terms.sale_lag_days,
        carry_usd=v * terms.cost_of_capital * (days_after_long_stop + terms.sale_lag_days) / 365,
    )


@dataclass(frozen=True)
class Severity:
    """Expected net loss if the long stop pays, for one cause."""
    cause: object
    delay_days: int
    long_stop_day: int
    chance: float
    expected: NetLoss                 # expected parts, over arrival day and past prices
    mean_days_after: float            # expected arrival, days after the long stop
    median_days_after: int
    stress_usd: float                 # largest past fall, at the median arrival
    stress_change: float
    tail_beyond_cap: float
    windows_capped: bool              # a price window longer than the series
    terms: SalvageTerms

    @property
    def share(self) -> float:
        return self.expected.total_usd / self.terms.agreed_value_usd

    @property
    def stress_share(self) -> float:
        return self.stress_usd / self.terms.agreed_value_usd

    @property
    def pure_cost_usd(self) -> float:
        return self.chance * self.expected.total_usd

    @property
    def premium_usd(self) -> float:
        return self.pure_cost_usd / self.terms.target_loss_ratio


def _moves_by_months(points, months_needed):
    """{months: list of price changes}; windows longer than the series use the
    longest the series has (flagged by the caller)."""
    longest = len(points) - 1
    out = {}
    for m in sorted(set(months_needed)):
        use = min(m, longest)
        out[m] = [mv.change for mv in pricemoves.moves(points, use)]
    return out


def severity(cause, points, terms: SalvageTerms = SalvageTerms(),
             delay_days: int = DEFAULT_DELAY, long_stop_day: int = DEFAULT_LONG_STOP,
             cap_days: int = EXCESS_CAP_DAYS) -> Severity:
    points = pricemoves.validate(points)
    chance = chance_of_passing(cause, delay_days, long_stop_day)
    dist = excess_after_long_stop(cause, delay_days, long_stop_day, cap_days)
    if not dist:
        raise ValueError(f"{cause.name}: the long stop is never passed, nothing to price")
    months_of = {k: pricemoves.months_for_days(terms.price_window_days(long_stop_day, k))
                 for k, _ in dist}
    by_months = _moves_by_months(points, months_of.values())
    capped = any(m > len(points) - 1 for m in months_of.values())
    mean_price = {m: statistics.fmean(net_loss(terms, c, 0).price_usd for c in cs)
                  for m, cs in by_months.items()}
    price = discount = storage = carry = mean_days = 0.0
    cum, median = 0.0, None
    for k, p in dist:
        one = net_loss(terms, 0.0, k)
        price += p * mean_price[months_of[k]]
        discount += p * one.discount_usd
        storage += p * one.storage_usd
        carry += p * one.carry_usd
        mean_days += p * k
        cum += p
        if median is None and cum >= 0.5:
            median = k
    median = median if median is not None else dist[-1][0]
    worst = min(by_months[months_of[median]])
    stress = net_loss(terms, worst, median)
    return Severity(cause, delay_days, long_stop_day, chance,
                    NetLoss(price, discount, storage, carry), mean_days, median,
                    stress.total_usd, worst, tail_beyond(cause, delay_days, long_stop_day, cap_days),
                    capped, terms)


@dataclass(frozen=True)
class Decision:
    severity: Severity
    max_chance: float

    @property
    def declined(self) -> bool:
        return self.severity.chance > self.max_chance

    @property
    def reason(self) -> str:
        s = self.severity
        if self.declined:
            return (f"declined: {s.chance:.1%} chance of passing the long stop is over the "
                    f"{self.max_chance:.0%} appetite (invented); the purchase route needs no long stop")
        return f"priced: {s.chance:.1%} chance, within the {self.max_chance:.0%} appetite (invented)"


def decide(sev: Severity, max_chance: float = DEFAULT_MAX_CHANCE) -> Decision:
    _finite("max_chance", max_chance)
    if not 0 <= max_chance <= 1:
        raise ValueError("max_chance must be between 0 and 1")
    return Decision(sev, max_chance)


MAX_LONG_STOP = 90           # search limit for a later long stop (days after T)


def first_long_stop_within(cause, delay_days: int = DEFAULT_DELAY,
                           max_chance: float = DEFAULT_MAX_CHANCE, limit: int = MAX_LONG_STOP):
    """Earliest long-stop day (after T) whose chance of passing is within the
    appetite, searching to `limit`; None if none is. Whether a lender would wait
    that long is a question for distributors, not answered here."""
    _check_dates(delay_days, delay_days + 1)
    for day in range(delay_days + 1, limit + 1):
        if chance_of_passing(cause, delay_days, day) <= max_chance:
            return day
    return None


# ---------------------------------------------------------------- inputs
def latest_rolled(months=None) -> Rolled:
    """The last month in the public file with an average lateness."""
    months = load_months() if months is None else months
    usable = [m for m in months if m.usable]
    if not usable:
        raise ValueError("no public month with an average lateness")
    m = usable[-1]
    return Rolled(m.on_time_share, m.mean_lateness_days, m.month)


def rolled_by_month(months=None, delay_days=DEFAULT_DELAY, long_stop_day=DEFAULT_LONG_STOP):
    """[(month, chance of passing)] for every usable public month."""
    months = load_months() if months is None else months
    return [(m.month, chance_of_passing(Rolled(m.on_time_share, m.mean_lateness_days, m.month),
                                        delay_days, long_stop_day))
            for m in months if m.usable]


def causes(rolled: Rolled, disruption: Disruption = Disruption()):
    return [Unknown(rolled.mean_lateness_days), rolled, disruption]


# ---------------------------------------------------------------- report
def _label(cause) -> str:
    if isinstance(cause, Rolled):
        return f"rolled ({cause.month or 'given'})"
    if isinstance(cause, Disruption):
        return f"disruption (shape {cause.shape:g}, mean +{cause.mean_extra_days:g}d)"
    return "cause unknown (longstop.py)"


def report(points=None, months=None, terms: SalvageTerms = SalvageTerms(),
           disruption: Disruption = Disruption(), delay_days: int = DEFAULT_DELAY,
           long_stop_day: int = DEFAULT_LONG_STOP, max_chance: float = DEFAULT_MAX_CHANCE,
           price_error: str = "") -> str:
    rolled = latest_rolled(months)
    gap = long_stop_day - delay_days
    L = [
        "LONG STOP BY DELAY CAUSE, WITH NET SALVAGE. ASSUMPTIONS AND A PUBLIC PROXY, NOT A QUOTE.",
        "Public: on-time share and average lateness of late vessels (Sea-Intelligence, "
        f"{rolled.month}: {rolled.on_time_share:.1%}, {rolled.mean_lateness_days:g} days); "
        "resin price index (BLS PPI WPU06621201, a proxy).",
        "Invented: the disruption tail, the 10% appetite, resale discount, storage rate, sale lag.",
        "",
        f"Boxes expected at T+{delay_days}, long stop at T+{long_stop_day}: the cover pays only "
        f"if they slip a further {gap} days.",
        "",
        "PART 1. Chance the boxes pass the long stop, by cause",
        "cause                                  " + "".join(f"T+{d:<8}" for d in LONG_STOP_DAYS),
    ]
    rows = causes(rolled, disruption)
    for c in rows:
        cells = []
        for d in LONG_STOP_DAYS:
            cells.append(f"{chance_of_passing(c, delay_days, d):>8.1%}  " if d > delay_days
                         else f"{'n/a':>8}  ")
        L.append(f"{_label(c):<39}" + "".join(cells))
    L += ["", f"Disruption grid at T+{long_stop_day} (invented; lower shape = fatter far tail; at a",
          "fixed mean the shape matters less here than the mean):",
          "mean further slip      " + "".join(f"shape {s:<5g}" for s in DISRUPTION_SHAPES)]
    for mean in DISRUPTION_MEANS:
        L.append(f"+{mean:<4g} days            " + "".join(
            f"{chance_of_passing(Disruption(s, mean), delay_days, long_stop_day):>8.1%}   "
            for s in DISRUPTION_SHAPES))
    by_month = rolled_by_month(months, delay_days, long_stop_day)
    ch = [c for _, c in by_month]
    lo, hi = min(by_month, key=lambda x: x[1]), max(by_month, key=lambda x: x[1])
    L += ["", f"Rolled, every usable public month ({len(by_month)}): median "
          f"{statistics.median(ch):.1%}, lowest {lo[1]:.1%} ({lo[0]}), highest {hi[1]:.1%} ({hi[0]}).",
          "A roll is the narrow case: the next vessel is on time about half the time, and the",
          "long stop sits almost three average delays further out."]

    if points is None:
        L += ["", "PART 2. Net salvage: not available (" + (price_error or "no price series") + ").",
              "Part 1 stands on its own."]
        return "\n".join(L)

    L += ["", "PART 2. Net loss to the insurer if the long stop pays (it takes the boxes and sells them)",
          f"Agreed value ${terms.agreed_value_usd:,.0f}, fixed at bind T-{terms.bind_lead_days}; "
          f"sold {terms.sale_lag_days} days after arrival at a {terms.resale_discount:.0%} discount; "
          f"storage ${terms.storage_usd_per_teu_day:g}/TEU/day; carry {terms.cost_of_capital:.0%} a year "
          "on the claim paid.",
          "Price rises credited to the insurer: " + ("yes" if terms.credit_rises else
                                                      "no (conservative default)") + ".",
          "cause                                  arrives   price  discount  storage   carry   net share",
          "                                       (mean)    move                              of value"]
    priced = [c for c in rows if chance_of_passing(c, delay_days, long_stop_day) > 0]
    for c in rows:
        if c not in priced:
            L.append(f"{_label(c):<39}never passes the long stop; nothing to price")
    sevs = [severity(c, points, terms, delay_days, long_stop_day) for c in priced]
    v = terms.agreed_value_usd
    for s in sevs:
        e = s.expected
        L.append(f"{_label(s.cause):<39}{'+' + format(s.mean_days_after, '.0f') + 'd':>6}    "
                 f"{e.price_usd / v:>6.1%}  {e.discount_usd / v:>6.1%}  {e.storage_usd / v:>6.1%}"
                 f"  {e.carry_usd / v:>6.1%}   {s.share:>6.1%}")
    L.append(f"longstop.py assumes a {LongStop().net_severity_share:.0%} net severity share for every cause.")
    for s in sevs:
        L.append(f"  stress, {_label(s.cause)}: largest past index fall over the median window "
                 f"({s.stress_change:+.1%}) gives {s.stress_share:.1%} of value")
    if any(s.windows_capped for s in sevs):
        L.append("  note: some price windows are longer than the series; the longest available was used")
    for s in sevs:
        if s.tail_beyond_cap > 0.001:
            L.append(f"  note: {_label(s.cause)}: {s.tail_beyond_cap:.1%} of claims arrive over "
                     f"{EXCESS_CAP_DAYS} days after the long stop; counted at {EXCESS_CAP_DAYS}")

    L += ["", f"PART 3. Premium by cause, at a {terms.target_loss_ratio:.0%} target loss ratio (method, not a quote)",
          "cause                                  chance   net loss    premium   decision"]
    decisions = [decide(s, max_chance) for s in sevs]
    for d in decisions:
        s = d.severity
        L.append(f"{_label(s.cause):<39}{s.chance:>6.1%}  ${s.expected.total_usd:>9,.0f}  "
                 f"${s.premium_usd:>8,.0f}   {'DECLINED' if d.declined else 'priced'}")
    base = LongStop(mean_lateness_days=rolled.mean_lateness_days, long_stop_day=long_stop_day,
                    expected_delay_days=delay_days, agreed_value_usd=v)
    L += [f"Published placeholder ${SwapCase().premium_usd:,.0f}; longstop.py at its 15% severity "
          f"${base.premium_usd:,.0f}.",
          *(f"  {_label(d.severity.cause)}: {d.reason}" for d in decisions)]
    for d in decisions:
        if d.declined:
            later = first_long_stop_within(d.severity.cause, delay_days, max_chance)
            L.append(f"  {_label(d.severity.cause)}: " + (
                f"a later long stop, T+{later}, brings it within the appetite" if later
                else f"no long stop up to T+{MAX_LONG_STOP} brings it within the appetite"))
    by_kind = {type(s.cause): s for s in sevs}
    unknown, roll, dis = (by_kind.get(k) for k in (Unknown, Rolled, Disruption))
    if unknown and dis and unknown.premium_usd > 0:
        roll_txt = f" and a roll ${roll.premium_usd:,.0f}" if roll else ""
        L += ["", "Selection: one price for every cause would be the cause-unknown "
              f"${unknown.premium_usd:,.0f}; a disruption costs ${dis.premium_usd:,.0f} "
              f"({dis.premium_usd / unknown.premium_usd:.1f}x){roll_txt}.",
              "So the cause must be declared at bind (proposed) and checked against tracking data,",
              "or the swaps with fat tails will be the ones that buy the cover."]
    L += ["", "Read with care: the disruption tail and appetite are invented; the price index is a",
          "proxy that moves less than one grade's spot price, so the price part is a floor; the",
          "exponential roll tail is thin. Weeks 1 to 3 replace the tails with real arrival data.",
          "Not a quote, not a result."]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="steadpoc.longstopcause", description=__doc__.splitlines()[0])
    ap.add_argument("--delay", type=int, default=DEFAULT_DELAY, help="expected delay, days (default 11)")
    ap.add_argument("--long-stop", type=int, default=DEFAULT_LONG_STOP, help="long-stop day after T (default 30)")
    ap.add_argument("--shape", type=float, default=Disruption.shape, help="disruption tail shape, above 1 (invented, 2)")
    ap.add_argument("--mean-extra", type=float, default=Disruption.mean_extra_days,
                    help="disruption mean further slip, days (invented, 14)")
    ap.add_argument("--sale-lag", type=int, default=SalvageTerms.sale_lag_days, help="arrival to sale, days (invented, 14)")
    ap.add_argument("--storage", type=float, default=SalvageTerms.storage_usd_per_teu_day,
                    help="USD per TEU per day (invented, 10)")
    ap.add_argument("--discount", type=float, default=SalvageTerms.resale_discount, help="resale discount (invented, 0.02)")
    ap.add_argument("--credit-rises", action="store_true", help="credit price rises to the insurer")
    ap.add_argument("--max-chance", type=float, default=DEFAULT_MAX_CHANCE, help="appetite (invented, 0.10)")
    ap.add_argument("--price-file", type=Path, default=pricemoves.DATA_FILE)
    a = ap.parse_args(argv)
    try:
        terms = SalvageTerms(sale_lag_days=a.sale_lag, storage_usd_per_teu_day=a.storage,
                             resale_discount=a.discount, credit_rises=a.credit_rises)
        disruption = Disruption(a.shape, a.mean_extra)
        _check_dates(a.delay, a.long_stop)
        _finite("--max-chance", a.max_chance)
        if not 0 <= a.max_chance <= 1:
            raise ValueError("--max-chance must be between 0 and 1")
    except ValueError as e:
        ap.error(str(e))
    points, err = None, ""
    try:
        points = pricemoves.load_series(a.price_file)
    except (OSError, ValueError) as e:
        err = str(e)
    print(report(points, None, terms, disruption, a.delay, a.long_stop, a.max_chance, err))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
