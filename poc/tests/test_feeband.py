"""Lender fee band. SIMULATED: distributor inputs invented, plant inputs the deck's."""
import math
from dataclasses import replace

import pytest

from steadpoc.economics import SwapCase
from steadpoc.feeband import (AIR, BUY, BUY_DIRECT, CLEARS, NO_BAND, NO_NEED,
                              PROFILES, PUBLISHED_FEE_USD, STOP, Distributor, FeeBand,
                              Plant, adverse_move, delay_sensitivity, floor_sensitivity,
                              main, report, resin_adverse_move)
from steadpoc.pricemoves import Point

RISK_95 = 0.03628327634428208          # 5th worst of 93 one-month resin moves
BASE = FeeBand(price_risk=RISK_95, plant_price_risk=RISK_95)
NO_RISK = FeeBand()
CASH = Plant(has_cash=True, has_room=True)


# The worked case is read, never changed
def test_published_fee_is_the_worked_case():
    assert PUBLISHED_FEE_USD == 28_000 == SwapCase().lender_yield_usd
    assert BASE.annualized(28_000) == pytest.approx(SwapCase().lender_annualized_yield)
    assert round(BASE.annualized(28_000), 2) == 0.77


def test_other_loan_costs_are_premium_plus_fee():
    assert BASE.other_loan_costs_usd == 16_000 + 24_000


# Price-risk charge
def test_resin_adverse_move_95_is_fifth_worst_month():
    assert resin_adverse_move(30, 0.95) == pytest.approx(RISK_95)
    assert resin_adverse_move(11, 0.95) == pytest.approx(RISK_95)   # 11 days reads as 1 month


def test_resin_adverse_move_rises_with_confidence():
    vals = [resin_adverse_move(30, c) for c in (0.0, 0.5, 0.8, 0.9, 0.95, 0.99)]
    assert vals[0] == 0
    assert vals == sorted(vals)


def test_adverse_move_nearest_rank():
    ch = [-0.10, -0.05, 0.0, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]
    assert adverse_move(ch, 0.9) == pytest.approx(0.10)     # rank 1
    assert adverse_move(ch, 0.8) == pytest.approx(0.05)     # rank 2
    assert adverse_move(ch, 0.75) == pytest.approx(0.0)     # rank 3, no fall
    assert adverse_move(list(reversed(ch)), 0.9) == pytest.approx(0.10)


def test_adverse_move_all_rises_gives_zero_and_single_move():
    assert adverse_move([0.01, 0.02], 0.95) == 0.0
    assert adverse_move([-0.04], 0.95) == pytest.approx(0.04)
    assert adverse_move([-0.04], 0.0) == 0.0


@pytest.mark.parametrize("conf", [1.0, 1.5, -0.1])
def test_adverse_move_bad_confidence(conf):
    with pytest.raises(ValueError):
        adverse_move([-0.01], conf)


def test_adverse_move_empty():
    with pytest.raises(ValueError):
        adverse_move([], 0.95)


def test_resin_adverse_move_on_given_points():
    pts = [Point("2020-01", 100.0), Point("2020-02", 90.0), Point("2020-03", 99.0)]
    assert resin_adverse_move(30, 0.95, pts) == pytest.approx(0.10)
    assert resin_adverse_move(61, 0.95, pts) == pytest.approx(0.01)   # 2 months: 100 -> 99


# Distributor floor
def test_floor_parts_default():
    parts = {p.label.split(" (")[0].split(",")[0]: p.usd for p in BASE.floor_parts}
    assert parts["handling"] == 4_000
    assert parts["admin"] == 2_000
    assert parts["margin on sales lost for good"] == pytest.approx(9_000)
    assert parts["waiting for cash on deferred sales"] == pytest.approx(150_000 * 0.08 * 11 / 365)
    assert parts["price risk on deferred sales"] == pytest.approx(150_000 * RISK_95)
    assert BASE.floor_usd == pytest.approx(20_804, abs=1)
    assert NO_RISK.floor_usd == pytest.approx(15_361.64, abs=0.01)


def test_floor_below_published_fee_on_defaults():
    assert BASE.floor_usd < 28_000
    assert round(BASE.annualized(BASE.floor_usd), 2) == 0.58


def test_floor_with_no_missed_sales_is_fixed_costs_only():
    b = replace(BASE, distributor=Distributor(sell_through=0.0))
    assert b.floor_usd == 6_000
    assert round(b.annualized(b.floor_usd), 2) == 0.17


def test_floor_scales_with_partial_lot():
    half = replace(BASE, swap=replace(SwapCase(), notional_usd=600_000, teu=20))
    assert half.floor_usd == pytest.approx((BASE.floor_usd - 2_000) / 2 + 2_000)


def test_floor_all_lost_vs_all_deferred():
    lost = replace(NO_RISK, distributor=Distributor(lost_share=1.0))
    deferred = replace(NO_RISK, distributor=Distributor(lost_share=0.0))
    assert lost.floor_usd == pytest.approx(6_000 + 300_000 * 0.06)
    assert deferred.floor_usd == pytest.approx(6_000 + 300_000 * 0.08 * 11 / 365)


def test_floor_rises_with_price_risk_and_loan_days():
    assert replace(BASE, price_risk=0.10).floor_usd > BASE.floor_usd > NO_RISK.floor_usd
    longer = replace(BASE, swap=replace(SwapCase(), delay_days=30))
    assert longer.floor_usd > BASE.floor_usd


def test_floor_sensitivity_monotone():
    rows = floor_sensitivity(BASE)
    zero = [fl for st, m, fl in rows if st == 0]
    assert len(set(zero)) == 1 and zero[0] == 6_000        # margin irrelevant at 0 sell-through
    for m in (0.03, 0.06, 0.10):
        col = [fl for st, mm, fl in rows if mm == m]
        assert col == sorted(col)
    for st in (0.1, 0.25, 0.5, 1.0):
        row = [fl for s, m, fl in rows if s == st]
        assert row == sorted(row)


# Sell-through at which the floor reaches a fee
def test_sell_through_breakeven_for_published_fee():
    be = BASE.sell_through_breakeven(28_000)
    assert be == pytest.approx(0.37, abs=0.005)
    at = replace(BASE, distributor=replace(BASE.distributor, sell_through=be))
    assert at.floor_usd == pytest.approx(28_000)


def test_sell_through_breakeven_edges():
    assert BASE.sell_through_breakeven(6_000) == 0.0
    assert BASE.sell_through_breakeven(1_000) == 0.0
    assert BASE.sell_through_breakeven(10_000_000) is None
    flat = FeeBand(distributor=Distributor(lost_share=0.0, cost_of_capital=0.0))
    assert flat.sell_through_breakeven(7_000) is None      # floor never moves
    assert flat.sell_through_breakeven(6_000) == 0.0


# Plant ceiling
def test_ceiling_no_cash_high_downtime_is_air_freight():
    assert BASE.best_alternative.label == AIR
    assert BASE.ceiling_usd == 390_000 - 40_000
    assert [a.label for a in BASE.alternatives] == [STOP, AIR]


def test_ceiling_no_cash_low_downtime_is_the_stop():
    b = replace(BASE, plant=Plant(downtime_cost_per_day_usd=30_000))
    assert b.best_alternative.label == STOP
    assert b.ceiling_usd == 180_000 - 40_000


def test_ceiling_without_air():
    b = replace(BASE, plant=Plant(air_possible=False))
    assert b.best_alternative.label == STOP
    assert b.ceiling_usd == 1_080_000 - 40_000


def test_ceiling_cash_and_room_with_and_without_price_charge():
    priced = replace(BASE, plant=CASH)
    assert priced.best_alternative.label == BUY
    assert priced.ceiling_usd == pytest.approx(7_890.41 + 24_000 + 1_200_000 * RISK_95 - 40_000,
                                               abs=0.01)
    assert priced.status == CLEARS and priced.fee_clears(28_000)
    ignored = replace(BASE, plant=CASH, plant_price_risk=0.0)
    assert ignored.ceiling_usd == pytest.approx(-8_109.59, abs=0.01)
    assert ignored.status == NO_BAND and not ignored.fee_clears(28_000)


def test_knows_holder_buys_direct_and_loan_does_not_clear():
    b = replace(BASE, plant=Plant(has_cash=True, has_room=True, knows_holder=True))
    assert b.best_alternative.label == BUY_DIRECT
    assert b.status == NO_BAND


def test_knows_holder_without_cash_cannot_buy():
    b = replace(BASE, plant=Plant(knows_holder=True))
    assert [a.label for a in b.alternatives] == [STOP, AIR]
    c = replace(BASE, plant=Plant(has_cash=True, knows_holder=True))   # no room
    assert [a.label for a in c.alternatives] == [STOP, AIR]


def test_tie_between_stop_and_air_goes_to_stop():
    b = replace(BASE, plant=Plant(downtime_cost_per_day_usd=65_000))   # 6 x 65k = 390k
    assert b.best_alternative.label == STOP


# Band
def test_band_boundaries_clear_and_outside_does_not():
    assert BASE.fee_clears(BASE.floor_usd)
    assert BASE.fee_clears(BASE.ceiling_usd)
    assert not BASE.fee_clears(BASE.floor_usd - 0.01)
    assert not BASE.fee_clears(BASE.ceiling_usd + 0.01)


def test_split_adds_to_width():
    pg, dg = BASE.split(28_000)
    assert pg + dg == pytest.approx(BASE.width_usd)
    assert pg == 322_000
    assert dg == pytest.approx(28_000 - BASE.floor_usd)


@pytest.mark.parametrize("delay", [0, 3, 5])
def test_no_action_when_delay_within_stock(delay):
    b = replace(BASE, swap=replace(SwapCase(), delay_days=delay))
    assert b.status == NO_NEED
    assert not b.fee_clears(28_000)


def test_zero_loan_days_has_no_annual_yield():
    b = replace(BASE, swap=replace(SwapCase(), delay_days=0))
    assert b.annualized(28_000) is None


def test_no_band_when_floor_above_ceiling():
    rich = Distributor(sell_through=1.0, gross_margin=0.5, lost_share=1.0)
    b = replace(BASE, plant=Plant(downtime_cost_per_day_usd=30_000), distributor=rich)
    assert b.floor_usd > b.ceiling_usd
    assert b.status == NO_BAND and b.width_usd < 0


def test_delay_sensitivity_rows():
    rows = delay_sensitivity(BASE, delays=(5, 6, 11, 30, 60))
    assert rows[0][3] == NO_NEED and rows[0][4] is False
    assert rows[1][2] == 180_000 - 40_000                 # 1 day stopped
    floors = [r[1] for r in rows]
    assert floors == sorted(floors)
    assert all(r[4] for r in rows[1:])


def test_delay_sensitivity_without_price_charge():
    rows = delay_sensitivity(BASE, delays=(11,), confidence=0.0)
    assert rows[0][1] == pytest.approx(NO_RISK.floor_usd)


# Validation
@pytest.mark.parametrize("kwargs", [
    {"handling_usd_per_teu": -1}, {"admin_usd": -1}, {"cost_of_capital": -0.01},
    {"sell_through": 1.01}, {"sell_through": -0.1}, {"lost_share": 2},
    {"gross_margin": -0.01}, {"gross_margin": float("nan")}, {"admin_usd": float("inf")},
])
def test_distributor_rejects_bad_inputs(kwargs):
    with pytest.raises(ValueError):
        Distributor(**kwargs)


def test_plant_rejects_negative_downtime():
    with pytest.raises(ValueError):
        Plant(downtime_cost_per_day_usd=-1)


@pytest.mark.parametrize("swap", [
    replace(SwapCase(), notional_usd=0), replace(SwapCase(), teu=0),
    replace(SwapCase(), delay_days=-1), replace(SwapCase(), safety_stock_days=-1),
    replace(SwapCase(), premium_usd=-1), replace(SwapCase(), fee_rate=-0.01),
    replace(SwapCase(), air_bridge_usd=-1),
])
def test_band_rejects_bad_swap(swap):
    with pytest.raises(ValueError):
        FeeBand(swap=swap)


@pytest.mark.parametrize("kwargs", [{"price_risk": -0.01}, {"price_risk": 1.5},
                                    {"plant_price_risk": -0.1}, {"plant_hold_days": -1}])
def test_band_rejects_bad_risk_or_days(kwargs):
    with pytest.raises(ValueError):
        FeeBand(**kwargs)


# Report and CLI
def test_report_is_labelled_and_honest():
    r = report()
    assert r.startswith("LENDER FEE BAND. SIMULATED")
    assert "invented" in r.lower()
    assert "not a market price or a quote" in r
    assert "$28,000" in r and "77% a year" in r
    assert "$20,804" in r
    assert "37%" in r
    assert "\u2014" not in r and "\u2013" not in r
    for label, _, _ in PROFILES:
        assert label in r


def test_report_without_price_charge():
    r = report(confidence=0.0)
    assert "Price-risk charge: 0.0%" in r
    assert "$15,362" in r


def test_report_with_slow_stock_distributor():
    r = report(distributor=Distributor(sell_through=0.0))
    assert "$6,000" in r
    assert "37%" in r          # break-even sell-through ignores the current sell-through


def test_main_runs(capsys):
    main(["--sell-through", "0.5", "--margin", "0.1", "--confidence", "0.9"])
    out = capsys.readouterr().out
    assert "SIMULATED" in out and "sell-through" in out


def test_profiles_cover_both_downtime_cases_and_cash():
    labels = [p[0] for p in PROFILES]
    assert any("$30,000" in l for l in labels) and any("cash and room" in l for l in labels)
    assert not math.isnan(BASE.width_usd)
