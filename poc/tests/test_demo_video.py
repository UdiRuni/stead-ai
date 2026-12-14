"""Video mode of the demo: every frame fits a large terminal font, is labelled, and says
nothing the full demo does not say."""
import io
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from steadpoc import demo_video as v
from steadpoc.demo import (BANNER, COLLATERAL_CASES, NO_CAPACITY, build_demo, demo_stock, main,
                           term_sheet_rows)
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot
from steadpoc.purchase import PurchaseCase
from steadpoc.stockfeed import load_feed

CASE = SwapCase()
DEMO = build_demo()
SCREENS = v.video_screens(DEMO)
FEED = Path(__file__).resolve().parents[1] / "data" / "sample_stock_feed.csv"


def text(screen):
    return "\n".join(screen)


def fits(screens):
    assert screens, "at least one screen"
    for s in screens:
        assert len(s) <= v.SCREEN_LINES, (len(s), text(s))
        assert all(len(line) <= v.WIDTH for line in s), max(s, key=len)
    return True


# every demo input the command line can reach, plus a few the code allows
CASES = {
    "worked case": dict(),
    "no alert": dict(case=replace(CASE, delay_days=4)),
    "zero stock, one day late": dict(case=replace(CASE, safety_stock_days=0, delay_days=1)),
    "long delay": dict(case=replace(CASE, delay_days=30), long_stop_day=31),
    "calendar dates": dict(arrival=date(2027, 3, 1)),
    "warning 8": dict(warning_days=8),
    "warning 7, purchase": dict(warning_days=7),
    "warning 3, purchase": dict(warning_days=3),
    "warning 3, no cash": dict(warning_days=3, purchase=PurchaseCase(has_cash=False)),
    "warning 3, no cash, no room": dict(warning_days=3, purchase=PurchaseCase(has_cash=False, has_room=False)),
    "warning 1": dict(warning_days=1),
    "warning 0": dict(warning_days=0),
    "vessel limit full": dict(other_on_vessel_usd=2_500_000),
    "long stop on the return day": dict(long_stop_day=11),
    "no stock at all": dict(stock=[]),
    "not worth it": dict(case=replace(CASE, downtime_cost_per_day_usd=1)),
    **{f"collateral {k}": dict(collateral=c) for k, c in COLLATERAL_CASES.items()},
}


@pytest.mark.parametrize("name", list(CASES))
def test_every_case_fits_and_is_labelled(name):
    d = build_demo(**CASES[name])
    screens = v.video_screens(d)
    assert fits(screens)
    n = len(screens)
    for k, s in enumerate(screens, 1):
        assert s[0] == f"stead.ai demo, booking BK-DEMO-001, screen {k} of {n}"
        assert s[1] == BANNER                        # any paused frame says it is illustrative
    last = text(screens[-1])
    assert " ".join(NO_CAPACITY.split()) in " ".join(last.split())
    assert all("No Lloyd's capacity" not in " ".join(text(s).split()) for s in screens[:-1])
    if d.term_sheet is None and d.purchase_sheet is None:
        assert "RESULT: " in last and " ".join(d.outcome.split()) in " ".join(last.split())
    assert not any("more lines" in line or "not shown" in line for s in screens for line in s)


def test_worked_case_is_four_screens_in_the_order_of_the_script():
    assert len(SCREENS) == 4
    titles = [s[3] for s in SCREENS]
    assert titles[0] == "1. EARLY WARNING"
    assert titles[1].startswith("2. MATCH")
    assert titles[2].startswith("3. COLLATERAL CHECK")
    assert titles[3].startswith("4. TERM SHEET, short")


def test_screen_one_shows_two_quiet_updates_then_the_alert():
    s = text(SCREENS[0])
    assert s.count("-> no alert: 5 days of stock cover it") == 2
    assert "T-12: ETA now 11 days late (boxes rolled to a later ship)" in s
    assert "-> ALERT: line would stop 6 days" in s
    assert "40 TEU of SABIC PP 575P arriving at Rotterdam" in s


def test_screen_two_lists_every_lot_with_one_chosen():
    s = SCREENS[1]
    rows = [line for line in s if line.startswith("  Hub ")]
    assert len(rows) == len(demo_stock())
    chosen = [line for line in rows if ">> CHOSEN" in line]
    assert len(chosen) == 1 and chosen[0].startswith("  Hub B PP 575P Geleen    Rotterdam 40, now")
    body = text(s)
    for reason in ("different grade code", "wrong port", "different producing plant",
                   "available too late", "too small alone"):
        assert reason in body
    assert "SABIC" in s[5] or "SABIC" in s[6]            # producer named once, in "Needed"


def test_producer_column_appears_when_a_lot_has_another_producer():
    stock = demo_stock() + [Lot("Hub E", "Borealis", "Geleen", "PP 575P", "Rotterdam", 40)]
    s = text(v.video_screens(build_demo(stock=stock))[1])
    assert "Producer" in s and "Borealis" in s and "different producer" in s


def test_screen_three_has_the_four_pass_lines():
    s = SCREENS[2]
    assert [line.strip() for line in s if line.strip().startswith("[")] == [
        "[pass] document matches the order", "[pass] plant holds the documents",
        "[pass] no other lender holds it as security", "[pass] lot backs one swap only"]
    assert "MOCK DOCUMENTS" in text(s) and "LOAN MAY BIND" in text(s)


def test_short_term_sheet_agrees_with_the_full_one():
    full = {label: value for _, rows in term_sheet_rows(DEMO.term_sheet) for label, value in rows}
    s = text(SCREENS[3])
    flat = " ".join(s.split())
    assert f"Total {full['Total']}" in flat
    assert "Split lender $28,000, long stop $16,000 (placeholder), fee $24,000" in flat
    assert CASE.lender_yield_usd + CASE.premium_usd + CASE.fee_usd == CASE.swap_cost_usd == 68_000
    assert f"No action {full['No action']}" in flat
    assert "Swap Line stops 0 days: $68,000" in flat
    assert f"Lender {full['Lender']}" in flat and f"Long-stop cover {full['Long-stop cover']}" in flat
    assert "long stop at T+30 pays an agreed value (new, proposed)" in flat
    for row in ("Boxes lost", "General Average", "Boxes far later", "Not covered"):
        assert row in s
    # one premium figure only on the video frame: the placeholder, labelled
    assert "$2,544" not in s and "$17,230" not in s and "$5,150" not in s


def test_calendar_dates_reach_the_screens():
    screens = v.video_screens(build_demo(arrival=date(2027, 3, 1)))
    assert "T-12 (17 Feb 2027): ETA now 11 days late" in text(screens[0])
    assert "long stop at T+30 (31 Mar 2027)" in " ".join(text(screens[3]).split())


def test_failed_check_keeps_every_reason_and_ends_on_its_own_outcome_screen():
    d = build_demo(collateral=COLLATERAL_CASES["split-pledged"])
    screens = v.video_screens(d)
    assert len(screens) == 4 and screens[3][3] == "4. OUTCOME"
    check = text(screens[2])
    assert "[FAIL] no other lender holds it as security" in check
    assert "Demo Bank holds a bank pledge over BL-DEMO-001B" in check
    assert "LOAN DOES NOT BIND" in " ".join(check.split())


def test_no_alert_is_one_screen():
    screens = v.video_screens(build_demo(case=replace(CASE, delay_days=4)))
    assert len(screens) == 1 and "RESULT: No alert" in text(screens[0])


def test_short_warning_ends_on_a_short_purchase_sheet_without_a_misleading_below():
    screens = v.video_screens(build_demo(warning_days=3))
    assert len(screens) == 3
    last = text(screens[-1])
    assert "PURCHASE SHEET (too little warning for the loan), short" in last
    assert "Line stops 0 days: $31,890" in last and "$1,200,000 of cash tied" in " ".join(last.split())
    assert "below" not in last and "RESULT" not in last


def test_many_lots_keep_the_chosen_one_and_count_the_rest():
    junk = [Lot(f"Hub {i}", "SABIC", "Geleen", "PP 571P", "Rotterdam", 40) for i in range(30)]
    d = build_demo(stock=junk + demo_stock())
    screens = v.video_screens(d)
    assert fits(screens)
    match = text(screens[1])
    assert ">> CHOSEN" in match and "Hub B" in match
    hidden = int(match.split("... ")[1].split(" more lots")[0])
    shown = sum(1 for line in screens[1] if line.startswith("  Hub "))
    assert shown + hidden == len(d.verdicts)
    assert "(full list: python3 -m steadpoc.demo)" in match


def test_very_long_names_fall_back_to_two_lines_per_lot():
    long = "Distributor with a very long registered trading name BV"
    stock = [replace(lot, distributor=long) if lot.distributor == "Hub B" else lot for lot in demo_stock()]
    d = build_demo(stock=stock)
    screens = v.video_screens(d)
    assert fits(screens)
    assert ">> CHOSEN" in text(screens[1]) and long[:30] in text(screens[1])


def test_feed_stock_fits():
    stock = load_feed(FEED, date(2027, 2, 19)).lots
    assert fits(v.video_screens(build_demo(stock=stock, arrival=date(2027, 3, 1))))


def test_overflowing_text_is_cut_with_a_pointer_not_silently():
    out = v._fit([str(i) for i in range(10)], 4)
    assert out[:3] == ["0", "1", "2"] and "7 more lines in the full demo" in out[3] and len(out) == 4
    with pytest.raises(ValueError):
        v._fit(["x"], 0)


def test_row_wraps_under_its_value_and_handles_a_long_label():
    lines = v._row("Label", "word " * 40)
    assert lines[0].startswith("  Label            word") and all(len(x) <= v.WIDTH for x in lines)
    assert all(x.startswith(" " * 19) for x in lines[1:])
    long = v._row("A label longer than the column", "value")
    assert long == ["  A label longer than the column", " " * 19 + "value"]


# ---- playing the screens ----

def test_play_without_pause_prints_all_with_a_rule_between():
    out = io.StringIO()
    assert v.play(SCREENS, out, pause=False) == 4
    assert out.getvalue().count("=" * 78) == 3 and v.CLEAR not in out.getvalue()


def test_play_with_pause_asks_between_screens_only():
    prompts = []
    out = io.StringIO()
    assert v.play(SCREENS, out, pause=True, ask=lambda p: prompts.append(p) or "") == 4
    assert prompts == ["[Enter: screen 2 of 4]", "[Enter: screen 3 of 4]", "[Enter: screen 4 of 4]"]
    assert "=" * 78 not in out.getvalue()


@pytest.mark.parametrize("stop", [EOFError, KeyboardInterrupt])
def test_play_stops_quietly_at_end_of_input_or_ctrl_c(stop):
    def ask(prompt):
        raise stop
    out = io.StringIO()
    assert v.play(SCREENS, out, pause=True, ask=ask) == 1


def test_play_clears_the_terminal_when_asked():
    out = io.StringIO()
    v.play(SCREENS, out, pause=True, ask=lambda p: "", clear=True)
    assert out.getvalue().count(v.CLEAR) == 4


# ---- the command line ----

def test_main_video_without_a_terminal_prints_every_screen(capsys):
    assert main(["--video"]) == 0          # pytest's stdin is not a terminal: no pause
    out = capsys.readouterr().out
    assert out.count("stead.ai demo, booking BK-DEMO-001, screen") == 4
    assert all(len(line) <= v.WIDTH for line in out.splitlines())


def test_main_video_with_a_feed_wraps_the_feed_note(capsys):
    assert main(["--video", "--no-pause", "--stock-feed", str(FEED), "--arrival", "2027-03-01"]) == 0
    out = capsys.readouterr().out
    assert "Stock read from" in out and all(len(line) <= v.WIDTH for line in out.splitlines())


def test_main_video_still_writes_the_full_html(tmp_path, capsys):
    page = tmp_path / "demo.html"
    assert main(["--video", "--no-pause", "--html", str(page)]) == 0
    assert "Method estimate" in page.read_text(encoding="utf-8")


@pytest.mark.parametrize("argv", [["--no-pause"], ["--video", "--hold"]])
def test_main_refuses_flags_that_do_not_go_together(argv, capsys):
    with pytest.raises(SystemExit) as e:
        main(argv)
    assert e.value.code == 2


def test_main_video_reports_bad_input_as_an_error(capsys):
    assert main(["--video", "--delay", "-1"]) == 2
    assert "error:" in capsys.readouterr().err
