"""The numbers published in the short deck and the 2-pager must follow from the model.

The published worked case is one draw on a shared port stock (`DrawCase`) and the three ways to
run a foam plant for a year (`sharedstock.py`). The swap figures below them are the phase 2 loan:
no longer in the deck or the brief, kept so its modules stay honest.

If one of these fails, either the code or the pitch materials are wrong. Do not
edit the expected values without changing the deck and the brief in the same
pull request.
"""
import pytest

from steadpoc import sharedstock as ss
from steadpoc.economics import DrawCase, SwapCase
from steadpoc.ownstock import percentile

# ---------- the worked case since 2026-12-23: one draw on the port stock, and the year ----------

DRAW = DrawCase()
YEAR = ss.three_ways()
STAY, ALONE, SHARE = (YEAR[k] for k in (ss.STAY, ss.ALONE, ss.SHARE))


def k(usd, digits=-4):
    return round(usd, digits)


def test_the_plant():
    """8,000 tonnes of foam, a third of it TDI, about 7 tonnes a day; 92 tonnes on site last about 12 days."""
    assert round(DRAW.tdi_tonnes_a_year, -2) == 2_700
    assert round(DRAW.tonnes_a_day, 1) == 7.3 and int(DRAW.site_days) == 12
    assert abs(900_000 / 109 - DRAW.foam_tonnes_a_year) / DRAW.foam_tonnes_a_year < 0.04
    assert int(79 / (18_000 / 3 / 365)) == 4                      # the second Belgian permit: under 5 days


def test_the_late_ship_and_the_gap():
    assert (DRAW.late_tanks, DRAW.late_value_usd) == (10, 550_000)
    assert (DRAW.delay_days, DRAW.stock_days, DRAW.gap_days, DRAW.tanks_needed) == (26, 20, 6, 2)
    assert round(DRAW.gap_days * DRAW.tonnes_a_day) == 44 and DRAW.value_of(2) == 110_000


def test_a_draw_costs_11k_split_6_6_and_4_4():
    assert DRAW.margin_on(2) == pytest.approx(6_600)
    assert DRAW.handling_of(2) == pytest.approx(4_400)
    assert DRAW.draw_cost_usd == pytest.approx(11_000)


def test_the_stop_it_avoids():
    assert (DRAW.stoppage_low_usd, DRAW.stoppage_high_usd) == (180_000, 360_000)


def test_the_port_stock():
    assert (ss.PLANTS, ss.TANKS_EACH, ss.PLANTS * ss.TANKS_EACH) == (10, 2, 20)
    assert k(20 * DRAW.tank_tonnes * DRAW.usd_per_tonne, -5) == 1_100_000


def test_how_often_the_line_stops():
    """In deck and brief: about once a year, once in 7 years, once in 19 years."""
    assert round(STAY.outcome.stops) == 1 and 0.9 < STAY.outcome.stops < 1.1
    assert round(ALONE.one_stop_in_years) == 7 and round(SHARE.one_stop_in_years) == 19


def test_what_a_year_costs():
    """In deck and brief: $350k to $580k, $220k to $240k, $200k to $210k."""
    assert [k(STAY.bill(d).total) for d in (30_000, 60_000)] == [350_000, 580_000]
    assert [k(ALONE.bill(d).total) for d in (30_000, 60_000)] == [220_000, 240_000]
    assert [k(SHARE.bill(d).total) for d in (30_000, 60_000)] == [200_000, 210_000]


def test_tanks_waiting_at_the_port():
    assert (round(STAY.tanks_at_port, 1), round(ALONE.tanks_at_port, 1), round(SHARE.tanks_at_port, 1)) == (5.5, 9.5, 5.1)


def test_what_sharing_is_made_of():
    b, c = SHARE.bill(30_000), SHARE.bill(60_000)
    assert [k(x, -3) for x in (b.own_stock, b.lot, b.bridges, b.fee)] == [113_000, 38_000, 16_000, 20_000]
    assert (k(b.premium, -3), k(c.premium, -3)) == (12_000, 20_000)
    assert round(SHARE.outcome.bridges, 1) == 1.2                 # draws a plant a year


def test_the_proposed_cover_for_ten_plants():
    """Pays in about one year in nine; $0.1M to $0.2M of premium, at most $2M of claims a year."""
    assert (ss.COVER.plant_days, ss.COVER.group_limit_usd) == (10, 2_000_000)
    for d, premium in ((30_000, 100_000), (60_000, 200_000)):
        paid = SHARE.claims(d)
        assert round(1 / (sum(x > 0 for x in paid) / len(paid))) == 9
        assert k(sum(paid) / len(paid) / 0.52, -5) == premium
    assert percentile(SHARE.claims(30_000), 0.99) == pytest.approx(1_230_000, rel=0.05)
    assert percentile(SHARE.claims(60_000), 0.99) == 2_000_000


def test_first_market_ceiling():
    """109 plants, all of them in groups: about $1.3M to $2.2M of premium a year."""
    assert [round(ss.first_market_premium(YEAR, d) / 1e6, 1) for d in (30_000, 60_000)] == [1.3, 2.2]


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
