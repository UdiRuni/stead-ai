"""`--warning`: the demo with less (or more) warning than the brief's T-12.

The demo must agree with the lead time study (steadpoc.leadtime): the loan binds
with 8 days or more, only the purchase works from 3 to 7 days, nothing below 3.
All inputs are assumptions; the 3 day purchase time is not sourced."""
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from steadpoc import leadtime as lt
from steadpoc.demo import (PURCHASE_SHEET_TITLE, Feed, Schedule, build_demo, decision_day,
                           demo_stock, main, purchase_sheet_rows, render_html, render_text,
                           schedule_for)
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot, Need
from steadpoc.purchase import PurchaseCase
from steadpoc.warning import EtaUpdate

CASE = SwapCase()
GOODS = ("SABIC", "Geleen", "PP 575P")
SAMPLE = str(Path(__file__).resolve().parents[1] / "data" / "sample_stock_feed.csv")


def lot(distributor="Hub X", teu=40, days=0, port="Rotterdam"):
    return Lot(distributor, *GOODS, port, teu, days_until_available=days)


def sheet(demo):
    return {title: dict(rows) for title, rows in purchase_sheet_rows(demo.purchase_sheet, demo.arrival)}


# ---------- schedule_for and decision_day ----------

@pytest.mark.parametrize("warning, expected", [
    (12, (-12, -10, -8)), (20, (-20, -10, -8)), (10, (-10, -10, -8)),
    (9, (-9, -9, -8)), (8, (-8, -8, -8)),
])
def test_schedule_follows_the_alert_and_never_binds_later_than_t_minus_8(warning, expected):
    s = schedule_for(warning)
    assert (s.alert, s.match, s.bind) == expected


@pytest.mark.parametrize("warning", [0, 1, 3, 7])
def test_no_loan_schedule_under_8_days(warning):
    assert schedule_for(warning) is None


@pytest.mark.parametrize("bad", [-1, True, 2.5, "3", None])
def test_bad_warning_is_refused(bad):
    with pytest.raises(ValueError):
        schedule_for(bad)


@pytest.mark.parametrize("bad", [-1, True, 2.5])
def test_build_demo_refuses_bad_warning(bad):
    with pytest.raises(ValueError):
        build_demo(warning_days=bad)


def test_schedule_for_respects_a_custom_base():
    base = Schedule(alert=-30, match=-28, bind=-25)
    assert schedule_for(24, base) is None
    s = schedule_for(26, base)
    assert (s.alert, s.match, s.bind) == (-26, -26, -25)


@pytest.mark.parametrize("warning, expected", [(None, -10), (12, -10), (20, -10), (9, -9), (5, -5), (3, -3), (0, 0)])
def test_decision_day(warning, expected):
    assert decision_day(warning) == expected


# ---------- the default is unchanged ----------

def test_twelve_days_is_the_published_demo_unchanged():
    plain, asked = build_demo(), build_demo(warning_days=12)
    assert render_text(plain) == render_text(asked)
    assert asked.term_sheet.case.swap_cost_usd == 68_000
    assert asked.purchase_sheet is None and plain.purchase_sheet is None


def test_more_warning_keeps_match_and_bind_and_the_68000():
    d = build_demo(warning_days=20)
    assert d.alert.lead_days == 20
    assert (d.schedule.alert, d.schedule.match, d.schedule.bind) == (-20, -10, -8)
    assert d.term_sheet.case.swap_cost_usd == 68_000


@pytest.mark.parametrize("warning", [8, 9, 10, 11])
def test_loan_still_binds_from_8_days(warning):
    d = build_demo(warning_days=warning)
    assert d.term_sheet is not None and d.purchase_sheet is None
    assert d.collateral is not None and d.collateral.binds
    assert d.schedule.bind == -8 and d.schedule.alert == -warning
    assert d.need.days_until_needed == min(warning, 10)


# ---------- 3 to 7 days: only the purchase works ----------

@pytest.mark.parametrize("warning", [3, 4, 5, 6, 7])
def test_short_warning_offers_the_purchase_not_the_loan(warning):
    d = build_demo(warning_days=warning)
    assert d.alert.lead_days == warning
    assert d.term_sheet is None and d.collateral is None
    assert d.purchase_sheet is not None
    assert "too late to bind a loan by T-8" in d.outcome and "purchase route still works" in d.outcome
    assert d.need.days_until_needed == warning            # lots must be free by T
    assert d.match.distributor == "Hub B"
    ps = d.purchase_sheet
    assert ps.warning_days == warning and ps.loan_bind_days == 8 and ps.purchase_days == 3


def test_purchase_sheet_numbers_come_from_purchase_py():
    d = build_demo(warning_days=3)
    expected = PurchaseCase(swap=CASE)
    assert d.purchase_sheet.purchase == expected
    rows = sheet(d)
    cost = rows["Cost to the plant (assumptions)"]
    assert cost["Purchase"].startswith(f"${expected.purchase_cost_usd:,.0f}:")
    assert cost["stead.ai earns"] == f"${expected.stead_on_purchase_usd:,.0f}"
    assert cost["Cash tied up"].startswith("$1,200,000 paid for the lots at T-3")
    alt = rows["Against the alternatives"]
    assert alt["No action"].startswith(f"Line stops {CASE.downtime_days} days: ${CASE.stoppage_cost_usd:,.0f}")
    assert alt["The loan"] == "Not possible with 3 days of warning"
    assert alt["Purchase"] == f"Line stops 0 days: ${expected.purchase_cost_usd:,.0f}"


def test_purchase_sheet_says_what_is_assumed_and_claims_no_cover():
    d = build_demo(warning_days=5)
    text = render_text(d)
    assert PURCHASE_SHEET_TITLE in text
    assert "assumed to need 3 days" in text and "not sourced" in text
    assert "No loan, no collateral check, no long-stop cover" in text
    assert "TERM SHEET" not in text and "Long-stop premium" not in text
    assert "ILLUSTRATIVE" in text and "No Lloyd's capacity" in text
    assert "\u2014" not in text and "\u2013" not in text


def test_purchase_follows_the_users_assumptions():
    p = PurchaseCase(extra_holding_days=60, price_change=-0.02, storage_usd_per_teu_day=5)
    d = build_demo(warning_days=4, purchase=p)
    got = d.purchase_sheet.purchase
    assert got.swap == CASE and got.extra_holding_days == 60 and got.price_change == -0.02
    assert sheet(d)["Dates (T is the late shipment's scheduled arrival)"]["Late boxes"].endswith(
        "held about 60 days (assumption)")


def test_purchase_follows_a_changed_case():
    case = replace(CASE, delay_days=15, safety_stock_days=3, teu=20)
    d = build_demo(case, warning_days=4, stock=[lot(teu=20)])
    assert d.purchase_sheet.purchase.swap == case
    assert d.purchase_sheet.teu == 20
    assert sheet(d)["Against the alternatives"]["No action"].startswith("Line stops 12 days")


def test_calendar_dates_on_the_purchase_sheet():
    d = build_demo(warning_days=3, arrival=date(2027, 3, 1))
    dates = sheet(d)["Dates (T is the late shipment's scheduled arrival)"]
    assert dates["Alert and order"].startswith("T-3 (26 Feb 2027)")
    assert dates["Stock released"].startswith("T (01 Mar 2027) at the latest")
    assert dates["Late boxes"].startswith("T+11 (12 Mar 2027)")


# ---------- under 3 days: nothing ----------

@pytest.mark.parametrize("warning", [0, 1, 2])
def test_too_little_warning_for_either_route(warning):
    d = build_demo(warning_days=warning)
    assert d.term_sheet is None and d.purchase_sheet is None and d.match is None
    assert d.verdicts == ()
    assert "too late to buy the stock outright" in d.outcome and "3 days" in d.outcome


def test_one_day_of_warning_reads_in_the_singular():
    assert "Alert came 1 day before arrival" in build_demo(warning_days=1).outcome


# ---------- the purchase route's own refusals ----------

@pytest.mark.parametrize("kwargs, reason", [
    ({"has_cash": False}, "no cash"), ({"has_room": False}, "no room"),
])
def test_blocked_purchase_is_refused_with_the_reason(kwargs, reason):
    d = build_demo(warning_days=3, purchase=PurchaseCase(**kwargs))
    assert d.purchase_sheet is None and d.term_sheet is None
    assert d.match is not None and reason in d.outcome and "No swap is offered" in d.outcome


def test_purchase_dearer_than_the_stoppage_is_refused():
    d = build_demo(warning_days=3, purchase=PurchaseCase(price_change=-0.9))
    assert d.purchase_sheet is None and "cost more than the stoppage" in d.outcome


@pytest.mark.parametrize("margin, offered", [(-1.0, False), (0.0, False), (1.0, True)])
def test_purchase_must_cost_less_than_the_stoppage(margin, offered):
    cost = PurchaseCase(swap=CASE).purchase_cost_usd
    per_day = (cost + margin) / CASE.downtime_days      # stoppage = cost + margin
    case = replace(CASE, downtime_cost_per_day_usd=per_day)
    if margin == 0.0:
        assert case.stoppage_cost_usd <= cost + 1e-6
    d = build_demo(case, warning_days=3)
    assert (d.purchase_sheet is not None) is offered


def test_no_stock_free_by_t():
    d = build_demo(warning_days=3, stock=[lot(days=4)])
    assert d.purchase_sheet is None and d.match is None
    assert "Nothing to buy either" in d.outcome
    assert d.verdicts[0].verdict == "available too late"


def test_stock_free_exactly_at_t_is_bought():
    d = build_demo(warning_days=3, stock=[lot(days=3)])
    assert d.purchase_sheet is not None
    assert "free in 3 days" in sheet(d)["Goods"]["Lots"]


def test_stock_that_frees_later_counts_with_more_warning():
    assert build_demo(warning_days=5, stock=[lot(days=4)]).purchase_sheet is not None


def test_partial_lots_from_one_distributor_combine_at_short_warning():
    d = build_demo(warning_days=3, stock=[lot("Hub X", 20), lot("Hub X", 20), lot("Hub Y", 20)])
    assert d.match.distributor == "Hub X" and len(d.match.lots) == 2
    assert d.purchase_sheet.lots == d.match.lots


def test_lots_are_never_combined_across_distributors_at_short_warning():
    d = build_demo(warning_days=3, stock=[lot("Hub X", 20), lot("Hub Y", 20)])
    assert d.purchase_sheet is None and "Nothing to buy" in d.outcome


def test_tie_between_distributors_is_stable():
    stock = [lot("Hub Y"), lot("Hub X")]
    first = build_demo(warning_days=3, stock=stock).match.distributor
    assert all(build_demo(warning_days=3, stock=stock).match.distributor == first for _ in range(3))


def test_no_alert_when_stock_covers_the_delay():
    d = build_demo(replace(CASE, delay_days=5), warning_days=3)
    assert d.alert is None and d.purchase_sheet is None and "No alert" in d.outcome


# ---------- the actual alert day decides ----------

def test_thin_stock_alerts_on_an_earlier_update_and_the_loan_binds():
    d = build_demo(replace(CASE, safety_stock_days=0), warning_days=3)
    assert d.alert.lead_days == 11
    assert (d.schedule.alert, d.schedule.match, d.schedule.bind) == (-11, -10, -8)
    assert d.term_sheet is not None and d.purchase_sheet is None


def test_a_given_feed_overrides_the_warning_lead():
    feed = (Feed(EtaUpdate("BK", 7, 11), "late notice"),)
    d = build_demo(feed=feed, warning_days=12)
    assert d.alert.lead_days == 7 and d.purchase_sheet is not None


def test_late_feed_without_warning_also_falls_to_the_purchase():
    feed = (Feed(EtaUpdate("BK", 4, 11), "late notice"),)
    d = build_demo(feed=feed)
    assert d.purchase_sheet is not None and "too late to bind" in d.outcome


# ---------- custom routes ----------

def test_faster_purchase_opens_the_route_at_2_days():
    d = build_demo(warning_days=2, routes=lt.Routes(purchase_min_lead_days=1))
    assert d.purchase_sheet is not None and d.purchase_sheet.purchase_days == 1


def test_slower_purchase_closes_the_route_at_3_days():
    d = build_demo(warning_days=3, routes=lt.Routes(purchase_min_lead_days=5))
    assert d.purchase_sheet is None and "5 days" in d.outcome


# ---------- agreement with the lead time study ----------

@pytest.mark.parametrize("warning", range(0, 15))
def test_demo_agrees_with_the_lead_time_study(warning):
    d = build_demo(warning_days=warning)
    need = Need(*GOODS, "Rotterdam", teu=CASE.teu, days_until_needed=0)
    study = lt.classify(lt.Delay(CASE.delay_days, CASE.safety_stock_days, need, tuple(demo_stock())),
                        warning)
    if study == lt.LOAN_BINDS:
        assert d.term_sheet is not None
    elif study == lt.PURCHASE_ONLY:
        assert d.purchase_sheet is not None and d.term_sheet is None
    else:
        assert d.purchase_sheet is None and d.term_sheet is None


# ---------- rendering and command line ----------

def test_html_shows_the_purchase_sheet_and_stays_self_contained():
    page = render_html(build_demo(warning_days=3))
    assert "3. Purchase sheet (too little warning for the loan)" in page
    assert "Not possible with 3 days of warning" in page
    assert "<script" not in page and "http" not in page


def test_html_escapes_hostile_names_on_the_purchase_sheet():
    page = render_html(build_demo(warning_days=3, stock=[lot("<b>Hub</b>")]))
    assert "<b>Hub</b>" not in page and "&lt;b&gt;Hub&lt;/b&gt;" in page


def test_cli_warning_prints_the_purchase_sheet(tmp_path, capsys):
    out_file = tmp_path / "w.html"
    assert main(["--warning", "3", "--html", str(out_file)]) == 0
    out = capsys.readouterr().out
    assert PURCHASE_SHEET_TITLE in out and "TERM SHEET" not in out
    assert "Purchase sheet" in out_file.read_text(encoding="utf-8")


def test_cli_warning_with_no_cash_and_bad_values(capsys):
    assert main(["--warning", "3", "--no-cash"]) == 0
    assert "no cash" in capsys.readouterr().out
    assert main(["--warning", "-1"]) == 2
    assert "warning_days" in capsys.readouterr().err


def test_cli_default_warning_is_the_published_demo(capsys):
    main([])
    plain = capsys.readouterr().out
    main(["--warning", "12"])
    assert capsys.readouterr().out == plain


def test_cli_stock_feed_is_counted_from_the_alert_day_on_short_warning(capsys):
    assert main(["--warning", "3", "--arrival", "2027-03-01",
                 "--stock-feed", SAMPLE]) == 0
    out = capsys.readouterr().out
    assert "counted from 2027-02-26" in out and PURCHASE_SHEET_TITLE in out


def test_cli_stock_feed_keeps_t_minus_10_by_default(capsys):
    assert main(["--arrival", "2027-03-01", "--stock-feed", SAMPLE]) == 0
    assert "counted from 2027-02-19" in capsys.readouterr().out
