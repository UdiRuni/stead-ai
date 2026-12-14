"""Deal pack: filled from the term sheet, honest about what is missing, and tracked step by step."""
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from steadpoc.accumulation import Decision
from steadpoc.collateral import CollateralResult, Finding
from steadpoc.dealpack import (BLOCKED, DONE, DO_LEAD_DAYS, FAILED, FILLED, LOAN, MISSING,
                               NEEDS_INPUT, PERSON, PURCHASE_ROUTE, READY, WAITING, DealPack,
                               Field, Step, chase, filled, loan_pack, main, missing, pack_for,
                               person, purchase_pack, render_html, render_text, summary_line, track)
from steadpoc.demo import COLLATERAL_CASES, NO_CAPACITY, build_demo
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot
from steadpoc.stockfeed import load_feed

DATA = Path(__file__).resolve().parents[1] / "data"
FEED = DATA / "sample_stock_feed.csv"
ARRIVAL = date(2027, 3, 1)
CASE = SwapCase()
DEMO = build_demo()
SHEET = DEMO.term_sheet
PACK = loan_pack(SHEET)
# the same sheet with the distributor references taken off, as a feed without them would give
NOREF_SHEET = replace(SHEET, lots=tuple(replace(lot, lot_id="") for lot in SHEET.lots))
NOREF_PACK = loan_pack(NOREF_SHEET)
LOAN_KEYS = ("collateral", "agreement", "loss_payee", "bind", "delivery_order", "release",
             "return", "close")
PRE_BIND = ("collateral", "agreement", "loss_payee", "bind")


def feed_demo(**kw):
    stock = load_feed(FEED, date(2027, 2, 19)).lots     # T-10 for an arrival on 1 Mar 2027
    return build_demo(stock=stock, arrival=ARRIVAL, **kw)


FEED_PACK = pack_for(feed_demo())


def fields(pack, key):
    return {f.label: f for f in pack.step(key).fields}


def value(pack, key, label):
    return fields(pack, key)[label].value


def states(statuses):
    return {st.step.key: st.state for st in statuses}


def all_text(pack, today=None, done=()):
    return render_text(pack, today, done) + render_html(pack, today, done)


# ---- the worked case ----

def test_worked_case_pack_has_the_eight_loan_papers_in_order():
    assert PACK.route == LOAN and PACK.keys == LOAN_KEYS
    assert PACK.booking == SHEET.booking


def test_due_days_follow_the_brief_timeline():
    due = {s.key: s.due for s in PACK.steps}
    for key in PRE_BIND:
        assert due[key] == SHEET.schedule.bind == -8
    assert due["delivery_order"] == -DO_LEAD_DAYS == -1
    assert due["release"] == 0
    assert due["return"] == due["close"] == CASE.delay_days == 11


def test_money_agrees_with_the_worked_case():
    assert value(PACK, "agreement", "Agreed value") == "$1,200,000 (assumption)"
    assert value(PACK, "agreement", "Lender's yield") == "$28,000"
    assert value(PACK, "agreement", "stead.ai fee") == "$24,000 (2.0% of value)"
    assert value(PACK, "bind", "Premium").startswith("$16,000 PLACEHOLDER")
    assert "not a quote" in value(PACK, "bind", "Premium")
    assert value(PACK, "bind", "Long-stop date") == "T+30, 19 days after the expected return"


def test_return_leg_states_the_temporary_storage_limit():
    assert value(PACK, "return", "Temporary storage ends").startswith("T+101 at the latest")
    assert "duty and VAT stay suspended" in value(PACK, "return", "To")


def test_counts_add_up_and_built_in_stock_has_invented_lot_references():
    # backlog c4: the default pack is the one to film, so it must show 0 missing
    assert PACK.count(FILLED) + PACK.count(PERSON) + PACK.count(MISSING) == PACK.field_total
    assert PACK.count(MISSING) == 0
    assert value(PACK, "delivery_order", "Lot references") == "DEMO-B1 (40 TEU)"
    assert value(PACK, "release", "Lot references") == "DEMO-B1 (40 TEU)"
    assert summary_line(PACK).startswith(f"8 papers, {PACK.field_total} fields")
    assert summary_line(PACK).endswith("0 missing")


def test_stock_without_lot_references_is_still_flagged_missing():
    p = NOREF_PACK
    assert p.count(FILLED) + p.count(PERSON) + p.count(MISSING) == p.field_total
    assert p.count(MISSING) == 2            # lot references, on the delivery order and the release
    assert p.field_total == PACK.field_total and p.count(FILLED) == PACK.count(FILLED) - 2
    assert fields(p, "delivery_order")["Lot references"].kind == MISSING
    assert "Hub B to supply" in fields(p, "delivery_order")["Lot references"].shown()


def test_feed_stock_fills_the_lot_references():
    assert FEED_PACK.count(MISSING) == 0
    assert value(FEED_PACK, "delivery_order", "Lot references") == "B-2001 (40 TEU)"
    assert value(FEED_PACK, "release", "Lot references") == "B-2001 (40 TEU)"


def test_calendar_dates_when_arrival_is_given():
    assert value(FEED_PACK, "agreement", "Stock released") == "T (01 Mar 2027)"
    assert "T+11 (12 Mar 2027)" in value(FEED_PACK, "bind", "Expected return")
    assert "T-8 (21 Feb 2027)" in render_text(FEED_PACK)


def test_collateral_record_copies_every_finding():
    f = fields(PACK, "collateral")
    assert f["Documents checked"].value == "BL-DEMO-001"
    assert sum(1 for x in PACK.step("collateral").fields if x.value and x.value.startswith("pass:")) == 4


def test_split_shipment_lists_every_document():
    d = build_demo(collateral=COLLATERAL_CASES["split"])
    p = pack_for(d)
    assert value(p, "collateral", "Documents checked") == "BL-DEMO-001A, BL-DEMO-001B"
    assert value(p, "loss_payee", "Transport documents") == "BL-DEMO-001A, BL-DEMO-001B"


def test_pack_is_deterministic():
    assert loan_pack(SHEET) == PACK
    assert render_text(PACK) == render_text(loan_pack(build_demo().term_sheet))


# ---- honesty ----

@pytest.mark.parametrize("pack", [PACK, FEED_PACK], ids=["built-in", "feed"])
def test_every_template_is_a_placeholder_or_a_record(pack):
    for s in pack.steps:
        assert "PLACEHOLDER" in s.template or "not a legal opinion" in s.template


@pytest.mark.parametrize("today", [None, -12, -8, 0, 11])
def test_rendered_text_stays_inside_the_house_rules(today):
    for text in (all_text(PACK, today), all_text(FEED_PACK, today)):
        assert "\u2014" not in text and "Lodestar" not in text
        assert "No time saving is measured or claimed" in text
        assert NO_CAPACITY.split(".")[0] in text
        assert "no insurer is committed" in text
        lowered = text.lower()
        for claim in ("hours", "faster", "saves time", "machine learning", "trained model"):
            assert claim not in lowered


def test_parties_are_invented_and_no_broker_is_named():
    assert "(invented)" in value(PACK, "agreement", "Borrower")
    f = fields(PACK, "bind")["Broker or coverholder"]
    assert f.kind == PERSON and "none named" in f.shown()


def test_counsel_and_declarant_fields_are_left_to_people():
    assert fields(PACK, "agreement")["Governing law and netted-sale wording"].who == "counsel"
    assert fields(PACK, "release")["Commodity code"].who == "the declarant"


# ---- fields and pack validation ----

def test_field_rules():
    with pytest.raises(ValueError):
        Field("x", None, FILLED)
    with pytest.raises(ValueError):
        Field("x", "   ", FILLED)
    with pytest.raises(ValueError):
        Field("x", None, PERSON)              # no who
    with pytest.raises(ValueError):
        Field("x", None, MISSING, "")
    with pytest.raises(ValueError):
        Field("x", "v", "guess")
    assert filled("x", 5).value == "5"
    assert person("x", "counsel").shown() == "[to be supplied by counsel]"
    assert missing("x", "Hub B", "why").shown() == "MISSING: Hub B to supply (why)"


def _step(key, after=(), due=0):
    return Step(key, key, "a", "b", due, (filled("f", "v"),), after=after)


def test_pack_rejects_duplicate_keys_cycles_and_unknown_routes():
    with pytest.raises(ValueError):
        DealPack(LOAN, "B", (_step("a"), _step("a")))
    with pytest.raises(ValueError):
        DealPack(LOAN, "B", (_step("a", after=("b",)), _step("b")))     # forward reference
    with pytest.raises(ValueError):
        DealPack(LOAN, "B", (_step("a", after=("a",)),))                # self reference
    with pytest.raises(ValueError):
        DealPack("barter", "B", (_step("a"),))
    with pytest.raises(KeyError):
        PACK.step("nope")


def test_builders_check_their_input():
    with pytest.raises(TypeError):
        loan_pack(DEMO)
    with pytest.raises(TypeError):
        purchase_pack(SHEET)
    with pytest.raises(ValueError):
        loan_pack(replace(SHEET, lots=()))
    sheet = build_demo(warning_days=3).purchase_sheet
    with pytest.raises(ValueError):
        purchase_pack(replace(sheet, lots=()))


# ---- lots ----

def test_lot_references_must_be_present_unique_and_not_blank():
    two = (Lot("Hub B", "SABIC", "Geleen", "PP 575P", "Rotterdam", 20, lot_id="X-1"),
           Lot("Hub B", "SABIC", "Geleen", "PP 575P", "Rotterdam", 20, lot_id="X-1"))
    p = loan_pack(replace(SHEET, lots=two))
    assert "the same reference appears twice" in fields(p, "delivery_order")["Lot references"].shown()
    blank = (replace(two[0], lot_id="  "), replace(two[1], lot_id="X-2"))
    p = loan_pack(replace(SHEET, lots=blank))
    assert "lot 1 of 2" in fields(p, "delivery_order")["Lot references"].shown()
    ok = (two[0], replace(two[1], lot_id="X-2"))
    p = loan_pack(replace(SHEET, lots=ok))
    assert value(p, "delivery_order", "Lot references") == "X-1 (20 TEU); X-2 (20 TEU)"


@pytest.mark.parametrize("free_in, due", [(0, -1), (8, -1), (9, -1), (10, 0)])
def test_delivery_order_waits_for_the_last_lot_but_never_passes_t(free_in, due):
    # the match is at T-10, so a lot free in 9 days is free at T-1 and in 10 days at T
    lots = (Lot("Hub B", "SABIC", "Geleen", "PP 575P", "Rotterdam", 20, lot_id="X-1"),
            Lot("Hub B", "SABIC", "Geleen", "PP 575P", "Rotterdam", 20, free_in, lot_id="X-2"))
    p = loan_pack(replace(SHEET, lots=lots))
    assert p.step("delivery_order").due == due
    free_day = -10 + free_in
    label = "T" if free_day == 0 else f"T{free_day:+d}"
    expect = "in bond now" if free_in == 0 else f"free from {label}"
    assert value(p, "delivery_order", "Lots free") == f"20 TEU in bond now; 20 TEU {expect}"


# ---- failure paths ----

def _failed_collateral():
    return CollateralResult("SW", "BL-DEMO-001", (Finding("no other lender holds it as security", False,
                                                          "Demo Bank holds a pledge"),), ("BL-DEMO-001",))


def test_failed_collateral_blocks_everything_that_depends_on_it():
    p = loan_pack(replace(SHEET, collateral=_failed_collateral()))
    st = states(track(p, -8))
    assert st["collateral"] == FAILED
    assert st["agreement"] == BLOCKED and st["bind"] == BLOCKED
    assert st["delivery_order"] == BLOCKED and st["close"] == BLOCKED
    assert st["loss_payee"] == READY           # needs no collateral, but the bind still fails
    with pytest.raises(ValueError):
        track(p, -8, {"collateral"})
    lines = chase(track(p, -8), -8)
    assert any("cannot go ahead" in line for line in lines)


def test_refused_cover_fails_the_bind():
    cover = replace(SHEET.cover, decision=Decision(False, ("vessel limit full",)))
    p = loan_pack(replace(SHEET, cover=cover))
    st = states(track(p, -8, {"collateral", "agreement", "loss_payee"}))
    assert st["bind"] == FAILED and st["delivery_order"] == BLOCKED
    assert "vessel limit full" in p.step("bind").stop


def test_term_sheet_without_collateral_is_missing_documents():
    p = loan_pack(replace(SHEET, collateral=None))
    assert fields(p, "collateral")["Documents checked"].kind == MISSING
    assert fields(p, "loss_payee")["Transport documents"].kind == MISSING
    assert fields(p, "return")["Transport documents"].kind == MISSING
    assert value(p, "bind", "Collateral") == "not passed"
    assert states(track(p, -10))["collateral"] == NEEDS_INPUT


# ---- tracking ----

def test_before_bind_only_the_first_papers_are_ready():
    st = states(track(PACK, -10))
    assert st == {"collateral": READY, "agreement": WAITING, "loss_payee": READY, "bind": WAITING,
                  "delivery_order": WAITING, "release": WAITING, "return": WAITING,
                  "close": WAITING}
    assert chase(track(PACK, -10), -10) == []


def test_bind_day_chases_what_is_due():
    lines = chase(track(PACK, -8, {"collateral"}), -8)
    assert len(lines) == 3 and all("due today" in line for line in lines)
    assert any(line.startswith("Bind request") and "waiting on swap agreement" in line for line in lines)


def test_lateness_counts_days_past_due():
    sts = {st.step.key: st for st in track(PACK, -5)}
    assert sts["agreement"].late_days == 3 and sts["agreement"].late
    assert sts["delivery_order"].late_days == 0


def test_waiting_chain_points_at_the_first_open_root():
    lines = chase(track(PACK, 3), 3)
    release = next(line for line in lines if line.startswith("Customs release"))
    assert "waiting on collateral check record; chase stead.ai" in release
    assert "3 days late" in release


def test_missing_lot_reference_shows_once_the_bind_is_done():
    sts = {st.step.key: st for st in track(NOREF_PACK, -1, PRE_BIND)}
    assert sts["delivery_order"].state == NEEDS_INPUT
    lines = chase(track(NOREF_PACK, -1, PRE_BIND), -1)
    assert any("needs input" in line and "Hub B to supply" in line for line in lines)
    waiting = track(NOREF_PACK, -10)[4]
    assert "also MISSING" in waiting.detail


def test_everything_done_leaves_nothing_to_chase():
    sts = track(FEED_PACK, 11, LOAN_KEYS)
    assert all(st.state == DONE and not st.late for st in sts)
    assert chase(sts, 11) == []
    assert "nothing late or due" in render_text(FEED_PACK, 11, LOAN_KEYS)


def test_feed_pack_flows_to_ready_on_release_day():
    st = states(track(FEED_PACK, 0, PRE_BIND + ("delivery_order",)))
    assert st["release"] == READY and st["return"] == WAITING


@pytest.mark.parametrize("today", [True, 1.5, "0", None])
def test_today_must_be_a_whole_day(today):
    with pytest.raises(ValueError):
        track(PACK, today)
    with pytest.raises(ValueError):
        chase((), today)


def test_done_is_checked():
    with pytest.raises(ValueError, match="unknown"):
        track(PACK, 0, {"sign"})
    with pytest.raises(ValueError, match="before"):
        track(PACK, 0, {"bind"})
    with pytest.raises(ValueError, match="before"):
        track(PACK, 0, {"collateral", "agreement", "bind"})   # loss payee still open


# ---- routes and variants ----

def test_short_warning_gives_a_purchase_pack():
    d = build_demo(warning_days=3)
    p = pack_for(d)
    assert p.route == PURCHASE_ROUTE and p.keys == ("sale", "delivery_order", "release")
    assert p.step("sale").due == -3 and p.step("delivery_order").due == -1
    text = render_text(p).lower()
    assert "purchase sheet" in text and "loss payee" not in text and "bind request" not in text
    assert "seller's customs warehouse keeper" in text


@pytest.mark.parametrize("warning", [3, 4, 5, 6, 7])
def test_purchase_pack_orders_at_the_alert(warning):
    p = pack_for(build_demo(warning_days=warning))
    assert p.step("sale").due == -warning
    assert [s.due for s in p.steps] == sorted(s.due for s in p.steps)


@pytest.mark.parametrize("warning", [8, 9, 10, 12, 20])
def test_enough_warning_keeps_the_loan(warning):
    p = pack_for(build_demo(warning_days=warning))
    assert p.route == LOAN and p.step("bind").due == -8


@pytest.mark.parametrize("kw", [dict(warning_days=2), dict(warning_days=0),
                                dict(collateral=COLLATERAL_CASES["pledged"]),
                                dict(case=replace(CASE, delay_days=4)),
                                dict(case=replace(CASE, delay_days=5))])
def test_nothing_bound_means_no_pack(kw):
    assert pack_for(build_demo(**kw)) is None


@pytest.mark.parametrize("delay", [6, 11, 20, 29])
def test_return_and_storage_follow_the_delay(delay):
    p = pack_for(build_demo(replace(CASE, delay_days=delay)))
    assert p.step("return").due == delay
    assert value(p, "return", "Temporary storage ends").startswith(f"T+{delay + 90} ")
    assert value(p, "bind", "Long-stop date").startswith(f"T+30, {30 - delay} day")


def test_earlier_long_stop_shows_in_the_pack():
    p = pack_for(build_demo(long_stop_day=21))
    assert value(p, "agreement", "Long-stop date") == "T+21 (assumption)"


@pytest.mark.parametrize("warning", [None, 3, 5, 8, 12])
@pytest.mark.parametrize("delay", [7, 11, 25])
def test_counts_always_add_up(warning, delay):
    p = pack_for(build_demo(replace(CASE, delay_days=delay), warning_days=warning))
    if p is None:
        return
    assert p.count(FILLED) + p.count(PERSON) + p.count(MISSING) == p.field_total
    for today in (-12, -8, 0, delay):
        sts = track(p, today)
        assert len(sts) == len(p.steps)
        assert all(st.late_days >= 0 for st in sts)


# ---- rendering and command line ----

def test_html_is_self_contained_and_escaped():
    odd = replace(SHEET, lender="Hub <B> & Co")
    page = render_html(loan_pack(odd), -8, ("collateral",))
    assert "<script" not in page and "http" not in page
    assert "Hub &lt;B&gt; &amp; Co" in page and "Hub <B>" not in page
    assert "Chase on T-8" in page


def test_cli_default_and_variants(capsys, tmp_path):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "DEAL PACK, booking BK-DEMO-001, loan route" in out and "CHASE" not in out
    assert main(["--today", "-8", "--done", "collateral, agreement"]) == 0
    assert "CHASE ON T-8" in capsys.readouterr().out
    page = tmp_path / "x" / "pack.html"
    assert main(["--stock-feed", str(FEED), "--arrival", "2027-03-01", "--html", str(page)]) == 0
    assert page.exists() and "B-2001" in page.read_text(encoding="utf-8")
    assert main(["--warning", "3"]) == 0
    assert "purchase" in capsys.readouterr().out
    assert main(["--collateral", "pledged"]) == 0
    assert "No deal pack" in capsys.readouterr().out


def test_cli_errors(capsys, tmp_path):
    with pytest.raises(SystemExit):
        main(["--done", "collateral"])                     # --done needs --today
    assert main(["--today", "0", "--done", "bind"]) == 2
    assert "marked done before" in capsys.readouterr().err
    assert main(["--today", "0", "--done", "sign"]) == 2
    assert main(["--stock-feed", str(tmp_path / "none.csv")]) == 2
    bad = tmp_path / "bad.csv"
    bad.write_text("lot_id,distributor\nX,Y\n", encoding="utf-8")
    assert main(["--stock-feed", str(bad)]) == 2
    assert main(["--warning", "-1"]) == 2
