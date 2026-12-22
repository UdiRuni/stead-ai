"""Who pays for the plant's credit risk on a loan swap? Pledge, credit cover, or both.

ASSUMPTIONS, NOT A QUOTE OR A RESULT. Every default rate, recovery, cost and premium
below is invented. No lender, credit insurer, counsel or plant has given a figure.

Why: the outside-reader test of 2026-12-19 (question 2) asks: "The lender's real risk
is a $1.2M unsecured loan to a mid-sized plant for 11 days. Who pays for that credit
risk, and can a trade credit limit be set between T-10 and T-8?" The brief says plant
default "needs trade credit cover or a pledge over the trailing cargo", but the
$68,000 cost stack has no line for it, and the fee band (`feeband.py`) left credit
risk out of the distributor's floor. Udi has an open decision on the design (log,
2026-12-19): the pledge alone, or trade credit cover set up in advance under the swap
line. This module puts the two (and both, and neither) side by side on one set of
stated assumptions, so the decision and the interview questions are concrete.

The loan: the lender releases stock worth V (the agreed value, $1.2M in the worked
case) at T; the late boxes repay it in kind at T + delay. If the plant defaults in
between, what the lender recovers depends on the protection:

  none     unsecured claim in the plant's insolvency: recovers R_u of V.
  pledge   security over the late boxes (the collateral check of `collateral.py`
           runs before bind). If the pledge holds, the lender takes the boxes on
           arrival: the same grade and quantity it lent, so no price loss on an
           in-kind loan; it pays enforcement (legal, fixed), handling per TEU and the
           carry on V while enforcement runs. If the pledge fails (a defect the check
           missed, a court stay, a prior claim), it falls back to the unsecured path.
  cover    trade credit cover arranged in advance under the swap line: a premium on
           V per swap; on default it pays `indemnity` of the unsecured shortfall.
  both     the pledge first; the cover pays its share of the shortfall only on the
           path where the pledge fails. Enforcement costs are not insured.

Expected credit cost per swap = fixed cost per swap (pledge set-up, cover premium)
                                + chance of default in the loan days x loss given default.

Chance of default over d days from an annual rate p, at a constant hazard:
    1 - (1 - p) ** (d / 365)
A `distress` multiplier scales the hazard for a weaker plant than its annual rate
suggests (the loan route serves plants that cannot buy, so a lender should expect
the weaker end of its customers; see `feeband.py`).

What the model shows (simulated, on invented inputs; see the report):
  - over 11 days the AVERAGE cost of credit risk is small next to the $28,000 fee
    unless the plant is distressed;
  - the problem is the single loss: one unsecured default costs about 32 fees; a
    pledge that holds cuts that to about 1.2 fees; cover caps the failed-pledge path.
    On a book of 40 loans the 1-in-100-year loss is one full unsecured default
    with no protection, and about one enforcement cost with a pledge (exact
    binomial, `book_tail_usd`), so the average alone points the wrong way. At
    1 in 1,000 a failed pledge shows, and cover is lower than the pledge alone;
  - the pledge needs no outside decision before bind (the collateral check is the
    lender's own step); cover needs a credit limit on the plant, which is why it can
    only work if set up in advance. How long a per-swap limit takes is unknown here.

Left out, on purpose: the lender's fee owed at default (taken as paid at bind), joint
default and non-arrival (the long stop is a separate cover, taken as independent),
a court stay longer than the enforcement days given, quality of the boxes taken,
and the cover's waiting period, policy minimum premium and limit cancellation.

Run:  (cd poc && python3 -m steadpoc.creditrisk)
"""
import argparse
import math
from dataclasses import dataclass, field, replace

from .economics import SwapCase

BANNER = ("ASSUMPTIONS, NOT A RESULT: every default rate, recovery, cost and premium "
          "is invented. Simulated arithmetic for an interview and a design choice.")

NONE = "none (unsecured)"
PLEDGE = "pledge over the late boxes"
COVER = "credit cover set up in advance"
BOTH = "pledge and credit cover"
OPTIONS = (NONE, PLEDGE, COVER, BOTH)
SHORT = {NONE: "none", PLEDGE: "pledge", COVER: "cover", BOTH: "both"}
TAIL_LEVEL = 0.99                 # a 1-in-100-year book loss
MAX_BOOK_LOANS = 2_000

DEFAULT_ANNUAL_PD = 0.02          # invented: a mid-sized unrated plant
PD_GRID = (0.005, 0.02, 0.05, 0.10, 0.20)   # invented, annual
DELAY_GRID = (11, 30, 60)         # worked case, the T+30 long stop, a long disruption
LOANS_A_YEAR = 40                 # illustrative book size (answers.md: about 40 swaps a year per 1%)
BIND_WINDOW_DAYS = 2              # match T-10 to bind T-8 (brief)


def _finite(name, x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number")


def _share(name, x, upper_open=False):
    _finite(name, x)
    if x < 0 or x > 1 or (upper_open and x == 1):
        bound = "below 1" if upper_open else "at most 1"
        raise ValueError(f"{name} must be at least 0 and {bound}")


def _nonneg(name, x):
    _finite(name, x)
    if x < 0:
        raise ValueError(f"{name} cannot be negative")


def _whole(name, x):
    if isinstance(x, bool) or not isinstance(x, int):
        raise ValueError(f"{name} must be a whole number")
    if x < 0:
        raise ValueError(f"{name} cannot be negative")


@dataclass(frozen=True)
class CreditTerms:
    """EVERY DEFAULT IS INVENTED. Replace from a lender, a credit insurer and counsel."""
    unsecured_recovery: float = 0.25        # invented: trade creditor in insolvency
    pledge_failure: float = 0.10            # invented: pledge fails despite the check
    enforcement_usd: float = 15_000.0       # invented: legal cost to take the boxes
    handling_usd_per_teu: float = 100.0     # as feeband.py's handling, invented
    enforcement_days: int = 60              # invented: default to boxes in hand and sold back to stock
    cost_of_capital: float = 0.08           # assumption, as purchase.py
    pledge_setup_usd: float = 1_500.0       # invented: documents and filing per swap
    cover_premium_rate: float = 0.002       # invented: share of V per swap under a set-up line
    indemnity: float = 0.90                 # invented: share of the shortfall the cover pays

    def __post_init__(self):
        _share("unsecured recovery", self.unsecured_recovery)
        _share("pledge failure", self.pledge_failure)
        _nonneg("enforcement cost", self.enforcement_usd)
        _nonneg("handling per TEU", self.handling_usd_per_teu)
        _whole("enforcement days", self.enforcement_days)
        _nonneg("cost of capital", self.cost_of_capital)
        _nonneg("pledge set-up", self.pledge_setup_usd)
        _share("cover premium rate", self.cover_premium_rate)
        _share("indemnity", self.indemnity)


# ---------------------------------------------------------------- arithmetic
def default_chance(annual_pd: float, days: float, distress: float = 1.0) -> float:
    """Chance the plant defaults within `days`, from an annual rate, constant hazard."""
    _share("annual default rate", annual_pd, upper_open=True)
    _nonneg("days", days)
    _nonneg("distress multiplier", distress)
    if annual_pd == 0 or days == 0 or distress == 0:
        return 0.0
    hazard = -math.log1p(-annual_pd) * distress
    return -math.expm1(-hazard * days / 365)


def annual_rate_for(chance: float, days: float, distress: float = 1.0):
    """Inverse of `default_chance`: the annual rate that gives `chance` over `days`.
    None if no annual rate below 100% does (chance 1, or zero days or distress)."""
    _share("chance", chance)
    _nonneg("days", days)
    _nonneg("distress multiplier", distress)
    if chance == 0:
        return 0.0
    if chance >= 1 or days == 0 or distress == 0:
        return None
    hazard = -math.log1p(-chance) * 365 / days / distress
    return -math.expm1(-hazard)


@dataclass(frozen=True)
class OptionCost:
    option: str
    fixed_usd: float             # paid on every swap
    hold_loss_usd: float         # loss if the plant defaults and the pledge holds
    fail_loss_usd: float         # loss if the plant defaults and the pledge fails
    pledge_failure: float        # chance the pledge fails, given a default
    chance: float                # of default within the loan days

    @property
    def loss_given_default_usd(self) -> float:
        q = self.pledge_failure
        return (1 - q) * self.hold_loss_usd + q * self.fail_loss_usd

    @property
    def worst_usd(self) -> float:
        """Fixed cost plus the worst loss path that can happen if the plant defaults."""
        q = self.pledge_failure
        paths = [l for l, w in ((self.hold_loss_usd, 1 - q), (self.fail_loss_usd, q)) if w > 0]
        return self.fixed_usd + max(paths)

    @property
    def expected_loss_usd(self) -> float:
        return self.chance * self.loss_given_default_usd

    @property
    def expected_cost_usd(self) -> float:
        return self.fixed_usd + self.expected_loss_usd


@dataclass(frozen=True)
class CreditCase:
    swap: SwapCase = field(default_factory=SwapCase)
    terms: CreditTerms = field(default_factory=CreditTerms)
    annual_pd: float = DEFAULT_ANNUAL_PD
    distress: float = 1.0

    def __post_init__(self):
        if self.swap.notional_usd <= 0 or self.swap.teu <= 0:
            raise ValueError("notional and TEU must be above 0")
        if self.swap.delay_days < 0:
            raise ValueError("delay cannot be negative")
        _share("annual default rate", self.annual_pd, upper_open=True)
        _nonneg("distress multiplier", self.distress)

    @property
    def value_usd(self) -> float:
        return self.swap.notional_usd

    @property
    def loan_days(self) -> int:
        return self.swap.loan_days

    @property
    def chance(self) -> float:
        return default_chance(self.annual_pd, self.loan_days, self.distress)

    # loss paths, in dollars, given the plant defaults
    @property
    def unsecured_shortfall_usd(self) -> float:
        return self.value_usd * (1 - self.terms.unsecured_recovery)

    @property
    def secured_loss_usd(self) -> float:
        """The pledge holds: enforcement, handling and carry while enforcement runs."""
        t = self.terms
        return (t.enforcement_usd + self.swap.teu * t.handling_usd_per_teu
                + self.value_usd * t.cost_of_capital * t.enforcement_days / 365)

    @property
    def cover_premium_usd(self) -> float:
        return self.value_usd * self.terms.cover_premium_rate

    def option(self, name: str) -> OptionCost:
        """Costs of one protection. Without a pledge both paths are the same loss."""
        t = self.terms
        short = self.unsecured_shortfall_usd
        kept = short * (1 - t.indemnity)          # shortfall left after the cover pays
        sec = self.secured_loss_usd
        if name == NONE:
            fixed, hold, fail = 0.0, short, short
        elif name == PLEDGE:
            fixed, hold, fail = t.pledge_setup_usd, sec, short
        elif name == COVER:
            fixed, hold, fail = self.cover_premium_usd, kept, kept
        elif name == BOTH:
            fixed, hold, fail = t.pledge_setup_usd + self.cover_premium_usd, sec, kept
        else:
            raise ValueError(f"unknown option {name!r}; pick one of {OPTIONS}")
        return OptionCost(name, fixed, hold, fail, t.pledge_failure, self.chance)

    def options(self) -> list:
        return [self.option(n) for n in OPTIONS]

    def cheapest(self) -> OptionCost:
        """Lowest expected cost; on a tie the first in OPTIONS order."""
        return min(self.options(), key=lambda o: o.expected_cost_usd)

    def breakeven_annual_pd(self, name: str, budget_usd: float):
        """Annual default rate at which the option's expected cost reaches `budget_usd`.

        0.0 means the fixed cost alone already reaches the budget; None means no
        annual rate below 100% gets there (the loss given default is too small, or
        the loan has zero days)."""
        _nonneg("budget", budget_usd)
        o = self.option(name)
        if o.fixed_usd >= budget_usd:
            return 0.0
        if o.loss_given_default_usd <= 0:
            return None
        need = (budget_usd - o.fixed_usd) / o.loss_given_default_usd
        if need >= 1:
            return None
        return annual_rate_for(need, self.loan_days, self.distress)

    def book(self, name: str, loans: int = LOANS_A_YEAR) -> dict:
        """A year of `loans` independent loans like this one (illustrative)."""
        _whole("loans", loans)
        o = self.option(name)
        fees = loans * self.swap.lender_yield_usd
        return {
            "chance_any_default": 1 - (1 - o.chance) ** loans,
            "expected_cost_usd": loans * o.expected_cost_usd,
            "fees_usd": fees,
            "fees_to_cover_worst": (o.worst_usd / self.swap.lender_yield_usd
                                    if self.swap.lender_yield_usd > 0 else None),
        }


def book_tail_usd(case: "CreditCase", name: str, loans: int = LOANS_A_YEAR,
                  level: float = TAIL_LEVEL) -> float:
    """Loss on a year of `loans` independent loans like this one that is not exceeded
    with probability `level` (0.99 = a 1-in-100-year loss), fixed costs included.

    Exact: the number of defaults is binomial, and each default independently takes
    the hold or the fail path, so the loss is a sum over (holds, fails) counts. The
    smallest loss whose cumulative probability reaches `level` is returned."""
    _whole("loans", loans)
    if loans > MAX_BOOK_LOANS:
        raise ValueError(f"loans must be at most {MAX_BOOK_LOANS}")
    _finite("level", level)
    if not 0 < level < 1:
        raise ValueError("level must be above 0 and below 1")
    o = case.option(name)
    p, q = o.chance, o.pledge_failure
    fixed = loans * o.fixed_usd
    if loans == 0 or p == 0:
        return fixed

    def log_binom(n, k, x):
        if x == 0:
            return 0.0 if k == 0 else -math.inf
        if x == 1:
            return 0.0 if k == n else -math.inf
        return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                + k * math.log(x) + (n - k) * math.log1p(-x))

    outcomes = []
    covered = 0.0
    for k in range(loans + 1):
        pk = math.exp(log_binom(loans, k, p))
        for f in range(k + 1):
            w = pk * math.exp(log_binom(k, f, q))
            if w > 0:
                outcomes.append(((k - f) * o.hold_loss_usd + f * o.fail_loss_usd, w))
        covered += pk
        if covered >= 1 - 1e-15:
            break
    outcomes.sort()
    cum = 0.0
    for loss, w in outcomes:
        cum += w
        if cum >= level - 1e-12:
            return fixed + loss
    return fixed + outcomes[-1][0]


def timing(name: str, limit_preset: bool = True, limit_decision_days=None,
           window_days: int = BIND_WINDOW_DAYS) -> str:
    """Can this protection be in place by bind? Plain-text status.

    The pledge needs only the lender's own collateral check. Cover needs a credit
    limit on the plant: fine if one was set up in advance under the swap line; if
    asked per swap, it depends on how many days the insurer takes, unknown here."""
    _whole("window days", window_days)
    if name not in OPTIONS:
        raise ValueError(f"unknown option {name!r}; pick one of {OPTIONS}")
    if name in (NONE, PLEDGE):
        return "in time: no outside decision needed"
    if limit_preset:
        return "in time: limit set up in advance under the swap line"
    if limit_decision_days is None:
        return "unknown: days for a per-swap credit limit are not known (interview question)"
    _nonneg("limit decision days", limit_decision_days)
    if limit_decision_days <= window_days:
        return f"in time: {limit_decision_days:g} days fits the {window_days}-day window"
    return f"too late: {limit_decision_days:g} days misses the {window_days}-day window"


# ---------------------------------------------------------------- report
def _usd(x) -> str:
    return f"${x:,.0f}"


def _pct(x, places=1) -> str:
    return f"{x * 100:.{places}f}%"


def _rate(x) -> str:
    if x is None:
        return "never (below 100%)"
    if x == 0:
        return "always (fixed cost alone)"
    if x > 0.995:
        return "over 99.5% (a plant about to fail)"
    return _pct(x)


def report(case: CreditCase = None, loans: int = LOANS_A_YEAR) -> str:
    from .feeband import FeeBand, resin_adverse_move
    case = case or CreditCase()
    s, t = case.swap, case.terms
    fee = s.lender_yield_usd
    lines = [BANNER, "",
             "Plant credit risk on a loan swap: who pays, and which protection",
             f"Loan: {_usd(case.value_usd)} of stock ({s.teu} TEU) out at T, repaid in kind "
             f"at T+{case.loan_days}. Lender fee {_usd(fee)}.",
             f"Plant default rate {_pct(case.annual_pd)} a year (invented), distress x{case.distress:g}: "
             f"{_pct(case.chance, 3)} chance of default in {case.loan_days} days.",
             "",
             "Invented terms: unsecured recovery "
             f"{_pct(t.unsecured_recovery, 0)}; pledge fails {_pct(t.pledge_failure, 0)} of the time; "
             f"enforcement {_usd(t.enforcement_usd)} + {_usd(t.handling_usd_per_teu)}/TEU + "
             f"{t.enforcement_days} days of carry at {_pct(t.cost_of_capital, 0)}; pledge set-up "
             f"{_usd(t.pledge_setup_usd)}; cover premium {_pct(t.cover_premium_rate, 2)} of value, "
             f"pays {_pct(t.indemnity, 0)} of the shortfall.",
             "",
             f"{'protection':<32}{'fixed':>10}{'loss if default':>17}{'expected':>11}"
             f"{'share of fee':>14}{'worst single':>14}"]
    for o in case.options():
        lines.append(f"{o.option:<32}{_usd(o.fixed_usd):>10}{_usd(o.loss_given_default_usd):>17}"
                     f"{_usd(o.expected_cost_usd):>11}{_pct(o.expected_cost_usd / fee) if fee else 'n/a':>14}"
                     f"{_usd(o.worst_usd):>14}")
    best = case.cheapest()
    hold = case.option(PLEDGE).hold_loss_usd
    lines += ["", f"If the pledge holds, a default costs {_usd(hold)} ({hold / fee:.1f} fees)"
              if fee else f"If the pledge holds, a default costs {_usd(hold)}",
              f"Lowest expected cost here: {best.option} ({_usd(best.expected_cost_usd)} a swap). "
              "The average hides the single loss; see the book view."]

    floor = FeeBand(swap=s, price_risk=resin_adverse_move(s.loan_days)).floor_usd
    lines += [f"Fee band floor ({_usd(floor)}, feeband.py as it reports it, invented) plus this credit cost: "
              f"{_usd(floor + best.expected_cost_usd)}; the {_usd(fee)} fee still "
              f"{'covers it' if floor + best.expected_cost_usd <= fee else 'does NOT cover it'}."]

    lines += ["", "Expected cost a swap by plant default rate (annual, invented)",
              f"{'rate':<8}" + "".join(f"{SHORT[n]:>12}" for n in OPTIONS) + f"{'lowest':>12}"]
    for p in PD_GRID:
        c = replace(case, annual_pd=p)
        row = [c.option(n).expected_cost_usd for n in OPTIONS]
        lines.append(f"{_pct(p):<8}" + "".join(f"{_usd(v):>12}" for v in row)
                     + f"{SHORT[c.cheapest().option]:>12}")

    lines += ["", f"Annual default rate at which expected credit cost eats 10% / all of the {_usd(fee)} fee"]
    for n in OPTIONS:
        lines.append(f"  {n:<32} 10%: {_rate(case.breakeven_annual_pd(n, 0.1 * fee)):<26}"
                     f"all: {_rate(case.breakeven_annual_pd(n, fee))}")

    lines += ["", "Longer loans (late boxes later than 11 days), same default rate"]
    for d in DELAY_GRID:
        c = replace(case, swap=replace(s, delay_days=d))
        row = ", ".join(f"{SHORT[n]} {_usd(c.option(n).expected_cost_usd)}" for n in OPTIONS)
        lines.append(f"  T+{d:<3} chance {_pct(c.chance, 3)}: {row}")

    lines += ["", f"A year of {loans} loans like this (illustrative book, defaults independent)"]
    for n in OPTIONS:
        b = case.book(n, loans)
        worst = (f"one bad default = {b['fees_to_cover_worst']:.1f} fees"
                 if b["fees_to_cover_worst"] is not None else "no fee to compare")
        lines.append(f"  {n:<32} chance of at least one default {_pct(b['chance_any_default'])}; "
                     f"expected cost {_usd(b['expected_cost_usd'])} vs fees {_usd(b['fees_usd'])}; "
                     + worst)
    lines.append(f"  Book loss not exceeded in 99% / 99.9% of years (exact, fixed costs included):")
    for n in OPTIONS:
        t99 = book_tail_usd(case, n, loans, 0.99)
        t999 = book_tail_usd(case, n, loans, 0.999)
        lines.append(f"    {n:<30} 1 in 100: {_usd(t99):>11}   1 in 1,000: {_usd(t999):>11}")

    lines += ["", f"Can it be in place by bind ({BIND_WINDOW_DAYS} days from match)?"]
    for n in OPTIONS:
        lines.append(f"  {n:<32} {timing(n)}")
    lines.append(f"  {COVER + ', asked per swap':<32} {timing(COVER, limit_preset=False)}")

    lines += ["",
              "Reading (simulated, invented inputs): over 11 days the average cost of plant",
              "credit risk is small next to the fee unless the plant is distressed, so on the",
              "average alone no protection looks cheapest. The single default is the problem:",
              "unsecured, it wipes out dozens of fees, and on a book of loans it is the",
              "1-in-100-year loss. A pledge that holds turns it into an enforcement cost, so",
              "the pledge has the lowest 1-in-100 loss here. At 1 in 1,000 a failed pledge",
              "shows, and cover (alone or with the pledge) is lower. Which matters depends on",
              "the lender's appetite. Cover can only work if the credit limit is set up before",
              "any swap.",
              "",
              "Interview questions this raises: does the distributor already hold credit limits",
              "on its plant customers? Would counsel expect a pledge over boxes in transit to",
              "hold in the plant's insolvency, and how long does enforcement take? What does a",
              "credit insurer charge, per swap, under a line set up in advance?"]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Plant credit risk on a loan swap (invented inputs).")
    ap.add_argument("--pd", type=float, default=DEFAULT_ANNUAL_PD,
                    help="annual plant default rate, e.g. 0.05 for 5%%")
    ap.add_argument("--delay", type=int, default=SwapCase().delay_days, help="loan days")
    ap.add_argument("--distress", type=float, default=1.0, help="hazard multiplier")
    ap.add_argument("--loans", type=int, default=LOANS_A_YEAR, help="loans a year in the book view")
    a = ap.parse_args(argv)
    try:
        case = CreditCase(swap=replace(SwapCase(), delay_days=a.delay), annual_pd=a.pd,
                          distress=a.distress)
        print(report(case, loans=a.loans))
    except ValueError as e:
        ap.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
