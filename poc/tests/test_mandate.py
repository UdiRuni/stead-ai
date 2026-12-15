"""Mandate-checked swap requests and the war-year switch (simulated, mock data)."""
import math
from dataclasses import replace

import pytest

from steadpoc import longstopcause
from steadpoc import mandate as m
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot, Need
from steadpoc.purchase import PurchaseCase

GRADE = ("SABIC", "Geleen", "PP 575P")
LANE = "Shanghai-Rotterdam"
NEED = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=8)
WORKED = SwapCase()
BUY_COST = PurchaseCase().purchase_cost_usd


class Flat:
    """A tail with a fixed chance of passing the long stop, for exact boundaries."""
    def __init__(self, p):
        self.p = p

    def survival(self, extra_days):
        return 1.0 if extra_days < 0 else self.p


CAUSES = {m.ROLLED: Flat(0.03), m.DISRUPTION: Flat(0.18), m.UNKNOWN: Flat(0.06)}

AGENT = m.Requester("plant-agent", m.PROGRAM, "Plant A")
OURS = m.Requester("stead-agent", m.PROGRAM, m.STEAD)
BUYER = m.Requester("buyer", m.PERSON, "Plant A")
OPS = m.Requester("duty officer", m.PERSON, m.STEAD)


def plant(**kw):
    base = dict(plant_id="Plant A", approved=frozenset({GRADE}), safety_stock_days=5,
                max_swap_cost_usd=80_000, routes=(m.BORROW, m.BUY, m.HOLD), cash_limit_usd=1_500_000)
    base.update(kw)
    return m.PlantMandate(**base)


def dist(name="Hub A", **kw):
    base = dict(min_fee_usd=25_000, credit_limit_usd=10_000_000)
    base.update(kw)
    return m.DistributorMandate(name, **base)


def lot(distributor="Hub A", teu=40, days=0, lot_id="L1", grade=GRADE, port="Rotterdam"):
    return Lot(distributor, *grade, port, teu, days, lot_id)


def desk(plants=None, dists=None, lots=None, uw=None, causes=None):
    return m.SwapDesk(plants if plants is not None else [plant()],
                      dists if dists is not None else [dist("Hub A"), dist("Hub B")],
                      lots if lots is not None else [lot("Hub A", lot_id="A1"), lot("Hub A", lot_id="A2"),
                                                     lot("Hub B", lot_id="B1")],
                      underwriter=uw or m.UnderwriterMandate(),
                      causes=CAUSES if causes is None else causes)


def req(rid="R1", who=AGENT, **kw):
    base = dict(request_id=rid, requester=who, plant_id="Plant A", need=NEED, lane=LANE,
                event_id="V1", delay_days=11, cause=m.ROLLED)
    base.update(kw)
    return m.SwapRequest(**base)


def clauses(d):
    return [(a.clause, a.result) for a in d.audit]


def has(d, clause, result):
    return (clause, result) in clauses(d)


# ---------------------------------------------------------------- the worked case
def test_worked_case_is_accepted_as_a_loan_at_68000():
    d = desk().request(req())
    assert d.outcome == m.ACCEPT and d.route == m.BORROW
    assert d.cost_usd == WORKED.swap_cost_usd == 68_000
    assert d.distributor == "Hub A" and d.teu == 40 and d.status == m.OPEN
    for c in ("request.authority", "plant.approved", "plant.safety_stock_days",
              "plant.max_swap_cost_usd", "underwriter.appetite[rolled]",
              "underwriter.per_swap_cap_usd", "underwriter.per_event_cap_usd",
              "distributor.credit_limit_usd", "distributor.mandate", "decision"):
        assert has(d, c, m.PASS), c


def test_defaults_of_the_request_are_the_published_case():
    r = req()
    assert r.notional_usd == WORKED.notional_usd
    assert r.lender_fee_usd == WORKED.lender_yield_usd
    assert r.premium_usd == WORKED.premium_usd


def test_every_audit_line_names_the_request_and_a_clause():
    d = desk().request(req())
    for a in d.audit:
        assert a.request_id == "R1" and a.clause and a.result in (m.PASS, m.FAIL, m.NOTE)
        assert str(a).startswith("R1 | ")


# ---------------------------------------------------------------- validation
@pytest.mark.parametrize("kw", [
    dict(routes=()), dict(routes=(m.BORROW, m.BORROW)), dict(routes=("lease",)),
    dict(routes=[m.BORROW]), dict(safety_stock_days=-1), dict(safety_stock_days=2.5),
    dict(safety_stock_days=True), dict(approved={GRADE}), dict(approved=frozenset({("a", "b")})),
    dict(approved=frozenset({("a", "", "c")})), dict(max_swap_cost_usd=-1),
    dict(max_swap_cost_usd=math.nan), dict(cash_limit_usd=-5), dict(plant_id=" "),
    dict(downtime_cost_per_day_usd=math.inf)])
def test_bad_plant_mandates_are_refused(kw):
    with pytest.raises(ValueError):
        plant(**kw)


@pytest.mark.parametrize("kw", [dict(min_fee_usd=-1), dict(credit_limit_usd=math.nan),
                                dict(max_loan_days=0), dict(lot_ids={"A1"})])
def test_bad_distributor_mandates_are_refused(kw):
    with pytest.raises(ValueError):
        dist(**kw)


@pytest.mark.parametrize("appetite", [((m.ROLLED, 0.1), (m.ROLLED, 0.2)), (("war", 0.1),),
                                      ((m.ROLLED, 1.5),), ((m.ROLLED, -0.1),), ((m.ROLLED, True),),
                                      ((m.ROLLED,),), ((m.ROLLED, math.nan),)])
def test_bad_appetites_are_refused(appetite):
    with pytest.raises(ValueError):
        m.UnderwriterMandate(appetite=appetite)


def test_bad_underwriter_caps_are_refused():
    with pytest.raises(ValueError):
        m.UnderwriterMandate(per_swap_cap_usd=-1)
    with pytest.raises(ValueError):
        m.UnderwriterMandate(long_stop_day=0)


@pytest.mark.parametrize("kind,name,acts", [("robot", "x", "P"), (m.PERSON, "", "P"), (m.PROGRAM, "x", "")])
def test_bad_requesters_are_refused(kind, name, acts):
    with pytest.raises(ValueError):
        m.Requester(name, kind, acts)


@pytest.mark.parametrize("kw", [dict(route="lease"), dict(cause="war"), dict(delay_days=11.0),
                                dict(delay_days=True), dict(notional_usd=math.nan),
                                dict(notional_usd="1"), dict(lender_fee_usd=-1), dict(premium_usd=-1),
                                dict(request_id=""), dict(lane=""), dict(event_id=" "),
                                dict(requester="me"), dict(need=("x",))])
def test_bad_requests_are_refused(kw):
    with pytest.raises(ValueError):
        req(**kw)


def test_desk_refuses_duplicate_or_wrong_parties():
    with pytest.raises(ValueError):
        desk(plants=[plant(), plant()])
    with pytest.raises(ValueError):
        desk(dists=[dist("Hub A"), dist("Hub A")])
    with pytest.raises(ValueError):
        desk(lots=[("Hub A", 40)])
    with pytest.raises(ValueError):
        desk(plants=["Plant A"])
    with pytest.raises(ValueError):
        desk(dists=["Hub A"])
    with pytest.raises(ValueError):
        m.SwapDesk([plant()], [dist()], [], underwriter="uw", causes=CAUSES)
    with pytest.raises(ValueError):
        desk().request("R1")


# ---------------------------------------------------------------- who may ask
def test_unknown_plant_is_declined():
    d = desk().request(req(plant_id="Plant Z", who=m.Requester("x", m.PROGRAM, "Plant Z")))
    assert d.outcome == m.DECLINE and "no mandate" in d.reason
    assert has(d, "plant.mandate", m.FAIL)


def test_requester_for_another_plant_is_declined():
    d = desk().request(req(who=m.Requester("other", m.PROGRAM, "Plant B")))
    assert d.outcome == m.DECLINE and has(d, "request.authority", m.FAIL)


def test_our_agent_may_act_for_a_plant():
    assert desk().request(req(who=OURS)).outcome == m.ACCEPT


def test_program_where_only_people_may_ask_needs_a_person():
    dk = desk(plants=[plant(programs_may_request=False)])
    d = dk.request(req())
    assert d.outcome == m.NEEDS_PERSON and has(d, "plant.programs_may_request", m.FAIL)
    assert dk.credit_used("Hub A") == 0 and dk.reserved_lots() == ()
    d2 = dk.request(req("R2", who=BUYER))
    assert d2.outcome == m.ACCEPT and has(d2, "plant.programs_may_request", m.NOTE)


# ---------------------------------------------------------------- inputs a program may get wrong
@pytest.mark.parametrize("kw,text", [(dict(need=replace(NEED, teu=0)), "TEU"),
                                     (dict(need=replace(NEED, teu=-3)), "TEU"),
                                     (dict(notional_usd=0), "notional"),
                                     (dict(notional_usd=-1), "notional"),
                                     (dict(delay_days=-1), "negative")])
def test_bad_values_get_a_decline_not_an_exception(kw, text):
    d = desk().request(req(**kw))
    assert d.outcome == m.DECLINE and text in d.reason and has(d, "request.inputs", m.FAIL)


# ---------------------------------------------------------------- QA and need
@pytest.mark.parametrize("field", ["producer", "plant", "grade"])
def test_grade_must_be_approved_on_all_three_parts(field):
    d = desk().request(req(need=replace(NEED, **{field: "other"})))
    assert d.outcome == m.DECLINE and has(d, "plant.approved", m.FAIL)


@pytest.mark.parametrize("delay", [0, 3, 5])
def test_delay_within_safety_stock_needs_no_action(delay):
    d = desk().request(req(delay_days=delay))
    assert d.outcome == m.DECLINE and "no action needed" in d.reason


def test_one_day_past_safety_stock_is_a_need():
    # 1 day stopped = $180,000, above the $68,000 loan
    d = desk().request(req(delay_days=6))
    assert d.outcome == m.ACCEPT and d.route == m.BORROW


def test_zero_safety_stock_plant():
    d = desk(plants=[plant(safety_stock_days=0)]).request(req(delay_days=1))
    assert d.outcome == m.ACCEPT


# ---------------------------------------------------------------- routes and preference
def test_route_not_in_the_mandate_is_declined():
    d = desk(plants=[plant(routes=(m.BORROW,))]).request(req(route=m.BUY))
    assert d.outcome == m.DECLINE and has(d, "plant.routes", m.FAIL)


def test_routes_follow_the_plants_preference_not_the_lowest_cost():
    d = desk(plants=[plant(routes=(m.BUY, m.BORROW))]).request(req())
    assert d.route == m.BUY and d.cost_usd == pytest.approx(BUY_COST)
    d = desk().request(req())
    assert d.route == m.BORROW and d.cost_usd > BUY_COST


def test_explicit_route_is_the_only_one_tried():
    d = desk().request(req(route=m.HOLD))
    assert d.route == m.HOLD and d.cost_usd == pytest.approx(WORKED.notional_usd * 0.0025)


# ---------------------------------------------------------------- plant limits
def test_cost_exactly_at_the_cap_is_inside():
    assert desk(plants=[plant(max_swap_cost_usd=68_000)]).request(req()).route == m.BORROW


def test_cost_over_the_cap_falls_to_the_next_route():
    d = desk(plants=[plant(max_swap_cost_usd=67_999)]).request(req())
    assert d.outcome == m.ACCEPT and d.route == m.BUY
    assert has(d, "plant.max_swap_cost_usd", m.FAIL)


def test_cost_over_the_cap_on_the_only_route_needs_a_person():
    d = desk(plants=[plant(max_swap_cost_usd=67_999, routes=(m.BORROW,))]).request(req())
    assert d.outcome == m.NEEDS_PERSON and "cap" in d.reason


def test_swap_not_below_the_stoppage_is_declined():
    # 1 day stopped at $68,000 a day: the loan costs the same as stopping
    d = desk(plants=[plant(downtime_cost_per_day_usd=68_000, routes=(m.BORROW,))]).request(req(delay_days=6))
    assert d.outcome == m.DECLINE and "stoppage" in d.reason
    d = desk(plants=[plant(downtime_cost_per_day_usd=68_001, routes=(m.BORROW,))]).request(req(delay_days=6))
    assert d.outcome == m.ACCEPT


def test_purchase_needs_cash():
    d = desk(plants=[plant(cash_limit_usd=0, routes=(m.BUY,))]).request(req())
    assert d.outcome == m.DECLINE and "no cash" in d.reason
    d = desk(plants=[plant(cash_limit_usd=1_199_999, routes=(m.BUY,))]).request(req())
    assert d.outcome == m.NEEDS_PERSON and "cash limit" in d.reason
    d = desk(plants=[plant(cash_limit_usd=1_200_000, routes=(m.BUY,))]).request(req())
    assert d.outcome == m.ACCEPT


# ---------------------------------------------------------------- underwriter
def test_disruption_outside_appetite_goes_to_purchase():
    d = desk().request(req(cause=m.DISRUPTION))
    assert d.route == m.BUY and has(d, "underwriter.appetite[disruption]", m.FAIL)


def test_disruption_with_borrow_only_is_declined():
    d = desk(plants=[plant(routes=(m.BORROW,))]).request(req(cause=m.DISRUPTION))
    assert d.outcome == m.DECLINE and "appetite" in d.reason


def test_chance_exactly_at_the_appetite_passes():
    d = desk(causes={**CAUSES, m.ROLLED: Flat(0.10)}).request(req())
    assert d.route == m.BORROW
    d = desk(causes={**CAUSES, m.ROLLED: Flat(0.1000001)}).request(req(route=m.BORROW))
    assert d.outcome == m.DECLINE


def test_cause_left_out_of_the_appetite_gets_no_cover():
    uw = m.UnderwriterMandate(appetite=((m.ROLLED, 0.1),))
    d = desk(uw=uw).request(req(cause=m.UNKNOWN, route=m.BORROW))
    assert d.outcome == m.DECLINE and "no cover" in d.reason


def test_cause_without_a_tail_model_is_declined():
    causes = {m.ROLLED: Flat(0.01)}
    d = desk(causes=causes).request(req(cause=m.UNKNOWN, route=m.BORROW))
    assert d.outcome == m.DECLINE and "tail model" in d.reason


@pytest.mark.parametrize("delay", [30, 31, 45])
def test_delay_at_or_past_the_long_stop_cannot_be_lent(delay):
    d = desk().request(req(delay_days=delay, route=m.BORROW))
    assert d.outcome == m.DECLINE and "long stop" in d.reason


def test_per_swap_cap():
    uw = m.UnderwriterMandate(per_swap_cap_usd=1_200_000)
    assert desk(uw=uw).request(req()).route == m.BORROW
    uw = m.UnderwriterMandate(per_swap_cap_usd=1_199_999)
    d = desk(uw=uw, plants=[plant(routes=(m.BORROW,))]).request(req())
    assert d.outcome == m.NEEDS_PERSON and "per-swap" in d.reason


def test_per_event_cap_sums_open_loans_on_one_voyage():
    uw = m.UnderwriterMandate(per_event_cap_usd=2_400_000)
    dk = desk(uw=uw, plants=[plant(routes=(m.BORROW,))],
              lots=[lot("Hub A", lot_id=f"A{i}") for i in range(4)])
    assert dk.request(req("R1")).outcome == m.ACCEPT
    assert dk.request(req("R2")).outcome == m.ACCEPT          # exactly at the cap
    d = dk.request(req("R3"))
    assert d.outcome == m.NEEDS_PERSON and "per-event" in d.reason
    assert dk.request(req("R4", event_id="V2")).outcome == m.ACCEPT
    assert dk.event_used("V1") == 2_400_000 and dk.event_used("V2") == 1_200_000


def test_long_stop_day_from_the_underwriter_drives_the_chance():
    causes = {m.ROLLED: longstopcause.Rolled(0.5, 6.65)}
    near = m.UnderwriterMandate(long_stop_day=13)
    d = desk(uw=near, causes=causes).request(req(route=m.BORROW))
    assert d.outcome == m.DECLINE   # 0.5 * exp(-2/6.65) is about 37%
    far = m.UnderwriterMandate(long_stop_day=30)
    assert desk(uw=far, causes=causes).request(req(route=m.BORROW)).outcome == m.ACCEPT


# ---------------------------------------------------------------- stock and distributors
def test_no_stock_is_declined():
    d = desk(lots=[]).request(req())
    assert d.outcome == m.DECLINE and has(d, "matching", m.FAIL)


@pytest.mark.parametrize("bad", [dict(days=9), dict(port="Antwerp"), dict(grade=("SABIC", "Geleen", "PP 579S")),
                                 dict(teu=0)])
def test_stock_that_cannot_serve_is_ignored(bad):
    d = desk(lots=[lot(**bad)]).request(req())
    assert d.outcome == m.DECLINE


def test_stock_free_on_the_day_needed_counts():
    assert desk(lots=[lot(days=8)]).request(req()).outcome == m.ACCEPT


def test_partial_lots_combine_within_one_distributor_only():
    split = [lot("Hub A", 20, lot_id="A1"), lot("Hub B", 20, lot_id="B1")]
    assert desk(lots=split).request(req()).outcome == m.DECLINE
    same = [lot("Hub A", 20, lot_id="A1"), lot("Hub A", 25, lot_id="A2")]
    d = desk(lots=same).request(req())
    assert d.outcome == m.ACCEPT and len(d.lots) == 2 and d.teu == 45


def test_ties_go_by_name_and_fewer_lots_win():
    d = desk(lots=[lot("Hub B", lot_id="B1"), lot("Hub A", lot_id="A1")]).request(req())
    assert d.distributor == "Hub A"
    d = desk(lots=[lot("Hub A", 20, lot_id="A1"), lot("Hub A", 20, lot_id="A2"),
                   lot("Hub B", 40, lot_id="B1")]).request(req())
    assert d.distributor == "Hub B" and len(d.lots) == 1


def test_lot_already_at_the_port_is_taken_first():
    d = desk(lots=[lot(days=3, lot_id="LATE"), lot(days=0, lot_id="NOW")]).request(req())
    assert d.lots[0].lot_id == "NOW"


def test_distributor_without_a_mandate_is_skipped():
    d = desk(dists=[dist("Hub B")]).request(req())
    assert d.distributor == "Hub B" and has(d, "distributor.mandate", m.FAIL)
    d = desk(dists=[]).request(req())
    assert d.outcome == m.DECLINE and "no distributor" in d.reason


def test_distributor_that_does_not_lend_can_still_sell():
    dk = desk(dists=[dist("Hub A", lends=False), dist("Hub B", lends=False)])
    d = dk.request(req())
    assert d.route == m.BUY and has(d, "distributor.lends", m.FAIL)


def test_distributor_lot_list_limits_what_it_offers():
    dk = desk(dists=[dist("Hub A", lot_ids=frozenset({"A2"})), dist("Hub B")],
              lots=[lot("Hub A", lot_id="A1"), lot("Hub B", lot_id="B1")])
    d = dk.request(req())
    assert d.distributor == "Hub B" and has(d, "distributor.lot_ids", m.FAIL)


def test_minimum_fee():
    dk = desk(dists=[dist("Hub A", min_fee_usd=28_000)], lots=[lot()])
    assert dk.request(req()).route == m.BORROW
    dk = desk(dists=[dist("Hub A", min_fee_usd=28_001)], lots=[lot()], plants=[plant(routes=(m.BORROW,))])
    d = dk.request(req())
    assert d.outcome == m.DECLINE and has(d, "distributor.min_fee_usd", m.FAIL)


def test_maximum_loan_days():
    dk = desk(dists=[dist("Hub A", max_loan_days=10)], lots=[lot()], plants=[plant(routes=(m.BORROW,))])
    assert dk.request(req()).outcome == m.DECLINE
    dk = desk(dists=[dist("Hub A", max_loan_days=11)], lots=[lot()])
    assert dk.request(req()).route == m.BORROW


def test_credit_limit_moves_to_the_next_lender_then_needs_a_person():
    dk = desk(dists=[dist("Hub A", credit_limit_usd=1_200_000), dist("Hub B", credit_limit_usd=1_200_000)],
              lots=[lot("Hub A", lot_id="A1"), lot("Hub A", lot_id="A2"), lot("Hub B", lot_id="B1"),
                    lot("Hub B", lot_id="B2")],
              plants=[plant(routes=(m.BORROW,))])
    assert dk.request(req("R1", event_id="V1")).distributor == "Hub A"   # exactly at the limit
    assert dk.request(req("R2", event_id="V2")).distributor == "Hub B"
    d = dk.request(req("R3", event_id="V3"))
    assert d.outcome == m.NEEDS_PERSON and "credit" in d.reason
    assert has(d, "distributor.credit_limit_usd", m.FAIL)
    assert dk.credit_used("Hub A") == dk.credit_used("Hub B") == 1_200_000


def test_purchase_and_hold_use_no_credit():
    dk = desk(dists=[dist("Hub A", credit_limit_usd=0)], lots=[lot(lot_id="A1"), lot(lot_id="A2")])
    assert dk.request(req("R1", route=m.BUY)).outcome == m.ACCEPT
    assert dk.request(req("R2", route=m.HOLD)).outcome == m.ACCEPT
    assert dk.credit_used("Hub A") == 0


def test_a_lot_backs_one_deal_only():
    dk = desk(lots=[lot(lot_id="A1")])
    assert dk.request(req("R1")).outcome == m.ACCEPT
    d = dk.request(req("R2"))
    assert d.outcome == m.DECLINE and "no identical stock" in d.reason
    assert [l.lot_id for l in dk.reserved_lots()] == ["A1"]


def test_a_bigger_lot_is_reserved_whole():
    dk = desk(lots=[lot(teu=50, lot_id="BIG")])
    dk.request(req(need=replace(NEED, teu=10)))
    assert dk.request(req("R2", need=replace(NEED, teu=10))).outcome == m.DECLINE


# ---------------------------------------------------------------- repeat requests and status
def test_same_request_twice_gives_the_same_answer_and_counts_once():
    dk = desk()
    a = dk.request(req())
    b = dk.request(req())
    assert a is b and dk.credit_used("Hub A") == 1_200_000 and len(dk.reserved_lots()) == 1


def test_reused_id_with_other_content_is_declined_and_changes_nothing():
    dk = desk()
    first = dk.request(req())
    d = dk.request(req(delay_days=12))
    assert d.outcome == m.DECLINE and "already used" in d.reason
    assert dk.decisions["R1"] is first and dk.credit_used("Hub A") == 1_200_000


def test_declined_and_needs_person_take_no_limits():
    dk = desk(plants=[plant(routes=(m.BORROW,), max_swap_cost_usd=1)])
    dk.request(req())
    assert dk.credit_used("Hub A") == 0 and dk.event_used("V1") == 0 and dk.reserved_lots() == ()


def test_bind_and_close():
    dk = desk()
    dk.request(req())
    assert dk.bind("R1").status == m.BOUND
    with pytest.raises(ValueError):
        dk.bind("R1")
    assert dk.close("R1").status == "closed"
    assert dk.credit_used("Hub A") == 0 and dk.event_used("V1") == 0 and dk.reserved_lots() == ()
    with pytest.raises(ValueError):
        dk.close("R1")
    with pytest.raises(ValueError):
        dk.bind("nope")


def test_cannot_bind_a_decline():
    dk = desk()
    dk.request(req(delay_days=2))
    with pytest.raises(ValueError):
        dk.bind("R1")


# ---------------------------------------------------------------- war-year switch
def test_only_a_person_may_switch():
    dk = desk()
    with pytest.raises(PermissionError):
        dk.set_war_year(LANE, True, AGENT, "2026-12-15")
    assert LANE not in dk.war_year
    assert dk.log[-1].result == m.FAIL


def test_switch_inputs_are_checked():
    dk = desk()
    with pytest.raises(ValueError):
        dk.set_war_year("", True, OPS, "2026-12-15")
    with pytest.raises(ValueError):
        dk.set_war_year(LANE, True, OPS, "")
    with pytest.raises(ValueError):
        dk.set_war_year(LANE, True, "ops", "2026-12-15")


def test_war_year_offers_no_loan_on_that_lane():
    dk = desk()
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    d = dk.request(req())
    assert d.route == m.BUY and has(d, "route.war_year", m.NOTE)
    assert not any(a.clause.startswith("underwriter.") for a in d.audit)
    other = dk.request(req("R2", lane="Houston-Rotterdam", event_id="V2"))
    assert other.route == m.BORROW


def test_war_year_without_cash_gives_a_hold_with_a_note():
    dk = desk(plants=[plant(routes=(m.BORROW, m.HOLD), cash_limit_usd=0)])
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    d = dk.request(req())
    assert d.route == m.HOLD and d.cost_usd == pytest.approx(3_000)
    assert has(d, "plant.cash_limit_usd", m.NOTE)


def test_hold_with_cash_has_no_cash_note():
    d = desk(plants=[plant(routes=(m.HOLD,))]).request(req())
    assert d.route == m.HOLD and not has(d, "plant.cash_limit_usd", m.NOTE)


def test_war_year_with_borrow_only_needs_a_person():
    dk = desk(plants=[plant(routes=(m.BORROW,))])
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    d = dk.request(req())
    assert d.outcome == m.NEEDS_PERSON and "allows no purchase or hold" in d.reason


def test_war_year_with_borrow_asked_explicitly_points_to_a_re_request():
    dk = desk()
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    d = dk.request(req(route=m.BORROW))
    assert d.outcome == m.NEEDS_PERSON and "re-request" in d.reason


def test_switch_withdraws_open_loans_keeps_bound_ones_and_others():
    dk = desk(lots=[lot("Hub A", lot_id=f"A{i}") for i in range(5)])
    dk.request(req("OPEN"))
    dk.request(req("SIGNED"))
    dk.bind("SIGNED")
    dk.request(req("ELSEWHERE", lane="Houston-Rotterdam", event_id="V2"))
    dk.request(req("BOUGHT", route=m.BUY))
    withdrawn, review = dk.set_war_year(LANE, True, OPS, "2026-12-15")
    assert withdrawn == ("OPEN",) and review == ("SIGNED",)
    assert dk.decisions["OPEN"].status == m.WITHDRAWN
    assert dk.decisions["SIGNED"].status == m.BOUND
    assert dk.decisions["ELSEWHERE"].status == m.OPEN
    assert dk.decisions["BOUGHT"].status == m.OPEN
    assert dk.credit_used("Hub A") == 2_400_000            # SIGNED and ELSEWHERE
    assert dk.event_used("V1") == 1_200_000
    assert len(dk.reserved_lots()) == 3
    # switching on again does not withdraw twice
    assert dk.set_war_year(LANE, True, OPS, "2026-12-16") == ((), ("SIGNED",))
    with pytest.raises(ValueError):
        dk.bind("OPEN")


def test_withdrawn_stock_can_serve_the_re_request():
    dk = desk(lots=[lot(lot_id="ONLY")])
    dk.request(req("R1"))
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    d = dk.request(req("R1b", who=BUYER))
    assert d.route == m.BUY and d.lots[0].lot_id == "ONLY"


def test_switch_off_brings_loans_back_and_off_twice_is_noted():
    dk = desk()
    dk.set_war_year(LANE, True, OPS, "2026-12-15")
    assert dk.set_war_year(LANE, False, OPS, "2027-01-05") == ((), ())
    assert dk.request(req()).route == m.BORROW
    dk.set_war_year(LANE, False, OPS, "2027-01-06")
    assert "was not on" in dk.log[-1].detail


# ---------------------------------------------------------------- public data and the scripted run
def test_default_causes_use_the_latest_public_month():
    c = m.default_causes()
    latest = longstopcause.latest_rolled()
    assert c[m.ROLLED] == latest
    assert c[m.UNKNOWN].mean_lateness_days == latest.mean_lateness_days
    assert isinstance(c[m.DISRUPTION], longstopcause.Disruption)


def test_scripted_run_outcomes():
    dk, steps = m.scripted_run()
    d = dk.decisions
    assert d["R1"].status == m.WITHDRAWN and d["R1"].cost_usd == 68_000
    assert d["R2"].status == m.BOUND and d["R2"].distributor == "Hub B"
    assert d["R3"].route == m.BUY
    assert d["R4"].outcome == m.DECLINE
    assert d["R5"].outcome == m.NEEDS_PERSON
    assert d["R1b"].route == m.BUY
    assert d["R9"].outcome == m.NEEDS_PERSON
    assert d["R11"].route == m.HOLD
    assert any("only a person may switch" in str(s) for _, s in steps)


def test_report_is_labelled_and_plain(capsys):
    assert m.main([]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED")
    assert "Simulated, not a result" in out and "placeholder" in out and "proposed" in out
    assert chr(0x2014) not in out and "Lodestar" not in out
    assert "$68,000" in out


def test_worked_case_is_untouched():
    assert WORKED.swap_cost_usd == 68_000 and WORKED.delay_days == 11 and WORKED.safety_stock_days == 5
