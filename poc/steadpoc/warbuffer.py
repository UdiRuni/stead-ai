"""War-year delay buffer: days of stock that cover delay, calm years against war years.

SIMULATED. Asked by Udi in chat on 2026-12-14, via the CEO agent's research note
(`docs/application/war_delay_evidence.md`, section 3 and 5). The note sized the buffer
with one exponential tail on period averages and found about 18 days at 99% in 2023
and about 25 in late 2026. This module redoes that sum on the POC's public monthly
data, so the figures rest on the same delay model as the rest of the POC, and says
where and why the two differ.

What is public and what is not:

PUBLIC
  - poc/data/schedule_reliability_monthly.csv: monthly share of vessel arrivals on
    time and average delay of late arrivals, global, Sea-Intelligence press releases
    (June 2024 to September 2026, first-published figures).
  - Three period figures not in that file, each with its source in PERIOD_INPUTS:
    full-year 2023 (opened by the CTO agent on 2026-12-16), January 2024 and October
    2026 (cited by the CEO agent's note, opened on 2026-12-14, not re-opened here).

ASSUMED (every buffer below depends on these)
  - Each late shipment's delay follows a gamma shape around the published mean,
    rounded to whole days and at least 1 day. Shape k=1 is the exponential used
    everywhere in the POC; k=0.5 (heavier tail) and k=2 (lighter) are a sensitivity
    check, not fits. One published average cannot pin down the tail.
  - A shipment is late or on time as one vessel arrival is (no rolled box, no missed
    transhipment, no inland leg), so real buffers for a plant's own boxes are likely
    longer.
  - "Covers delay at 99%" means: across all shipments in the period, on time or late,
    no more than 1 in 100 has a delay longer than the stock (the note's definition).
  - A delay equal to the stock does not stop the line (as in `warning.evaluate`).
  - The data are global. No public source gives the delay distribution per trade
    lane, so this is NOT per lane, although the ask said per lane. Per-lane buffers
    need per-vessel arrival data (backtest step 2).

Three ways to read a period, all reported:
  - note formula: the note's continuous exponential on the period's average on-time
    share and average delay, mean x ln((1 - on time) / (1 - a)). For comparison only.
  - pooled months: whole days of stock such that the period's months, each weighed
    the same, together stay within 1 - a. A bad month counts at its own level instead
    of being averaged away, which matters in the tail.
  - worst month: whole days that cover the worst single month of the period at a.
    This is what a plant needs if it cannot predict which month it will face.

Days released by a swap line: if a standing swap line covered every delay past the
`hold` confidence (default 90%), a plant would hold the 90% buffer instead of the
99% one. The difference is the days released. Simulated, illustrative, and only true
where port stock exists in a war (unproven; interviews with distributors).

Run: (cd poc && python3 -m steadpoc.warbuffer). Output is simulated, never a result.
The worked case (5 days of stock, $68,000) is not touched.
"""
import argparse
import math
from dataclasses import dataclass

from .backtest import Month, load_months

CONFIDENCES = (0.90, 0.95, 0.99)
HOLD, FULL = 0.90, 0.99            # swap line covers past HOLD; full buffer is FULL
SHAPES = (0.5, 1.0, 2.0)           # gamma shape k: heavier, exponential, lighter
MAX_DAYS = 3650                    # search cap; a buffer beyond 10 years is an input error

# Illustrative only, the note's own assumptions (not data): one grade's spend and the
# deck's 8% a year carrying cost, to turn released days into cash.
ILLUSTRATIVE_SPEND_PER_YEAR = 10_000_000
ILLUSTRATIVE_CARRY_RATE = 0.08

# Figures the note quotes for comparison (section 3 table, 2026-12-14).
NOTE_FIGURES = {             # period key -> (days for 95%, days for 99%)
    "2023": (9.8, 17.6),
    "2024-01": (13.6, 23.3),
    "2026-09": (15.2, 25.9),
    "2026-10": (15.0, 25.2),
}


@dataclass(frozen=True)
class PeriodInput:
    """One period figure that is not a row of the monthly file."""
    key: str
    on_time_share: float
    mean_late_days: float
    source_url: str
    read_by: str


PERIOD_INPUTS = {
    "2023": PeriodInput(
        "2023", 0.621, 4.83,
        "https://sea-intelligence.com/press-room/249-2023-fy-schedule-reliability-overview",
        "CTO agent opened 2026-12-16: 'from 42.6% to 62.1%'; average delay 'from 6.38 "
        "to 4.83 days in 2023-FY' (Sea-Intelligence, 1 Feb 2024)"),
    "2024-01": PeriodInput(
        "2024-01", 0.516, 6.01,
        "https://maritime-executive.com/index.php/article/red-sea-problems-drive-schedule-reliability-to-lowest-level-in-15-months",
        "cited by the CEO note, opened 2026-12-14; not re-opened by the CTO agent"),
    "2026-10": PeriodInput(
        "2026-10", 0.466, 6.34,
        "https://blogs.tradlinx.com/october-reliability-46-6-or-24-depending-on-the-measure/",
        "secondary source citing Sea-Intelligence GLP issue 183, cited by the CEO note, "
        "opened 2026-12-14. The Sea-Intelligence release (press room no. 425, 27 Nov "
        "2026, 'drops -3.7 PP M/M') could not be opened on 2026-12-16; not checked"),
}


@dataclass(frozen=True)
class Period:
    name: str
    months: tuple            # of (label, on_time_share, mean_late_days)
    sources: tuple           # one line per input, where it came from
    note_key: str | None = None
    calm: bool = False

    @property
    def avg_on_time(self) -> float:
        return sum(m[1] for m in self.months) / len(self.months)

    @property
    def avg_late_days(self) -> float:
        return sum(m[2] for m in self.months) / len(self.months)


# ------------------------------------------------------------------ maths

def _check_conf(a: float) -> None:
    if isinstance(a, bool) or not isinstance(a, (int, float)) or not 0 < a < 1:
        raise ValueError("confidence must be strictly between 0 and 1")


def _check_month(on_time_share: float, mean_late_days: float) -> None:
    if not 0 <= on_time_share <= 1:
        raise ValueError("on-time share must be between 0 and 1")
    if not (isinstance(mean_late_days, (int, float)) and math.isfinite(mean_late_days)
            and mean_late_days > 0):
        raise ValueError("mean late days must be a positive number")


def _check_shape(k: float) -> None:
    if isinstance(k, bool) or not isinstance(k, (int, float)) or not math.isfinite(k) or k <= 0:
        raise ValueError("shape must be a positive number")


def gamma_q(k: float, x: float) -> float:
    """Regularized upper incomplete gamma Q(k, x) = P(Gamma(k, 1) >= x).

    Series below k + 1, Lentz continued fraction above (Numerical Recipes 6.2).
    Exact enough for tails down to about 1e-300; checked in tests against the
    closed forms for k = 1, 2 and 0.5."""
    _check_shape(k)
    if x <= 0:
        return 1.0
    log_pre = -x + k * math.log(x) - math.lgamma(k)
    if x < k + 1:
        term = total = 1.0 / k
        n = k
        for _ in range(10_000):
            n += 1
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-16:
                break
        return max(0.0, 1.0 - total * math.exp(log_pre))
    tiny = 1e-300
    b = x + 1 - k
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 10_000):
        an = -i * (i - k)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-16:
            break
    return math.exp(log_pre) * h


def late_tail(stock_days: int, mean_late_days: float, shape: float = 1.0) -> float:
    """Chance a late shipment's delay, in whole days and at least 1, exceeds the stock.

    For k=1 this is exp(-(S + 0.5) / mean), the same as `stockdays.late_tail`."""
    if isinstance(stock_days, bool) or not isinstance(stock_days, int) or stock_days < 0:
        raise ValueError("stock days must be a whole number, 0 or more")
    _check_month(0.0, mean_late_days)
    _check_shape(shape)
    if stock_days == 0:
        return 1.0
    if shape == 1.0:
        return math.exp(-(stock_days + 0.5) / mean_late_days)
    return gamma_q(shape, (stock_days + 0.5) * shape / mean_late_days)


def exceed_share(stock_days: int, months, shape: float = 1.0) -> float:
    """Share of ALL shipments, months weighed the same, whose delay exceeds the stock."""
    months = tuple(months)
    if not months:
        raise ValueError("give at least one month")
    total = 0.0
    for _, on_time, late in months:
        _check_month(on_time, late)
        total += (1 - on_time) * late_tail(stock_days, late, shape)
    return total / len(months)


def buffer_days(confidence: float, months, shape: float = 1.0) -> int:
    """Fewest whole days of stock such that at most 1 - confidence of shipments,
    pooled across the months, have a longer delay. 0 if the late share is small enough."""
    _check_conf(confidence)
    months = tuple(months)
    target = 1 - confidence
    if exceed_share(0, months, shape) <= target:
        return 0
    lo, hi = 0, 1                      # exceed(lo) > target; find hi with exceed(hi) <= target
    while exceed_share(hi, months, shape) > target:
        lo, hi = hi, hi * 2
        if hi > MAX_DAYS:
            raise ValueError(f"buffer beyond {MAX_DAYS} days: check the inputs")
    while hi - lo > 1:                 # exceed_share falls as stock rises
        mid = (lo + hi) // 2
        if exceed_share(mid, months, shape) > target:
            lo = mid
        else:
            hi = mid
    return hi


def worst_month_buffer(confidence: float, months, shape: float = 1.0) -> tuple:
    """(days, label) for the single month of the period that needs the most stock."""
    months = tuple(months)
    if not months:
        raise ValueError("give at least one month")
    best = max(((buffer_days(confidence, (m,), shape), m[0]) for m in months),
               key=lambda t: t[0])
    return best


def note_formula(confidence: float, on_time_share: float, mean_late_days: float) -> float:
    """The note's continuous exponential: mean x ln((1 - on time) / (1 - a)), at least 0."""
    _check_conf(confidence)
    _check_month(on_time_share, mean_late_days)
    late = 1 - on_time_share
    if late <= 1 - confidence:
        return 0.0
    return mean_late_days * math.log(late / (1 - confidence))


def released_days(months, hold: float = HOLD, full: float = FULL, shape: float = 1.0) -> int:
    """Days of stock a plant could release if a swap line covered delays past `hold`."""
    _check_conf(hold)
    _check_conf(full)
    if not hold < full:
        raise ValueError("hold confidence must be below the full confidence")
    return buffer_days(full, months, shape) - buffer_days(hold, months, shape)


def cash_released(days: float, spend_per_year: float = ILLUSTRATIVE_SPEND_PER_YEAR,
                  carry_rate: float = ILLUSTRATIVE_CARRY_RATE) -> tuple:
    """(cash freed once, carrying cost saved a year). ILLUSTRATIVE inputs, not data."""
    if days < 0 or spend_per_year < 0 or carry_rate < 0:
        raise ValueError("days, spend and carry rate must be 0 or more")
    cash = spend_per_year * days / 365
    return cash, cash * carry_rate


# ------------------------------------------------------------------ periods

def _csv_months(rows, first: str, last: str) -> tuple:
    picked = [m for m in rows if isinstance(m, Month) and first <= m.month <= last]
    usable = tuple((m.month, m.on_time_share, m.mean_lateness_days) for m in picked if m.usable)
    skipped = tuple(m.month for m in picked if not m.usable)
    return usable, skipped


def build_periods(rows=None) -> list:
    """The periods the ask names, plus the monthly-file windows around them.

    Calm reference: 2023 (full year) and the July 2025 to January 2026 lull.
    War: January 2024 (Red Sea), June to December 2024 (Cape routing), July to
    September 2026 and September to October 2026 (Iran war)."""
    rows = load_months() if rows is None else rows
    out = []

    def point(key: str, name: str, calm: bool = False):
        p = PERIOD_INPUTS[key]
        out.append(Period(name, ((key, p.on_time_share, p.mean_late_days),),
                          (f"{key}: {p.source_url} ({p.read_by})",), key, calm))

    def window(first: str, last: str, name: str, calm: bool = False, extra=None):
        months, skipped = _csv_months(rows, first, last)
        if extra:
            months = months + extra[0]
        if not months:
            return
        src = [f"{first} to {last}: poc/data/schedule_reliability_monthly.csv "
               "(Sea-Intelligence releases, first-published)"]
        if skipped:
            src.append(f"skipped {', '.join(skipped)}: average delay not published")
        if extra:
            src += list(extra[1])
        out.append(Period(name, months, tuple(src), None, calm))

    point("2023", "2023 full year (last calm year)", calm=True)
    window("2025-07", "2026-01", "Jul 2025 to Jan 2026 (lull)", calm=True)
    point("2024-01", "Jan 2024 (Red Sea)")
    window("2024-06", "2024-12", "Jun to Dec 2024 (Cape routing)")
    window("2026-07", "2026-09", "Jul to Sep 2026 (Iran war)")
    sep = [m for m in rows if isinstance(m, Month) and m.month == "2026-09" and m.usable]
    if sep:
        p = PERIOD_INPUTS["2026-10"]
        out.append(Period(
            "Sep to Oct 2026 (Iran war)",
            ((sep[0].month, sep[0].on_time_share, sep[0].mean_lateness_days),
             ("2026-10", p.on_time_share, p.mean_late_days)),
            ("2026-09: poc/data/schedule_reliability_monthly.csv",
             f"2026-10: {p.source_url} ({p.read_by})"),
            None, False))
    return out


@dataclass(frozen=True)
class Row:
    period: Period
    note: dict               # confidence -> note formula on period averages
    pooled: dict             # confidence -> whole days, exponential, pooled months
    worst: dict              # confidence -> (days, month label), exponential
    shapes: dict             # shape -> whole days at FULL, pooled
    released: dict           # shape -> days released (HOLD to FULL), pooled


def analyse(periods, confidences=CONFIDENCES, shapes=SHAPES) -> list:
    confidences = tuple(confidences)
    if not confidences:
        raise ValueError("give at least one confidence")
    for a in confidences:
        _check_conf(a)
    for k in shapes:
        _check_shape(k)
    rows = []
    for p in periods:
        rows.append(Row(
            p,
            {a: note_formula(a, p.avg_on_time, p.avg_late_days) for a in confidences},
            {a: buffer_days(a, p.months) for a in confidences},
            {a: worst_month_buffer(a, p.months) for a in confidences},
            {k: buffer_days(FULL, p.months, k) for k in shapes},
            {k: released_days(p.months, shape=k) for k in shapes},
        ))
    return rows


# ------------------------------------------------------------------ report

def _wrap(text: str, width: int = 86) -> list:
    out, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    return out + ([line] if line else [])


def _span(lo, hi) -> str:
    return f"{lo}" if lo == hi else f"{lo} to {hi}"


def note_comparison(month_rows=None) -> list:
    """For each period the note quotes: (key, note figures, recomputed note formula,
    POC whole days), at 95% and 99%. Inputs from PERIOD_INPUTS or the monthly file;
    a key with no input is left out."""
    month_rows = load_months() if month_rows is None else month_rows
    by_month = {m.month: m for m in month_rows if isinstance(m, Month) and m.usable}
    out = []
    for key, figs in NOTE_FIGURES.items():
        if key in by_month:
            on_time, late = by_month[key].on_time_share, by_month[key].mean_lateness_days
        elif key in PERIOD_INPUTS:
            on_time, late = PERIOD_INPUTS[key].on_time_share, PERIOD_INPUTS[key].mean_late_days
        else:
            continue
        one = ((key, on_time, late),)
        out.append((key, figs,
                    (note_formula(0.95, on_time, late), note_formula(0.99, on_time, late)),
                    (buffer_days(0.95, one), buffer_days(0.99, one))))
    return out


def report(rows, confidences=CONFIDENCES, month_rows=None) -> str:
    pc = lambda a: f"{100 * a:g}%"
    lines = [
        "SIMULATED. War-year delay buffer: days of stock that cover delay.",
        "Public: on-time share and average delay of late vessel arrivals (global,",
        "Sea-Intelligence; sources below). ASSUMED: gamma-shaped delay of late shipments",
        "around the published mean (exponential unless stated), whole days, at least 1;",
        "a vessel arrival stands for a shipment; global, not per lane. Not evidence.",
        "",
        "1. Days of stock so that at most 1 - a of ALL shipments wait longer than the stock",
        f"{'period':<34}{'on time':>8}{'late d':>7} | "
        + "".join(f"{'note ' + pc(a):>10}" for a in confidences),
        f"{'':<49} | " + "".join(f"{'POC ' + pc(a):>10}" for a in confidences),
        f"{'':<49} | " + "".join(f"{'worst mo':>10}" for _ in confidences),
    ]
    for r in rows:
        p = r.period
        lines.append(f"{p.name:<34}{100 * p.avg_on_time:7.1f}%{p.avg_late_days:7.2f} | "
                     + "".join(f"{r.note[a]:10.1f}" for a in confidences))
        lines.append(f"{'  (' + str(len(p.months)) + ' month' + ('s' if len(p.months) > 1 else '') + ')':<49} | "
                     + "".join(f"{r.pooled[a]:10d}" for a in confidences))
        lines.append(f"{'':<49} | " + "".join(f"{r.worst[a][0]:10d}" for a in confidences))
    lines += [
        "",
        "  note = the CEO note's formula on period averages (continuous, for comparison);",
        "  POC = whole days, months pooled, POC rounding; worst mo = worst single month.",
        "",
        f"2. Tail shape check at {pc(FULL)} (same monthly means; gamma k, not fitted) and days",
        f"   released if a swap line covered every delay past {pc(HOLD)}",
        f"{'period':<34}" + "".join(f"{f'k={k:g}':>8}" for k in SHAPES)
        + " | " + "".join(f"{f'rel k={k:g}':>10}" for k in SHAPES),
    ]
    for r in rows:
        lines.append(f"{r.period.name:<34}" + "".join(f"{r.shapes[k]:8d}" for k in SHAPES)
                     + " | " + "".join(f"{r.released[k]:10d}" for k in SHAPES))

    calm = [r for r in rows if r.period.calm]
    war = [r for r in rows if not r.period.calm]
    lines.append("")
    if calm and war and all(1.0 in r.shapes and 1.0 in r.released for r in rows):
        c_lo = min(r.shapes[1.0] for r in calm)
        c_hi = max(r.shapes[1.0] for r in calm)
        w_lo = min(r.shapes[1.0] for r in war)
        w_hi = max(r.shapes[1.0] for r in war)
        rel = [r.released[1.0] for r in war]
        k_lo = min(min(r.shapes.values()) for r in war)
        k_hi = max(max(r.shapes.values()) for r in war)
        cash, carry = cash_released(max(rel))
        text = (
            f"Read: on these assumptions a plant needs about {_span(c_lo, c_hi)} days of stock to"
            f" cover {pc(FULL)} of shipments in calm periods and about {_span(w_lo, w_hi)} in the war"
            f" periods, so war adds roughly {_span(w_lo - c_hi, w_hi - c_lo)} days. A swap line"
            f" covering delays past {pc(HOLD)} would release about {_span(min(rel), max(rel))} days"
            f" in the war periods. The tail shape matters more than the war: with the same"
            f" averages the war-period {pc(FULL)} buffer runs from {k_lo} to {k_hi} days as the"
            f" shape moves from light to heavy, and the published averages do not show the"
            f" shape. Illustrative only: at an assumed ${ILLUSTRATIVE_SPEND_PER_YEAR:,} a year"
            f" on one grade and {100 * ILLUSTRATIVE_CARRY_RATE:g}% carrying cost, {max(rel)} days"
            f" is about ${cash:,.0f} of stock once and ${carry:,.0f} a year to carry."
        )
        lines += _wrap(text)
    lines.append("")
    comp = note_comparison(month_rows)
    if comp:
        lines.append("3. Against the note's figures (days at 95% and 99%, one period figure each)")
        for key, (n95, n99), (r95, r99), (p95, p99) in comp:
            lines.append(f"  {key:<8} note {n95:5.1f} {n99:5.1f}   recomputed {r95:5.1f} {r99:5.1f}"
                         f"   POC whole days {p95:3d} {p99:3d}")
        lines += _wrap(
            "Where they differ: the note's sums reproduce to 0.1 day. The POC's whole-day"
            " count (each delay rounded, at least 1 day, stock must cover the delay) moves"
            " each figure by under a day. Pooling a period's months, or covering its worst"
            " month, adds up to about 2 days in war periods, because the bad months set the"
            " tail. The large difference is the tail shape (section 2), which the note's"
            " single exponential hides.")
        lines.append("")
    lines.append("Sources")
    seen = set()
    for r in rows:
        for s in r.period.sources:
            if s not in seen:
                seen.add(s)
                lines += ["  " + l for l in _wrap(s, 84)]
    lines += _wrap(
        "Limits: global vessel arrivals, not a plant's boxes or a lane; rolled boxes and"
        " missed transhipments add delay these figures do not show; the tail shape, the"
        " 90% swap point and the spend are assumptions; and a swap only releases stock if"
        " a distributor still holds the grade at the port in a war, which nobody has"
        " shown yet. Simulated, never a result. The worked case is unchanged.")
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.warbuffer", description=__doc__.splitlines()[0])
    p.add_argument("--confidence", type=float, nargs="+", default=list(CONFIDENCES),
                   help="confidence levels, strictly between 0 and 1 (default 0.90 0.95 0.99)")
    args = p.parse_args(argv)
    try:
        confs = tuple(args.confidence)
        for a in confs:
            _check_conf(a)
        if len(set(confs)) != len(confs):
            raise ValueError("confidence levels must be distinct")
    except ValueError as e:
        p.error(str(e))
    rows = load_months()
    print(report(analyse(build_periods(rows), confs), confs, rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
