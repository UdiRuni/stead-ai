"""Deal economics. `BridgeCase` holds the worked case used in the deck and the 2-pager.

Lead product since 2026-12-23 (decided by Udi): the bridge purchase. The plant buys only
the stock that covers the gap, keeps its late shipment, and pays the extra cost.
`SwapCase` is the earlier worked case, a loan of the whole lot, kept as the phase 2 route.

If you change a default here, the deck and the brief must change too (and the
other way round). poc/tests/test_worked_case.py enforces the published numbers.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BridgeCase:
    """One bridge: 20 TEU run 11 days late, the plant holds 5 days, 8 TEU cover the gap.

    Every figure is an assumption, not data. A TEU is one 20-foot container; about 12
    tonnes of resin each (a 40-foot box takes about 24.75 t in 25 kg bags on pallets).

    How the days are counted. T is the arrival date confirmed when the boxes are loaded.
    `safety_stock_days` is what the plant still holds on the day that shipment would
    normally reach it, so the trip from port to plant is already inside it. The late boxes
    and the reserved lot make the same trip from the same port, so that trip cancels out:
    the gap at the plant is the delay at the port less the stock days.
    stead.ai's fee is not in the cost of a bridge: it is a flat yearly subscription, so
    we gain nothing from calling one."""
    late_teu: int = 20
    usd_per_teu: float = 30_000
    delay_days: int = 11
    safety_stock_days: int = 5
    lot_lasts_days: float = 15               # the plant uses 20 TEU in 15 days
    downtime_low_usd: float = 30_000         # per day stopped
    downtime_high_usd: float = 180_000
    margin_usd_per_teu: float = 14_500 / 8   # the distributor's rush margin, about 6%
    logistics_usd_per_teu: float = 9_500 / 8  # transport and 3 weeks of extra storage

    def __post_init__(self):
        if self.late_teu <= 0 or self.usd_per_teu <= 0 or self.lot_lasts_days <= 0:
            raise ValueError("lot size, value and use must be above zero")
        if self.delay_days < 0 or self.safety_stock_days < 0:
            raise ValueError("days cannot be negative")
        if not 0 <= self.downtime_low_usd <= self.downtime_high_usd:
            raise ValueError("downtime range must run from low to high")

    @property
    def late_value_usd(self) -> float:
        return self.late_teu * self.usd_per_teu

    @property
    def gap_days(self) -> int:
        """Days the line would stop with no action, if nothing else arrives first (at this
        rate of use the plant's next lot is due 15 days after this one)."""
        return max(0, self.delay_days - self.safety_stock_days)

    @property
    def bridge_teu(self) -> int:
        """Whole containers that cover the gap, never more than the late lot."""
        return min(self.late_teu, self.teu_needed)

    @property
    def teu_needed(self) -> int:
        """Whole containers the plant would use during the gap, however long it is."""
        return math.ceil(self.gap_days * self.late_teu / self.lot_lasts_days - 1e-9)

    def days_covered(self, teu: int) -> int:
        """Whole days this many containers keep the line running."""
        if teu < 0:
            raise ValueError("containers cannot be negative")
        return math.floor(teu * self.lot_lasts_days / self.late_teu + 1e-9)

    def cost_of(self, teu: int) -> float:
        """What releasing this many containers costs on top of the price of the stock."""
        if teu < 0:
            raise ValueError("containers cannot be negative")
        return teu * (self.margin_usd_per_teu + self.logistics_usd_per_teu)

    @property
    def bridge_value_usd(self) -> float:
        return self.bridge_teu * self.usd_per_teu

    @property
    def margin_usd(self) -> float:
        return self.bridge_teu * self.margin_usd_per_teu

    @property
    def logistics_usd(self) -> float:
        return self.bridge_teu * self.logistics_usd_per_teu

    @property
    def extra_cost_usd(self) -> float:
        """What one bridge costs on top of the price of the stock itself."""
        return self.cost_of(self.bridge_teu)

    @property
    def stoppage_low_usd(self) -> float:
        return self.gap_days * self.downtime_low_usd

    @property
    def stoppage_high_usd(self) -> float:
        return self.gap_days * self.downtime_high_usd

    def saving_vs(self, stoppage_usd: float) -> float:
        if stoppage_usd <= 0:
            raise ValueError("no stoppage to compare with")
        return 1 - self.extra_cost_usd / stoppage_usd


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
