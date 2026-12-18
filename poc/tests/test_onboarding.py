"""Onboarding stoppage-risk check (SIMULATED; invented orders, approvals and stock)."""
import csv
import math
from datetime import date

import pytest

from steadpoc import onboarding as ob
from steadpoc import stockdays as sd
from steadpoc.backtest import Month, load_months
from steadpoc.economics import SwapCase
from steadpoc.matching import Lot

ON = date(2027, 2, 19)
HEADER = "po_number,po_line,producer,plant,grade,origin_port,destination_port,teu,eta,vessel,status"
APPROVED = "producer,plant,grade,safety_stock_days\nP,X,G1,5\nP,X,G2,15\nP,X,G3,\n"


def month(m="2025-01", on_time=0.5, late=6.0):
    return Month(m, on_time, late, "https://example.org/x", "2026-12-18")


def orders(*rows, header=HEADER):
    return "\n".join((header,) + rows) + "\n"


def row(po="PO-1", line="10", producer="P", plant="X", grade="G1", origin="A",
        dest="Rotterdam", teu="40", eta="2027-03-01", vessel="V1", status="Open"):
    return ",".join((po, line, producer, plant, grade, origin, dest, teu, eta, vessel, status))


def run(order_text, approved_text=APPROVED, lots=(), months=(month(),), on=ON, **kw):
    lines, notes, warnings = ob.read_orders(order_text, on, kw.pop("horizon_days", None))
    approvals = ob.read_approved(approved_text)
    return ob.check(lines, approvals, list(lots), months, on, notes=notes, warnings=warnings, **kw)


def lot(dist="Hub A", grade="G1", port="Rotterdam", teu=40, later=0, plant="X", producer="P"):
    return Lot(dist, producer, plant, grade, port, teu, later)


# ---------------------------------------------------------------- ties to the rest of the POC

def test_stop_share_matches_stockdays_study_on_the_public_file():
    months = ob.usable_months(load_months())
    s = sd.study(months, (5, 10, 15, 30))
    for stock in (5, 10, 15, 30):
        assert ob.risk_for(stock, months).stop_share == pytest.approx(s.average(stock))


def test_worked_case_stock_gives_about_15_percent_as_stockdays_logged():
    months = ob.usable_months(load_months())
    assert SwapCase().safety_stock_days == ob.DEFAULT_STOCK_DAYS
    assert round(ob.risk_for(5, months).stop_share, 2) == 0.15


def test_risk_range_is_the_month_range():
    months = (month("2025-01", 0.6, 4.0), month("2025-02", 0.4, 8.0))
    r = ob.risk_for(5, months)
    shares = [sd.stop_share(5, m.on_time_share, m.mean_lateness_days) for m in months]
    assert r.lowest == min(shares) and r.highest == max(shares)
    assert r.lowest <= r.stop_share <= r.highest
    days = [s * sd.mean_stop_days(5, m.mean_lateness_days) for s, m in zip(shares, months)]
    assert r.stop_days == pytest.approx(sum(days) / 2)


def test_zero_stock_means_every_late_arrival_stops():
    r = ob.risk_for(0, (month(on_time=0.3),))
    assert r.stop_share == pytest.approx(0.7)


def test_more_stock_never_raises_the_risk():
    months = ob.usable_months(load_months())
    shares = [ob.risk_for(s, months).stop_share for s in range(0, 40)]
    assert all(a >= b for a, b in zip(shares, shares[1:]))


def test_all_on_time_month_gives_no_risk():
    r = ob.risk_for(5, (month(on_time=1.0),))
    assert r.stop_share == 0 and r.stop_days == 0


def test_risk_needs_a_month():
    with pytest.raises(ValueError):
        ob.risk_for(5, ())


def test_usable_months_drops_months_without_a_mean_and_takes_recent():
    ms = [month("2025-01"), Month("2025-02", 0.5, None, "https://x", "d"), month("2025-03")]
    assert [m.month for m in ob.usable_months(ms)] == ["2025-01", "2025-03"]
    assert [m.month for m in ob.usable_months(ms, recent=1)] == ["2025-03"]
    assert len(ob.usable_months(ms, recent=99)) == 2
    with pytest.raises(ValueError):
        ob.usable_months(ms, recent=0)
    with pytest.raises(ob.OnboardingError):
        ob.usable_months([Month("2025-02", 0.5, None, "https://x", "d")])


# ---------------------------------------------------------------- reading orders

def test_reads_a_clean_line():
    lines, notes, warnings = ob.read_orders(orders(row()), ON)
    assert len(lines) == 1 and not notes and not warnings
    ol = lines[0]
    assert ol.identity == ob.Identity("P", "X", "G1")
    assert (ol.teu, ol.eta, ol.vessel, ol.po) == (40, date(2027, 3, 1), "V1", "PO-1/10")


def test_erp_header_synonyms_and_case():
    header = "PO Number,Line,Supplier,Producing Plant,Grade Code,POL,POD,TEU,ETA,Vessel,Status"
    lines, notes, _ = ob.read_orders(orders(row(), header=header), ON)
    assert len(lines) == 1 and not notes


def test_columns_in_any_order_and_spaces_trimmed():
    header = "eta,teu,destination_port,origin_port,grade,plant,producer,po_number"
    text = header + "\n 2027-03-01 , 20 , Rotterdam , A , G1 , X , P , PO-9 \n"
    lines, _, warnings = ob.read_orders(text, ON)
    assert lines[0].teu == 20 and lines[0].identity.grade == "G1"
    assert any("no status column" in w for w in warnings)
    assert any("no vessel column" in w for w in warnings)


def test_missing_required_column_refuses_the_file():
    with pytest.raises(ob.OnboardingError, match="eta"):
        ob.read_orders("po_number,producer,plant,grade,origin_port,destination_port,teu\n", ON)


def test_two_columns_meaning_the_same_refuse_the_file():
    header = HEADER + ",supplier"
    with pytest.raises(ob.OnboardingError, match="producer"):
        ob.read_orders(orders(row() + ",Q", header=header), ON)


def test_empty_file_and_comment_only_file_refused():
    for text in ("", "# only a comment\n\n"):
        with pytest.raises(ob.OnboardingError):
            ob.read_orders(text, ON)


def test_byte_order_mark_is_ignored():
    lines, _, _ = ob.read_orders("\ufeff" + orders(row()), ON)
    assert len(lines) == 1


def test_extra_columns_are_ignored_with_a_warning():
    lines, _, warnings = ob.read_orders(orders(row() + ",x", header=HEADER + ",buyer"), ON)
    assert len(lines) == 1 and any("buyer" in w for w in warnings)


@pytest.mark.parametrize("teu,reason", [("0", "0 TEU"), ("-5", "not a whole number"),
                                        ("2.5", "not a whole number"), ("two", "not a whole number")])
def test_bad_teu_is_left_out(teu, reason):
    lines, notes, _ = ob.read_orders(orders(row(teu=teu)), ON)
    assert not lines and notes[0].state == "left out" and reason in notes[0].reason


@pytest.mark.parametrize("eta", ["01/03/2027", "2027-3-1", "2027-02-30", "soon"])
def test_bad_date_is_left_out(eta):
    lines, notes, _ = ob.read_orders(orders(row(eta=eta)), ON)
    assert not lines and notes[0].state == "left out" and "not a date" in notes[0].reason


def test_empty_required_values_are_named():
    lines, notes, _ = ob.read_orders(orders(row(grade="", dest="")), ON)
    assert not lines and "grade" in notes[0].reason and "destination_port" in notes[0].reason


def test_wrong_number_of_values_left_out():
    lines, notes, _ = ob.read_orders(orders("PO-1,10,P,X"), ON)
    assert not lines and "values" in notes[0].reason


@pytest.mark.parametrize("status", ["Closed", "cancelled", "CANCELED", "Received", "delivered"])
def test_closed_statuses_are_skipped(status):
    lines, notes, _ = ob.read_orders(orders(row(status=status)), ON)
    assert not lines and notes[0].state == "skipped"


@pytest.mark.parametrize("status", ["Open", "confirmed", "Shipped", "In  Transit", ""])
def test_open_statuses_and_blank_are_counted(status):
    lines, _, _ = ob.read_orders(orders(row(status=status)), ON)
    assert len(lines) == 1


def test_unknown_status_is_left_out_for_a_person():
    lines, notes, _ = ob.read_orders(orders(row(status="On hold")), ON)
    assert not lines and notes[0].state == "left out" and "person" in notes[0].reason


def test_arrival_before_the_check_date_is_skipped_on_the_day_is_counted():
    lines, notes, _ = ob.read_orders(orders(row(eta="2027-02-18"), row(po="PO-2", eta="2027-02-19")), ON)
    assert [l.po for l in lines] == ["PO-2/10"]
    assert notes[0].state == "skipped" and "before" in notes[0].reason


def test_horizon():
    text = orders(row(eta="2027-03-21"), row(po="PO-2", eta="2027-03-22"))
    lines, notes, _ = ob.read_orders(text, ON, horizon_days=30)
    assert [l.po for l in lines] == ["PO-1/10"] and "horizon" in notes[0].reason
    lines, _, _ = ob.read_orders(text, ON, horizon_days=0)
    assert not lines
    with pytest.raises(ValueError):
        ob.read_orders(text, ON, horizon_days=-1)


def test_duplicate_order_line_left_out_once():
    lines, notes, _ = ob.read_orders(orders(row(), row(teu="20")), ON)
    assert len(lines) == 1 and lines[0].teu == 40
    assert notes[0].state == "left out" and "line 2" in notes[0].reason


def test_same_po_different_lines_are_both_counted():
    lines, _, _ = ob.read_orders(orders(row(line="10"), row(line="20")), ON)
    assert len(lines) == 2


def test_without_a_line_column_only_full_repeats_are_duplicates():
    header = "po_number,producer,plant,grade,origin_port,destination_port,teu,eta"
    a = "PO-1,P,X,G1,A,Rotterdam,40,2027-03-01"
    b = "PO-1,P,X,G2,A,Rotterdam,20,2027-03-01"
    lines, notes, _ = ob.read_orders("\n".join((header, a, b, a)), ON)
    assert len(lines) == 2 and len(notes) == 1 and notes[0].state == "left out"


def test_every_line_ends_in_exactly_one_state():
    text = orders(row(), row(po="PO-2", status="Closed"), row(po="PO-3", teu="x"),
                  row(po="PO-4", eta="2027-01-01"), row(po="PO-5"))
    lines, notes, _ = ob.read_orders(text, ON)
    numbers = [l.line for l in lines] + [n.line for n in notes]
    assert sorted(numbers) == [2, 3, 4, 5, 6]


def test_quoted_value_over_two_lines_refused():
    with pytest.raises(ob.OnboardingError, match="quoted"):
        ob.read_orders(HEADER + '\nPO-1,10,P,X,"G\n1",A,R,40,2027-03-01,V,Open\n', ON)


# ---------------------------------------------------------------- reading the approved list

def test_reads_stock_and_blank_stock():
    a = {x.identity.grade: x.stock_days for x in ob.read_approved(APPROVED)}
    assert a == {"G1": 5, "G2": 15, "G3": None}


def test_list_without_stock_column_is_fine():
    a = ob.read_approved("producer,plant,grade\nP,X,G1\n")
    assert a[0].stock_days is None


def test_existing_sample_catalogue_reads():
    text = (ob.DATA_DIR / "sample_catalogue.csv").read_text(encoding="utf-8")
    assert len(ob.read_approved(text)) == 3


@pytest.mark.parametrize("stock", ["-1", "2.5", "five"])
def test_bad_stock_refused(stock):
    with pytest.raises(ob.OnboardingError, match="safety stock"):
        ob.read_approved(f"producer,plant,grade,safety_stock_days\nP,X,G1,{stock}\n")


def test_same_grade_twice_with_different_stock_refused_same_stock_fine():
    with pytest.raises(ob.OnboardingError, match="twice"):
        ob.read_approved("producer,plant,grade,safety_stock_days\nP,X,G1,5\nP,X,G1,10\n")
    assert len(ob.read_approved("producer,plant,grade,safety_stock_days\nP,X,G1,5\nP,X,G1,5\n")) == 1


def test_approved_list_errors():
    for text in ("", "producer,plant\nP,X\n", "producer,plant,grade\n",
                 "producer,plant,grade\nP,,G1\n", "producer,plant,grade\nP,X\n"):
        with pytest.raises(ob.OnboardingError):
            ob.read_approved(text)


# ---------------------------------------------------------------- arrivals

def test_lines_on_one_vessel_and_date_are_one_arrival():
    c = run(orders(row(line="10", teu="40"), row(line="20", teu="20")))
    g = c.groups[0]
    assert len(g.arrivals) == 1 and g.teu == 60 and g.largest_arrival_teu == 60
    assert g.arrivals[0].lines == (2, 3)


def test_lines_without_vessel_are_never_merged():
    c = run(orders(row(line="10", vessel=""), row(line="20", vessel="")))
    assert len(c.groups[0].arrivals) == 2


def test_same_vessel_other_date_or_origin_or_grade_not_merged():
    c = run(orders(row(line="10"), row(line="20", eta="2027-03-02"),
                   row(line="30", origin="B"), row(line="40", grade="G2")))
    assert c.arrivals == 4


def test_risk_counts_arrivals_not_lines():
    one = run(orders(row(line="10", teu="20"), row(line="20", teu="20")))
    two = run(orders(row(line="10", teu="20", vessel=""), row(line="20", teu="20", vessel="")))
    assert two.expected_stops == pytest.approx(2 * one.expected_stops)


# ---------------------------------------------------------------- the check

def test_stock_from_the_list_and_assumed_default():
    c = run(orders(row(grade="G2"), row(po="PO-2", grade="G3")), default_stock_days=7)
    by = {g.identity.grade: g for g in c.groups}
    assert by["G2"].stock_days == 15 and not by["G2"].stock_assumed
    assert by["G3"].stock_days == 7 and by["G3"].stock_assumed


def test_bad_default_stock_refused():
    lines, notes, _ = ob.read_orders(orders(row()), ON)
    for bad in (-1, 2.5, True):
        with pytest.raises(ValueError):
            ob.check(lines, ob.read_approved(APPROVED), [], (month(),), ON, default_stock_days=bad)


def test_check_needs_months():
    lines, _, _ = ob.read_orders(orders(row()), ON)
    with pytest.raises(ValueError):
        ob.check(lines, ob.read_approved(APPROVED), [], (), ON)


def test_unapproved_grade_flagged_with_near_miss_never_accepted():
    c = run(orders(row(grade="g 1")), lots=[lot(grade="G1")])
    g = c.groups[0]
    assert not g.approved and g.stock_assumed
    assert g.near_misses == (ob.Identity("P", "X", "G1"),)
    assert g.holders == ()          # the G1 lot is not the order's "g 1"
    assert "QA approves" in g.verdict


def test_unapproved_with_no_near_miss():
    c = run(orders(row(grade="ZZ")))
    assert not c.groups[0].approved and c.groups[0].near_misses == ()


def test_other_producing_plant_is_not_the_same_grade():
    c = run(orders(row()), lots=[lot(plant="Y")])
    assert c.groups[0].holders == ()


def test_holders_only_at_the_destination_port_and_with_stock():
    c = run(orders(row()), lots=[lot(port="Antwerp"), lot(dist="Hub B", teu=0)])
    assert c.groups[0].holders == ()
    assert "no distributor" in c.groups[0].verdict


def test_holders_sorted_largest_first_ties_by_name():
    c = run(orders(row(teu="20")), lots=[lot("Hub C", teu=20), lot("Hub B", teu=20),
                                         lot("Hub A", teu=40)])
    assert [h.distributor for h in c.groups[0].holders] == ["Hub A", "Hub B", "Hub C"]


def test_lots_of_one_distributor_add_up_across_distributors_do_not():
    one = run(orders(row(teu="60")), lots=[lot("Hub A", teu=40), lot("Hub A", teu=20)])
    assert one.groups[0].one_holder_covers
    split = run(orders(row(teu="60")), lots=[lot("Hub A", teu=40), lot("Hub B", teu=20)])
    g = split.groups[0]
    assert not g.one_holder_covers and g.covered() == 0
    assert "no single distributor" in g.verdict


def test_partial_cover_counts_arrivals():
    c = run(orders(row(line="10", teu="60"), row(po="PO-2", teu="40", vessel="V2")),
            lots=[lot(teu=40)])
    g = c.groups[0]
    assert g.covered() == 1 and "1 of 2" in g.verdict


def test_stock_not_yet_free_is_shown_apart():
    c = run(orders(row(teu="40")), lots=[lot(teu=20), lot(teu=20, later=10)])
    g = c.groups[0]
    h = g.holders[0]
    assert (h.teu_free_now, h.teu_free_later, h.teu) == (20, 20, 40)
    assert g.covered(now_only=True) == 0 and g.covered() == 1
    assert "0 of 1" in g.verdict and "not yet free" in g.verdict


def test_full_cover_today():
    c = run(orders(row(teu="40")), lots=[lot(teu=40)])
    assert c.groups[0].verdict == "one distributor holds enough for every arrival today"


def test_groups_ranked_by_expected_stop_days():
    c = run(orders(row(grade="G2"), row(po="PO-2", grade="G1"), row(po="PO-3", grade="G1", vessel="V9")))
    assert [g.identity.grade for g in c.groups] == ["G1", "G2"]
    days = [g.expected_stop_days for g in c.groups]
    assert days == sorted(days, reverse=True)


def test_same_grade_two_lanes_are_two_groups():
    c = run(orders(row(), row(po="PO-2", dest="Antwerp")))
    assert len(c.groups) == 2


def test_totals_add_up():
    c = run(orders(row(), row(po="PO-2", grade="G2"), row(po="PO-3", grade="G3", vessel="")))
    assert c.expected_stops == pytest.approx(sum(g.expected_stops for g in c.groups))
    assert c.arrivals == 3 and c.counted_lines == 3


def test_approved_without_orders_listed():
    c = run(orders(row()))
    assert [i.grade for i in c.unordered_approvals] == ["G2", "G3"]


def test_no_counted_lines_gives_an_empty_check():
    c = run(orders(row(status="Closed")))
    assert c.groups == [] and c.expected_stops == 0
    assert "nothing to rank" in ob.render(c)


# ---------------------------------------------------------------- the sample files and output

def sample():
    return ob.run_files(ob.SAMPLE_ORDERS, ob.SAMPLE_APPROVED, ob.SAMPLE_STOCK, ON)


def test_sample_runs_and_says_simulated_and_illustrative():
    text = ob.render(sample())
    assert "SIMULATED" in text and "ILLUSTRATIVE" in text and "nothing committed" in text
    assert "\u2014" not in text                       # house rule 1: no em dashes


def test_sample_headline_figures():
    c = sample()
    assert c.counted_lines == 10 and c.arrivals == 9
    assert len(c.notes_in("skipped")) == 3 and len(c.notes_in("left out")) == 1
    top = c.groups[0]
    assert str(top.identity) == "SABIC Al Jubail PP 575P" and top.destination_port == "Rotterdam"
    assert [h.distributor for h in top.holders] == ["Hub C"]
    assert top.covered() == 2 and len(top.arrivals) == 3


def test_sample_near_miss_is_flagged():
    c = sample()
    miss = [g for g in c.groups if g.identity.grade == "PP575P"]
    assert miss and not miss[0].approved and miss[0].near_misses


def test_sample_files_are_marked_illustrative():
    for path in (ob.SAMPLE_ORDERS, ob.SAMPLE_APPROVED):
        assert "ILLUSTRATIVE" in path.read_text(encoding="utf-8").splitlines()[0]


def test_csv_output(tmp_path):
    c = sample()
    path = tmp_path / "out.csv"
    ob.write_csv(c, path)
    rows = list(csv.reader(path.open(encoding="utf-8")))
    assert "SIMULATED" in rows[0][0]
    assert tuple(rows[1]) == ob.CSV_COLUMNS
    assert len(rows) == 2 + len(c.groups)
    assert float(rows[2][rows[1].index("stop_share")]) == pytest.approx(c.groups[0].risk.stop_share, abs=1e-6)


def test_main_runs(capsys, tmp_path):
    assert ob.main(["--csv", str(tmp_path / "x.csv"), "--recent", "3"]) == 0
    out = capsys.readouterr().out
    assert "3 month(s)" in out and (tmp_path / "x.csv").exists()


def test_main_reports_a_bad_file(capsys, tmp_path):
    bad = tmp_path / "o.csv"
    bad.write_text("nothing,useful\n", encoding="utf-8")
    assert ob.main(["--orders", str(bad)]) == 2
    assert "cannot run the check" in capsys.readouterr().err


def test_main_refuses_a_bad_stock_feed(capsys, tmp_path):
    bad = tmp_path / "f.csv"
    bad.write_text("lot_id\nx\n", encoding="utf-8")
    assert ob.main(["--stock-feed", str(bad)]) == 2


def test_main_bad_date_is_an_argument_error():
    with pytest.raises(SystemExit):
        ob.main(["--on", "19/02/2027"])


def test_output_formatting_helpers():
    assert ob._pct(0) == "0%" and ob._pct(0.0005) == "<0.1%" and ob._pct(0.025) == "2.5%"
    assert ob._pct(0.15) == "15%"
    assert ob._one_in(0) == "never, on this model" and ob._one_in(0.9) == "nearly every arrival"
    assert ob._one_in(0.1) == "about 1 in 10"
    assert not math.isnan(ob.risk_for(30, (month(),)).stop_share)
