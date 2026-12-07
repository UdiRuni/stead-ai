"""A loan backed by late boxes on several vessels, repaid part by part. Mock data only."""
import math
import subprocess
import sys
from pathlib import Path

import pytest

from steadpoc.collateral import (CHECK_FREE, CHECK_HOLDER, CHECK_MATCH, CHECK_ONE, LotRegister,
                                 SecurityInterest, bind_split, check_collateral, check_split,
                                 mock_doc)
from steadpoc.economics import SwapCase
from steadpoc.longstop import LongStop
from steadpoc.multivessel import (AGREED_VALUE_USD, CHECK_TIMING, LONG_STOP_DAY, MULTI_CHECKS, ORDER,
                                  bind_multi, check_multi, group_parts, mock_part,
                                  plan_repayment, repay_part, report, scenarios, settle)

POC = Path(__file__).resolve().parents[1]
ETAS = {"MV A": 11, "MV B": 16}


def two(a_teu=25, b_teu=15, **b_changes):
    return (mock_part("BL-A", a_teu, "MV A"), mock_part("BL-B", b_teu, "MV B", **b_changes))


def failed(result):
    return {f.check for f in result.collateral.findings if not f.passed}


def detail(result, name):
    return next(f.detail for f in result.collateral.findings if f.check == name)


def bound(docs=None, etas=None, reg=None, swap="S"):
    reg = LotRegister() if reg is None else reg
    result = bind_multi(swap, ORDER, two() if docs is None else docs, ETAS if etas is None else etas, reg)
    assert result.binds, result.reasons
    return result, reg


# ---- checks: the clean case ----

def test_two_vessels_bind_and_tie_every_document():
    result, reg = bound()
    assert result.reasons == []
    assert [f.check for f in result.collateral.findings] == list(MULTI_CHECKS)
    assert reg.docs_for("S") == ("BL-A", "BL-B")
    assert "MV A due day +11 with 25 TEU" in detail(result, CHECK_TIMING)
    assert "long stop T+30" in detail(result, CHECK_TIMING)


def test_check_does_not_change_the_register():
    reg = LotRegister()
    assert check_multi("S", ORDER, two(), ETAS, reg).binds
    assert len(reg) == 0


def test_check_split_still_refuses_two_vessels():
    docs = two()
    assert not check_split("S", ORDER, docs, LotRegister()).binds
    assert check_multi("S", ORDER, docs, ETAS, LotRegister()).binds


def test_single_vessel_split_still_works_in_check_split():
    a = mock_doc(doc_ref="X1", teu=20, tonnes=480)
    b = mock_doc(doc_ref="X2", teu=20, tonnes=480)
    assert bind_split("S", ORDER, (a, b), LotRegister()).binds


def test_one_document_one_vessel():
    doc = mock_part("BL-1", 40, "MV A")
    result = check_multi("S", ORDER, (doc,), {"MV A": 11}, LotRegister())
    assert result.binds
    assert "bill of lading BL-1 matches booking" in detail(result, CHECK_MATCH)
    assert len(result.parts) == 1 and result.parts[0].teu == 40


def test_one_document_agrees_with_check_collateral_on_the_four_checks():
    doc = mock_part("BL-1", 40, "MV A")
    single = check_collateral("S", ORDER, doc, LotRegister())
    multi = check_multi("S", ORDER, (doc,), {"MV A": 11}, LotRegister())
    assert [f.passed for f in single.findings] == [f.passed for f in multi.collateral.findings[:4]]


def test_several_documents_on_one_vessel_form_one_part():
    docs = (mock_part("A1", 10, "MV A"), mock_part("A2", 15, "mv a "), mock_part("B1", 15, "MV B"))
    result = check_multi("S", ORDER, docs, {"MV A": 11, "MV B": 16}, LotRegister())
    assert result.binds
    assert [(p.vessel, p.teu, p.doc_refs) for p in result.parts] == [
        ("MV A", 25, ("A1", "A2")), ("MV B", 15, ("B1",))]
    assert result.parts[0].tonnes == 600


def test_three_vessels_and_vessel_names_ignore_case_in_etas():
    docs = (mock_part("A", 10, "MV A"), mock_part("B", 10, "MV B"), mock_part("C", 20, "MV C"))
    result = check_multi("S", ORDER, docs, {"mv a": 14, " MV B": 9, "MV C": 20}, LotRegister())
    assert result.binds
    assert [p.vessel for p in result.parts] == ["MV B", "MV A", "MV C"]


def test_parts_on_the_same_day_sorted_by_name():
    docs = (mock_part("Z", 20, "MV Z"), mock_part("A", 20, "MV A"))
    result = check_multi("S", ORDER, docs, {"MV Z": 12, "MV A": 12}, LotRegister())
    assert [p.vessel for p in result.parts] == ["MV A", "MV Z"]


def test_mixed_document_kinds():
    docs = two(kind="delivery order")
    result = check_multi("S", ORDER, docs, ETAS, LotRegister())
    assert result.binds and "2 documents" in detail(result, CHECK_MATCH)


# ---- checks: refusals, every reason at once ----

def test_vessel_due_on_the_long_stop_is_refused():
    result = check_multi("S", ORDER, two(), {"MV A": 11, "MV B": 30}, LotRegister())
    assert failed(result) == {CHECK_TIMING}
    assert "on or after the long-stop date T+30" in detail(result, CHECK_TIMING)


def test_vessel_due_one_day_before_the_long_stop_binds():
    assert check_multi("S", ORDER, two(), {"MV A": 11, "MV B": 29}, LotRegister()).binds


def test_custom_long_stop():
    etas = {"MV A": 11, "MV B": 25}
    assert not check_multi("S", ORDER, two(), etas, LotRegister(), long_stop_day=21).binds
    assert check_multi("S", ORDER, two(), etas, LotRegister(), long_stop_day=45).binds


@pytest.mark.parametrize("day", [0, -3])
def test_vessel_due_by_t_is_not_late(day):
    result = check_multi("S", ORDER, two(), {"MV A": 11, "MV B": day}, LotRegister())
    assert failed(result) == {CHECK_TIMING}
    assert "by T: not late" in detail(result, CHECK_TIMING)


def test_day_one_is_late_enough():
    assert check_multi("S", ORDER, two(), {"MV A": 1, "MV B": 2}, LotRegister()).binds


def test_missing_eta_is_named():
    result = check_multi("S", ORDER, two(), {"MV A": 11}, LotRegister())
    assert failed(result) == {CHECK_TIMING}
    assert "MV B has no expected arrival day" in detail(result, CHECK_TIMING)
    assert [p.vessel for p in result.parts] == ["MV A"]


def test_eta_for_a_vessel_no_document_names():
    result = check_multi("S", ORDER, two(), {**ETAS, "MV GHOST": 12}, LotRegister())
    assert failed(result) == {CHECK_TIMING}
    assert "MV GHOST, but no document names it" in detail(result, CHECK_TIMING)


def test_document_without_a_vessel():
    docs = (mock_part("BL-A", 25, "MV A"), mock_part("BL-B", 15, ""))
    result = check_multi("S", ORDER, docs, {"MV A": 11}, LotRegister())
    assert failed(result) == {CHECK_TIMING}
    assert "BL-B names no vessel" in detail(result, CHECK_TIMING)


def test_short_quantity_across_vessels():
    result = check_multi("S", ORDER, two(b_teu=10), ETAS, LotRegister())
    assert failed(result) == {CHECK_MATCH}
    assert "35 TEU together, the order 40" in detail(result, CHECK_MATCH)


def test_tonnes_tolerance_applies_to_the_total():
    docs = (mock_part("BL-A", 25, "MV A"), mock_doc(doc_ref="BL-B", teu=15, tonnes=355, vessel="MV B"))
    assert not check_multi("S", ORDER, docs, ETAS, LotRegister()).binds
    assert check_multi("S", ORDER, docs, ETAS, LotRegister(), tonnes_tolerance=0.01).binds


def test_wrong_grade_on_one_vessel():
    result = check_multi("S", ORDER, two(grade="PP 571P"), ETAS, LotRegister())
    assert failed(result) == {CHECK_MATCH}
    assert "BL-B: grade 'PP 571P'" in detail(result, CHECK_MATCH)


def test_bank_holds_one_original_and_pledge_released_after_bind():
    docs = two(holder="Demo Bank")
    interest = SecurityInterest("BL-B", "Demo Bank", "letter of credit", released_on=-2)
    result = check_multi("S", ORDER, docs, ETAS, LotRegister(), [interest])
    assert failed(result) == {CHECK_HOLDER, CHECK_FREE}


def test_pledge_released_before_bind_passes():
    interest = SecurityInterest("BL-B", "Demo Bank", "bank pledge", released_on=-20)
    assert check_multi("S", ORDER, two(), ETAS, LotRegister(), [interest]).binds


def test_document_already_backing_another_swap():
    _, reg = bound(swap="FIRST")
    docs = (mock_part("BL-NEW", 25, "MV A"), mock_part("BL-B", 15, "MV B"))
    result = bind_multi("SECOND", ORDER, docs, ETAS, reg)
    assert failed(result) == {CHECK_ONE}
    assert "BL-B already backs swap FIRST" in detail(result, CHECK_ONE)
    assert reg.docs_for("SECOND") == () and reg.docs_for("FIRST") == ("BL-A", "BL-B")


def test_every_failure_listed_together():
    docs = (mock_part("BL-A", 25, "MV A", holder="Demo Bank"), mock_part("BL-B", 10, "MV B"))
    result = check_multi("S", ORDER, docs, {"MV A": 40}, LotRegister(),
                         [SecurityInterest("BL-A", "Demo Bank", "bank pledge")])
    assert failed(result) == {CHECK_MATCH, CHECK_HOLDER, CHECK_FREE, CHECK_TIMING}
    assert len(result.reasons) == 4
    timing = detail(result, CHECK_TIMING)
    assert "MV B has no expected arrival day" in timing and "day +40" in timing


def test_refused_bind_ties_nothing():
    reg = LotRegister()
    assert not bind_multi("S", ORDER, two(), {"MV A": 11, "MV B": 31}, reg).binds
    assert len(reg) == 0


# ---- input errors ----

@pytest.mark.parametrize("kwargs, message", [
    (dict(docs=()), "at least one document"),
    (dict(docs=("not a doc",)), "TransportDoc"),
    (dict(swap_id=" "), "swap_id"),
    (dict(etas=[("MV A", 11)]), "etas must map"),
    (dict(etas={"MV A": 11.5, "MV B": 16}), "whole number"),
    (dict(etas={"MV A": True, "MV B": 16}), "whole number"),
    (dict(etas={"": 11, "MV B": 16}), "named"),
    (dict(etas={"MV A": 11, "mv a": 12, "MV B": 16}), "two expected days"),
    (dict(long_stop_day=0), "after T"),
    (dict(long_stop_day=-5), "after T"),
    (dict(long_stop_day=30.0), "whole number"),
    (dict(bind_day=0), "before T"),
    (dict(bind_day=2), "before T"),
    (dict(tonnes_tolerance=1.0), "tonnes_tolerance"),
    (dict(tonnes_tolerance=-0.1), "tonnes_tolerance"),
])
def test_bad_inputs_raise(kwargs, message):
    args = dict(swap_id="S", order=ORDER, docs=two(), etas=ETAS, register=LotRegister())
    args.update(kwargs)
    with pytest.raises(ValueError, match=message):
        check_multi(**args)


def test_group_parts_skips_unknown_and_unnamed():
    docs = (mock_part("A", 20, "MV A"), mock_part("B", 10, ""), mock_part("C", 10, "MV C"))
    parts = group_parts(docs, {"MV A": 5})
    assert [p.vessel for p in parts] == ["MV A"]


# ---- the repayment plan ----

def test_plan_shares_value_by_teu_and_steps_down():
    result, _ = bound()
    plan = plan_repayment(result, 1_200_000)
    assert [(s.day, s.vessel, s.teu, s.value_usd, s.owed_teu_after, s.owed_value_after_usd)
            for s in plan.steps] == [(11, "MV A", 25, 750_000, 15, 450_000),
                                     (16, "MV B", 15, 450_000, 0, 0)]
    assert plan.steps[0].doc_refs == ("BL-A",) and plan.steps[1].tonnes == 360
    assert plan.last_day == 16 and plan.full_exposure_days == 11


def test_plan_values_add_up_exactly_with_awkward_shares():
    docs = (mock_part("A", 13, "MV A"), mock_part("B", 13, "MV B"), mock_part("C", 14, "MV C"))
    result = check_multi("S", ORDER, docs, {"MV A": 5, "MV B": 9, "MV C": 12}, LotRegister())
    plan = plan_repayment(result, 1_000_000.01)
    assert round(sum(s.value_usd for s in plan.steps), 2) == 1_000_000.01
    assert plan.steps[-1].owed_value_after_usd == 0 and plan.steps[-1].owed_teu_after == 0
    owed = [s.owed_value_after_usd for s in plan.steps]
    assert owed == sorted(owed, reverse=True)


def test_teu_days_and_one_vessel_comparison():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    assert plan.teu_days == 25 * 11 + 15 * 16 == 515
    assert plan.teu_days_one_vessel == 40 * 16 == 640


def test_single_vessel_plan_matches_the_worked_case():
    case = SwapCase()
    doc = mock_part("BL-1", case.teu, "MV A")
    result = check_multi("S", ORDER, (doc,), {"MV A": case.delay_days}, LotRegister())
    plan = plan_repayment(result, case.notional_usd)
    assert len(plan.steps) == 1 and plan.steps[0].value_usd == case.notional_usd
    (step, ls), = plan.long_stop_parts()
    assert ls.premium_usd == pytest.approx(LongStop().premium_usd)
    assert plan.teu_days == plan.teu_days_one_vessel


def test_owed_on_each_day():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    assert plan.owed_on(-1) == (0, 0.0)
    assert plan.owed_on(0) == (40, 1_200_000)
    assert plan.owed_on(10) == (40, 1_200_000)
    assert plan.owed_on(11) == (15, 450_000)
    assert plan.owed_on(15) == (15, 450_000)
    assert plan.owed_on(16) == (0, 0)
    assert plan.owed_on(99) == (0, 0)
    with pytest.raises(ValueError):
        plan.owed_on(1.5)


def test_long_stop_per_part_uses_the_method():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    parts = plan.long_stop_parts()
    for step, ls in parts:
        assert ls.agreed_value_usd == step.value_usd and ls.expected_delay_days == step.day
        assert ls.chance_of_passing == pytest.approx(math.exp(-(30 - step.day) / 6.65))
    total = sum(ls.premium_usd for _, ls in parts)
    assert plan.long_stop_one_vessel(11).premium_usd < total < plan.long_stop_one_vessel().premium_usd


def test_long_stop_assumptions_pass_through():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    fat = sum(ls.premium_usd for _, ls in plan.long_stop_parts(tail_stretch=1.5))
    thin = sum(ls.premium_usd for _, ls in plan.long_stop_parts())
    assert fat > thin


def test_plan_refuses_a_loan_that_did_not_bind():
    result = check_multi("S", ORDER, two(), {"MV A": 11}, LotRegister())
    with pytest.raises(ValueError, match="did not bind"):
        plan_repayment(result, AGREED_VALUE_USD)


@pytest.mark.parametrize("value", [0, -1, True])
def test_plan_needs_a_positive_value(value):
    result, _ = bound()
    with pytest.raises(ValueError, match="agreed value"):
        plan_repayment(result, value)


def test_plan_refuses_a_shorter_long_stop_than_the_check():
    result, _ = bound()
    with pytest.raises(ValueError, match="long stop"):
        plan_repayment(result, AGREED_VALUE_USD, long_stop_day=16)


# ---- the return leg ----

def test_repay_part_frees_only_that_vessel():
    result, reg = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    assert repay_part(reg, "S", plan.steps[0]) == ("BL-A",)
    assert reg.docs_for("S") == ("BL-B",)
    assert reg.swap_for("BL-A") is None
    assert repay_part(reg, "S", plan.steps[1]) == ("BL-B",)
    assert len(reg) == 0


def test_freed_document_cannot_be_repaid_twice():
    result, reg = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    repay_part(reg, "S", plan.steps[0])
    with pytest.raises(ValueError, match="not tied to swap S"):
        repay_part(reg, "S", plan.steps[0])
    assert reg.docs_for("S") == ("BL-B",)


def test_repay_part_refuses_another_swaps_documents():
    result, reg = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    with pytest.raises(ValueError, match="not tied to swap OTHER"):
        repay_part(reg, "OTHER", plan.steps[0])
    assert reg.docs_for("S") == ("BL-A", "BL-B")


def test_release_some_is_all_or_none():
    reg = LotRegister()
    reg.tie_all(("A", "B", "C"), "S")
    with pytest.raises(ValueError):
        reg.release_some("S", ("A", "Z"))
    assert reg.docs_for("S") == ("A", "B", "C")
    with pytest.raises(ValueError):
        reg.release_some("S", ())
    assert reg.release_some("S", ("C", "C")) == ("C",)
    assert reg.docs_for("S") == ("A", "B")


def test_freed_document_can_back_a_new_swap():
    result, reg = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    repay_part(reg, "S", plan.steps[0])
    reg.tie("BL-A", "NEW")
    assert reg.swap_for("BL-A") == "NEW"


def test_settle_all_repaid():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    out = settle(plan, {"MV A": 11, "mv b": 20})
    assert all(o.repaid for o in out) and sum(o.claim_usd for o in out) == 0
    assert [o.arrived_day for o in out] == [11, 20]


def test_settle_claims_only_the_missing_part():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    out = settle(plan, {"MV A": 12})
    assert [(o.vessel, o.repaid, o.claim_usd) for o in out] == [
        ("MV A", True, 0.0), ("MV B", False, 450_000)]
    assert out[1].arrived_day is None


def test_settle_arrival_on_the_long_stop_is_a_claim():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    out = settle(plan, {"MV A": 29, "MV B": 30})
    assert [o.repaid for o in out] == [True, False]
    assert out[1].claim_usd == 450_000 and out[1].arrived_day == 30


def test_settle_nothing_arrived_claims_everything():
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    assert sum(o.claim_usd for o in settle(plan, {})) == AGREED_VALUE_USD


@pytest.mark.parametrize("arrivals, message", [
    ([("MV A", 11)], "must map"),
    ({"MV GHOST": 11}, "carries no part"),
    ({"MV A": 11.0}, "whole number"),
    ({"": 11}, "named"),
    ({"MV A": 11, "mv a": 12}, "two arrival days"),
])
def test_settle_bad_inputs(arrivals, message):
    result, _ = bound()
    plan = plan_repayment(result, AGREED_VALUE_USD)
    with pytest.raises(ValueError, match=message):
        settle(plan, arrivals)


# ---- mock run and command line ----

def test_scenarios_first_binds_rest_refused():
    cases, reg = scenarios()
    assert [r.binds for _, r in cases] == [True, False, False, False]
    assert reg.docs_for("MV-1") == ("BL-MV-A", "BL-MV-B") and len(reg) == 2
    assert failed(cases[3][1]) == {CHECK_FREE, CHECK_TIMING}


def test_report_is_labelled_and_honest():
    text = report()
    assert text.startswith("MOCK DATA")
    assert "not a quote" in text and "assumptions" in text
    assert "LOAN MAY BIND" in text and "LOAN DOES NOT BIND" in text
    assert "515 TEU-days" in text and "640" in text
    assert "long-stop claim on its part only: $450,000" in text
    assert "documents still tied: BL-MV-B" in text
    assert "—" not in text and "Lodestar" not in text


def test_command_line_runs():
    out = subprocess.run([sys.executable, "-m", "steadpoc.multivessel"], cwd=POC,
                         capture_output=True, text=True, check=True).stdout
    assert out.startswith("MOCK DATA") and "Repayment plan for swap MV-1" in out


def test_long_stop_constant_matches_longstop_module():
    assert LONG_STOP_DAY == LongStop().long_stop_day == 30
