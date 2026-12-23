"""The proposed yearly cover: the plant pays for a normal year, the cover pays in a bad one.

SIMULATED ON PUBLIC AVERAGES. A METHOD, NOT A QUOTE. No insurer has agreed to any of it.

Why it works this way (decided by Udi, 2026-12-23). Cover that pays for every bridge does
not hold up: on the worked case a plant with 5 days of stock needs about five bridges in an
average year, so claims would be about $120,000 against $30,000 to $70,000 of premium. So:

- layer 1, the plant: it pays for its first five bridges of the year (a normal year);
- layer 2, the proposed cover: it pays the extra cost of the next five (a bad year), up to
  $24,000 a bridge and $120,000 a year, and only for bridges the port's arrival record
  confirms;
- above that the plant pays again. The yearly limit bounds what the book can lose.

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases): the
share of vessel arrivals on time and the mean delay of late ones, per month, global.
Lloyd's market ratios for 2025 (expense ratio 35.6%, combined ratio 87.6%):
https://www.lloyds.com/insights/media-centre/press-releases/lloyds-announces-full-year-results-2025

ASSUMED, for underwriters and plants to replace:
- the plant ships $20M a year in 20 TEU lots worth $600,000, so 33 whole lots a year, each
  with 5 days of stock behind it;
- each late lot's delay follows an exponential shape around the month's published mean, as
  in `stockdays.py`; lots are independent within a month, but every plant in the book shares
  the same months, so bad years hit all plants together;
- one bridge costs $24,000 extra whatever its size (the worked case; also the cap). One
  late lot is one bridge, however many purchases it takes. `mean_bridge_cost_usd` checks this:
  sized to its own gap, the average bridge costs less from the reserve alone, so the cover's
  claims lean high, and about the same once longer delays take a second purchase;
- the reserve holds the worked case's 8 TEU, 6 days of use. A longer gap needs a second
  purchase: `reserve_enough_share` says how often the reserve is enough;
- a year is any run of 12 usable months in the file, wrapping round its end.

What the data misses, both ways: it is vessel level, so it does not see boxes rolled to a
later ship or missed connections (claims too low); and it includes delay from war, strikes
and port-wide events, which the cover would exclude or limit (claims too high). Each late lot
is counted on its own, though a bridge leaves the plant with more stock until it trims an
order, so a second delay soon after would need less (claims too high).

THE LANE DECIDES THE PRICE. These are global averages against published schedules. Far East
to Europe ran far worse: 4% on time and 9.9 days late on average across all vessels in
September 2026, against carriers' original schedules (Xeneta,
https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-september-2026). On those
figures `lane_study(0.04, 9.9)` gives about 19 bridges a year for a plant with 5 days of stock:
it would use up the cover every year, so it cannot be covered on these terms. It would need
about 19 days of stock first (`stock_days_for_a_normal_year`). Two rules follow, both proposed:
the delay is counted from the arrival date confirmed when the boxes are loaded, not from the
carrier's first schedule (so delay before loading does not count); and terms are set lane by
lane, on the stock the plant really holds.

FIVE DAYS OF STOCK IS A STRESS CASE. `by_stock_days` prices the same plant on 5, 10 and 15 days,
each time keeping a normal year's bridges with the plant.

Run: (cd poc && python3 -m steadpoc.annualcover)                        the published case
     (cd poc && python3 -m steadpoc.annualcover --on-time 4 --avg-late 9.9)    one lane
Output is simulated, never a result.
"""
import argparse
from dataclasses import dataclass, field, replace

from .backtest import Month, load_months
from .economics import BridgeCase
from .stockdays import stop_share

LLOYDS_EXPENSE_RATIO_2025 = 0.356
LLOYDS_COMBINED_RATIO_2025 = 0.876
YEAR = 12
ROUGH_MONTHS = ("2026-08", "2026-09")     # the two worst months in the file


@dataclass(frozen=True)
class Plant:
    """The worked plant. Assumptions, not data."""
    yearly_spend_usd: float = 20_000_000
    stock_days: int = 5
    reserve_rate: float = 0.08             # yearly reserve fee, share of the reserved value
    subscription_usd: float = 20_000       # stead.ai, flat, never per bridge
    bridge: BridgeCase = field(default_factory=BridgeCase)

    def __post_init__(self):
        if self.yearly_spend_usd < self.bridge.late_value_usd:
            raise ValueError("the plant must ship at least one lot a year")
        if isinstance(self.stock_days, bool) or not isinstance(self.stock_days, int) or self.stock_days < 0:
            raise ValueError("stock days must be a whole number, 0 or more")
        if self.reserve_rate < 0 or self.subscription_usd < 0:
            raise ValueError("fees cannot be negative")

    @property
    def lots_a_year(self) -> int:
        return int(self.yearly_spend_usd // self.bridge.late_value_usd)

    @property
    def reserve_fee_usd(self) -> float:
        """Paid to the distributor for keeping one bridge lot on call, before storage."""
        return self.bridge.bridge_value_usd * self.reserve_rate


@dataclass(frozen=True)
class Layer:
    """The proposed yearly cover, counted in bridges."""
    plant_pays_first: int = 5
    cover_pays_next: int = 5
    max_per_bridge_usd: float = 24_000

    def __post_init__(self):
        for n in (self.plant_pays_first, self.cover_pays_next):
            if isinstance(n, bool) or not isinstance(n, int) or n < 0:
                raise ValueError("bridge counts must be whole numbers, 0 or more")
        if self.max_per_bridge_usd < 0:
            raise ValueError("the cap per bridge cannot be negative")

    @property
    def yearly_limit_usd(self) -> float:
        return self.cover_pays_next * self.max_per_bridge_usd

    def bridges_paid(self, bridges: int) -> int:
        """How many of this year's confirmed bridges the cover pays for."""
        if bridges < 0:
            raise ValueError("bridges cannot be negative")
        return min(max(bridges - self.plant_pays_first, 0), self.cover_pays_next)


def bridge_distribution(month_shares, lots: int) -> list:
    """Chance of 0, 1, 2 ... bridges in a year, exact. `month_shares` holds the share of
    lots that need a bridge in each month; the lots are spread evenly over the months."""
    shares = list(month_shares)
    if not shares or lots < 1:
        raise ValueError("needs at least one month and one lot")
    if any(not 0 <= p <= 1 for p in shares):
        raise ValueError("shares must be between 0 and 1")
    dist = [1.0]
    for lot in range(lots):
        p = shares[lot * len(shares) // lots]
        nxt = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            nxt[k] += v * (1 - p)
            nxt[k + 1] += v * p
        dist = nxt
    return dist


def mean(dist) -> float:
    return sum(k * v for k, v in enumerate(dist))


def paid_distribution(dist, layer: Layer) -> list:
    """Chance that the cover pays for 0, 1 ... bridges in the year."""
    out = [0.0] * (layer.cover_pays_next + 1)
    for bridges, v in enumerate(dist):
        out[layer.bridges_paid(bridges)] += v
    return out


def convolve(a, b) -> list:
    out = [0.0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def year_runs(month_shares) -> list:
    """Every run of 12 months, wrapping round the end of the file."""
    shares = list(month_shares)
    if not shares:
        raise ValueError("no usable months")
    return [[shares[(start + i) % len(shares)] for i in range(YEAR)] for start in range(len(shares))]


@dataclass(frozen=True)
class Study:
    plant: Plant
    layer: Layer
    months: tuple                 # month labels used
    shares: tuple                 # share of lots needing a bridge, per month
    rough_share: float            # the same, average of ROUGH_MONTHS
    inputs: tuple                 # (on-time share, mean days late) behind each month

    # one plant, an average year
    def _over_years(self, f) -> float:
        runs = year_runs(self.shares)
        return sum(f(bridge_distribution(r, self.plant.lots_a_year)) for r in runs) / len(runs)

    @property
    def bridges_a_year(self) -> float:
        return self._over_years(mean)

    @property
    def expected_claims_usd(self) -> float:
        return self._over_years(lambda d: mean(paid_distribution(d, self.layer))) * self.layer.max_per_bridge_usd

    @property
    def claim_every_bridge_usd(self) -> float:
        """What claims would be if the cover paid for every bridge: why it does not."""
        return self.bridges_a_year * self.layer.max_per_bridge_usd

    def _late_beyond(self, days: int) -> float:
        """Share of all lots later than this many days, average month."""
        return sum(stop_share(days, on_time, late) for on_time, late in self.inputs) / len(self.inputs)

    @property
    def reserve_days(self) -> int:
        """Whole days the reserve keeps the line running: 6 for the worked case's 8 TEU."""
        b = self.plant.bridge
        return b.days_covered(b.bridge_teu)

    @property
    def reserve_enough_share(self) -> float:
        """Share of bridges that end before the reserve does. The rest need a second purchase."""
        need = self._late_beyond(self.plant.stock_days)
        return 1 - self._late_beyond(self.plant.stock_days + self.reserve_days) / need if need else 1.0

    def mean_bridge_cost_usd(self, most_teu: int) -> float:
        """Average extra cost of a bridge when each is sized to its own gap and sends at most
        this many containers: 8 is the reserve alone, 20 (the whole late lot) lets a longer
        delay take a second purchase."""
        if isinstance(most_teu, bool) or not isinstance(most_teu, int) or most_teu < 0:
            raise ValueError("containers must be a whole number, 0 or more")
        stock, b = self.plant.stock_days, self.plant.bridge
        need = beyond = self._late_beyond(stock)
        if not need:
            return 0.0
        total, delay = 0.0, stock + 1
        while beyond > 1e-12 * need:
            later = self._late_beyond(delay)
            teu = replace(b, delay_days=delay, safety_stock_days=stock).bridge_teu
            total += (beyond - later) * b.cost_of(min(teu, most_teu))
            beyond, delay = later, delay + 1
        return total / need

    def land_anyway_share(self, release_day: int) -> float:
        """Of the boxes still missing this many days after T, the share that land before the
        plant's own stock ends. With no tracking at all, these would be the false alarms."""
        if release_day < 0:
            raise ValueError("the release comes after T")
        missing = self._late_beyond(release_day)
        if release_day >= self.plant.stock_days or not missing:
            return 0.0                                  # by then a delay beyond the stock is a fact
        return 1 - self._late_beyond(self.plant.stock_days) / missing

    @property
    def chance_cover_pays(self) -> float:
        return self._over_years(lambda d: sum(v for k, v in enumerate(d) if self.layer.bridges_paid(k) > 0))

    # price
    @property
    def break_even_premium_usd(self) -> float:
        return self.expected_claims_usd / (1 - LLOYDS_EXPENSE_RATIO_2025)

    @property
    def indicative_premium_usd(self) -> float:
        """Premium at which claims plus expenses equal the Lloyd's 2025 combined ratio."""
        return self.expected_claims_usd / (LLOYDS_COMBINED_RATIO_2025 - LLOYDS_EXPENSE_RATIO_2025)

    # a year in which every month looks like the two worst
    @property
    def _rough(self) -> list:
        return bridge_distribution([self.rough_share] * YEAR, self.plant.lots_a_year)

    @property
    def rough_bridges(self) -> float:
        return mean(self._rough)

    @property
    def rough_claims_usd(self) -> float:
        return mean(paid_distribution(self._rough, self.layer)) * self.layer.max_per_bridge_usd

    # a book of plants that share the same months
    def book_distribution(self, plants: int) -> list:
        """Chance of 0, 1 ... bridges paid by the whole book in a year. Exact: plants are
        independent within a given year but share its months, so bad years are common."""
        if isinstance(plants, bool) or not isinstance(plants, int) or plants < 1:
            raise ValueError("a book needs at least one plant")
        runs = year_runs(self.shares)
        total = [0.0] * (plants * self.layer.cover_pays_next + 1)
        for r in runs:
            one = paid_distribution(bridge_distribution(r, self.plant.lots_a_year), self.layer)
            book = [1.0]
            for _ in range(plants):
                book = convolve(book, one)
            for k, v in enumerate(book):
                total[k] += v / len(runs)
        return total

    def book_loss_usd(self, plants: int, chance: float) -> float:
        """Smallest yearly claim total that is exceeded with at most this chance."""
        if not 0 < chance < 1:
            raise ValueError("chance must be between 0 and 1")
        tail = 1.0
        for k, v in enumerate(self.book_distribution(plants)):
            tail -= v
            if tail <= chance + 1e-12:
                return k * self.layer.max_per_bridge_usd
        return plants * self.layer.yearly_limit_usd

    def book_limit_usd(self, plants: int) -> float:
        return plants * self.layer.yearly_limit_usd

    # what the plant pays, and its main alternative
    @property
    def normal_year_bridges(self) -> int:
        """Bridges the plant itself pays for in an average year: all but those the cover takes.
        Above the cover's last bridge the plant pays again."""
        bridges = round(self.bridges_a_year)
        return bridges - self.layer.bridges_paid(bridges)

    def plant_year_usd(self, premium_usd: float) -> float:
        """What a normal year costs the plant: its bridges, the reserve, us, the premium.
        Left out: false alarms, storage of the reserve, a reserve for any second grade."""
        return (self.normal_year_bridges * self.plant.bridge.extra_cost_usd
                + self.plant.reserve_fee_usd + self.plant.subscription_usd + premium_usd)

    def year_cost_per_bridge_usd(self, premium_usd: float) -> float | None:
        """What the plant pays in an average year, for each bridge it gets: the figure to
        compare with a stop. None when an average year brings no bridge."""
        n = round(self.bridges_a_year)
        return self.plant_year_usd(premium_usd) / n if n else None

    def stock_days_for_a_normal_year(self, bridges: int | None = None) -> int:
        """Fewest stock days at which an average year brings no more than this many bridges
        (default: the plant's own share). How the terms would be set lane by lane."""
        target = self.layer.plant_pays_first if bridges is None else bridges
        if target <= 0:
            raise ValueError("needs at least one bridge a year")
        days = 0
        while self._late_beyond(days) * self.plant.lots_a_year > target + 0.05:   # 5.01 is five
            days += 1
        return days

    def more_stock(self, extra_days: int, cost_of_capital: float = 0.08):
        """(yearly capital cost before storage, stops a year left) if the plant just holds
        more stock instead. The honest alternative for a plant with room and cash."""
        if extra_days < 0:
            raise ValueError("extra days cannot be negative")
        capital = self.plant.yearly_spend_usd / 365 * extra_days * cost_of_capital
        return capital, self._late_beyond(self.plant.stock_days + extra_days) * self.plant.lots_a_year


def first_market_premium_usd(s: "Study", tonnes: float = 2_000_000, tonnes_per_teu: float = 12) -> float:
    """Ceiling, not a forecast: the premium if every tonne of the first market were covered.

    2 million tonnes: ChemOrbis, 5 Dec 2025, projected polypropylene imports into Europe for
    2025. 12 tonnes per TEU: a 40-foot box (2 TEU) takes about 24.75 t in 25 kg bags."""
    if tonnes < 0 or tonnes_per_teu <= 0:
        raise ValueError("tonnes must be 0 or more and tonnes per TEU above zero")
    goods = tonnes / tonnes_per_teu * s.plant.bridge.usd_per_teu
    return goods * s.indicative_premium_usd / s.plant.yearly_spend_usd


def study(plant: Plant = None, layer: Layer = None, months=None) -> Study:
    plant, layer = plant or Plant(), layer or Layer()
    usable = [m for m in (load_months() if months is None else months) if m.usable]
    if not usable:
        raise ValueError("no usable months")
    share = {m.month: stop_share(plant.stock_days, m.on_time_share, m.mean_lateness_days) for m in usable}
    rough = [share[m] for m in ROUGH_MONTHS if m in share] or [max(share.values())]
    inputs = tuple((m.on_time_share, m.mean_lateness_days) for m in {m.month: m for m in usable}.values())
    return Study(plant, layer, tuple(share), tuple(share.values()), sum(rough) / len(rough), inputs)


def lane_study(on_time_share: float, avg_days_late: float, plant: Plant = None, layer: Layer = None) -> Study:
    """The same model on one lane, every month alike. `avg_days_late` is the average over all
    vessels, as Xeneta gives it; on-time ships are taken as 0 days late."""
    if not 0 <= on_time_share < 1:
        raise ValueError("the on-time share must be from 0 to below 1")
    if avg_days_late <= 0:
        raise ValueError("the average delay must be above zero")
    month = Month("one lane", on_time_share, avg_days_late / (1 - on_time_share), "given by the user", "")
    return study(plant, layer, [month])


def by_stock_days(days=(5, 10, 15), plant: Plant = None, months=None) -> list:
    """The same plant on more or fewer days of stock. The plant keeps a normal year's bridges
    each time, at least one, and the cover pays the next five."""
    plant, out = plant or Plant(), []
    for d in days:
        p = replace(plant, stock_days=d)
        share = max(1, round(study(p, months=months).bridges_a_year))
        out.append(study(p, Layer(plant_pays_first=share), months))
    return out


def report(s: Study, plants: int = 10) -> str:
    b, l, p = s.plant.bridge, s.layer, s.plant
    prem = s.indicative_premium_usd
    first, last = l.plant_pays_first + 1, l.plant_pays_first + l.cover_pays_next
    cap10, stops10 = s.more_stock(10)
    per = s.year_cost_per_bridge_usd(prem)
    table = []
    if len(s.months) > 1:
        table = ["", "THE SAME PLANT ON MORE STOCK (it keeps a normal year's bridges, at least one)",
                 "  stock days   bridges a year   plant keeps   premium   plant's normal year   market ceiling"]
        for x in by_stock_days(plant=p):
            y = x.indicative_premium_usd
            table.append(f"  {x.plant.stock_days:>10}   {x.bridges_a_year:>14.1f}   {x.layer.plant_pays_first:>11}   "
                         f"{f'${y:,.0f}':>7}   {f'${x.plant_year_usd(y):,.0f}':>19}   "
                         f"{f'${first_market_premium_usd(x):,.0f}':>14}")
    if prem >= l.yearly_limit_usd > 0:
        verdict = ["  -> NOT INSURABLE on these terms: the premium passes the yearly limit. Raise the stock",
                   "     days for this lane, or the plant's share"]
        ceiling = []
    else:
        verdict = []
        ceiling = ["  first market ceiling, all of Europe's polypropylene imports covered: "
                   f"${first_market_premium_usd(s):,.0f} a year"]
    return "\n".join([
        "SIMULATED on public monthly averages. A METHOD, NOT A QUOTE. No insurer has agreed to it.",
        (f"months used: {len(s.months)} ({s.months[0]} to {s.months[-1]}), global vessel averages"
         if len(s.months) > 1 else "one lane, the same every month, on the figures you gave"),
        "",
        "THE PLANT (assumptions)",
        f"  ships ${p.yearly_spend_usd:,.0f} a year in {p.lots_a_year} lots of ${b.late_value_usd:,.0f}, "
        f"{p.stock_days} days of stock behind each",
        f"  bridges in an average year:        {s.bridges_a_year:.1f}",
        f"  if the cover paid for every one:   ${s.claim_every_bridge_usd:,.0f} of claims a year",
        f"  a reserve of {b.bridge_teu} TEU ({s.reserve_days} days) is enough for {s.reserve_enough_share:.0%} of them; "
        f"the others outlast it and need a second purchase",
        f"  a bridge sized to its own gap costs ${s.mean_bridge_cost_usd(b.bridge_teu):,.0f} on average from the "
        f"reserve alone, ${s.mean_bridge_cost_usd(b.late_teu):,.0f} with second purchases (we use "
        f"${b.extra_cost_usd:,.0f} for every one)",
        f"  stock days at which an average year brings {l.plant_pays_first} bridges or fewer: "
        f"{s.stock_days_for_a_normal_year() if l.plant_pays_first else 'none'}",
        "",
        "THE PROPOSED COVER",
        f"  plant pays bridges 1 to {l.plant_pays_first}; cover pays bridges {first} to {last}, up to "
        f"${l.max_per_bridge_usd:,.0f} each, ${l.yearly_limit_usd:,.0f} a year",
        f"  chance it pays anything in a year: {s.chance_cover_pays:.0%}",
        f"  expected claims:                   ${s.expected_claims_usd:,.0f} a plant a year",
        f"  break-even premium:                ${s.break_even_premium_usd:,.0f} "
        f"(Lloyd's 2025 expense ratio {LLOYDS_EXPENSE_RATIO_2025:.1%})",
        f"  indicative premium:                ${prem:,.0f} "
        f"(Lloyd's 2025 combined ratio {LLOYDS_COMBINED_RATIO_2025:.1%}), "
        f"{prem / p.yearly_spend_usd:.2%} of the goods shipped",
        f"  a year as rough as {' and '.join(ROUGH_MONTHS) if len(s.months) > 1 else 'this lane'} "
        f"throughout: {s.rough_bridges:.1f} bridges, "
        f"${s.rough_claims_usd:,.0f} of claims a plant",
        *verdict, "",
        f"A FIRST BOOK OF {plants} PLANTS, sharing the same bad months",
        f"  premium ${plants * prem:,.0f}; expected claims ${plants * s.expected_claims_usd:,.0f}",
        f"  1 year in 10 above ${s.book_loss_usd(plants, 0.10):,.0f}; 1 in 100 above "
        f"${s.book_loss_usd(plants, 0.01):,.0f}; never above ${s.book_limit_usd(plants):,.0f}",
        *ceiling,
        "",
        "WHAT THE PLANT PAYS IN A NORMAL YEAR",
        f"  {s.normal_year_bridges} bridges ${s.normal_year_bridges * b.extra_cost_usd:,.0f}, reserve "
        f"${p.reserve_fee_usd:,.0f}, stead.ai ${p.subscription_usd:,.0f}, premium ${prem:,.0f}: "
        f"${s.plant_year_usd(prem):,.0f}" + (f", or ${per:,.0f} a bridge" if per else ""),
        f"  one stop avoided is worth ${b.stoppage_low_usd:,.0f} to ${b.stoppage_high_usd:,.0f}",
        f"  alternative, 10 more days of stock: ${cap10:,.0f} a year in capital before storage, "
        f"{stops10:.1f} stops a year left",
        *table,
    ])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="steadpoc.annualcover", description=__doc__.splitlines()[0])
    ap.add_argument("--stock-days", type=int, default=5)
    ap.add_argument("--spend", type=float, default=20_000_000, help="goods shipped a year, USD")
    ap.add_argument("--plant-pays", type=int, default=5, help="bridges the plant pays for first")
    ap.add_argument("--cover-pays", type=int, default=5, help="bridges the cover pays for next")
    ap.add_argument("--plants", type=int, default=10, help="plants in the first book")
    ap.add_argument("--on-time", type=float, help="one lane: percent of vessels on time")
    ap.add_argument("--avg-late", type=float, help="one lane: average days late across all vessels")
    a = ap.parse_args(argv)
    if (a.on_time is None) != (a.avg_late is None):
        ap.error("--on-time and --avg-late go together")
    try:
        plant, layer = Plant(yearly_spend_usd=a.spend, stock_days=a.stock_days), Layer(a.plant_pays, a.cover_pays)
        s = study(plant, layer) if a.on_time is None else lane_study(a.on_time / 100, a.avg_late, plant, layer)
        print(report(s, a.plants))
    except ValueError as e:
        ap.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
