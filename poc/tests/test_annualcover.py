"""The proposed yearly cover: the arithmetic, the exact distributions, and the refusals."""
import itertools
import math

import pytest

from steadpoc import annualcover as ac
from steadpoc.annualcover import Layer, Plant, bridge_distribution, mean, paid_distribution, study
from steadpoc.backtest import load_months

S = study()


def test_distribution_matches_brute_force():
    shares, lots = [0.1, 0.5], 4
    dist = bridge_distribution(shares, lots)
    p = [0.1, 0.1, 0.5, 0.5]
    brute = [0.0] * 5
    for outcome in itertools.product((0, 1), repeat=4):
        brute[sum(outcome)] += math.prod(q if o else 1 - q for o, q in zip(outcome, p))
    assert dist == pytest.approx(brute)


@pytest.mark.parametrize("share, lots", [(0.0, 33), (0.152, 33), (1.0, 5)])
def test_distribution_sums_to_one_with_the_right_mean(share, lots):
    dist = bridge_distribution([share] * 12, lots)
    assert sum(dist) == pytest.approx(1)
    assert mean(dist) == pytest.approx(share * lots)


@pytest.mark.parametrize("shares, lots", [([], 3), ([0.1], 0), ([1.2], 3), ([-0.1], 3)])
def test_distribution_refuses_bad_input(shares, lots):
    with pytest.raises(ValueError):
        bridge_distribution(shares, lots)


@pytest.mark.parametrize("bridges, paid", [(0, 0), (5, 0), (6, 1), (10, 5), (11, 5), (33, 5)])
def test_layer_pays_only_bridges_6_to_10(bridges, paid):
    assert Layer().bridges_paid(bridges) == paid


def test_layer_limit_and_refusals():
    assert Layer().yearly_limit_usd == 120_000
    assert Layer(cover_pays_next=0).yearly_limit_usd == 0
    for bad in (dict(plant_pays_first=-1), dict(cover_pays_next=1.5), dict(max_per_bridge_usd=-1),
                dict(plant_pays_first=True)):
        with pytest.raises(ValueError):
            Layer(**bad)
    with pytest.raises(ValueError):
        Layer().bridges_paid(-1)


def test_paid_distribution_keeps_all_the_chance():
    paid = paid_distribution(bridge_distribution([0.2] * 12, 33), Layer())
    assert len(paid) == 6 and sum(paid) == pytest.approx(1)


def test_every_year_run_has_twelve_months_and_covers_the_file():
    runs = ac.year_runs(range(23))
    assert len(runs) == 23 and all(len(r) == 12 for r in runs)
    assert runs[22][:3] == [22, 0, 1]
    with pytest.raises(ValueError):
        ac.year_runs([])


def test_uses_every_usable_month_in_the_public_file():
    usable = [m.month for m in load_months() if m.usable]
    assert list(S.months) == usable and len(usable) >= 23


def test_covering_every_bridge_costs_far_more_than_the_first_draft_premium():
    """Why the cover is for a bad year only: 30k to 70k was the first draft's premium."""
    assert S.claim_every_bridge_usd > 1.5 * 70_000


def test_more_retained_bridges_mean_smaller_claims_and_premium():
    claims = [study(layer=Layer(plant_pays_first=n)).expected_claims_usd for n in range(0, 9)]
    assert claims == sorted(claims, reverse=True)


def test_premium_order_and_ratios():
    assert S.expected_claims_usd < S.break_even_premium_usd < S.indicative_premium_usd
    combined = S.expected_claims_usd / S.indicative_premium_usd + ac.LLOYDS_EXPENSE_RATIO_2025
    assert combined == pytest.approx(ac.LLOYDS_COMBINED_RATIO_2025)


def test_a_rough_year_costs_more_than_the_premium_and_less_than_the_limit():
    assert S.indicative_premium_usd < S.rough_claims_usd < S.layer.yearly_limit_usd
    assert S.rough_bridges > S.bridges_a_year


def test_book_shares_bad_years():
    """Same average as separate plants, but a fatter bad year than independent years give."""
    n = 10
    book = S.book_distribution(n)
    assert sum(book) == pytest.approx(1)
    assert mean(book) * 24_000 == pytest.approx(n * S.expected_claims_usd)
    one = [0.0] * 6
    for r in ac.year_runs(S.shares):
        for k, v in enumerate(paid_distribution(bridge_distribution(r, 33), S.layer)):
            one[k] += v / len(S.shares)
    naive = [1.0]
    for _ in range(n):
        naive = ac.convolve(naive, one)
    var = lambda d: sum(k * k * v for k, v in enumerate(d)) - mean(d) ** 2
    assert var(book) > var(naive)


def test_book_loss_is_ordered_and_capped():
    assert S.book_loss_usd(10, 0.10) <= S.book_loss_usd(10, 0.01) <= S.book_limit_usd(10)
    for bad in (0, 1, -0.1):
        with pytest.raises(ValueError):
            S.book_loss_usd(10, bad)
    for bad in (0, 1.5, True):
        with pytest.raises(ValueError):
            S.book_distribution(bad)


def test_more_stock_is_an_honest_alternative():
    c5, s5 = S.more_stock(5)
    c10, s10 = S.more_stock(10)
    assert c10 == pytest.approx(2 * c5) and s10 < s5 < S.bridges_a_year
    assert S.more_stock(0)[0] == 0
    with pytest.raises(ValueError):
        S.more_stock(-1)


def test_more_stock_uses_the_months_it_was_given():
    calm = [m for m in load_months() if m.usable][:12]
    assert study(months=calm).more_stock(10)[1] != pytest.approx(S.more_stock(10)[1])


def test_reserve_enough_share():
    """8 TEU last 6 days: enough for a delay of up to 11 days, about two bridges in three."""
    assert S.reserve_days == 6
    assert 0.6 < S.reserve_enough_share < 0.7
    months = [m for m in load_months() if m.usable]
    late = lambda d: sum(ac.stop_share(d, m.on_time_share, m.mean_lateness_days) for m in months)
    assert S.reserve_enough_share == pytest.approx(1 - late(11) / late(5))


def test_mean_bridge_cost_sized_to_each_gap():
    """The flat $24,000 leans high for the cover and is about right for the plant."""
    reserve_only, whole_lot = S.mean_bridge_cost_usd(8), S.mean_bridge_cost_usd(20)
    assert S.mean_bridge_cost_usd(0) == 0 and reserve_only < whole_lot < 24_000
    assert S.mean_bridge_cost_usd(1_000) == pytest.approx(whole_lot)      # never more than the late lot
    assert (round(reserve_only, -2), round(whole_lot, -2)) == (16_700, 23_500)
    for bad in (-1, 2.5, True):
        with pytest.raises(ValueError):
            S.mean_bridge_cost_usd(bad)


def test_no_late_ships_means_no_bridges():
    from dataclasses import replace
    calm = study(months=[replace(m, on_time_share=1.0) for m in load_months() if m.usable])
    assert calm.bridges_a_year == 0 and calm.expected_claims_usd == 0
    assert calm.reserve_enough_share == 1 and calm.mean_bridge_cost_usd(8) == 0
    assert calm.normal_year_bridges == 0 and calm.year_cost_per_bridge_usd(0) is None
    assert calm.plant_year_usd(0) == pytest.approx(19_200 + 20_000)        # only the yearly fees
    assert "0 bridges $0" in ac.report(calm)


def test_plant_year_adds_up():
    assert S.plant_year_usd(38_000) == pytest.approx(5 * 24_000 + 19_200 + 20_000 + 38_000)


@pytest.mark.parametrize("kept, normal", [(5, 5), (6, 5), (3, 3), (0, 0)])
def test_a_normal_year_is_an_average_one_whatever_the_plant_keeps(kept, normal):
    s = study(layer=Layer(plant_pays_first=kept))
    assert s.normal_year_bridges == normal
    assert f"{normal} bridges" in ac.report(s)


def test_above_the_cover_the_plant_pays_again():
    lane = ac.lane_study(0.04, 9.9)                    # about 19 bridges: 5 plant, 5 cover, 9 plant
    assert lane.normal_year_bridges == 14
    assert lane.plant_year_usd(0) == pytest.approx(14 * 24_000 + 19_200 + 20_000)


def test_waiting_turns_false_alarms_into_facts():
    """With no tracking at all, about 3 in 10 boxes still missing on T+3 land by T+5 anyway."""
    shares = [S.land_anyway_share(d) for d in range(0, 7)]
    assert shares[:6] == sorted(shares[:6], reverse=True) and shares[5] == shares[6] == 0
    assert shares[3] == pytest.approx(0.31, abs=0.01)
    with pytest.raises(ValueError):
        S.land_anyway_share(-1)


def test_the_same_plant_on_more_stock():
    five, ten, fifteen = ac.by_stock_days()
    assert [x.layer.plant_pays_first for x in (five, ten, fifteen)] == [5, 2, 1]
    assert five.indicative_premium_usd == pytest.approx(S.indicative_premium_usd)
    cost = [x.plant_year_usd(x.indicative_premium_usd) for x in (five, ten, fifteen)]
    assert cost == sorted(cost, reverse=True)
    assert ac.by_stock_days(days=(30,))[0].layer.plant_pays_first == 1       # never below one


def test_one_lane_on_xeneta_figures_uses_up_the_cover():
    """Far East to Europe, September 2026: 4% on time, 9.9 days late across all vessels."""
    lane = ac.lane_study(0.04, 9.9)
    assert round(lane.bridges_a_year) == 19 and lane.chance_cover_pays > 0.99
    assert lane.indicative_premium_usd > lane.layer.yearly_limit_usd
    assert "NOT INSURABLE on these terms" in ac.report(lane) and "ceiling" not in ac.report(lane)
    assert "NOT INSURABLE" not in ac.report(S)


def test_stock_days_set_lane_by_lane_bring_a_normal_year_back():
    assert S.stock_days_for_a_normal_year() == 5                 # the worked case, on global averages
    lane = ac.lane_study(0.04, 9.9)
    days = lane.stock_days_for_a_normal_year()
    assert days == 19
    fixed = ac.lane_study(0.04, 9.9, Plant(stock_days=days))
    assert 4 < fixed.bridges_a_year <= 5.05
    with pytest.raises(ValueError):
        S.stock_days_for_a_normal_year(0)


@pytest.mark.parametrize("on_time, late", [(1.0, 5), (-0.1, 5), (0.5, 0)])
def test_lane_refuses_bad_input(on_time, late):
    with pytest.raises(ValueError):
        ac.lane_study(on_time, late)


def test_plant_refuses_bad_input():
    for bad in (dict(yearly_spend_usd=1), dict(stock_days=-1), dict(stock_days=2.5),
                dict(reserve_rate=-0.1), dict(subscription_usd=-1)):
        with pytest.raises(ValueError):
            Plant(**bad)


def test_first_market_ceiling_scales_with_tonnes():
    full = ac.first_market_premium_usd(S)
    assert ac.first_market_premium_usd(S, tonnes=1_000_000) == pytest.approx(full / 2)
    with pytest.raises(ValueError):
        ac.first_market_premium_usd(S, tonnes_per_teu=0)


def test_study_needs_usable_months():
    with pytest.raises(ValueError):
        study(months=[])


def test_report_labels_itself_and_never_claims_capacity(capsys):
    assert ac.main([]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SIMULATED") and "NOT A QUOTE" in out and "No insurer has agreed" in out
    assert "\u2014" not in out


def test_cli_refuses_bad_input():
    for bad in (["--plant-pays", "-1"], ["--on-time", "4"], ["--on-time", "100", "--avg-late", "5"]):
        with pytest.raises(SystemExit):
            ac.main(bad)


def test_cli_one_lane(capsys):
    assert ac.main(["--on-time", "4", "--avg-late", "9.9"]) == 0
    assert "one lane" in capsys.readouterr().out
