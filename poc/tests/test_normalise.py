"""Feed normaliser: messy stock lists in, strict feed out, and matching never loosened."""
import random
from datetime import date
from pathlib import Path

import pytest

from steadpoc.demo import main as demo_main
from steadpoc.matching import Need, find_match
from steadpoc.normalise import (KG_PER_BAG, TONNES_PER_TEU, Alias, AmbiguousDate, Catalogue,
                                check_aliases, date_order_evidence, load_aliases,
                                load_catalogue, main, normalise, parse_date, parse_number,
                                render, sniff_delimiter, suggestions)
from steadpoc.stockfeed import parse_feed

DATA = Path(__file__).resolve().parents[1] / "data"
MESSY = DATA / "sample_messy_feed.csv"
CATALOGUE = DATA / "sample_catalogue.csv"
ALIASES = DATA / "sample_aliases.csv"
SNAP = date(2027, 2, 19)

CAT = Catalogue(frozenset({("SABIC", "Geleen", "PP 575P"), ("SABIC", "Geleen", "PP 571P"),
                           ("SABIC", "Al Jubail", "PP 575P")}),
                frozenset({"Rotterdam", "Antwerp"}))
HEADER = "lot,producer,plant,grade,port,teu"


def lst(*rows, header=HEADER):
    return "\n".join([header, *rows]) + "\n"


def run(text, **kw):
    kw.setdefault("distributor", "Hub X")
    kw.setdefault("snapshot_date", SNAP)
    return normalise(text, CAT, kw.pop("aliases", None), **kw)


def held(nf):
    return {(r.line, r.field) for r in nf.review}


def sample():
    return normalise(MESSY.read_text(encoding="utf-8"), load_catalogue(
        CATALOGUE.read_text(encoding="utf-8"), ["Rotterdam", "Antwerp"]),
        load_aliases(ALIASES.read_text(encoding="utf-8")), distributor="Hub E")


# ---------------------------------------------------------------- the sample

def test_sample_files_are_labelled_illustrative():
    for path in (MESSY, CATALOGUE, ALIASES):
        assert "ILLUSTRATIVE" in path.read_text(encoding="utf-8").splitlines()[0], path


def test_sample_reads_three_lots_and_holds_three_rows():
    nf = sample()
    assert nf.ok
    assert [r["lot_id"] for r in nf.rows] == ["E-501", "E-502", "E-506"]
    assert [r["teu"] for r in nf.rows] == [40, 20, 20] and nf.teu == 80
    assert [r["port"] for r in nf.rows] == ["Rotterdam", "Rotterdam", "Antwerp"]
    assert nf.rows[1]["producer"] == "SABIC"            # by the Hub E alias
    assert nf.rows[1]["available_on"] == "2027-02-24"   # 24.02.2027, day first
    assert {(r.raw, r.field) for r in nf.review} == {
        ("PP575P", "grade"), ("PP 757P", "grade"), ("TBA", "available_on")}
    reasons = " | ".join(e.reason for e in nf.excluded)
    for word in ("reserved", "less than one TEU", "quality hold", "in transit", "total line"):
        assert word in reasons
    assert nf.teu_rounded_away == pytest.approx(500 / 24 - 20)


def test_sample_output_passes_the_strict_parser_and_matches():
    nf = sample()
    report = nf.feed_report()
    assert report.ok and report.warnings == []
    assert report.snapshot_date == SNAP
    assert [(l.lot_id, l.teu, l.days_until_available) for l in report.lots] == [
        ("E-501", 40, 0), ("E-502", 20, 5), ("E-506", 20, 0)]
    m = find_match(Need("SABIC", "Geleen", "PP 575P", "Rotterdam", 40, 10), report.lots)
    assert m.distributor == "Hub E" and [l.lot_id for l in m.lots] == ["E-501"]


def test_sample_typo_lot_is_never_matched_until_a_person_approves_it():
    nf = sample()
    assert "E-503" not in [r["lot_id"] for r in nf.rows]
    approved = load_aliases(ALIASES.read_text(encoding="utf-8")) + [
        Alias("grade", "PP575P", "PP 575P", "A. Reviewer", SNAP, "Hub E")]
    nf2 = normalise(MESSY.read_text(encoding="utf-8"), load_catalogue(
        CATALOGUE.read_text(encoding="utf-8"), ["Rotterdam", "Antwerp"]), approved,
        distributor="Hub E")
    assert "E-503" in [r["lot_id"] for r in nf2.rows] and nf2.teu == 120


def test_strict_feed_works_in_the_demo(tmp_path, capsys):
    out = tmp_path / "clean.csv"
    out.write_text(sample().to_stockfeed_csv(), encoding="utf-8")
    assert demo_main(["--stock-feed", str(out)]) == 0
    assert "Hub E" in capsys.readouterr().out


def test_render_shows_every_section():
    text = render(sample(), "x.csv")
    for word in ("READ", "ILLUSTRATIVE", "ready", "HOLD", "out", "note", "rounded down"):
        assert word in text


# ---------------------------------------------------------------- exactness

@pytest.mark.parametrize("raw", ["pp 575p", "PP575P", "PP 575 P", "PP-575P", " PP  575P",
                                 "PP_575P", "Pp 575P"])
def test_formatting_variants_are_held_never_accepted(raw):
    nf = run(lst(f"L1,SABIC,Geleen,{raw},Rotterdam,40"))
    assert nf.rows == []
    (item,) = nf.review
    assert item.field == "grade" and item.suggestions == ("PP 575P",)
    assert "case, spacing or punctuation" in item.reason


def test_trimmed_exact_value_is_accepted():
    nf = run(lst("L1,  SABIC ,Geleen,PP 575P ,Rotterdam,40"))
    assert [(r["producer"], r["grade"]) for r in nf.rows] == [("SABIC", "PP 575P")]


def test_close_spelling_is_held_with_candidates():
    nf = run(lst("L1,SABIC,Geleen,PP 576P,Rotterdam,40"))
    (item,) = nf.review
    assert "typo" in item.reason and "PP 575P" in item.suggestions and nf.rows == []


def test_unrelated_clean_value_passes_through_and_cannot_match():
    nf = run(lst("L1,Borealis,Schwechat,HD 120MO,Rotterdam,40"))
    assert [r["grade"] for r in nf.rows] == ["HD 120MO"] and nf.review == []
    assert any("not in the catalogue" in n.message for n in nf.notes)
    lots = nf.feed_report().lots
    assert find_match(Need("SABIC", "Geleen", "PP 575P", "Rotterdam", 40, 10), lots) is None


def test_case_variant_of_port_is_held():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,ROTTERDAM,40"))
    assert held(nf) == {(2, "port")}


def test_alias_is_applied_and_noted():
    a = [Alias("port", "NLRTM", "Rotterdam", "R. Person", SNAP)]
    nf = run(lst("L1,SABIC,Geleen,PP 575P,NLRTM,40"), aliases=a)
    assert nf.rows[0]["port"] == "Rotterdam"
    assert any("approved by R. Person" in n.message for n in nf.notes)


def test_alias_matches_only_its_exact_spelling():
    a = [Alias("port", "NLRTM", "Rotterdam", "R. Person", SNAP)]
    nf = run(lst("L1,SABIC,Geleen,PP 575P,nlrtm,40"), aliases=a)
    assert nf.rows == [] or nf.rows[0]["port"] == "nlrtm"
    assert all(r["port"] != "Rotterdam" for r in nf.rows)


def test_alias_limited_to_one_distributor():
    a = [Alias("grade", "575", "PP 575P", "R. Person", SNAP, "Hub E")]
    text = lst("L1,SABIC,Geleen,575,Rotterdam,40")
    assert run(text, aliases=a, distributor="Hub E").rows[0]["grade"] == "PP 575P"
    other = run(text, aliases=a, distributor="Hub F")
    assert all(r["grade"] != "PP 575P" for r in other.rows)


def test_distributor_specific_alias_beats_a_general_one():
    a = [Alias("grade", "575", "PP 571P", "R. Person", SNAP),
         Alias("grade", "575", "PP 575P", "R. Person", SNAP, "Hub E")]
    assert run(lst("L1,SABIC,Geleen,575,Rotterdam,40"), aliases=a,
               distributor="Hub E").rows[0]["grade"] == "PP 575P"
    assert run(lst("L1,SABIC,Geleen,575,Rotterdam,40"), aliases=a,
               distributor="Hub F").rows[0]["grade"] == "PP 571P"


@pytest.mark.parametrize("aliases, words", [
    ([Alias("grade", "575", "PP 999P", "R", SNAP)], "not an approved grade"),
    ([Alias("grade", "575", "PP 575P", "R", SNAP), Alias("grade", "575", "PP 571P", "R", SNAP)],
     "points to both"),
    ([Alias("grade", "PP 575P", "PP 575P", "R", SNAP)], "points to itself"),
    ([Alias("grade", "PP 571P", "PP 575P", "R", SNAP)], "rename an approved code"),
])
def test_unsafe_aliases_stop_the_whole_list(aliases, words):
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40"), aliases=aliases)
    assert not nf.ok and words in " ".join(str(e) for e in nf.errors) and nf.rows == []
    assert check_aliases(aliases, CAT)


def test_same_raw_for_different_distributors_is_not_a_conflict():
    a = [Alias("grade", "575", "PP 575P", "R", SNAP, "Hub E"),
         Alias("grade", "575", "PP 571P", "R", SNAP, "Hub F")]
    assert check_aliases(a, CAT) == []


@pytest.mark.parametrize("kwargs", [dict(field="lot_id"), dict(raw=" "), dict(canonical=""),
                                    dict(approved_by="")])
def test_alias_fields_are_checked(kwargs):
    base = dict(field="grade", raw="x", canonical="PP 575P", approved_by="R", approved_on=SNAP)
    with pytest.raises(ValueError):
        Alias(**{**base, **kwargs})


def test_fuzzed_values_never_become_approved_codes_without_an_alias():
    """Whatever the spelling, an emitted identity is the raw text or an alias's code."""
    rng = random.Random(20261211)
    codes = ["PP 575P", "PP 571P", "SABIC", "Geleen", "Al Jubail", "Rotterdam"]

    def mutate(s):
        ops = [lambda t: t.lower(), lambda t: t.upper(), lambda t: t.replace(" ", ""),
               lambda t: t + rng.choice(["", " ", ".", "-"]),
               lambda t: t[:-1] + rng.choice("0123456789PX"),
               lambda t: t.replace(" ", "  "), lambda t: t]
        for _ in range(rng.randint(1, 3)):
            s = rng.choice(ops)(s)
        return s.replace(",", ";")

    for _ in range(300):
        p, pl, g, port = (mutate(c) for c in ("SABIC", "Geleen", rng.choice(codes[:2]), "Rotterdam"))
        nf = run(lst(f"L1,{p},{pl},{g},{port},40"))
        for r in nf.rows:
            for field_name, raw in (("producer", p), ("plant", pl), ("grade", g), ("port", port)):
                assert r[field_name] == raw.strip(), (field_name, raw, r)


def test_suggestions_ignore_empty_and_unrelated():
    assert suggestions("", frozenset({"PP 575P"})) == ("", ())
    assert suggestions("Totally different", frozenset({"PP 575P"})) == ("", ())
    assert suggestions("x", frozenset()) == ("", ())


# ---------------------------------------------------------------- quantity and units

@pytest.mark.parametrize("header, value, teu", [
    ("lot,producer,plant,grade,port,teu", "40", 40),
    ("lot,producer,plant,grade,port,Qty (MT)", "960", 40),
    ("lot,producer,plant,grade,port,Quantity tonnes", "959.9", 39),   # rounds down
    ("lot,producer,plant,grade,port,Net weight kg", "960000", 40),
    ("lot,producer,plant,grade,port,Bags", "38400", 40),              # 25 kg bags
    ("lot,producer,plant,grade,port,No. of bags", "1000", 1),         # 25 t = 1.04 TEU
    ("lot,producer,plant,grade,port,Weight lbs", "2204623", 41),      # 1,000,000 kg / 24 t
    ("lot,producer,plant,grade,port,qty", "960 MT", 40),              # unit in the cell
    ("lot,producer,plant,grade,port,qty", "48 TEU", 48),
])
def test_quantities_convert_to_whole_teu(header, value, teu):
    nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,{value}", header=header))
    assert nf.review == [] and [r["teu"] for r in nf.rows] == [teu]


def test_rounding_is_always_down():
    rng = random.Random(7)
    for _ in range(200):
        tonnes = round(rng.uniform(24, 2400), 3)
        nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,{tonnes}",
                     header="lot,producer,plant,grade,port,Qty t"))
        (r,) = nf.rows
        assert r["teu"] * TONNES_PER_TEU <= tonnes + 1e-6 < (r["teu"] + 1) * TONNES_PER_TEU + 1e-6


def test_tonnes_per_teu_and_bag_size_are_parameters():
    h = "lot,producer,plant,grade,port,Bags"
    assert run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,800", header=h),
               tonnes_per_teu=20).rows[0]["teu"] == 1
    assert run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,800", header=h), kg_per_bag=600,
               tonnes_per_teu=20).rows[0]["teu"] == 24
    assert KG_PER_BAG == 25 and TONNES_PER_TEU == 24
    assert any("25 kg each" in n.message for n in
               run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,1000", header=h)).notes)


def test_unit_column_and_default_unit():
    h = "lot,producer,plant,grade,port,qty,uom"
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,960,MT", "L2,SABIC,Geleen,PP 575P,Rotterdam,2,TEU",
                 header=h))
    assert [r["teu"] for r in nf.rows] == [40, 2]
    h2 = "lot,producer,plant,grade,port,qty"
    assert held(run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,960", header=h2))) == {(2, "unit")}
    assert run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,960", header=h2),
               default_unit="t").rows[0]["teu"] == 40


@pytest.mark.parametrize("header, value, words", [
    ("lot,producer,plant,grade,port,Qty tons", "960", "metric or short"),
    ("lot,producer,plant,grade,port,Containers", "2", "20 or 40 foot"),
    ("lot,producer,plant,grade,port,qty", "2 FCL", "20 or 40 foot"),
    ("lot,producer,plant,grade,port,qty", "2 pallets", "not known"),
    ("lot,producer,plant,grade,port,Qty (MT),uom", "960,kg", "disagree"),
    ("lot,producer,plant,grade,port,Qty (MT)", "960 kg", "disagree"),
])
def test_units_we_cannot_convert_are_held(header, value, words):
    nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,{value}", header=header))
    assert nf.rows == [] and words in nf.review[0].reason


def test_agreeing_units_in_two_places_are_fine():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,960 t", header="lot,producer,plant,grade,port,Qty (MT)"))
    assert nf.rows[0]["teu"] == 40


@pytest.mark.parametrize("value, field_name, words", [
    ("2.5", "quantity", "part of a TEU"), ("-1", "quantity", "negative"),
    ("abc", "quantity", "not a number"), ("", "quantity", "empty"),
    ("1e3", "quantity", "not a number"),
])
def test_bad_quantities_are_held(value, field_name, words):
    nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,{value}"))
    assert nf.rows == [] and nf.review[0].field == field_name and words in nf.review[0].reason


def test_zero_and_sub_teu_lots_are_left_out_not_held():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,0 TEU", "L2,SABIC,Geleen,PP 575P,Rotterdam,23 t",
                 header="lot,producer,plant,grade,port,qty"))
    assert nf.rows == [] and nf.review == []
    assert [e.lot_id for e in nf.excluded] == ["L1", "L2"]
    assert "less than one TEU" in nf.excluded[1].reason


@pytest.mark.parametrize("text, decimal, declared, value", [
    ("960", ".", True, 960), ("960.5", ".", True, 960.5), ("1,200", ".", True, 1200),
    ("1,200,000.5", ".", False, 1200000.5), ("1 200", ".", False, 1200),
    ("960,5", ",", False, 960.5), ("1.200,5", ",", False, 1200.5),
    ("1.200", ",", True, 1200), ("1.200.000", ",", False, 1200000), ("-5", ".", True, -5),
    (".5", ".", True, 0.5), ("1 200", ".", False, 1200),
])
def test_parse_number(text, decimal, declared, value):
    assert parse_number(text, decimal, declared) == pytest.approx(value)


@pytest.mark.parametrize("text, decimal, declared", [
    ("1,200", ".", False), ("1.200", ",", False), ("", ".", True), ("abc", ".", True),
    ("1e3", ".", True), ("nan", ".", True), ("inf", ".", True), ("1,2,3", ".", True),
    ("12,34", ".", True), ("1.2.3", ",", True), ("960.5", ",", True),
])
def test_parse_number_refuses(text, decimal, declared):
    with pytest.raises(ValueError):
        parse_number(text, decimal, declared)


def test_parse_number_needs_a_decimal_mark():
    with pytest.raises(ValueError):
        parse_number("1", "x")


def test_ambiguous_thousands_held_unless_decimal_declared():
    text = lst('L1,SABIC,Geleen,PP 575P,Rotterdam,"1,200"', header="lot,producer,plant,grade,port,Qty t")
    assert held(run(text)) == {(2, "quantity")}
    assert run(text, decimal=".").rows[0]["teu"] == 50


# ---------------------------------------------------------------- dates

@pytest.mark.parametrize("text, order, expected", [
    ("2027-02-19", None, date(2027, 2, 19)), ("2027/02/19", None, date(2027, 2, 19)),
    ("19.02.2027", None, date(2027, 2, 19)), ("02/19/2027", None, date(2027, 2, 19)),
    ("03/04/2027", "DMY", date(2027, 4, 3)), ("03/04/2027", "MDY", date(2027, 3, 4)),
    ("04.04.2027", None, date(2027, 4, 4)), ("19-Feb-2027", None, date(2027, 2, 19)),
    ("19 February 2027", None, date(2027, 2, 19)), ("Feb 19, 2027", None, date(2027, 2, 19)),
    ("Sept 3rd 2027", None, date(2027, 9, 3)), ("2027-02-19 00:00:00", None, date(2027, 2, 19)),
    ("19.02.2027 14:30", None, date(2027, 2, 19)),
])
def test_parse_date(text, order, expected):
    assert parse_date(text, order) == expected


@pytest.mark.parametrize("text", ["03/04/2027", "1.2.2027"])
def test_parse_date_ambiguous(text):
    with pytest.raises(AmbiguousDate):
        parse_date(text, None)


@pytest.mark.parametrize("text", ["19.02.27", "31.02.2027", "2027-13-01", "next week", "46437",
                                  "", "32 Feb 2027", "Foo 19 2027"])
def test_parse_date_refuses(text):
    with pytest.raises(ValueError):
        parse_date(text, "DMY")


@pytest.mark.parametrize("text, evidence", [("19.02.2027", "DMY"), ("02/19/2027", "MDY"),
                                            ("03/04/2027", None), ("2027-02-19", None),
                                            ("19.02.2027 10:00", "DMY"), ("13/13/2027", None)])
def test_date_order_evidence(text, evidence):
    assert date_order_evidence(text) == evidence


H_AV = "lot,producer,plant,grade,port,teu,available from"


def test_date_order_taken_from_one_unambiguous_date():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,03/04/2027",
                 "L2,SABIC,Geleen,PP 575P,Rotterdam,40,25/03/2027", header=H_AV))
    assert [r["available_on"] for r in nf.rows] == ["2027-04-03", "2027-03-25"]
    assert any("day/month/year" in n.message for n in nf.notes)


def test_ambiguous_date_held_without_evidence_and_resolved_by_parameter():
    text = lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,03/04/2027", header=H_AV)
    assert held(run(text)) == {(2, "available_on")}
    assert run(text, date_order="MDY").rows[0]["available_on"] == "2027-03-04"


def test_mixed_date_orders_stop_the_list():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,25/03/2027",
                 "L2,SABIC,Geleen,PP 575P,Rotterdam,40,03/25/2027", header=H_AV))
    assert not nf.ok and "both day-first" in str(nf.errors[0])


@pytest.mark.parametrize("value, outcome", [
    ("", "now"), ("ASAP", "now"), ("immediate", "now"), ("TBA", "held"), ("-", "held"),
    ("n/a", "held"), ("no", "out"), ("19.02.27", "held"), ("soon", "held"),
])
def test_available_words(value, outcome):
    nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,40,{value}", header=H_AV))
    got = "now" if nf.rows and nf.rows[0]["available_on"] == "" else \
          "held" if nf.review else "out" if nf.excluded else "?"
    assert got == outcome


def test_past_release_date_is_free_now_in_the_strict_feed():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-01", header=H_AV))
    assert nf.feed_report().lots[0].days_until_available == 0


# ---------------------------------------------------------------- snapshot

def test_snapshot_from_column():
    h = "lot,producer,plant,grade,port,teu,as of"
    nf = normalise(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-19", header=h),
                   CAT, distributor="Hub X")
    assert nf.rows[0]["snapshot_date"] == "2027-02-19"


def test_several_snapshots_stop_the_list():
    h = "lot,producer,plant,grade,port,teu,as of"
    nf = normalise(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-19",
                       "L2,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-20", header=h),
                   CAT, distributor="Hub X")
    assert not nf.ok and "several snapshot dates" in str(nf.errors[0])


def test_snapshot_cell_that_disagrees_with_the_parameter_is_held():
    h = "lot,producer,plant,grade,port,teu,as of"
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-18", "L2,SABIC,Geleen,PP 575P,Rotterdam,40,",
                 header=h))
    assert held(nf) == {(2, "snapshot_date")} and [r["lot_id"] for r in nf.rows] == ["L2"]


def test_no_snapshot_anywhere_is_an_error():
    nf = normalise(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40"), CAT, distributor="Hub X")
    assert not nf.ok and "snapshot" in str(nf.errors[0])


def test_empty_snapshot_cell_without_parameter_is_held():
    h = "lot,producer,plant,grade,port,teu,as of"
    nf = normalise(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,2027-02-19",
                       "L2,SABIC,Geleen,PP 575P,Rotterdam,40,", header=h), CAT, distributor="Hub X")
    assert held(nf) == {(3, "snapshot_date")}


# ---------------------------------------------------------------- structure

@pytest.mark.parametrize("delim", [",", ";", "\t", "|"])
def test_delimiters(delim):
    text = lst(*[delim.join(["L1", "SABIC", "Geleen", "PP 575P", "Rotterdam", "40"])],
               header=HEADER.replace(",", delim))
    nf = run(text, decimal=".")
    assert [r["teu"] for r in nf.rows] == [40]


def test_sniff_delimiter():
    assert sniff_delimiter("a;b;c") == ";" and sniff_delimiter("abc") == ","
    assert sniff_delimiter("a,b;c") == ","          # a tie goes to comma


def test_byte_order_mark_comments_and_blank_lines():
    text = "﻿# a comment\n\n" + lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40", "", "# x")
    assert run(text).rows[0]["lot_id"] == "L1"


def test_title_lines_are_skipped_with_line_numbers_kept():
    text = "Stock report\nprinted 19 Feb\n" + lst("L1,SABIC,Geleen,PP575P,Rotterdam,40")
    nf = run(text)
    assert nf.review[0].line == 4
    assert sum("title line" in n.message for n in nf.notes) == 2


def test_header_must_be_in_the_top_rows():
    text = "\n".join(f"title {i}" for i in range(12)) + "\n" + lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40")
    nf = run(text)
    assert not nf.ok and "no header row" in str(nf.errors[0])


@pytest.mark.parametrize("text", ["", "\n\n", "# only a comment\n", "a,b,c\n1,2,3\n"])
def test_unreadable_lists(text):
    nf = run(text)
    assert not nf.ok and nf.rows == []
    with pytest.raises(ValueError):
        nf.to_stockfeed_csv()


@pytest.mark.parametrize("header, words", [
    ("lot,plant,grade,port,teu", "no column for producer"),
    ("lot,producer,grade,port,teu", "no column for plant"),
    ("lot,producer,plant,grade,teu", "no column for port"),
    ("lot,producer,plant,grade,product,port,teu", "several columns could be grade"),
])
def test_column_problems(header, words):
    nf = run(lst("x", header=header))
    assert not nf.ok and words in " ".join(str(e) for e in nf.errors)


def test_column_override_settles_a_clash_and_names_odd_headers():
    h = "lot,producer,plant,grade,product,port,teu"
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Polypropylene,Rotterdam,40", header=h),
             columns={"grade": "grade"})
    assert nf.ok and nf.rows[0]["grade"] == "PP 575P"
    h2 = "lot,producer,plant,Sorte,port,teu"
    nf2 = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40", header=h2), columns={"grade": "Sorte"})
    assert nf2.ok and nf2.columns["grade"] == "Sorte"


def test_override_to_a_missing_column_or_unknown_field():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40"), columns={"grade": "Nope", "producer": "producer"})
    assert not nf.ok
    with pytest.raises(ValueError):
        run(lst("x"), columns={"colour": "x"})


def test_quantity_column_priority_prefers_teu():
    h = "lot,producer,plant,grade,port,Qty (MT),TEU"
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,900,40", header=h))
    assert nf.rows[0]["teu"] == 40 and nf.columns["quantity"] == "TEU"


def test_distributor_column_or_parameter():
    h = "lot,distributor,producer,plant,grade,port,teu"
    nf = normalise(lst("L1,Hub Y,SABIC,Geleen,PP 575P,Rotterdam,40",
                       "L2,,SABIC,Geleen,PP 575P,Rotterdam,40", header=h), CAT, snapshot_date=SNAP)
    assert [r["distributor"] for r in nf.rows] == ["Hub Y"] and held(nf) == {(3, "distributor")}
    nf2 = normalise(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40"), CAT, snapshot_date=SNAP)
    assert not nf2.ok and "distributor" in str(nf2.errors[0])


def test_unused_columns_are_noted():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40,blue", header=HEADER + ",colour"))
    assert nf.rows and any("'colour' not used" in n.message for n in nf.notes)


def test_short_and_long_rows_are_held():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam", "L2,SABIC,Geleen,PP 575P,Rotterdam,40,x",
                 "L3,SABIC,Geleen,PP 575P,Rotterdam,40"))
    assert {r.line for r in nf.review} == {2, 3} and [r["lot_id"] for r in nf.rows] == ["L3"]


@pytest.mark.parametrize("row", ["Total,,,,,80", "Grand total,,,,,80", "Subtotal Rotterdam,,,,,80",
                                 ",,,,,80", "TOTAL,,,,"])
def test_total_lines_are_left_out(row):
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40", row))
    assert [r["lot_id"] for r in nf.rows] == ["L1"]
    assert any("total line" in e.reason for e in nf.excluded) and nf.review == []


def test_a_lot_called_sum_or_total_with_a_grade_is_still_a_lot():
    nf = run(lst("SUM-1,SABIC,Geleen,PP 575P,Rotterdam,40", "Total-7,SABIC,Geleen,PP 575P,Rotterdam,20"))
    assert [r["lot_id"] for r in nf.rows] == ["SUM-1", "Total-7"]


def test_quoted_delimiter_and_quoted_line_break():
    nf = run(lst('L1,SABIC,Geleen,"PP 575P",Rotterdam,40', '"L,2",SABIC,Geleen,PP 575P,Rotterdam,40',
                 '"L\n3",SABIC,Geleen,PP 575P,Rotterdam,40', "L4,SABIC,Geleen,PP 575P,Rotterdam,40"))
    assert [r["lot_id"] for r in nf.rows] == ["L1", "L,2", "L4"]
    assert held(nf) == {(4, "lot_id")}
    assert nf.feed_report().ok
    assert dict(zip([r["lot_id"] for r in nf.rows], nf.row_lines))["L4"] == 6


def test_lot_id_starting_with_hash_survives_the_strict_parser():
    nf = run(lst('"#77",SABIC,Geleen,PP 575P,Rotterdam,40'))
    assert [l.lot_id for l in nf.feed_report().lots] == ["#77"]


def test_empty_identity_and_empty_lot_reference_are_held():
    nf = run(lst("L1,,Geleen,PP 575P,Rotterdam,40", ",SABIC,Geleen,PP 575P,Rotterdam,40"))
    assert held(nf) == {(2, "producer"), (3, "lot_id")}


def test_no_lot_column_names_rows_by_line():
    nf = run(lst("SABIC,Geleen,PP 575P,Rotterdam,40", header="producer,plant,grade,port,teu"))
    assert nf.rows[0]["lot_id"] == "ROW-2"


# ---------------------------------------------------------------- status and duplicates

@pytest.mark.parametrize("status, outcome", [
    ("Available", "ready"), ("", "ready"), ("unrestricted", "ready"), ("Reserved", "out"),
    ("SOLD", "out"), ("QC hold", "out"), ("in transit", "out"), ("Quarantine", "out"),
    ("allocated", "out"), ("maybe", "held"), ("on order", "held"),
])
def test_status(status, outcome):
    nf = run(lst(f"L1,SABIC,Geleen,PP 575P,Rotterdam,40,{status}", header=HEADER + ",status"))
    got = "ready" if nf.rows else "out" if nf.excluded else "held" if nf.review else "?"
    assert got == outcome


def test_reserved_lot_with_other_problems_is_simply_left_out():
    nf = run(lst("L1,sabic,Geleen,PP575P,Rotterdam,abc,Reserved", header=HEADER + ",status"))
    assert nf.review == [] and len(nf.excluded) == 1


def test_same_lot_twice_holds_both_rows():
    nf = run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40", "L1,SABIC,Geleen,PP 575P,Rotterdam,40",
                 "L2,SABIC,Geleen,PP 575P,Rotterdam,20"))
    assert {r.line for r in nf.review} == {2, 3} and [r["lot_id"] for r in nf.rows] == ["L2"]


def test_same_lot_id_at_two_distributors_is_fine():
    h = "lot,distributor,producer,plant,grade,port,teu"
    nf = run(lst("L1,Hub A,SABIC,Geleen,PP 575P,Rotterdam,40",
                 "L1,Hub B,SABIC,Geleen,PP 575P,Rotterdam,40", header=h))
    assert len(nf.rows) == 2
    # the strict feed wants unique lot ids across the file: that is its rule, kept
    assert not nf.feed_report().ok


def test_identical_rows_without_lot_reference_are_held():
    h = "producer,plant,grade,port,teu"
    nf = run(lst("SABIC,Geleen,PP 575P,Rotterdam,40", "SABIC,Geleen,PP 575P,Rotterdam,40",
                 "SABIC,Geleen,PP 575P,Rotterdam,20", header=h))
    assert {r.line for r in nf.review} == {2, 3} and nf.teu == 20


# ---------------------------------------------------------------- safety properties

def test_never_raises_on_garbage_and_never_overcounts():
    rng = random.Random(11)
    alphabet = "abcPP 575;,.\t|\"#\n0123456789-/TEUkgt"
    for _ in range(300):
        body = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 200)))
        nf = run(HEADER + "\n" + body)
        assert isinstance(nf.rows, list)
        if nf.ok and nf.rows:
            for r in nf.rows:
                assert isinstance(r["teu"], int) and r["teu"] > 0


def test_every_input_row_is_accounted_for():
    nf = sample()
    lines = set(nf.row_lines) | {r.line for r in nf.review} | {e.line for e in nf.excluded}
    assert len(lines) == nf.data_rows
    assert not set(nf.row_lines) & {r.line for r in nf.review}


@pytest.mark.parametrize("kwargs", [dict(date_order="YMD"), dict(decimal=";"),
                                    dict(tonnes_per_teu=0), dict(tonnes_per_teu=-1),
                                    dict(tonnes_per_teu=float("nan")),
                                    dict(tonnes_per_teu=float("inf")), dict(kg_per_bag=0),
                                    dict(default_unit="tons"), dict(default_unit="pallets")])
def test_bad_parameters(kwargs):
    with pytest.raises(ValueError):
        run(lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40"), **kwargs)


# ---------------------------------------------------------------- loaders and CLI

def test_load_catalogue():
    cat = load_catalogue("﻿Producer;Plant;Grade\nSABIC;Geleen;PP 575P\n SABIC ;Geleen;PP 575P\n",
                         [" Rotterdam ", ""])
    assert cat.triples == {("SABIC", "Geleen", "PP 575P")} and cat.ports == {"Rotterdam"}


@pytest.mark.parametrize("text", ["", "producer,plant\nA,B\n", "producer,plant,grade\nA,,C\n",
                                  "producer,plant,grade\nA,B\n", "producer,plant,grade\n"])
def test_load_catalogue_refuses(text):
    with pytest.raises(ValueError):
        load_catalogue(text)


@pytest.mark.parametrize("triples", [{("A", "B")}, {("A", "B", " C")}, {("A", "", "C")}],
                         ids=["short", "spaces", "empty"])
def test_catalogue_checks_entries(triples):
    with pytest.raises(ValueError):
        Catalogue(frozenset(triples))


def test_catalogue_checks_ports():
    with pytest.raises(ValueError):
        Catalogue(frozenset({("A", "B", "C")}), frozenset({" X"}))


def test_load_aliases():
    a = load_aliases(ALIASES.read_text(encoding="utf-8"))
    assert {x.raw for x in a} == {"NLRTM", "BEANR", "Sabic Europe"}
    assert [x.distributor for x in a if x.raw == "Sabic Europe"] == ["Hub E"]
    assert load_aliases("") == []
    assert load_aliases("field,raw,canonical,approved_by,approved_on\nport,X,Rotterdam,R,2027-01-01\n")[0].distributor == ""


@pytest.mark.parametrize("text", ["field,raw\nport,X\n",
                                  "field,raw,canonical,approved_by,approved_on\nport,X,R,P,soon\n",
                                  "field,raw,canonical,approved_by,approved_on\nport,X,R\n",
                                  "field,raw,canonical,approved_by,approved_on\ncolour,X,R,P,2027-01-01\n"])
def test_load_aliases_refuses(text):
    with pytest.raises(ValueError):
        load_aliases(text)


def cli_args(*extra):
    return [str(MESSY), "--catalogue", str(CATALOGUE), "--aliases", str(ALIASES),
            "--distributor", "Hub E", "--port", "Rotterdam", "--port", "Antwerp", *extra]


def test_cli_sample(tmp_path, capsys):
    out = tmp_path / "clean.csv"
    assert main(cli_args("--out", str(out), "--match-date", "2027-02-19")) == 0
    text = capsys.readouterr().out
    assert "3 lot(s) ready (80 TEU)" in text and "strict feed check: OK" in text
    assert parse_feed(out.read_text(encoding="utf-8")).ok


def test_cli_errors(tmp_path, capsys):
    assert main([str(tmp_path / "missing.csv"), "--catalogue", str(CATALOGUE)]) == 2
    bad = tmp_path / "bad.csv"
    bad.write_text("nothing here\n", encoding="utf-8")
    assert main([str(bad), "--catalogue", str(CATALOGUE), "--distributor", "X",
                 "--snapshot-date", "2027-02-19"]) == 1
    assert "NOT READ" in capsys.readouterr().out


def test_cli_reads_windows_1252(tmp_path, capsys):
    f = tmp_path / "w.csv"
    f.write_bytes(("lot,producer,plant,grade,port,teu,comment\n"
                   "L1,SABIC,Geleen,PP 575P,Rotterdam,40,café\n").encode("cp1252"))
    assert main([str(f), "--catalogue", str(CATALOGUE), "--distributor", "X", "--port", "Rotterdam",
                 "--snapshot-date", "2027-02-19"]) == 0
    assert "Windows-1252" in capsys.readouterr().out


def test_cli_stale_list_is_flagged_by_the_strict_check(capsys):
    assert main(cli_args("--match-date", "2027-02-25")) == 0
    assert "days old" in capsys.readouterr().out


def test_override_names_count_only_on_the_row_that_has_them():
    text = "Title line\n" + lst("L1,SABIC,Geleen,PP 575P,Rotterdam,40",
                                header="lot,producer,plant,Sorte,port,Menge TEU")
    assert not run(text, columns={"grade": "Sorte"}).ok        # "Menge" is not a word we know
    nf = run(text, columns={"grade": "Sorte", "quantity": "Menge TEU"})
    assert nf.ok and nf.rows[0]["grade"] == "PP 575P" and nf.rows[0]["teu"] == 40
    assert nf.review == [] and any("title line" in n.message for n in nf.notes)
