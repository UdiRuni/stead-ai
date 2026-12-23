"""Deal economics. `DrawCase` holds the worked case used in the deck and the 2-pager.

Lead product since 2026-12-23 (decided by Udi): foam plants that cannot hold more stock share
one stock at the port. A plant whose ship is too late buys from it, and sells the same amount
back when its own tanks land. The yearly side is in `sharedstock.py`.
`SwapCase` is the first worked case, a loan of a whole lot, kept as a phase 2 route.

If you change a default here, the deck and the brief must change too (and the
other way round). poc/tests/test_worked_case.py enforces the published numbers.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class DrawCase:
    """One late ship and one draw on the port stock.

    PUBLIC, opened 2026-12-23:
    - 8,000 tonnes of foam a year and 92 tonnes of TDI on site: the permit of one foam plant in
      Belgium (Flemish permit file 2023_DEP_02136). The average is close: 109 plants in the EEA,
      Switzerland and the UK make about 900,000 tonnes a year
      (https://europur.org/flexible-pu-foam/industry-data/);
    - a third of that weight is TDI: "100 parts of polyols and 50 parts of TDI"
      (https://europur.org/wp-content/uploads/2023/05/Ecoprofile-PU-Foam-2015.pdf);
    - $2,500 a tonne sits in the middle of November 2026 estimates for Europe, $1,945 to $2,990
      (https://www.procurementresource.com/resource-center/toluene-diisocyanate-price-trends,
      https://www.imarcgroup.com/toluene-diisocyanate-pricing-report).
    ASSUMED: everything else. TDI is toluene diisocyanate, one of the two liquids that make
    flexible foam. A tank is a 20-foot tank container.

    How the days are counted. T is the arrival date confirmed when the tanks are loaded.
    `stock_days` is what the plant still has on the day that shipment would normally reach it,
    in its own tanks and in tank containers waiting for it at the port. The late tanks and the
    port stock make the same trip from the same port, so that trip cancels out: the gap at the
    plant is the delay at the port less the stock days."""
    foam_tonnes_a_year: float = 8_000
    tdi_share: float = 1 / 3
    site_tonnes: float = 92
    usd_per_tonne: float = 2_500
    tank_tonnes: float = 22
    late_tanks: int = 10                     # one ship a month
    delay_days: int = 26
    stock_days: int = 20
    downtime_low_usd: float = 30_000         # per day stopped
    downtime_high_usd: float = 60_000
    margin_rate: float = 0.06                # the distributor's, on the price of the goods
    handling_usd_per_tonne: float = 100      # release, transport and extra storage

    def __post_init__(self):
        if min(self.foam_tonnes_a_year, self.tdi_share, self.usd_per_tonne, self.tank_tonnes) <= 0:
            raise ValueError("volumes and price must be above zero")
        if self.late_tanks < 1:
            raise ValueError("a shipment is at least one tank")
        if self.delay_days < 0 or self.stock_days < 0 or self.site_tonnes < 0:
            raise ValueError("days and tonnes on site cannot be negative")
        if self.margin_rate < 0 or self.handling_usd_per_tonne < 0:
            raise ValueError("costs cannot be negative")
        if not 0 <= self.downtime_low_usd <= self.downtime_high_usd:
            raise ValueError("downtime range must run from low to high")

    @property
    def tdi_tonnes_a_year(self) -> float:
        return self.foam_tonnes_a_year * self.tdi_share

    @property
    def tonnes_a_day(self) -> float:
        return self.tdi_tonnes_a_year / 365

    @property
    def site_days(self) -> float:
        """How long the stock the site may hold keeps the line running."""
        return self.site_tonnes / self.tonnes_a_day

    @property
    def late_value_usd(self) -> float:
        return self.late_tanks * self.tank_tonnes * self.usd_per_tonne

    @property
    def gap_days(self) -> int:
        """Days the line would stop with no action, if nothing else lands first."""
        return max(0, self.delay_days - self.stock_days)

    @property
    def tanks_needed(self) -> int:
        """Whole tanks the plant would use during the gap, however long it is."""
        return math.ceil(self.gap_days * self.tonnes_a_day / self.tank_tonnes - 1e-9)

    def days_covered(self, tanks: int) -> int:
        """Whole days this many tanks keep the line running. A day needs its full tonnage, but a
        shortfall under 1% of a day is not counted as a stop."""
        if tanks < 0:
            raise ValueError("tanks cannot be negative")
        return math.floor(tanks * self.tank_tonnes / self.tonnes_a_day + 0.01)

    def value_of(self, tanks: int) -> float:
        if tanks < 0:
            raise ValueError("tanks cannot be negative")
        return tanks * self.tank_tonnes * self.usd_per_tonne

    def margin_on(self, tanks: int) -> float:
        return self.value_of(tanks) * self.margin_rate

    def handling_of(self, tanks: int) -> float:
        return self.value_of(tanks) / self.usd_per_tonne * self.handling_usd_per_tonne

    def cost_of(self, tanks: int) -> float:
        """What drawing this many tanks costs on top of the price of the goods."""
        return self.margin_on(tanks) + self.handling_of(tanks)

    @property
    def draw_cost_usd(self) -> float:
        return self.cost_of(self.tanks_needed)

    @property
    def stoppage_low_usd(self) -> float:
        return self.gap_days * self.downtime_low_usd

    @property
    def stoppage_high_usd(self) -> float:
        return self.gap_days * self.downtime_high_usd


@dataclass(frozen=True)
class SwapCase:
    """Phase 2: a loan of the whole lot, repaid by the late boxes. Not the lead product."""
    notional_usd: float = 1_200_000        # 40 TEU of polypropylene
    teu: int = 40
    delay_days: int = 11                   # late shipment arrives at T+11
    safety_stock_days: int = 5             # thin-stock case
    downtime_cost_per_day_usd: float = 180_000
    lender_yield_usd: float = 28_000       # paid to the distributor hub
    premium_usd: float = 16_000            # placeholder long-stop premium
    fee_rate: float = 0.02                 # stead.ai fee, share of notional
    air_bridge_usd: float = 390_000        # partial air freight alternative

    @property
    def downtime_days(self) -> int:
        """Days the line stops with no action: delay beyond the safety stock."""
        return max(0, self.delay_days - self.safety_stock_days)

    @property
    def stoppage_cost_usd(self) -> float:
        return self.downtime_days * self.downtime_cost_per_day_usd

    @property
    def fee_usd(self) -> float:
        return self.notional_usd * self.fee_rate

    @property
    def swap_cost_usd(self) -> float:
        """Total cost of one swap to the plant (or to its insurer on a covered claim)."""
        return self.lender_yield_usd + self.premium_usd + self.fee_usd

    @property
    def loan_days(self) -> int:
        """Stock goes out at T and the late boxes repay it at T + delay."""
        return self.delay_days

    @property
    def lender_annualized_yield(self) -> float:
        """Simple (not compounded) annualized yield on the lent stock."""
        return self.lender_yield_usd / self.notional_usd * 365 / self.loan_days

    def loss_reduction_vs(self, alternative_cost_usd: float) -> float:
        return 1 - self.swap_cost_usd / alternative_cost_usd

    @property
    def swap_is_worth_it(self) -> bool:
        return self.swap_cost_usd < self.stoppage_cost_usd
