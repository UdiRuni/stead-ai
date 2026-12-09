"""`--hold`: the demo with a paid hold on port stock (steadpoc.demo_hold).

ILLUSTRATIVE: the early signal, the stock, the other buyer and the fee are invented.
These tests pin the story the video would show and the edge cases around it: the
hold saves the swap only when the stock would be gone by the decision day, it never
costs the plant a swap it would have had, and the published demo is unchanged."""
from dataclasses import replace

import pytest

from steadpoc import demo as d
from steadpoc import demo_hold as dh
from steadpoc.demo import (BANNER, COLLATERAL_CASES, NO_CAPACITY, build_demo, demo_stock, main,
                           render_html, render_text)
from steadpoc.demo_hold import (CONVERTED, MARKET_SALE_DAY, NOT_NEEDED, NO_SIGNAL, NOTHING_TO_HOLD,
                                RELEASED, build_hold_demo, decision_day_for, difference_text,
                                hold_rows, render_hold_html, render_hold_text)
from steadpoc.economics import SwapCase
from steadpoc.holds import HoldTerms
from steadpoc.matching import Lot, Match
from steadpoc.purchase import PurchaseCase

CASE = SwapCase()
EM_DASH = chr(0x2014)       # house rule: none on screen
GOODS = ("SABIC", "Geleen", "PP 575P")
FEE = 3_000.0          # 0.25% of $1,200,000, invented rate


def lot(distributor="Hub X", teu=40, days=0, port="Rotterdam"):
    return Lot(distributor, *GOODS, port, teu, days_until_available=days)


def rows(h):
    return dict(hold_rows(h))


# ---------- the story the video shows ----------

def test_three_days_of_warning_the_hold_saves_the_purchase():
    h = build_hold_demo(warning_days=3)
    assert h.status == CONVERTED
    assert h.saved_with and not h.saved_without
    assert h.fee_usd == pytest.approx(FEE)
    assert h.held.distributor == "Hub B" and [l.teu for l in h.held.lots] == [40]
    assert h.with_hold.purchase_sheet.seller == "Hub B"
    assert "Nothing to buy either" in h.without_hold.outcome
    route = h.with_hold.purchase_sheet.purchase.purchase_cost_usd
    assert h.route_cost_usd == pytest.approx(route)
    assert h.total_cost_usd == pytest.approx(route + FEE)
    assert h.total_cost_usd < CASE.stoppage_cost_usd
    assert difference_text(h).startswith("Saved the swap")


@pytest.mark.parametrize("warning", [3, 4, 5, 6, 7])
def test_purchase_window_hold_saves_the_swap_after_the_market_event(warning):
    h = build_hold_demo(warning_days=warning)
    assert h.status == CONVERTED
    assert h.with_hold.purchase_sheet is not None and h.with_hold.term_sheet is None
    assert not h.saved_without


@pytest.mark.parametrize("warning", [8, 9, 10, 11])
def test_loan_window_decides_before_the_market_event_so_the_hold_only_costs_its_fee(warning):
    h = build_hold_demo(warning_days=warning)
    assert h.status == CONVERTED
    assert h.with_hold.term_sheet is not None and h.without_hold.term_sheet is not None
    assert h.route_cost_usd == pytest.approx(68_000)          # published loan, untouched
    assert h.total_cost_usd == pytest.approx(71_000)
    assert difference_text(h).startswith("Cost $3,000 and changed nothing")


@pytest.mark.parametrize("warning", [None, 12, 13, 20])
def test_no_hold_when_the_delay_is_certain_on_or_before_the_early_signal(warning):
    h = build_hold_demo(warning_days=warning)
    assert h.status == NOT_NEEDED
    assert h.held is None and h.fee_usd == 0
    assert h.with_hold is h.without_hold
    assert h.with_hold.term_sheet.case.swap_cost_usd == 68_000
    assert difference_text(h) == ("Changed nothing: the same stock was still free when the swap "
                                  "was decided")


@pytest.mark.parametrize("warning", [0, 1, 2])
def test_too_little_warning_for_any_route_releases_the_hold_and_the_fee_is_paid(warning):
    h = build_hold_demo(warning_days=warning)
    assert h.status == RELEASED
    assert "A hold keeps stock, not time" in h.reason
    assert h.fee_usd == pytest.approx(FEE)
    assert not h.saved_with and not h.saved_without
    assert h.total_cost_usd == pytest.approx(FEE)
    assert rows(h)["Cost to the plant"].endswith("for a hold not used")


def test_hold_keeps_the_stock_not_the_paperwork_for_a_plant_that_cannot_buy():
    h = build_hold_demo(warning_days=5, purchase=PurchaseCase(has_cash=False))
    assert h.status == RELEASED
    assert "loan still needs 8 days" in h.reason
    assert "no cash" in h.with_hold.outcome
    assert not h.saved_with


def test_plant_that_cannot_buy_still_gets_the_loan_with_enough_warning():
    h = build_hold_demo(warning_days=9, purchase=PurchaseCase(has_cash=False))
    assert h.status == CONVERTED and h.with_hold.term_sheet is not None
    assert "paperwork" not in h.reason


def test_failed_collateral_check_releases_the_hold_without_a_paperwork_line():
    h = build_hold_demo(warning_days=9, collateral=COLLATERAL_CASES["pledged"])
    assert h.status == RELEASED
    assert "cannot secure the loan" in h.with_hold.outcome
    assert "paperwork" not in h.reason


def test_a_later_market_event_lets_the_hold_save_a_loan():
    h = build_hold_demo(warning_days=8, sale_day=-9)
    assert h.status == CONVERTED
    assert h.with_hold.term_sheet is not None
    assert h.without_hold.term_sheet is None and "no single distributor" in h.without_hold.outcome


# ---------- the early signal ----------

def test_estimate_inside_the_stock_places_no_hold_and_the_swap_is_lost():
    h = build_hold_demo(warning_days=3, estimate_days=3)
    assert h.status == NO_SIGNAL
    assert h.held is None and h.fee_usd == 0
    assert h.with_hold is h.without_hold and not h.saved_with
    assert "Cost to the plant" not in rows(h)


def test_estimate_equal_to_the_stock_does_not_trigger_but_a_margin_does():
    assert build_hold_demo(warning_days=3, estimate_days=5).status == NO_SIGNAL
    h = build_hold_demo(warning_days=3, estimate_days=4, terms=HoldTerms(trigger_margin_days=2))
    assert h.status == CONVERTED


def test_boxes_catch_up_the_hold_is_released_and_the_fee_paid():
    case = replace(CASE, delay_days=4)
    h = build_hold_demo(case, warning_days=3, estimate_days=9)
    assert h.status == RELEASED and "caught up" in h.reason
    assert h.with_hold.alert is None
    assert h.fee_usd == pytest.approx(FEE)
    assert difference_text(h) == "Cost $3,000 and changed nothing: no swap either way"


def test_zero_fee_rate_still_converts_at_no_cost():
    h = build_hold_demo(warning_days=3, terms=HoldTerms(hold_fee_rate=0.0))
    assert h.status == CONVERTED and h.fee_usd == 0
    assert h.total_cost_usd == pytest.approx(h.route_cost_usd)


def test_fee_follows_the_held_value_for_a_20_teu_order():
    case = replace(CASE, teu=20, notional_usd=600_000)
    h = build_hold_demo(case, warning_days=3)
    assert h.fee_usd == pytest.approx(1_500)


# ---------- the stock ----------

def test_no_identical_stock_at_the_signal_means_no_hold_and_no_fee():
    stock = [lot("Hub C", 20), lot("Hub D", 20), lot("Hub D", 40, days=14)]
    h = build_hold_demo(warning_days=3, stock=stock)
    assert h.status == NOTHING_TO_HOLD and h.fee_usd == 0 and h.taken == ()
    assert "Market event" not in rows(h)


def test_lot_freeing_on_t_can_be_held_and_frees_sooner_by_the_decision_day():
    h = build_hold_demo(warning_days=3, stock=[lot("Hub E", 40, days=12)])
    assert h.status == CONVERTED
    assert h.with_hold.purchase_sheet.lots[0].days_until_available == 3    # 12 - (12 - 3)


def test_lot_freeing_after_t_cannot_be_held():
    h = build_hold_demo(warning_days=3, stock=[lot("Hub E", 40, days=13)])
    assert h.status == NOTHING_TO_HOLD


def test_a_hold_of_two_lots_from_one_distributor_converts_with_both():
    stock = [lot("Hub C", 20), lot("Hub C", 20, days=4)]
    h = build_hold_demo(warning_days=3, stock=stock)
    assert h.status == CONVERTED
    assert sorted(l.teu for l in h.with_hold.purchase_sheet.lots) == [20, 20]
    assert len(h.taken) == 2


def test_the_other_buyer_takes_one_of_two_identical_lots_by_identity():
    stock = [lot("Hub B", 40), lot("Hub B", 40)]
    h = build_hold_demo(warning_days=3, stock=stock)
    assert len(h.taken) == 1
    assert h.saved_without            # the twin lot is still there
    assert difference_text(h).startswith("Cost $3,000 and changed nothing")


def test_other_lots_chosen_on_the_day_release_the_hold(monkeypatch):
    decoy = lot("Hub Z", 40)          # not in the stock: the hold sets aside a lot nobody picks
    monkeypatch.setattr(dh, "find_match", lambda need, lots: Match("Hub Z", (decoy,)))
    h = build_hold_demo(warning_days=3)
    assert h.status == RELEASED and "Other lots covered" in h.reason
    assert h.with_hold.purchase_sheet.seller == "Hub B"


def test_the_caller_stock_list_is_not_changed():
    stock = demo_stock()
    before = list(stock)
    build_hold_demo(warning_days=3, stock=stock)
    assert stock == before


GRID = [(w, delay, stock, est, cash)
        for w in (0, 2, 3, 5, 7, 8, 10, 12, 14)
        for delay in (0, 4, 6, 11, 20)
        for stock in (0, 5, 10)
        for est in (0, 5, 11)
        for cash in (True, False)]


@pytest.mark.parametrize("w, delay, stock_days, est, cash", GRID)
def test_the_hold_never_costs_a_swap_the_plant_would_have_had(w, delay, stock_days, est, cash):
    case = replace(CASE, delay_days=delay, safety_stock_days=stock_days)
    h = build_hold_demo(case, estimate_days=est, warning_days=w, purchase=PurchaseCase(has_cash=cash))
    assert h.saved_with or not h.saved_without
    assert (h.fee_usd > 0) == (h.status in (CONVERTED, RELEASED))
    assert (h.held is not None) == (h.status in (CONVERTED, RELEASED))
    assert "Lost the swap" not in difference_text(h)


# ---------- decision day and validation ----------

@pytest.mark.parametrize("lead, expected", [
    (None, None), (0, None), (2, None), (3, -3), (7, -7), (8, -8), (9, -9), (10, -10),
    (12, -10), (20, -10),
])
def test_decision_day_matches_the_demo_timeline(lead, expected):
    assert decision_day_for(lead) == expected


@pytest.mark.parametrize("bad", [-1, True, 2.5, "3"])
def test_bad_estimate_is_refused(bad):
    with pytest.raises(ValueError, match="early estimate"):
        build_hold_demo(estimate_days=bad, warning_days=3)


@pytest.mark.parametrize("bad", [-12, -13, 1, True])
def test_market_event_must_fall_after_the_signal_and_by_t(bad):
    with pytest.raises(ValueError, match="market event"):
        build_hold_demo(warning_days=3, sale_day=bad)


def test_market_event_on_t_is_allowed_and_then_changes_nothing():
    h = build_hold_demo(warning_days=3, sale_day=0)
    assert h.saved_without and h.status == CONVERTED


def test_short_hold_lead_with_the_default_market_event_is_refused():
    with pytest.raises(ValueError, match="market event"):
        build_hold_demo(warning_days=3, terms=HoldTerms(hold_lead_days=5))


def test_demo_errors_still_surface():
    with pytest.raises(ValueError):
        build_hold_demo(warning_days=-1)
    with pytest.raises(ValueError):
        build_hold_demo(replace(CASE, teu=0))


# ---------- rendering ----------

def test_text_has_the_banner_first_then_the_hold_then_the_unchanged_demo():
    h = build_hold_demo(warning_days=3)
    text = render_hold_text(h)
    lines = text.split("\n")
    assert lines[0] == BANNER
    assert lines[2] == f"0. {dh.HOLD_TITLE}"
    body = render_text(h.with_hold).split("\n")
    assert lines[-len(body) + 1:] == body[1:]
    assert text.rstrip().endswith(NO_CAPACITY)
    for word in ("invented", "no distributor has quoted a fee", "assumption"):
        assert word in text
    assert EM_DASH not in text                 # house rule: no em dashes


def test_text_with_calendar_dates():
    from datetime import date
    h = build_hold_demo(warning_days=3, arrival=date(2027, 3, 1))
    r = rows(h)
    assert "17 Feb 2027" in r["Early signal"]       # T-12
    assert "22 Feb 2027" in r["Market event"]       # T-7


def test_html_has_one_hold_section_after_the_banner_and_no_scripts():
    h = build_hold_demo(warning_days=3)
    page = render_hold_html(h)
    assert page.count("0. Hold on port stock") == 1
    assert page.index('class="banner"') < page.index("0. Hold on port stock") < page.index("1. Early warning")
    assert "<script" not in page and EM_DASH not in page
    assert page.startswith("<!doctype html>")


def test_rows_for_every_status_are_plain_and_complete():
    cases = [build_hold_demo(warning_days=3), build_hold_demo(), build_hold_demo(warning_days=1),
             build_hold_demo(warning_days=3, estimate_days=0),
             build_hold_demo(warning_days=3, stock=[lot("Hub C", 20)])]
    assert {h.status for h in cases} == {CONVERTED, NOT_NEEDED, RELEASED, NO_SIGNAL, NOTHING_TO_HOLD}
    for h in cases:
        r = rows(h)
        for label in ("Early signal", "Hold", "With the hold", "Without the hold", "What the hold did"):
            assert r[label]
        assert ("Hold fee" in r) == (h.held is not None)


# ---------- command line ----------

def test_cli_hold_three_days(capsys):
    assert main(["--hold", "--warning", "3"]) == 0
    out = capsys.readouterr().out
    assert out.startswith(BANNER)
    assert "Saved the swap" in out and "PURCHASE SHEET" in out


def test_cli_without_hold_is_byte_for_byte_the_published_demo(capsys):
    assert main([]) == 0
    assert capsys.readouterr().out == render_text(build_demo()) + "\n"


def test_cli_hold_estimate_needs_hold(capsys):
    with pytest.raises(SystemExit) as e:
        main(["--hold-estimate", "3"])
    assert e.value.code == 2
    assert "--hold-estimate needs --hold" in capsys.readouterr().err


def test_cli_hold_refuses_a_stock_feed(capsys, tmp_path):
    with pytest.raises(SystemExit) as e:
        main(["--hold", "--stock-feed", str(tmp_path / "x.csv")])
    assert e.value.code == 2
    assert "cannot read a one-snapshot --stock-feed" in capsys.readouterr().err


def test_cli_bad_estimate_is_an_error_not_a_crash(capsys):
    assert main(["--hold", "--hold-estimate", "-1"]) == 2
    assert "early estimate" in capsys.readouterr().err


def test_cli_hold_released_on_boxes_catching_up(capsys):
    assert main(["--hold", "--warning", "3", "--delay", "4", "--hold-estimate", "9"]) == 0
    assert "Released. The boxes caught up" in capsys.readouterr().out


def test_cli_hold_html(tmp_path, capsys):
    out = tmp_path / "sub" / "hold.html"
    assert main(["--hold", "--warning", "3", "--html", str(out)]) == 0
    page = out.read_text(encoding="utf-8")
    assert "0. Hold on port stock" in page and "Purchase sheet" in page
    capsys.readouterr()


def test_cli_plain_html_unchanged(tmp_path, capsys):
    out = tmp_path / "plain.html"
    assert main(["--html", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == render_html(build_demo())
    capsys.readouterr()
