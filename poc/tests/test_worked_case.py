"""The numbers published in the short deck and the 2-pager must follow from the model.

The bridge and the yearly cover are the published worked case. The swap figures below them
are the phase 2 loan: no longer in the deck or the brief, kept so its modules stay honest.

If one of these fails, either the code or the pitch materials are wrong. Do not
edit the expected values without changing the deck and the brief in the same
pull request.
"""
import pytest

from steadpoc.annualcover import (Layer, Plant, by_stock_days, first_market_premium_usd, lane_study,
                                  study)
from steadpoc.economics import BridgeCase, SwapCase

# ---------- the worked case since 2026-12-23: one bridge, and the yearly cover ----------

BRIDGE = BridgeCase()
YEAR = study()


def test_bridge_sizes_in_deck_and_brief():
    assert (BRIDGE.late_teu, BRIDGE.late_value_usd) == (20, 600_000)
    assert BRIDGE.gap_days == 6
    assert (BRIDGE.bridge_teu, BRIDGE.bridge_value_usd) == (8, 240_000)


def test_bridge_costs_24k_split_14_5_and_9_5():
    assert BRIDGE.margin_usd == pytest.approx(14_500)
    assert BRIDGE.logistics_usd == pytest.approx(9_500)
    assert BRIDGE.extra_cost_usd == pytest.approx(24_000)
    assert round(100 * BRIDGE.margin_usd / BRIDGE.bridge_value_usd) == 6


def test_bridge_stoppage_range_and_saving_87_to_98_percent():
    assert (BRIDGE.stoppage_low_usd, BRIDGE.stoppage_high_usd) == (180_000, 1_080_000)
    assert round(100 * BRIDGE.saving_vs(BRIDGE.stoppage_low_usd)) == 87
    assert round(100 * BRIDGE.saving_vs(BRIDGE.stoppage_high_usd)) == 98


def test_air_freight_for_the_gap_about_336k():
    """96 tonnes at the November 2026 global average spot rate of $3.50 a kg (Xeneta)."""
    assert BRIDGE.bridge_teu * 12 * 1000 * 3.50 == pytest.approx(336_000)


def test_yearly_layers_and_limit():
    layer = Layer()
    assert (layer.plant_pays_first, layer.cover_pays_next) == (5, 5)
    assert layer.yearly_limit_usd == 120_000
    assert Plant().lots_a_year == 33


def test_yearly_figures_in_deck_and_brief():
    assert round(YEAR.bridges_a_year) == 5
    assert round(YEAR.claim_every_bridge_usd, -4) == 120_000
    assert round(YEAR.expected_claims_usd, -3) == 20_000
    assert round(YEAR.break_even_premium_usd, -3) == 31_000
    assert round(YEAR.indicative_premium_usd, -3) == 38_000
    assert round(100 * YEAR.chance_cover_pays, -1) == 40         # "about 4 years in 10"
    assert round(YEAR.rough_claims_usd, -3) == 55_000


def test_reserve_is_enough_for_about_two_bridges_in_three():
    assert YEAR.reserve_days == BRIDGE.gap_days == 6
    assert YEAR.reserve_enough_share == pytest.approx(2 / 3, abs=0.02)


def test_first_book_of_ten_plants():
    assert round(10 * YEAR.indicative_premium_usd, -5) == 400_000
    assert YEAR.book_limit_usd(10) == 1_200_000
    assert YEAR.book_loss_usd(10, 0.01) == pytest.approx(504_000)
    assert round(first_market_premium_usd(YEAR), -6) == 9_000_000


def test_plant_pays_about_197k_in_a_normal_year():
    assert Plant().reserve_fee_usd == pytest.approx(19_200)
    assert Plant().subscription_usd == 20_000
    assert YEAR.normal_year_bridges == 5
    assert round(YEAR.plant_year_usd(38_000), -3) == 197_000


def test_a_bridge_with_its_yearly_costs_saves_78_to_96_percent_of_a_stop():
    a_bridge = YEAR.year_cost_per_bridge_usd(38_000)
    assert round(a_bridge, -3) == 39_000
    assert round(100 * (1 - a_bridge / BRIDGE.stoppage_low_usd)) == 78
    assert round(100 * (1 - a_bridge / BRIDGE.stoppage_high_usd)) == 96


def test_yearly_cost_by_stock_days():
    """In deck and brief: $197k on 5 days of stock (the stress case), $112k on 10, $75k on 15."""
    cases = by_stock_days((5, 10, 15))
    assert [round(c.bridges_a_year) for c in cases] == [5, 2, 1] and cases[2].bridges_a_year < 1
    costs = [c.plant_year_usd(c.indicative_premium_usd) for c in cases]
    assert [round(x, -3) for x in costs] == [197_000, 112_000, 75_000]
    ceilings = [first_market_premium_usd(c) for c in cases]
    assert round(ceilings[0], -6) == 9_000_000 and round(ceilings[2], -6) == 3_000_000
    assert study(Plant(stock_days=30)).bridges_a_year < 0.1


def test_far_east_to_europe_in_september_2026():
    """In deck and brief: on Xeneta's figures the worked plant would need about 19 days of stock."""
    assert lane_study(0.04, 9.9).stock_days_for_a_normal_year() == 19


def test_the_alternative_of_ten_more_days_of_stock():
    capital, stops = YEAR.more_stock(10)
    assert round(capital, -3) == 44_000
    assert 0.5 < stops < 1


# ---------- phase 2, the stock loan: the worked case until 2026-12-23 ----------

CASE = SwapCase()


def test_line_stops_six_days_without_action():
    assert CASE.downtime_days == 6


def test_stoppage_range_180k_to_1_08m():
    assert CASE.stoppage_cost_usd == 1_080_000
    assert SwapCase(downtime_cost_per_day_usd=30_000).stoppage_cost_usd == 180_000


def test_no_stoppage_when_stock_covers_delay():
    assert SwapCase(safety_stock_days=11).stoppage_cost_usd == 0


def test_swap_costs_68k_split_28_16_24():
    assert CASE.fee_usd == 24_000
    assert CASE.swap_cost_usd == 68_000


def test_lender_yield_about_77_percent_annualized():
    assert CASE.lender_annualized_yield == pytest.approx(0.774, abs=0.001)


def test_loss_reduction_83_to_94_percent():
    assert round(CASE.loss_reduction_vs(CASE.air_bridge_usd) * 100) == 83
    assert round(CASE.loss_reduction_vs(CASE.stoppage_cost_usd) * 100) == 94


def test_premium_about_1_6m_per_100_swaps():
    assert CASE.premium_usd * 100 == 1_600_000
