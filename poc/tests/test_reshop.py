"""Re-shop the hold before the bind (simulated, invented feeds)."""
import math
import random
from dataclasses import replace

import pytest

from steadpoc import reshop as r
from steadpoc.economics import SwapCase
from steadpoc.holds import HoldTerms, hold_fee_usd
from steadpoc.matching import Lot, Need

GRADE = ("SABIC", "Geleen", "PP 575P")
OTHER = ("Borealis", "Schwechat", "HD120MO")
NEED = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=0)
TERMS = r.ReshopTerms()
FEE = 3_000.0          # 0.25% of 40 TEU at $30,000


def lot(d="Hub A", teu=40, days=0, grade=GRADE, port="Rotterdam", ref=""):
    return Lot(d, *grade, port, teu, days, ref)


def P(d, charge, haul=0.0):
    return r.Price(d, charge, haul)


def snap(day, lots=(), prices=()):
    return r.Snapshot(day, tuple(lots), tuple(prices))


def window(per_day, days=(12, 11, 10, 9, 8)):
    """The same lots and prices every day unless a day is given in per_day."""
    out = []
    last = None
    for d in days:
        last = per_day.get(d, last)
        out.append(snap(d, *last))
    return out


def actions(o):
    return [e.action for e in o.events]


# ------------------------------------------------------------------ records and checks
def test_price_adds_charge_and_haul():
    assert P("Hub A", 30_000, 400).per_teu_usd == 30_400


@pytest.mark.parametrize("charge,haul", [(-1, 0), (0, -1), (math.nan, 0), (0, math.inf),
                                         (True, 0), ("1", 0)])
def test_price_rejects_bad_amounts(charge, haul):
    with pytest.raises(ValueError):
        r.Price("Hub A", charge, haul)


@pytest.mark.parametrize("name", ["", "   ", None])
def test_price_needs_a_name(name):
    with pytest.raises(ValueError):
        r.Price(name, 1, 0)


def test_zero_price_is_allowed():
    assert P("Hub A", 0).per_teu_usd == 0


def test_snapshot_checks():
    with pytest.raises(ValueError):
        snap(-1)
    with pytest.raises(ValueError):
        r.Snapshot(True)
    with pytest.raises(ValueError):
        snap(10, prices=(P("Hub A", 1), P("Hub A", 2)))
    with pytest.raises(ValueError):
        snap(10, lots=("not a lot",))
    with pytest.raises(ValueError):
        snap(10, prices=(("Hub A", 1),))
    s = snap(10, prices=(P("Hub A", 1),))
    assert s.price_of("Hub A").charge_per_teu_usd == 1
    assert s.price_of("Hub B") is None


@pytest.mark.parametrize("kw", [dict(hold_lead_days=7), dict(bind_lead_days=-1),
                                dict(freeze_days=-1), dict(max_moves=-1),
                                dict(hold_lead_days=12.0), dict(max_moves=True),
                                dict(hold_fee_rate=1), dict(hold_fee_rate=-0.01),
                                dict(hold_fee_rate=True), dict(min_saving_usd=-1),
                                dict(min_saving_usd=math.nan)])
def test_terms_reject_bad_values(kw):
    with pytest.raises(ValueError):
        r.ReshopTerms(**kw)


def test_default_terms_are_the_labelled_assumptions():
    assert (TERMS.hold_lead_days, TERMS.bind_lead_days, TERMS.freeze_days) == (12, 8, 1)
    assert TERMS.hold_fee_rate == HoldTerms().hold_fee_rate == 0.0025
    assert TERMS.min_saving_usd == 500 and TERMS.max_moves == 2
    assert TERMS.last_move_day == 9


def test_fee_agrees_with_holds_module():
    assert TERMS.fee_usd(NEED) == pytest.approx(hold_fee_usd(NEED, HoldTerms())) == FEE
    assert TERMS.fee_usd(replace(NEED, teu=20)) == pytest.approx(1_500)


# ------------------------------------------------------------------ offers
def test_offer_costs_the_plants_teu_even_from_a_bigger_lot():
    o = r.best_offer(NEED, snap(12, [lot(teu=60)], [P("Hub A", 30_000, 500)]))
    assert o.cost_usd == 40 * 30_500
    assert o.match.teu == 60


def test_offers_skip_other_grades_ports_and_late_lots():
    s = snap(10, [lot("Hub A", grade=OTHER), lot("Hub B", port="Antwerp"),
                  lot("Hub C", days=11), lot("Hub D", days=10)],
             [P(d, 1) for d in ("Hub A", "Hub B", "Hub C", "Hub D")])
    found, unpriced = r.offers(NEED, s)
    assert [o.distributor for o in found] == ["Hub D"]
    assert unpriced == ()


def test_lots_combine_within_one_distributor_never_across():
    s = snap(12, [lot("Hub A", 20), lot("Hub A", 20), lot("Hub B", 20)],
             [P("Hub A", 31_000), P("Hub B", 1)])
    found, _ = r.offers(NEED, s)
    assert [o.distributor for o in found] == ["Hub A"]
    assert len(found[0].match.lots) == 2


def test_unpriced_distributor_is_skipped_and_reported_even_if_it_has_stock():
    s = snap(12, [lot("Hub A"), lot("Hub B")], [P("Hub A", 30_000)])
    found, unpriced = r.offers(NEED, s)
    assert [o.distributor for o in found] == ["Hub A"]
    assert unpriced == ("Hub B",)


def test_price_without_stock_is_ignored():
    assert r.best_offer(NEED, snap(12, [], [P("Hub A", 1)])) is None


def test_ranking_cost_then_fewest_lots_then_free_stock_then_name():
    # equal cost: Hub B needs two lots, Hub C's lot frees in 5 days, Hub D and Hub E tie
    s = snap(12, [lot("Hub B", 20), lot("Hub B", 20), lot("Hub C", days=5),
                  lot("Hub E"), lot("Hub D")],
             [P(d, 30_000) for d in ("Hub B", "Hub C", "Hub D", "Hub E")])
    found, _ = r.offers(NEED, s)
    assert [o.distributor for o in found] == ["Hub D", "Hub E", "Hub C", "Hub B"]
    cheaper = snap(12, list(s.lots), [P("Hub B", 29_999)] +
                   [P(d, 30_000) for d in ("Hub C", "Hub D", "Hub E")])
    assert r.best_offer(NEED, cheaper).distributor == "Hub B"


def test_nearer_wins_at_equal_price():
    s = snap(12, [lot("Hub A"), lot("Hub B")], [P("Hub A", 30_000, 600), P("Hub B", 30_000, 150)])
    assert r.best_offer(NEED, s).distributor == "Hub B"


def test_exclude_removes_a_distributor():
    s = snap(12, [lot("Hub A"), lot("Hub B")], [P("Hub A", 1), P("Hub B", 2)])
    assert r.best_offer(NEED, s, exclude=("Hub A",)).distributor == "Hub B"
    assert r.best_offer(NEED, s, exclude=("Hub A", "Hub B")) is None


@pytest.mark.parametrize("teu", [0, -20])
def test_offers_refuse_a_need_with_no_teu(teu):
    with pytest.raises(ValueError):
        r.offers(replace(NEED, teu=teu), snap(12))
    with pytest.raises(ValueError):
        r.reshop(replace(NEED, teu=teu), [])


# ------------------------------------------------------------------ the re-shop
def test_no_feeds_means_nothing_to_bind():
    o = r.reshop(NEED, [])
    assert o.final is None and o.first is None and not o.held
    assert o.fees_usd == 0 and o.moves == 0
    assert actions(o) == [r.NO_STOCK]


def test_two_feeds_for_one_day_are_refused():
    with pytest.raises(ValueError):
        r.reshop(NEED, [snap(12), snap(12)])


def test_feeds_outside_the_window_are_ignored_and_counted():
    feeds = window({12: ([lot("Hub A")], [P("Hub A", 30_000)])}) + [
        snap(14, [lot("Hub B")], [P("Hub B", 1)]), snap(7, [lot("Hub B")], [P("Hub B", 1)])]
    o = r.reshop(NEED, feeds)
    assert o.ignored_snapshots == 2
    assert o.final.distributor == "Hub A"


def test_hold_with_no_better_offer_binds_the_first_lot():
    o = r.reshop(NEED, window({12: ([lot("Hub A")], [P("Hub A", 30_000)])}))
    assert actions(o) == [r.HOLD, r.KEEP, r.KEEP, r.KEEP, r.BIND]
    assert o.first is o.final and o.held
    assert o.fees_usd == FEE and o.extra_fees_usd == 0
    assert o.net_saving_usd == 0


def _two_hubs(saving_usd, days=(12, 11, 10, 9, 8), terms=TERMS):
    """Hub A held at T-12; from T-11 Hub B is cheaper by saving_usd on 40 TEU."""
    a = (lot("Hub A"), P("Hub A", 30_000))
    b = (lot("Hub B"), P("Hub B", 30_000 - saving_usd / 40))
    feeds = window({12: ([a[0]], [a[1]]), 11: ([a[0], b[0]], [a[1], b[1]])}, days)
    return r.reshop(NEED, feeds, terms)


def test_move_when_saving_beats_fee_plus_minimum():
    o = _two_hubs(10_000)
    assert actions(o) == [r.HOLD, r.MOVE, r.KEEP, r.KEEP, r.BIND]
    assert o.final.distributor == "Hub B" and o.moves == 1
    assert o.fees_usd == 2 * FEE and o.extra_fees_usd == FEE
    assert o.gross_saving_usd == pytest.approx(10_000)
    assert o.net_saving_usd == pytest.approx(7_000)


def test_no_move_when_saving_only_equals_fee_plus_minimum():
    o = _two_hubs(FEE + 500)
    assert o.moves == 0 and o.final.distributor == "Hub A"
    assert "does not beat" in o.events[1].note


def test_move_one_dollar_above_the_line():
    assert _two_hubs(FEE + 501).moves == 1


def test_tie_keeps_the_hold():
    o = _two_hubs(0, terms=replace(TERMS, hold_fee_rate=0, min_saving_usd=0))
    assert o.moves == 0 and o.final.distributor == "Hub A"


def test_zero_fee_and_minimum_move_on_any_saving():
    o = _two_hubs(1, terms=replace(TERMS, hold_fee_rate=0, min_saving_usd=0))
    assert o.moves == 1 and o.fees_usd == 0 and o.net_saving_usd == pytest.approx(1)


def test_held_distributor_is_not_counted_twice():
    # Hub A lists a cheaper lot after the hold; moving within Hub A is a re-price,
    # not a re-shop, so the hold does not move
    feeds = window({12: ([lot("Hub A", ref="A1")], [P("Hub A", 30_000)]),
                    11: ([lot("Hub A", ref="A1"), lot("Hub A", ref="A2")], [P("Hub A", 20_000)])})
    o = r.reshop(NEED, feeds)
    assert o.moves == 0
    assert o.final.cost_usd == 40 * 30_000      # price locked at the hold


def test_held_price_is_locked_when_the_holder_raises_it():
    feeds = window({12: ([lot("Hub A")], [P("Hub A", 30_000)]),
                    10: ([lot("Hub A")], [P("Hub A", 40_000)])})
    assert r.reshop(NEED, feeds).final.cost_usd == 40 * 30_000


def test_max_moves_zero_never_moves():
    o = _two_hubs(50_000, terms=replace(TERMS, max_moves=0))
    assert o.moves == 0
    assert "move limit reached" in o.events[1].note


def test_move_limit_stops_a_second_move():
    a, b, c = (lot("Hub A"), lot("Hub B"), lot("Hub C"))
    pa, pb, pc = P("Hub A", 30_000), P("Hub B", 29_000), P("Hub C", 28_000)
    feeds = window({12: ([a], [pa]), 11: ([a, b], [pa, pb]), 10: ([a, b, c], [pa, pb, pc])})
    one = r.reshop(NEED, feeds, replace(TERMS, max_moves=1))
    assert one.moves == 1 and one.final.distributor == "Hub B"
    assert "move limit reached" in one.events[2].note
    two = r.reshop(NEED, feeds)
    assert two.moves == 2 and two.final.distributor == "Hub C"
    assert two.fees_usd == 3 * FEE
    assert two.net_saving_usd == pytest.approx(80_000 - 2 * FEE)


def test_hold_can_move_back_to_an_earlier_distributor():
    a, b = lot("Hub A"), lot("Hub B")
    feeds = window({12: ([a], [P("Hub A", 30_000)]),
                    11: ([a, b], [P("Hub A", 30_000), P("Hub B", 29_000)]),
                    10: ([a, b], [P("Hub A", 27_000), P("Hub B", 29_000)])})
    o = r.reshop(NEED, feeds)
    assert [e.distributor for e in o.events if e.action == r.MOVE] == ["Hub B", "Hub A"]
    assert o.final.cost_usd == 40 * 27_000


def test_no_move_in_the_freeze_before_the_bind():
    # the cheaper offer appears at T-9; with freeze 2 the last move day is T-10
    a, b = lot("Hub A"), lot("Hub B")
    feeds = window({12: ([a], [P("Hub A", 30_000)]),
                    9: ([a, b], [P("Hub A", 30_000), P("Hub B", 20_000)])})
    assert r.reshop(NEED, feeds).moves == 1
    frozen = r.reshop(NEED, feeds, replace(TERMS, freeze_days=2))
    assert frozen.moves == 0
    assert actions(frozen) == [r.HOLD, r.KEEP, r.KEEP, r.FROZEN, r.BIND]


def test_freeze_zero_allows_a_move_on_the_bind_day():
    need, feeds = r.example()
    o = r.reshop(need, feeds, replace(TERMS, freeze_days=0))
    assert o.final.distributor == "Hub D"
    assert o.events[-2].action == r.MOVE and o.events[-2].day == 8
    assert o.events[-1].action == r.BIND


def test_late_hold_when_no_stock_on_the_hold_day():
    b = lot("Hub B")
    feeds = window({12: ([], [P("Hub B", 30_000)]), 10: ([b], [P("Hub B", 30_000)])})
    o = r.reshop(NEED, feeds)
    assert actions(o)[:3] == [r.NO_STOCK, r.NO_STOCK, r.LATE_HOLD]
    assert o.first is None and o.held and o.final.distributor == "Hub B"
    assert o.fees_usd == FEE and o.extra_fees_usd == 0
    assert o.gross_saving_usd == 0 and o.net_saving_usd == 0


def test_no_feed_on_the_hold_day_makes_the_first_hold_late():
    o = r.reshop(NEED, window({11: ([lot("Hub A")], [P("Hub A", 1)])}, days=(11, 10, 9, 8)))
    assert o.first is None and o.events[0].action == r.LATE_HOLD


def test_no_hold_placed_on_the_bind_day_binds_directly():
    feeds = window({12: ([], [P("Hub B", 30_000)]), 8: ([lot("Hub B")], [P("Hub B", 30_000)])})
    o = r.reshop(NEED, feeds)
    assert not o.held and o.fees_usd == 0
    assert o.final.distributor == "Hub B"
    assert actions(o)[-1] == r.BIND_NO_HOLD
    assert r.LATE_HOLD not in actions(o)


def test_stock_only_in_the_freeze_binds_without_a_hold():
    feeds = window({12: ([], [P("Hub B", 1)]), 9: ([], [P("Hub B", 1)]),
                    8: ([lot("Hub B")], [P("Hub B", 1)])}, days=(12, 11, 10, 9, 8))
    o = r.reshop(NEED, feeds, replace(TERMS, freeze_days=3))
    # freeze 3: the last day a hold can be placed is T-11
    assert actions(o) == [r.NO_STOCK, r.NO_STOCK, r.FROZEN, r.FROZEN, r.BIND_NO_HOLD]


def test_nothing_at_all_to_bind():
    o = r.reshop(NEED, window({12: ([lot("Hub A", grade=OTHER)], [P("Hub A", 1)])}))
    assert o.final is None and not o.held
    assert actions(o)[-1] == r.NO_STOCK


def test_no_feed_on_the_bind_day_still_binds_the_held_lot():
    o = r.reshop(NEED, window({12: ([lot("Hub A")], [P("Hub A", 1)])}, days=(12, 11, 10)))
    assert o.held and o.events[-1].action == r.BIND
    assert "no feed on the bind day" in o.events[-1].note


def test_no_feed_on_the_bind_day_and_no_hold_means_nothing_binds():
    o = r.reshop(NEED, window({12: ([], [])}, days=(12, 11, 10)))
    assert o.final is None


def test_hold_day_equal_to_bind_day_is_a_bind_without_hold():
    t = replace(TERMS, hold_lead_days=8)
    o = r.reshop(NEED, [snap(8, [lot("Hub A")], [P("Hub A", 1)])], t)
    assert not o.held and o.final.distributor == "Hub A" and o.fees_usd == 0


def test_unpriced_distributors_are_collected_once():
    feeds = window({12: ([lot("Hub A"), lot("Hub B")], [P("Hub A", 30_000)])})
    o = r.reshop(NEED, feeds)
    assert o.unpriced == ("Hub B",) and o.moves == 0


def test_purchase_route_binds_later():
    t = replace(TERMS, bind_lead_days=3)
    days = tuple(range(12, 2, -1))
    a, b = lot("Hub A"), lot("Hub B")
    feeds = window({12: ([a], [P("Hub A", 30_000)]),
                    5: ([a, b], [P("Hub A", 30_000), P("Hub B", 29_000)])}, days)
    assert r.reshop(NEED, feeds, t).final.distributor == "Hub B"
    assert r.reshop(NEED, feeds).final.distributor == "Hub A"   # T-5 is after a loan binds


def test_feeds_in_any_order_give_the_same_outcome():
    need, feeds = r.example()
    assert r.reshop(need, list(reversed(feeds))).events == r.reshop(need, feeds).events


def test_bind_without_hold_reads_the_bind_day():
    need, feeds = r.example()
    assert r.bind_without_hold(need, feeds).distributor == "Hub D"
    assert r.bind_without_hold(need, feeds[:-1]) is None


# ------------------------------------------------------------------ the worked example
def test_example_story():
    need, feeds = r.example()
    o = r.reshop(need, feeds)
    assert actions(o) == [r.HOLD, r.KEEP, r.MOVE, r.KEEP, r.BIND]
    assert o.first.distributor == "Hub A" and o.first.cost_usd == 1_232_000
    assert o.final.distributor == "Hub C" and o.final.cost_usd == 1_202_000
    assert o.net_saving_usd == 27_000
    text = r.report_example()
    assert "net saving $27,000" in text and "T-10" in text


# ------------------------------------------------------------------ the market
@pytest.mark.parametrize("kw", [dict(distributors=()), dict(distributors=("A", "A")),
                                dict(lots_per_distributor=-1), dict(charge_per_teu_usd=math.nan),
                                dict(haul_low_usd=500, haul_high_usd=100),
                                dict(daily_sell_prob=1.5), dict(no_price_prob=-0.1),
                                dict(daily_new_lot_prob=True), dict(teu_choices=(0,)),
                                dict(teu_choices=()), dict(availability_choices=(-1,))])
def test_market_rejects_bad_values(kw):
    with pytest.raises(ValueError):
        r.Market(**kw)


def test_loan_market_charges_the_worked_case_fee_per_teu():
    assert r.LOAN_MARKET.charge_per_teu_usd == SwapCase().lender_yield_usd / SwapCase().teu == 700
    assert r.PURCHASE_MARKET.charge_per_teu_usd == SwapCase().notional_usd / SwapCase().teu


def test_feeds_run_daily_from_hold_to_bind_and_are_reproducible():
    a = r.draw_feeds(random.Random(3), NEED)
    b = r.draw_feeds(random.Random(3), NEED)
    assert [s.day for s in a] == [12, 11, 10, 9, 8]
    assert a == b
    for s in a:
        for l in s.lots:
            assert (l.producer, l.plant, l.grade, l.port) == (*GRADE, "Rotterdam")
            assert l.teu > 0 and l.days_until_available >= 0


def test_lots_that_stay_come_closer_by_a_day():
    m = replace(r.PURCHASE_MARKET, daily_sell_prob=0, daily_new_lot_prob=0,
                lots_per_distributor=3, availability_choices=(12,))
    feeds = r.draw_feeds(random.Random(1), NEED, m)
    for earlier, later in zip(feeds, feeds[1:]):
        assert [l.lot_id for l in earlier.lots] == [l.lot_id for l in later.lots]
        assert all(b.days_until_available == a.days_until_available - 1
                   for a, b in zip(earlier.lots, later.lots))


def test_draw_feeds_checks_days():
    with pytest.raises(ValueError):
        r.draw_feeds(random.Random(1), NEED, first_day=8, last_day=12)
    with pytest.raises(ValueError):
        r.draw_feeds(random.Random(1), NEED, first_day=-1, last_day=-2)
    assert len(r.draw_feeds(random.Random(1), NEED, first_day=8, last_day=8)) == 1


def test_no_prices_means_no_hold():
    m = replace(r.PURCHASE_MARKET, no_price_prob=1.0)
    t = r.study(m, situations=50)
    assert t.held_on_time == 0 and t.late_holds == 0
    assert t.no_stock_at_all == 50


def test_no_lots_means_no_stock():
    m = replace(r.PURCHASE_MARKET, lots_per_distributor=0, daily_new_lot_prob=0)
    t = r.study(m, situations=30)
    assert t.no_stock_at_all == 30 and t.held_on_time == 0
    assert t.share(t.moved) == 0


# ------------------------------------------------------------------ the study
def test_study_is_reproducible_and_checks_size():
    assert r.study(situations=200).__dict__ == r.study(situations=200).__dict__
    with pytest.raises(ValueError):
        r.study(situations=0)


def test_study_counts_add_up():
    t = r.study(situations=400)
    assert t.situations == 400
    assert t.held_on_time + t.late_holds <= t.situations
    assert t.both_bound + t.no_hold_lost == t.held_on_time
    assert 0 <= t.moved <= t.moves <= TERMS.max_moves * t.held_on_time
    assert t.extra_fees_usd == pytest.approx(t.moves * FEE, rel=0.5)   # 20 or 40 TEU


@pytest.mark.parametrize("market", [r.PURCHASE_MARKET, r.LOAN_MARKET])
def test_a_move_never_loses_against_keeping_the_first_hold(market):
    # by construction: locked price and a saving above fee plus minimum on every move
    rng = random.Random(11)
    for _ in range(300):
        need = replace(NEED, teu=rng.choice([20, 40]))
        o = r.reshop(need, r.draw_feeds(rng, need, market))
        if o.first is not None:
            assert o.net_saving_usd >= o.moves * TERMS.min_saving_usd - 1e-6
            assert o.final.cost_usd <= o.first.cost_usd


def test_no_moves_allowed_means_no_saving():
    t = r.study(terms=replace(TERMS, max_moves=0), situations=300)
    assert t.moves == 0 and t.net_saving_usd == 0 and t.extra_fees_usd == 0


def test_a_higher_fee_never_moves_more_holds():
    low = r.study(terms=replace(TERMS, hold_fee_rate=0.001), situations=400)
    high = r.study(terms=replace(TERMS, hold_fee_rate=0.01), situations=400)
    assert high.moved <= low.moved
    assert high.held_on_time == low.held_on_time    # the fee does not change the hold


def test_share_with_no_holds_is_zero_not_an_error():
    assert r.StudyTally().share(5) == 0.0


# ------------------------------------------------------------------ report and command
def test_report_is_labelled_and_clean():
    res = {"purchase route": r.study(situations=100), "loan route": r.study(r.LOAN_MARKET, situations=100)}
    sens = {0.0025: res}
    text = r.report(res, TERMS, 100, sens)
    assert text.startswith("SIMULATED")
    assert "INVENTED" in text and "not a forecast" in text
    assert "by construction" in text
    assert "\u2014" not in text and "Lodestar" not in text
    assert "fee 0.25% of held value" in text


def test_report_handles_a_route_with_no_holds():
    empty = r.study(replace(r.PURCHASE_MARKET, lots_per_distributor=0, daily_new_lot_prob=0),
                    situations=10)
    text = r.report({"none": empty}, TERMS, 10)
    assert "n/a" in text


def test_main_runs(capsys):
    assert r.main(["--situations", "40"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED") and "purchase route" in out and "loan route" in out


@pytest.mark.parametrize("args", [["--situations", "0"], ["--bind", "13"], ["--freeze", "-1"],
                                  ["--fee-rate", "1"], ["--min-saving", "-5"],
                                  ["--max-moves", "-1"]])
def test_main_rejects_bad_arguments(args):
    with pytest.raises(SystemExit) as e:
        r.main(args)
    assert e.value.code == 2
