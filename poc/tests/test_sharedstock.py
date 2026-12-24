"""Ten foam plants, one port stock: the yearly case, its cover and what moves it."""
from dataclasses import replace

import pytest

from steadpoc import sharedstock as ss
from steadpoc.ownstock import FAR_EAST_TO_EUROPE, Cover, global_world


def test_weeks_of_stock():
    """Five weeks on average with one ship a month: 20 days left when it is due, plus half of 30."""
    assert (ss.days_left(5), ss.days_left(7)) == (20, 34)
    assert ss.days_left(5, 15) == 28 and ss.days_left(1) == 0
    with pytest.raises(ValueError):
        ss.days_left(0)


def test_the_port_stock_in_days_of_one_plants_use():
    lot = ss.port_stock()
    assert lot.plants == 10 and lot.days == 60 and lot.refill == ss.SOLD_BACK        # 440 tonnes at 7.3 a day
    assert ss.port_stock(5).days == 30 and ss.port_stock(tanks_each=0).days == 0
    with pytest.raises(ValueError):
        ss.port_stock(tanks_each=-1)


def test_costs_come_from_the_worked_case():
    lot = ss.port_stock()
    days = 2 * ss.CASE.tank_tonnes / ss.PLANT.tonnes_a_day                            # two tanks
    assert lot.bridge_usd(ss.PLANT, days) == pytest.approx(ss.CASE.draw_cost_usd)
    assert ss.PLANT.site_days == 12 and ss.PLANT.yearly_spend_usd == pytest.approx(6_666_667, rel=1e-6)
    assert ss.PLANT.port_storage_usd_per_tonne * ss.CASE.tank_tonnes == pytest.approx(40 * 365)


SMALL = ss.three_ways(groups=120)


def test_the_same_ships_for_all_three_and_a_cover_only_for_sharing():
    stay, alone, share = (SMALL[k] for k in (ss.STAY, ss.ALONE, ss.SHARE))
    assert stay.outcome.stops > alone.outcome.stops > share.outcome.stops > 0
    assert stay.lot is None and stay.cover is None and stay.bill(30_000).premium == 0
    assert share.bill(30_000).premium == pytest.approx(share.bill(30_000).claims / 0.52)
    assert share.one_stop_in_years == pytest.approx(1 / share.outcome.stops)
    assert alone.tanks_at_port > stay.tanks_at_port > 4


def test_the_bill_of_sharing_adds_up_from_its_parts():
    y = SMALL[ss.SHARE]
    b = y.bill(30_000)
    assert b.lot == pytest.approx(6 * ss.PLANT.stock_day_usd) and b.fee == 20_000
    assert b.total == pytest.approx(b.own_stock + b.stops + b.lot + b.bridges + b.fee + b.premium - b.claims)
    assert y.bill(60_000).stops == pytest.approx(2 * b.stops)


def test_claims_respect_both_limits():
    y = SMALL[ss.SHARE]
    assert max(y.claims(60_000)) <= ss.COVER.group_limit_usd
    tight = replace(y, cover=Cover(60_000, plant_days=1, group_limit_usd=120_000))
    assert max(tight.claims(60_000)) == 120_000 and sum(tight.claims(60_000)) < sum(y.claims(60_000))
    assert sum(x > 0 for x in tight.claims(60_000)) == sum(x > 0 for x in y.claims(60_000))


def test_ships_apart_make_sharing_safer():
    apart = ss.three_ways(FAR_EAST_TO_EUROPE, groups=120)
    assert apart[ss.SHARE].outcome.stops < SMALL[ss.SHARE].outcome.stops / 3
    assert apart[ss.SHARE].bill(30_000).total < SMALL[ss.SHARE].bill(30_000).total


def test_five_weeks_used_to_be_enough():
    """On the world average of 23 months a plant with five weeks stops about once in eight years; on this
    year's Far East figures about once a year. That is the change the adviser's paper describes."""
    calm = ss.three_ways(global_world(shared_ship=1.0), groups=200)
    assert 5 < calm[ss.STAY].one_stop_in_years < 11
    assert 0.8 < SMALL[ss.STAY].one_stop_in_years < 1.3


def test_the_better_spring_softens_the_case_but_does_not_break_it():
    """Against the charge that the four months were picked for the story: with April to June added,
    five weeks alone stop about once in 18 months, seven weeks once in 13 years, sharing once in 34."""
    y = ss.three_ways(ss.WITH_THE_BETTER_SPRING)
    assert [round(y[k].one_stop_in_years, 1) for k in (ss.STAY, ss.ALONE, ss.SHARE)] == [1.5, 13.4, 33.9]
    assert [round(y[ss.STAY].bill(d).total, -4) for d in (30_000, 60_000)] == [280_000, 430_000]
    assert y[ss.SHARE].bill(60_000).total < y[ss.ALONE].bill(30_000).total


def test_best_picks_a_stock_and_prices_it_on_other_ships():
    y = ss.best(ss.HARSH, ss.PLANT, None, 30_000, groups=100, stocks=(6, 33))
    assert y.name == "33 days" and y.cover is None
    s = ss.best(ss.HARSH, ss.PLANT, ss.port_stock(), 30_000, groups=100, stocks=(6, 21))
    assert s.name == "21 days" and s.bill(30_000).total < y.bill(30_000).total


def test_report_and_cli(capsys, monkeypatch):
    out = ss.report(SMALL)
    assert "one in" in out and "Proposed cover" in out and "\u2014" not in out + ss.__doc__
    small = ss.three_ways
    monkeypatch.setattr(ss, "three_ways", lambda *a, **k: small(groups=20))
    assert ss.main([]) == 0
    assert capsys.readouterr().out.startswith("SIMULATED")
    y = SMALL[ss.SHARE]
    monkeypatch.setattr(ss, "sensitivity", lambda: [("a change", [(30_000, SMALL[ss.ALONE], y)])])
    monkeypatch.setattr(ss, "if_the_site_could_hold_it_all", lambda: [(30_000, SMALL[ss.ALONE])])
    monkeypatch.setattr(ss, "three_ways", lambda *a, **k: SMALL)
    monkeypatch.setattr(ss, "one_common_stock", lambda *a, **k: SMALL[ss.ALONE])
    assert ss.main(["--sensitivity"]) == 0
    out = capsys.readouterr().out
    assert "a change" in out and "would not need us" in out and "by road costs less than sharing" in out


def test_every_sensitivity_runs():
    rows = ss.sensitivity(stop_costs=(30_000,), groups=50)
    assert len(rows) == 18 and len({name for name, _ in rows}) == 18
    for _, results in rows:
        for d, alone, share in results:
            assert alone.bill(d).total > 0 and share.bill(d).total > 0


PUBLISHED_SAVINGS = {                         # $ thousands a plant a year, at $30k and $60k a stopped day
    "the published costs and ships": (17, 30),
    "no two plants of a group on one ship": (43, 62),
    "five plants, no two on one ship": (30, 44),
    "five plants, ships shared": (6, 14),
    "restocked by sea, nothing sold back": (-2, 6),
    "two weeks of ships late as one": (7, 12),
    "a month of ships late as one": (-1, 11),
    "port shut two weeks, once in five years": (17, 26),
    "the better spring of 2026 added": (21, 31),
    "November 2026 added": (18, 30),
    "the lane runs like the world average": (9, 24),
    "a tank at the port at $20 a day": (4, 10),
    "a tank at the port at $70 a day": (44, 54),
    "a ship every two weeks": (-6, -1),
    "a ship every week": (-21, -18),
}


def test_the_savings_quoted_in_the_underwriter_answers():
    """`docs/application/underwriter_qa.md` and the deck's notes quote these. Change them together."""
    rows = dict(ss.sensitivity())
    for name, published in PUBLISHED_SAVINGS.items():
        for (d, alone, share), k in zip(rows[name], published):
            assert (alone.bill(d).total - share.bill(d).total) / 1000 == pytest.approx(k, abs=1), (name, d)


def test_a_site_without_a_limit_beats_sharing():
    """Quoted in the underwriter answers and the deck's notes: $75,000 to $80,000 a year, six weeks of
    stock when a ship is due. If this were every plant's case, there would be no product."""
    (_, low), (_, high) = ss.if_the_site_could_hold_it_all()
    assert (low.name, high.name) == ("42 days", "45 days")
    assert low.bill(30_000).total == pytest.approx(75_000, abs=1_500)
    assert high.bill(60_000).total == pytest.approx(80_000, abs=1_500)
    assert low.one_stop_in_years > 30 and low.tanks_at_port == 0


FULL = ss.three_ways()


def test_a_weekly_ship_beats_sharing():
    """Quoted in the deck, the brief and the underwriter answers: spread the month's tanks over weekly ships
    and the plant pays $77,000 to $88,000 a year alone, less than half of what sharing costs."""
    weekly = replace(ss.PLANT, lot_days=7)
    alone = [ss.best(ss.HARSH, weekly, None, d, groups=100).bill(d).total for d in (30_000, 60_000)]
    assert alone == [pytest.approx(77_000, abs=1_500), pytest.approx(88_000, abs=1_500)]


def test_how_often_rush_buying_must_work():
    """Quoted in the same places: about 3 times in 4 to 7 in 8 at $500 a tonne above the usual price, about
    19 in 20 at the rise of summer 2025."""
    assert [round(ss.rush_buying_must_work(FULL, d, 500), 2) for d in (30_000, 60_000)] == [0.77, 0.87]
    assert all(0.95 < ss.rush_buying_must_work(FULL, d, 1_230) < 0.99 for d in (30_000, 60_000))
    assert ss.rush_buying_must_work(FULL, 30_000, 50_000) == float("inf")
    assert ss.rush_buying_must_work(FULL, 30_000, 0) < ss.rush_buying_must_work(FULL, 30_000, 500)
    with pytest.raises(ValueError):
        ss.rush_buying_must_work(FULL, 30_000, -1)


@pytest.mark.parametrize("weeks,stops_in,claims", [(2, 10, (111_000, 177_000)), (4, 6, (132_000, 185_000))])
def test_claims_when_whole_weeks_of_ships_run_late_together(weeks, stops_in, claims):
    """Quoted in the underwriter answers: expected claims rise from $60,000 to $106,000 to about double."""
    share = ss.three_ways(replace(ss.HARSH, shared_weeks=weeks))[ss.SHARE]
    assert round(share.one_stop_in_years) == stops_in
    for d, mean in zip((30_000, 60_000), claims):
        paid = share.claims(d)
        assert sum(paid) / len(paid) == pytest.approx(mean, rel=0.02)


def test_one_common_stock_would_cost_about_half():
    """Quoted in the product case as a design not built: about $90,000 to $100,000 a plant a year with our
    fee, before a premium, against $200,000 to $210,000 for the design in the deck."""
    for d in (30_000, 60_000):
        y = ss.one_common_stock(d)
        assert 82_000 < y.bill(d).total + ss.FEE_USD < 102_000
        assert y.tanks_at_port < 3.5 and y.one_stop_in_years > 3
    apart = ss.one_common_stock(30_000, FAR_EAST_TO_EUROPE)
    assert apart.bill(30_000).total < ss.one_common_stock(30_000).bill(30_000).total
