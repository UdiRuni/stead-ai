"""How often does a delay outrun a plant's stock? Share of shipments by days of stock.

SIMULATED. Asked by the CEO agent on 2026-11-28 (outside-reader question 2): the
worked case assumes 5 days of stock, while the brief says plants often hold about 30.
This module gives, for 5, 10, 15 and 30 days of safety stock, the share of all
shipments whose delay is longer than the stock, so the line would stop with no action.
It is the first step to a market size, not a market size.

What is public and what is not:

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases):
  the monthly share of vessel arrivals on time and the average delay of late
  arrivals, global.

ASSUMED (the answer depends on these, especially at 30 days):
  - each late shipment's delay follows an exponential shape around the published
    monthly mean, rounded to whole days, at least 1 day (the same shape as
    `simulate.py`, `backtest.py`, `leadtime.py` and `longstop.py`);
  - a shipment is late or on time as one vessel arrival is (no transhipment, no
    inland leg, no customs hold);
  - every shipment of the plant has the same days of stock behind it;
  - a delay equal to the stock does not stop the line (as in `warning.evaluate`).

Under the exponential shape the share is exact, so no random draws are needed:
  P(stop) = (1 - on-time share) * exp(-(S + 0.5) / mean late days), for S >= 1.
A Monte Carlo check (`monte_carlo`) draws the same model to confirm it, and
`shape_sensitivity` redraws with heavier and lighter tails of the same mean, because
the 30 day share is a tail far beyond the mean, which one published average cannot pin
down. Read the 30 day column as an order of magnitude at best.

Run: (cd poc && python3 -m steadpoc.stockdays). Output is simulated, never a result.
"""
import argparse
import csv
import math
import random
from dataclasses import dataclass, field

from .backtest import Month, load_months

STOCK_DAYS = (5, 10, 15, 30)
# Gamma shape k with the same mean: 1 is the exponential used everywhere in the POC;
# 0.5 is a heavier tail (more very long delays), 2 a lighter one. Assumptions, not fits.
SHAPES = (0.5, 1.0, 2.0)
MC_DRAWS = 20_000            # late shipments drawn per month in the shape check
SEED = 18                    # the POC's usual seed
_TAIL_EPS = 1e-15


def _check_stock(stock_days) -> tuple:
    stock_days = tuple(stock_days)
    if not stock_days:
        raise ValueError("give at least one stock level")
    for s in stock_days:
        if not isinstance(s, int) or isinstance(s, bool) or s < 0:
            raise ValueError("stock days must be whole numbers, 0 or more")
    if len(set(stock_days)) != len(stock_days):
        raise ValueError("stock levels must be distinct")
    return stock_days


def _check_month(on_time_share: float, mean_late_days: float) -> None:
    if not 0 <= on_time_share <= 1:
        raise ValueError("on-time share must be between 0 and 1")
    if not mean_late_days > 0:
        raise ValueError("mean late days must be positive")


def late_tail(stock_days: int, mean_late_days: float) -> float:
    """Chance a late shipment's rounded delay (at least 1 day) is longer than the stock."""
    _check_stock((stock_days,))
    _check_month(0.0, mean_late_days)
    if stock_days == 0:
        return 1.0                       # every late shipment is at least 1 day late
    return math.exp(-(stock_days + 0.5) / mean_late_days)


def stop_share(stock_days: int, on_time_share: float, mean_late_days: float) -> float:
    """Share of ALL shipments that would stop the line with this much stock."""
    _check_month(on_time_share, mean_late_days)
    return (1 - on_time_share) * late_tail(stock_days, mean_late_days)


def _p_delay(k: int, mean: float) -> float:
    """Chance a late shipment is exactly k days late under the rounded exponential."""
    lo = 0.0 if k == 1 else math.exp(-(k - 0.5) / mean)
    return (1.0 if k == 1 else lo) - math.exp(-(k + 0.5) / mean)


def mean_stop_days(stock_days: int, mean_late_days: float) -> float:
    """Average days the line stops, given that it stops (exact under the model).

    With 1 day of stock or more, the days past the stock are geometric with
    q = exp(-1 / mean), so the average is 1 / (1 - q) whatever the stock: the
    exponential tail has no memory. With no stock it is the mean rounded delay."""
    _check_stock((stock_days,))
    _check_month(0.0, mean_late_days)
    q = math.exp(-1 / mean_late_days)
    if stock_days >= 1:
        return 1 / (1 - q)
    total, k = 0.0, 1
    while True:
        total += k * _p_delay(k, mean_late_days)
        if math.exp(-(k + 0.5) / mean_late_days) < _TAIL_EPS:
            return total
        k += 1


@dataclass(frozen=True)
class MonthShares:
    month: str
    on_time_share: float
    mean_late_days: float
    shares: dict = field(default_factory=dict)       # stock days -> share of shipments


@dataclass(frozen=True)
class Study:
    months: tuple
    skipped: tuple
    stock_days: tuple

    def average(self, s: int) -> float | None:
        """Plain mean of the monthly shares (each month weighs the same)."""
        return sum(m.shares[s] for m in self.months) / len(self.months) if self.months else None

    def month_range(self, s: int):
        if not self.months:
            return None
        lowest = min(self.months, key=lambda m: m.shares[s])
        highest = max(self.months, key=lambda m: m.shares[s])
        return lowest, highest


def study(months, stock_days=STOCK_DAYS) -> Study:
    stock_days = _check_stock(stock_days)
    done, skipped = [], []
    for m in months:
        if not isinstance(m, Month) or not m.usable:
            skipped.append(m)
            continue
        done.append(MonthShares(m.month, m.on_time_share, m.mean_lateness_days,
                                {s: stop_share(s, m.on_time_share, m.mean_lateness_days)
                                 for s in stock_days}))
    return Study(tuple(done), tuple(skipped), stock_days)


def draw_delay(rng: random.Random, mean_late_days: float, shape: float = 1.0) -> int:
    """One late shipment's delay in whole days, at least 1, gamma shape with this mean."""
    if not shape > 0:
        raise ValueError("shape must be positive")
    if shape == 1.0:
        x = rng.expovariate(1 / mean_late_days)          # identical to simulate.py
    else:
        x = rng.gammavariate(shape, mean_late_days / shape)
    return max(1, round(x))


def monte_carlo(months, stock_days=STOCK_DAYS, shape: float = 1.0,
                draws: int = MC_DRAWS, seed: int = SEED) -> dict:
    """Average over usable months of the drawn share of shipments that stop.

    Draws only late shipments and scales by each month's late share, so the noise
    is in the delay tail only. Deterministic for a given seed."""
    stock_days = _check_stock(stock_days)
    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 1:
        raise ValueError("draws must be a whole number, 1 or more")
    usable = [m for m in months if isinstance(m, Month) and m.usable]
    if not usable:
        return {s: None for s in stock_days}
    sums = dict.fromkeys(stock_days, 0.0)
    for index, m in enumerate(usable):
        rng = random.Random(seed + index)
        delays = [draw_delay(rng, m.mean_lateness_days, shape) for _ in range(draws)]
        for s in stock_days:
            sums[s] += (1 - m.on_time_share) * sum(d > s for d in delays) / draws
    return {s: sums[s] / len(usable) for s in stock_days}


def shape_sensitivity(months, stock_days=STOCK_DAYS, shapes=SHAPES,
                      draws: int = MC_DRAWS, seed: int = SEED) -> dict:
    return {k: monte_carlo(months, stock_days, k, draws, seed) for k in shapes}


def _pct(x: float | None) -> str:
    """Two significant figures, so small tail shares stay readable."""
    if x is None:
        return "n/a"
    if x == 0:
        return "0%"
    return f"{100 * x:#.2g}".rstrip(".") + "%"


def _one_in(x: float | None) -> str:
    """'1 in N' with N rounded to two significant figures."""
    if not x:
        return "none"
    n = 1 / x
    return f"1 in {float(f'{n:.2g}'):,.0f}"


def _per_1000(x: float | None) -> str:
    if x is None:
        return "n/a"
    v = 1000 * x
    return f"{v:.1f}" if v < 10 else f"{v:.0f}"


def _wrap(text: str, width: int = 84) -> list:
    out, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    return out + ([line] if line else [])


def report(s: Study, sensitivity: dict | None = None) -> str:
    cols = s.stock_days
    head = lambda label: f"{label:<22}" + "".join(f"{f'{d} days':>10}" for d in cols)
    lines = [
        "SIMULATED. How often does a delay outrun a plant's stock?",
        "Public: monthly on-time share and average delay of late vessel arrivals",
        "(global, Sea-Intelligence press releases). ASSUMED: each late shipment's delay",
        "has an exponential shape around the monthly mean (as in the rest of the POC);",
        "every shipment has the same days of stock. Assumptions, not evidence.",
        "",
    ]
    if not s.months:
        lines.append("(no usable months)")
        return "\n".join(lines)
    lines += [
        f"months replayed: {len(s.months)} ({s.months[0].month} to {s.months[-1].month})"
        + (f", skipped {len(s.skipped)} (average delay not published)" if s.skipped else ""),
        "",
        "share of ALL shipments that would stop the line, by days of safety stock",
        f"{'month   on time  late d':<22}" + "".join(f"{f'{d} days':>10}" for d in cols),
    ]
    for m in s.months:
        lines.append(f"{m.month}  {100 * m.on_time_share:4.1f}%  {m.mean_late_days:5.2f}"
                     .ljust(22) + "".join(f"{_pct(m.shares[d]):>10}" for d in cols))
    lines.append("")
    lines.append(f"{'average of months':<22}" + "".join(f"{_pct(s.average(d)):>10}" for d in cols))
    lines.append(f"{'lowest month':<22}" + "".join(f"{_pct(s.month_range(d)[0].shares[d]):>10}" for d in cols))
    lines.append(f"{'highest month':<22}" + "".join(f"{_pct(s.month_range(d)[1].shares[d]):>10}" for d in cols))
    lines.append(f"{'per 1,000 shipments':<22}" + "".join(f"{_per_1000(s.average(d)):>10}" for d in cols))
    mean_late = sum(m.mean_late_days for m in s.months) / len(s.months)
    lines.append(f"{'avg stop when it stops':<22}"
                 + "".join(f"{f'{mean_stop_days(d, mean_late):.1f} d':>10}" for d in cols))
    if sensitivity:
        lines += ["", "same, averaged, if the delay tail is heavier or lighter (same monthly mean;",
                  f"gamma shape, Monte Carlo {MC_DRAWS:,} late shipments a month; not fitted to data)",
                  head("tail shape")]
        names = {0.5: "heavier (k=0.5)", 1.0: "exponential (k=1)", 2.0: "lighter (k=2)"}
        for k, avg in sensitivity.items():
            lines.append(f"{names.get(k, f'k={k}'):<22}" + "".join(f"{_pct(avg[d]):>10}" for d in cols))
    late = sum(1 - m.on_time_share for m in s.months) / len(s.months)
    lo, hi = cols[0], cols[-1]
    lines += ["", f"Read: on these assumptions {_pct(late)} of shipments are late on average, but few"
              f" delays are long. With {lo} days of stock the line would stop on about"
              f" {_one_in(s.average(lo))} shipments; with {hi} days, about {_one_in(s.average(hi))}."]
    if sensitivity and all(sensitivity[k][hi] is not None for k in sensitivity):
        tail = [sensitivity[k][hi] for k in sensitivity]
        lines[-1] += (f" The {hi} day share runs from {_pct(min(tail))} to {_pct(max(tail))} as the"
                      " tail shape changes, and the published averages do not show the shape.")
    lines[-1] += (" Under the exponential shape a plant with more stock stops less often but not"
                  " for fewer days when it does (the tail has no memory), an artefact of the"
                  " assumption. Real stock per grade and the real tail of delays must come from"
                  " plants and from arrival data (backtest step 2). Simulated shares, not a"
                  " market size.")
    lines[-1:] = _wrap(lines[-1])
    return "\n".join(lines)


def write_csv(s: Study, path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "on_time_share", "mean_late_days"]
                   + [f"stop_share_{d}d" for d in s.stock_days] + ["note"])
        for m in s.months:
            w.writerow([m.month, f"{m.on_time_share:.3f}", f"{m.mean_late_days:.2f}"]
                       + [f"{m.shares[d]:.6f}" for d in s.stock_days]
                       + ["SIMULATED: exponential delay shape assumed"])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="steadpoc.stockdays", description=__doc__.splitlines()[0])
    p.add_argument("--stock", type=int, nargs="+", default=list(STOCK_DAYS),
                   help="days of safety stock to show (default: 5 10 15 30)")
    p.add_argument("--csv", help="also write the per-month table to this CSV file")
    p.add_argument("--no-sensitivity", action="store_true",
                   help="skip the tail shape check (faster)")
    args = p.parse_args(argv)
    try:
        stock = _check_stock(args.stock)
    except ValueError as e:
        p.error(str(e))
    months = load_months()
    s = study(months, stock)
    sens = None if args.no_sensitivity else shape_sensitivity(months, stock)
    print(report(s, sens))
    if args.csv:
        write_csv(s, args.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
