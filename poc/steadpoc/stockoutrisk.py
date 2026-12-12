"""Stockout probability from arrival-estimate revisions, compared with today's rule.

SIMULATED, on an INVENTED revision history. Slice (a) of the Product ask "AI across
the swap" (Udi in chat, 2026-12-10; `docs/application/product_framework.md` section
7b, "Detect"). Today `warning.py` is a rule: alert when the latest estimated delay is
longer than the plant's safety stock. This module turns the same estimate into a
number per plant and grade: the chance that the delay outruns that plant's stock, and
the expected days the line would stop, by learning from finished shipments how far
arrival estimates still moved between an update and the real arrival.

Two small statistical models (learned from data, not a neural network), both scored
against the rule on shipments they were not fitted on:

- Normal (`RevisionModel`): final delay = estimate + drift * h + an error with
  variance var * h, where h is the horizon (days from the update to the estimated
  arrival). Two numbers, fitted by maximum likelihood.
- Empirical (`EmpiricalModel`): for each horizon band, and for "vendor already shows a
  delay" or "vendor still shows on time", the actual list of past errors. The chance
  of a stockout is the share of past errors that would have pushed this estimate past
  the plant's stock. No shape is assumed, so a long tail of late news is kept.

Both give exactly the rule's answer when h is 0 (nothing left to learn). Stockout
means final delay > safety stock, in whole days. Expected stockout days is
E[max(final delay - safety stock, 0)], the days the line would stop with no action.

What is public and what is not:

PUBLIC (`simulate.Assumptions`, Sea-Intelligence, September 2026, the same figures
  the brief quotes): 50.6% of vessels on time, 6.65 days average lateness of late
  vessels. They set how final delays are drawn.

INVENTED (all in `HistoryAssumptions`, none measured): when a delay first shows in
  the vendor's estimate (mean 10, sd 4 days before T, as `simulate.py`), when updates
  arrive (from T-30, every 3 days), how much estimates still move once a delay shows
  (0.6 days per square root of a day), any steady slip, and safety stock (mean 12,
  sd 6 days, as `simulate.py`). A real ETA revision history (poc/DATA_AUDIT.md, row D)
  would replace all of it. We have none.

Read the comparison with care: on invented data a model can only find what the
invented history put there. Here that is one thing: a delay usually shows about 10
days before T, so "on time" at T-25 is weak news for a plant with 2 days of stock. The
rule cannot say that; the models can, as a probability. Whether real estimates behave
like this is unknown, so no number here is a finding.

Limits: one inbound shipment per plant and grade at a time (two late shipments of the
same grade are not combined); no ships arriving early (delays are 0 or more, as in
`warning.py`); first alert counts, later cancellations are not modelled.

Run: (cd poc && python3 -m steadpoc.stockoutrisk). Output is simulated, never a result.
"""
import argparse
import bisect
import math
import random
from dataclasses import dataclass, field, replace

from .simulate import GRADES, Assumptions
from .warning import EtaUpdate, evaluate

DEFAULT_THRESHOLDS = (0.2, 0.5, 0.8)
DEFAULT_EDGES = (4, 8, 15, 22)       # horizon bands: 1-3, 4-7, 8-14, 15-21, 22+ days
_FAR = 10**6


def _check_number(name: str, value: float, low: float = 0.0) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{name} must be finite")
    if value < low:
        raise ValueError(f"{name} must be {low:g} or more")


def _check_whole(name: str, value: int, low: int = 0) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be a whole number")
    if value < low:
        raise ValueError(f"{name} must be {low} or more")


def _check_update(update: EtaUpdate) -> None:
    if not isinstance(update, EtaUpdate):
        raise TypeError("update must be an EtaUpdate")
    _check_whole("days_before_scheduled_arrival", update.days_before_scheduled_arrival, -_FAR)
    _check_whole("delay_days", update.delay_days)


def _phi(z: float) -> float:
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


def _cdf(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def horizon_days(update: EtaUpdate) -> int:
    """Days from the update to the estimated arrival, never below 0."""
    _check_update(update)
    return max(0, update.days_before_scheduled_arrival + update.delay_days)


@dataclass(frozen=True)
class Forecast:
    probability: float      # chance the final delay is longer than the safety stock
    expected_days: float    # expected days the line stops, no action
    mean_days: float        # expected final delay
    spread_days: float      # standard deviation of the final delay


def _no_error_left(estimate: float, safety: int) -> Forecast:
    return Forecast(1.0 if estimate > safety else 0.0, max(0.0, estimate - safety),
                    float(estimate), 0.0)


@dataclass(frozen=True)
class RevisionModel:
    """Normal model: final - estimate ~ N(drift * h, var * h)."""
    bias_per_day: float = 0.0
    var_per_day: float = 0.0
    residuals: int = 0            # updates it was fitted on; 0 means set by hand
    name: str = "normal"

    def __post_init__(self):
        _check_number("bias_per_day", self.bias_per_day, low=-math.inf)
        _check_number("var_per_day", self.var_per_day)
        _check_whole("residuals", self.residuals)

    def forecast(self, update: EtaUpdate, safety_stock_days: int) -> Forecast:
        h = horizon_days(update)
        mean = update.delay_days + self.bias_per_day * h
        sd = math.sqrt(self.var_per_day * h)
        s = safety_stock_days
        if sd == 0:
            if h == 0 or self.bias_per_day == 0:
                return _no_error_left(update.delay_days, s)
            # drift but no spread: whole days, so a stockout needs mean >= s + 1/2
            return Forecast(1.0 if mean >= s + 0.5 else 0.0, max(0.0, mean - s), mean, 0.0)
        p = 1 - _cdf((s + 0.5 - mean) / sd)       # half-day continuity correction
        z = (mean - s) / sd
        days = max(0.0, (mean - s) * _cdf(z) + sd * _phi(z))
        return Forecast(min(1.0, max(0.0, p)), days, mean, sd)


@dataclass(frozen=True)
class _Pool:
    residuals: tuple              # sorted
    suffix: tuple                 # suffix[i] = sum(residuals[i:])
    mean: float
    sd: float

    @classmethod
    def of(cls, values):
        r = tuple(sorted(values))
        if not r:
            raise ValueError("a pool needs at least one error")
        suffix = [0] * (len(r) + 1)
        for i in range(len(r) - 1, -1, -1):
            suffix[i] = suffix[i + 1] + r[i]
        mean = suffix[0] / len(r)
        sd = math.sqrt(sum((x - mean) ** 2 for x in r) / len(r))
        return cls(r, tuple(suffix), mean, sd)


@dataclass(frozen=True)
class EmpiricalModel:
    """Past errors (final - estimate), per horizon band and flagged / not flagged."""
    edges: tuple
    pools: dict                   # (band, flagged) -> _Pool; (None, flagged) and (None, None)
    min_count: int
    residuals: int
    name: str = "empirical"

    def band(self, h: int) -> int:
        return bisect.bisect_right(self.edges, h)

    def pool_for(self, update: EtaUpdate) -> _Pool:
        flagged = update.delay_days > 0
        for key in ((self.band(horizon_days(update)), flagged), (None, flagged), (None, None)):
            pool = self.pools.get(key)
            if pool is not None and len(pool.residuals) >= self.min_count:
                return pool
        return self.pools[(None, None)]

    def forecast(self, update: EtaUpdate, safety_stock_days: int) -> Forecast:
        h = horizon_days(update)
        e, s = update.delay_days, safety_stock_days
        if h == 0:
            return _no_error_left(e, s)
        pool = self.pool_for(update)
        r, n = pool.residuals, len(pool.residuals)
        i = bisect.bisect_right(r, s - e)         # residuals with e + r > s start here
        over = n - i
        p = over / n
        days = (pool.suffix[i] + over * (e - s)) / n
        return Forecast(p, max(0.0, days), e + pool.mean, pool.sd)


@dataclass(frozen=True)
class Risk:
    booking: str
    lead_days: int                 # days before scheduled arrival T
    estimate_days: int             # the vendor's estimated delay
    safety_stock_days: int
    expected_delay_days: float
    spread_days: float
    stockout_probability: float    # chance the delay outruns the safety stock
    expected_stockout_days: float  # expected days the line stops, no action
    rule_alerts: bool              # what `warning.py` says on the same update


def assess(update: EtaUpdate, safety_stock_days: int, model) -> Risk:
    """Chance and expected days of a stockout for one update, with the rule beside it."""
    _check_update(update)
    _check_whole("safety_stock_days", safety_stock_days)
    f = model.forecast(update, safety_stock_days)
    rule = evaluate(update, safety_stock_days) is not None
    return Risk(update.booking, update.days_before_scheduled_arrival, update.delay_days,
                safety_stock_days, f.mean_days, f.spread_days, f.probability,
                f.expected_days, rule)


@dataclass(frozen=True)
class ShipmentHistory:
    """One finished shipment: its updates (earliest first) and what really happened."""
    booking: str
    producer: str
    plant: str
    grade: str
    safety_stock_days: int
    final_delay_days: int
    updates: tuple = field(default_factory=tuple)

    def __post_init__(self):
        _check_whole("safety_stock_days", self.safety_stock_days)
        _check_whole("final_delay_days", self.final_delay_days)
        leads = []
        for u in self.updates:
            _check_update(u)
            if u.booking != self.booking:
                raise ValueError(f"update for {u.booking} in history of {self.booking}")
            leads.append(u.days_before_scheduled_arrival)
        if any(b >= a for a, b in zip(leads, leads[1:])):
            raise ValueError(f"{self.booking}: updates must be earliest first, one per day")
        if leads and leads[-1] < -self.final_delay_days:
            raise ValueError(f"{self.booking}: update after the real arrival")

    @property
    def stockout(self) -> bool:
        return self.final_delay_days > self.safety_stock_days


def _pairs(histories):
    """(residual, horizon, flagged) for every update with a horizon above 0."""
    out = []
    for h in histories:
        for u in h.updates:
            hz = horizon_days(u)
            if hz > 0:
                out.append((h.final_delay_days - u.delay_days, hz, u.delay_days > 0))
    return out


def fit(histories) -> RevisionModel:
    """Normal model by maximum likelihood (drift = sum of errors / sum of horizons)."""
    pairs = _pairs(histories)
    if len(pairs) < 2:
        raise ValueError("need at least 2 updates with a horizon above 0 to fit")
    bias = sum(r for r, _, _ in pairs) / sum(hz for _, hz, _ in pairs)
    var = sum((r - bias * hz) ** 2 / hz for r, hz, _ in pairs) / len(pairs)
    return RevisionModel(bias, var, len(pairs))


def fit_empirical(histories, edges=DEFAULT_EDGES, min_count: int = 30) -> EmpiricalModel:
    """Empirical model. A band with fewer than `min_count` errors falls back to all
    errors with the same flag, then to all errors."""
    _check_whole("min_count", min_count, 1)
    edges = tuple(edges)
    for x in edges:
        _check_whole("edge", x, 1)
    if any(b <= a for a, b in zip(edges, edges[1:])):
        raise ValueError("edges must be increasing")
    pairs = _pairs(histories)
    if not pairs:
        raise ValueError("need at least 1 update with a horizon above 0 to fit")
    groups = {}
    for r, hz, flagged in pairs:
        for key in ((bisect.bisect_right(edges, hz), flagged), (None, flagged), (None, None)):
            groups.setdefault(key, []).append(r)
    pools = {k: _Pool.of(v) for k, v in groups.items()}
    return EmpiricalModel(edges, pools, min_count, len(pairs))


@dataclass(frozen=True)
class HistoryAssumptions:
    shipments: int = 2000
    on_time_share: float = Assumptions.on_time_share            # public, Sep 2026
    mean_lateness_days: float = Assumptions.mean_lateness_days  # public, Sep 2026
    mean_safety_stock_days: float = Assumptions.mean_safety_stock_days  # invented
    safety_stock_sd_days: float = 6.0                           # invented
    mean_onset_days: float = Assumptions.mean_warning_lead_days  # invented (10)
    onset_sd_days: float = 4.0                                  # invented, as simulate.py
    first_update_days: int = 30                                 # invented
    update_every_days: int = 3                                  # invented
    slip_per_day: float = 0.0                                   # invented
    noise_sd_per_sqrt_day: float = 0.6                          # invented
    seed: int = 18

    def __post_init__(self):
        _check_whole("shipments", self.shipments, 1)
        _check_number("on_time_share", self.on_time_share)
        if self.on_time_share > 1:
            raise ValueError("on_time_share must be 1 or less")
        _check_number("mean_lateness_days", self.mean_lateness_days)
        if self.mean_lateness_days == 0 and self.on_time_share < 1:
            raise ValueError("mean_lateness_days must be above 0 when some ships are late")
        _check_number("mean_safety_stock_days", self.mean_safety_stock_days)
        _check_number("safety_stock_sd_days", self.safety_stock_sd_days)
        _check_number("mean_onset_days", self.mean_onset_days)
        _check_number("onset_sd_days", self.onset_sd_days)
        _check_whole("first_update_days", self.first_update_days, 0)
        _check_whole("update_every_days", self.update_every_days, 1)
        _check_number("slip_per_day", self.slip_per_day, low=-math.inf)
        _check_number("noise_sd_per_sqrt_day", self.noise_sd_per_sqrt_day)
        _check_whole("seed", self.seed, low=-2**63)


def synthetic_histories(a: HistoryAssumptions = HistoryAssumptions()) -> list:
    """INVENTED revision histories. Updates run from T-first until the real arrival.

    Before a late shipment's delay shows (its onset, drawn around 10 days before T),
    and always for an on-time shipment, the estimate is 0 plus noise. Once it shows,
    at a true horizon of h days the estimate is the final delay minus slip * h plus a
    normal error with sd noise * sqrt(h). Estimates are whole days, never below 0. The
    last update is on the arrival day, when the estimate equals the final delay.
    """
    rng = random.Random(a.seed)
    out = []
    for i in range(a.shipments):
        if rng.random() < a.on_time_share:
            final, onset = 0, _FAR
        else:
            final = max(1, round(rng.expovariate(1 / a.mean_lateness_days)))
            onset = max(0, round(rng.gauss(a.mean_onset_days, a.onset_sd_days)))
        safety = max(0, round(rng.gauss(a.mean_safety_stock_days, a.safety_stock_sd_days)))
        producer, plant, grade = rng.choice(GRADES)
        booking = f"RV{i:05d}"
        updates = []
        lead = a.first_update_days
        while lead + final > 0:
            h = lead + final
            noise = rng.gauss(0, a.noise_sd_per_sqrt_day * math.sqrt(h))
            centre = final - a.slip_per_day * h if lead <= onset else 0
            updates.append(EtaUpdate(booking, lead, max(0, round(centre + noise))))
            lead -= a.update_every_days
        updates.append(EtaUpdate(booking, -final, final))   # arrival day: estimate is final
        out.append(ShipmentHistory(booking, producer, plant, grade, safety, final, tuple(updates)))
    return out


@dataclass(frozen=True)
class PolicyScore:
    name: str
    stockouts: int            # shipments whose delay really outran safety stock
    alerts: int               # shipments the policy alerted on (first alert counts)
    true_alerts: int
    false_alerts: int
    in_time: int              # true alerts with at least `min_lead_days` of warning
    mean_true_lead_days: float | None

    @property
    def late_or_missed(self) -> int:
        """Stockouts not alerted in time (alerted too late, or only on arrival)."""
        return self.stockouts - self.in_time

    @property
    def in_time_share(self) -> float | None:
        return self.in_time / self.stockouts if self.stockouts else None

    @property
    def false_per_100_alerts(self) -> float | None:
        return 100 * self.false_alerts / self.alerts if self.alerts else None


def _score(name, histories, fires, min_lead_days) -> PolicyScore:
    stockouts = alerts = true = false = in_time = 0
    leads = []
    for h in histories:
        first = next((u for u in h.updates if fires(h, u)), None)
        stockouts += h.stockout
        if first is None:
            continue
        alerts += 1
        if h.stockout:
            true += 1
            leads.append(first.days_before_scheduled_arrival)
            in_time += first.days_before_scheduled_arrival >= min_lead_days
        else:
            false += 1
    mean = sum(leads) / len(leads) if leads else None
    return PolicyScore(name, stockouts, alerts, true, false, in_time, mean)


def compare(histories, models, thresholds=DEFAULT_THRESHOLDS,
            min_lead_days: int = Assumptions.min_lead_days_to_act) -> list:
    """The rule first, then each model at each probability threshold."""
    _check_whole("min_lead_days", min_lead_days, -_FAR)
    thresholds = tuple(thresholds)
    for t in thresholds:
        _check_number("threshold", t)
        if not 0 < t <= 1:
            raise ValueError("thresholds must be above 0 and at most 1")
    rows = [_score("rule (warning.py)", histories,
                   lambda h, u: evaluate(u, h.safety_stock_days) is not None, min_lead_days)]
    for m in models:
        for t in thresholds:
            rows.append(_score(f"{m.name} at {t:.0%}", histories,
                               lambda h, u, m=m, t=t: m.forecast(u, h.safety_stock_days)
                               .probability >= t, min_lead_days))
    return rows


@dataclass(frozen=True)
class Calibration:
    bins: tuple               # (low, high, updates, mean predicted, share that stocked out)
    brier_model: float        # mean squared error of the probability, lower is better
    brier_rule: float         # the same for the rule's yes / no (1 or 0)
    updates: int


def calibration(histories, model, bins: int = 10, min_lead_days: int = -_FAR) -> Calibration:
    """Does a 30% risk come true about 30% of the time? Scored over every update made
    at least `min_lead_days` before T (default: all)."""
    _check_whole("bins", bins, 1)
    counts = [[0, 0.0, 0] for _ in range(bins)]
    sq_model = sq_rule = 0.0
    n = 0
    for h in histories:
        y = 1.0 if h.stockout else 0.0
        for u in h.updates:
            if u.days_before_scheduled_arrival < min_lead_days:
                continue
            p = model.forecast(u, h.safety_stock_days).probability
            rule = 1.0 if evaluate(u, h.safety_stock_days) is not None else 0.0
            k = min(bins - 1, int(p * bins))
            counts[k][0] += 1
            counts[k][1] += p
            counts[k][2] += y
            sq_model += (p - y) ** 2
            sq_rule += (rule - y) ** 2
            n += 1
    if n == 0:
        raise ValueError("no updates to score")
    rows = tuple((k / bins, (k + 1) / bins, c, s / c if c else None, o / c if c else None)
                 for k, (c, s, o) in enumerate(counts))
    return Calibration(rows, sq_model / n, sq_rule / n, n)


def risk_board(histories, model, as_of_days: int) -> list:
    """Per plant and grade, the riskiest open shipment as seen `as_of_days` before T.

    The latest update made on or before that day counts (an update at lead L is known
    on day T-L, so it counts when L >= as_of_days). Shipments with no update by then
    are left out. Highest probability first; ties by plant and grade.
    """
    _check_whole("as_of_days", as_of_days, -_FAR)
    best = {}
    for h in histories:
        known = [u for u in h.updates if u.days_before_scheduled_arrival >= as_of_days]
        if not known:
            continue
        r = assess(known[-1], h.safety_stock_days, model)
        key = (h.producer, h.plant, h.grade)
        if key not in best or r.stockout_probability > best[key][1].stockout_probability:
            best[key] = (key, r)
    return sorted(best.values(), key=lambda kr: (-kr[1].stockout_probability, kr[0]))


def _fmt(x, pattern="{:.1f}"):
    return "n/a" if x is None else pattern.format(x)


def report(a: HistoryAssumptions = HistoryAssumptions(), thresholds=DEFAULT_THRESHOLDS,
           min_lead_days: int = Assumptions.min_lead_days_to_act, board_days: int = 15) -> str:
    train = synthetic_histories(a)
    test = synthetic_histories(replace(a, seed=a.seed + 1))
    normal, empirical = fit(train), fit_empirical(train)
    rows = compare(test, (normal, empirical), thresholds, min_lead_days)
    out = [
        "SIMULATED: stockout probability on an INVENTED arrival-estimate history",
        "Not a result. Final delays use public Sea-Intelligence Sep 2026 figures "
        f"({a.on_time_share:.1%} on time, {a.mean_lateness_days} days mean lateness);",
        "when a delay shows, update timing, estimate error, slip and safety stock are invented.",
        f"Invented history: delay shows around T-{a.mean_onset_days:g} (sd "
        f"{a.onset_sd_days:g}); updates from T-{a.first_update_days} every "
        f"{a.update_every_days} days; noise {a.noise_sd_per_sqrt_day} days per sqrt(day); "
        f"slip {a.slip_per_day}.",
        f"Fitted on {a.shipments} shipments ({normal.residuals} updates). Normal model: "
        f"drift {normal.bias_per_day:+.3f} days per day of horizon, spread "
        f"{math.sqrt(normal.var_per_day):.2f} days per sqrt(day).",
        f"Scored on {a.shipments} other shipments (seed {a.seed + 1}).",
        "",
        f"{'policy':<20}{'alerts':>7}{'true':>6}{'false':>7}{'false/100':>10}"
        f"{'lead':>6}{f'>={min_lead_days}d':>7}{'of stockouts':>14}",
    ]
    for r in rows:
        out.append(f"{r.name:<20}{r.alerts:>7}{r.true_alerts:>6}{r.false_alerts:>7}"
                   f"{_fmt(r.false_per_100_alerts, '{:.0f}'):>10}"
                   f"{_fmt(r.mean_true_lead_days):>6}{r.in_time:>7}"
                   f"{_fmt(r.in_time_share, '{:.0%}'):>14}")
    out += [
        f"({rows[0].stockouts} of {a.shipments} shipments really stocked out. lead = mean "
        "days before T of the first true alert;",
        f" >={min_lead_days}d = stockouts alerted at least {min_lead_days} days before T, "
        "in time for a loan.)",
        "",
    ]
    for m in (normal, empirical):
        cal = calibration(test, m, min_lead_days=min_lead_days)
        out.append(f"Calibration, {m.name} model, updates at T-{min_lead_days} or earlier "
                   f"({cal.updates}): predicted vs happened")
        for lo, hi, c, mp, ob in cal.bins:
            if c:
                out.append(f"  {lo:.0%} to {hi:.0%}: {c:>6} updates, predicted "
                           f"{mp:.0%}, happened {ob:.0%}")
        out.append(f"  Brier score (lower is better): model {cal.brier_model:.3f}, "
                   f"rule {cal.brier_rule:.3f}")
    out += ["", f"Risk board at T-{board_days}, empirical model, riskiest shipment per "
            "plant and grade (invented shipments):"]
    for (producer, plant, grade), r in risk_board(test[:40], empirical, board_days):
        out.append(f"  {producer} {plant} {grade}: estimate {r.estimate_days} d, stock "
                   f"{r.safety_stock_days} d, chance {r.stockout_probability:.0%}, "
                   f"expected stop {r.expected_stockout_days:.1f} d, rule "
                   f"{'alerts' if r.rule_alerts else 'quiet'} ({r.booking})")
    out += [
        "",
        "Read: the only pattern in this invented history is that delays show about 10",
        "days before T. The models turn that into a probability the rule cannot give,",
        "and a threshold the plant and underwriter can set (earlier alerts for more false",
        "ones). Needs real ETA revision history (DATA_AUDIT.md row D) before any number",
        "here means anything.",
    ]
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.stockoutrisk",
                                description=__doc__.splitlines()[0])
    d = HistoryAssumptions()
    p.add_argument("--shipments", type=int, default=d.shipments,
                   help="invented shipments to fit on, and again to score on (default 2000)")
    p.add_argument("--onset", type=float, default=d.mean_onset_days,
                   help="invented mean days before T a delay first shows (default 10)")
    p.add_argument("--slip", type=float, default=d.slip_per_day,
                   help="invented later slip per day of horizon once shown (default 0)")
    p.add_argument("--noise", type=float, default=d.noise_sd_per_sqrt_day,
                   help="invented estimate error, days per sqrt(day) (default 0.6)")
    p.add_argument("--stock", type=float, default=d.mean_safety_stock_days,
                   help="mean safety stock days (default 12, as simulate.py)")
    p.add_argument("--board-days", type=int, default=15,
                   help="risk board as seen this many days before T (default 15)")
    p.add_argument("--seed", type=int, default=d.seed)
    args = p.parse_args(argv)
    try:
        a = HistoryAssumptions(shipments=args.shipments, mean_onset_days=args.onset,
                               slip_per_day=args.slip, noise_sd_per_sqrt_day=args.noise,
                               mean_safety_stock_days=args.stock, seed=args.seed)
        text = report(a, board_days=args.board_days)
    except (TypeError, ValueError) as e:
        p.error(str(e))
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
