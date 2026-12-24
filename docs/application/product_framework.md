# stead.ai product case, built on the product framework

Draft by the CEO agent, 2026-11-17, for Udi's approval. It applies the nine-step
framework Udi supplied (clarifying questions, mission, vision, goal and north star,
users, pain points, solutions, tradeoffs, metrics) to stead.ai, as a Lloyd's Lab
reviewer scoring the Product criterion would read it. It feeds the deck's vision
slide, the video script and the application answers.

Rules that bind this file: the cover is always "proposed"; no Lloyd's capacity,
partner or customer is committed; figures marked "assumption" are not data; every
source in sections 1 to 9 was opened on 2026-11-17, and those behind section 0 on 2026-12-23
(links in `underwriter_qa.md`).

## 0. The product now: one port stock, shared by foam plants (2026-12-23)

Decided by Udi on 2026-12-23: a purchase, not a loan, is the lead product; foam plants that share one
port stock are the lead case; the proposed cover pays only in a bad year; interviews are planned
during the Lab. **This section wins wherever an older section below differs.** Sections 1 to 9 were
written for the stock loan, now phase 2; they stay as the record of that work. Numbers come from
`poc/steadpoc/economics.py` (`DrawCase`, assumptions) and `sharedstock.py` (simulated).

"TDI" in this section is the chemical, toluene diisocyanate. In sections 1 to 9 the insurance is
always written out as trade disruption cover.

| Framework step | Answer now |
|---|---|
| Who it is for | A European plant that makes foam for mattresses and sofas, gets its TDI by sea about once a month, and has a full site: a permit just under 100 tonnes |
| Pain | One very late ship outlasts its stock, and a permit caps what the site holds. Cargo cover excludes delay; trade disruption cover is not built for it; parametric cover pays cash, not TDI |
| Mission, vision, north star | Unchanged (sections 2 to 4) |
| Solution | One year, four steps: ten plants would share 20 tanks at a licensed port terminal; detect the delay and size the gap; draw just before the plant's own stock ends; refill the stock when the plant's own tanks land |
| The proposed cover | An agreed sum for each day a line stops because the port stock is empty ($30,000 to $60,000 in our example), at most 10 days a plant and $2M a group in one year. Two records decide: when the plant's own tanks landed (the port's) and whether a tank was free (the stock register) |
| MVP | One late ship walked end to end (`python3 -m steadpoc.portstock`, mock data), the stock register, and the wording and price method for the cover |
| Next | Other hazardous materials that are hard to stockpile, placed by brokers at renewal; the stock loan, if a plant or a distributor asks for it |

**What each user gets**

| User | Offering | Stage |
|---|---|---|
| Plant | The line keeps running without storing more than the permit allows, for about $200,000 to $210,000 a year, our fee and the premium included. Holding seven weeks alone costs $220,000 to $240,000 and stops more often (simulated) | In the Lab, on paper |
| Distributor | About $380,000 a year to own and keep 20 tanks, plus a 6% margin on each draw (assumptions) | In the Lab. None has joined |
| Underwriter | A cover that pays in about one year in nine for a group of ten: about $0.1M to $0.2M of premium, at most $2M of claims a year (simulated, not a quote) | Co-designed in the Lab |
| Broker | A prevention service to offer at renewal | Next |
| Underwriters pricing delay | Records of real lateness, false alarms and how fast the stock came back | Later, only with volume |

**What we tested and dropped, in order**

1. *The stock loan* (until 2026-12-23). Nobody lends $1.2M of stock to a plant that might fail without
   a credit question the cover cannot carry. Phase 2 now.
2. *A cover that pays for every late ship.* It would swap expected claims for a larger premium.
3. *One plant reserving its own small lot of polypropylene, with a cover from the sixth bridge of the
   year.* Udi passed on a critique the same day, and it was right: no plant that can hold more stock
   runs on 5 days of it, and ten more days cost far less than the product. Our example also priced
   polypropylene at about twice its market price.
4. *A shared stock restocked by sea.* It costs about the same as holding stock alone. Late tanks that
   refill it within days are what make sharing pay.

**The three strongest arguments against us.** Each is a question for the first interviews.

1. *Room on site.* A plant that could keep everything on its own site would pay about $75,000 to $80,000
   a year on our model and would not need us. EU rules do not forbid more than 100 tonnes; they add
   duties. What it costs a plant to go above the line is not known to us.
2. *Weekly ships.* We model ten tanks on one ship a month. A plant that can spread them over weekly ships
   pays about $77,000 to $88,000 a year alone. Freight is paid per tank, so this may be an easy fix. We
   have no evidence yet that plants cannot do it. This is the weakest point of the case.
3. *Rush buying.* If approved TDI can be found in time about 8 to 9 times in 10, at $500 a tonne above the
   usual price, staying at five weeks and buying by road costs less than sharing.

**If ships must come monthly, a stronger design is open.** Let every tank of all ten plants land in one
common stock, and let each plant draw what it uses. The group then gets a ship every three days instead
of one a month each. A first run of our engine puts that at about $90,000 to $100,000 a plant a year,
with our fee and before the premium. Not built, not in the deck, and for Udi to decide.

**The weakest numbers.** (1) Ships run late one week at a time in our model. If two weeks of ships run
late as one, the saving shrinks to $7,000 to $12,000 a plant and expected claims nearly double. (2) $40 a
day for a tank at the port. At $20 the saving shrinks to $4,000 to $10,000; at $70 it grows to $44,000 to
$54,000. (3) Four rough months of 2026 on one route. With the better spring added, the ranking holds and
the stops are fewer. (4) A stopped day at $30,000 to $60,000 is our assumption.

**Whom it does not suit.** A plant with a ship every week or two; a plant with its own large licensed
store; fewer than about ten plants, unless they keep to different ships. How many of the 109 plants
EUROPUR counts are left is not known.

**Metrics for the ten weeks:** how many plants say the limit binds, why their ships come monthly, and how
often they look for approved TDI and find none; how often whole weeks of ships from Asia run late
together; false alarms per 100 alerts from logged forecasts; a wording mentors have reviewed; a price method underwriters have corrected; one late
ship and one bad year walked end to end on paper.

---

*Sections 1 to 9: the stock loan, as written from 2026-11-17 to 2026-12-18.*

## 1. Clarifying questions

| Question | Answer |
|---|---|
| Who is it for? | Three parties in one deal: a factory with thin stock, a distributor holding identical stock at the port, and the syndicate that insures the return leg. The Lab reviewer reads it as the third. |
| Why build it? | A standard cargo policy pays nothing for delay (Institute Cargo Clauses, Clause 4.5), and trade disruption cover starts after a long deductible. In between, the factory carries the loss and the underwriter has nothing to sell and nothing to do. |
| Why at Lloyd's? | The one new risk, the long stop, needs wording and a price. That is specialty marine work. The Lab's own FAQ asks whether a product solves "a problem or create[s] opportunities for the Lloyd's market" (https://www.lloyds.com/insights/lloyds-lab/faqs). |
| Where first? | Rotterdam and Antwerp, polymers. Port release is digital there and customs rules let goods change hands under suspension (sources in the brief). |
| What is out of scope? | Systemic events, when the lender's own boxes are late too. Mid-ocean title swaps. Any cover on Lloyd's paper today. |

## 2. Mission

Keep factories running when shipping runs late.

Updated 2026-11-22 on Udi's request: the mission now heads deck slide 8 and opens the
brief and the video, and the offering below is stated per user on slide 8 and in the
application answers.

## 3. Vision

Stock on call at the port, on terms agreed before the delay.

Why: the cure for a late shipment is often already in a warehouse at the same port.
What is missing is an early warning, a view of that stock and a safe way to borrow it.
Insurance can supply the third, and get something no delay cover has today: a way to
stop the loss, not only to pay for it.

## 4. Goal and north star

Goal: reduce factory stoppage caused by late inbound shipments, and turn that into a
small new line of premium and smaller trade disruption claims for the market.

North star: **factory stoppage days avoided per insured plant, per year.**

Why this one: it is the only number all three parties care about. The plant counts it
in lost output, the syndicate in claims it does not pay, the distributor in loans it
earns a yield on. Premium and fees follow from it; the reverse is not true.

## 5. Users

| # | User group | What they want | Size of the group |
|---|---|---|---|
| 1 | Supply chain or procurement lead at a plant that imports a commodity grade by sea and holds thin stock | The line does not stop | First market: Europe's polypropylene imports were projected above 2 million tonnes for 2025, more than half from Saudi Arabia and South Korea (ChemOrbis, https://www.chemorbis.com/en/premium-plastics-news/Europe-PP-outlook-for-2026-A-market-in-structural-reset-amid-growing-imports-and-deeper-restructuri/2025/12/05/954179). How many of those buyers hold thin stock is not known; interviews must find out |
| 2 | The plant's risk manager and its broker | A delay answer they can buy | Not sized |
| 3 | Distributor with bonded stock at the port | Yield on idle stock, with a safe return leg | Named targets in the brief; none is a partner |
| 4 | Marine cargo or trade disruption underwriter | A delay risk that can be priced, and a lever on the loss | The reviewer. Global cargo premium is in the deck (IUMI) |
| 5 | Claims lead on a trade disruption book | A cheaper outcome than a stoppage claim | Not sized |

Priority for demand: group 1. Without a plant that wants the swap there is no deal.
Priority for the Lab: group 4. The Lab can help with wording and pricing method, and
mentors can lead us to underwriters, brokers and their insured plants for research
interviews that test the problem. We do not ask the Lab for customers or distributors.

### The offering, per user (2026-11-22)

| User | Offering | Stage |
|---|---|---|
| Plant with thin stock (group 1) | Warned early, buys or borrows identical stock at the port; the line keeps running | Now: one insured swap (solution A) |
| Distributor (group 3) | Yield on idle stock, return leg covered by the proposed long stop | Now (A) |
| Underwriter (group 4) | A new long-stop premium line; past the deductible, a lever on the claim | Co-designed in the Lab |
| Broker and risk manager (group 2) | A standing swap line to place each year | Next (solution B) |
| Underwriters pricing delay (groups 4 and 5) | Delay and stock-depth records | Later (solution C) |

Honest note on size. A sized market is part of the Product score in the scoring
guidance we found (hosted by Sonr, not Lloyd's, undated). We can size the first market
by arithmetic only, on assumptions: at about 12 tonnes per TEU (assumption), 2 million
tonnes is about 4,000 shipments of the worked-case size a year. Each 1% of them that
became a swap would be about 40 swaps, about $640,000 of premium at the $16,000
placeholder. That is an illustration of scale, not a forecast, and it is small. The
honest answer to "how big" is: one grade in one region is a pilot-sized book; the
market case rests on the standing line in section 7 and on other graded inputs, and
neither is proven.

## 6. Pain points

For the underwriter (group 4):

| # | Pain point | How often | How painful | Evidence |
|---|---|---|---|---|
| 1 | Past the deductible, a delay claim cannot be made smaller. There is no physical lever | Rare | High: a stopped large plant is costly. Siemens puts unplanned downtime at $36,000 an hour in consumer goods and $2.3 million an hour at a large car plant (True Cost of Downtime 2024, https://assets.new.siemens.com/siemens/assets/api/uuid:1b43afb5-2d07-47f7-9eb7-893fe7d0bc59/TCOD-2024_original.pdf). Those are general downtime figures, not delay claims | No underwriter has told us this yet |
| 2 | Below the deductible there is nothing to sell that keeps the line running. Parametric delay cover pays cash after the stop | Frequent: more than half of vessels were late in October 2026 (Sea-Intelligence, in the brief) | Medium per event | Published policy terms, in the brief |
| 3 | Delay cannot be priced well: shipment-level delay history is not for sale at a published price | Constant | Medium | `poc/DATA_AUDIT.md` |
| 4 | Accumulation: many insureds behind one late vessel or one event | Rare | High | Our own reasoning; not yet modelled |

For the plant (group 1): the line stops (rare, severe); air freight moves only part of
the load at high cost; buying spot needs cash and storage for double stock; insurance
pays late or not at all.

Priority: pain point 2 for the underwriter, paired with "the line stops" for the plant.
It is the frequent one, it is where no product exists that prevents the stop, and it is
where a small new premium line can be written. Pain point 1 is the bigger number per
event but needs a covered named-peril claim, so it is the second act, not the first.

A broader signal that cover and concern are out of line: a WTW study of 1,000 firms
with revenue above $250 million finds wide gaps between what firms worry about in
their supply chains and what they insure, and notes that many disruptions "do not
result in direct physical loss where the policy expects to see it"
(https://www.wtwco.com/en-gb/insights/2026/05/mind-the-gap-what-1000-executives-reveal-about-supply-chain-insurance-misalignment).
It does not measure delay, so it supports the direction, not our numbers.

## 7. Solutions

| # | Solution | Solves | Cost to build | Scales? |
|---|---|---|---|---|
| A | **One insured swap.** Warning bought in, identical stock matched, the plant buys or borrows, the proposed long stop covers the return leg. Arranged when the alert fires | Pain 2, and the plant's stoppage | Lowest: wording, a price, one distributor | Slowly. Each deal is set up under time pressure, 8 to 12 days out |
| B | **Standing swap line.** A proposed annual add-on to the plant's cargo policy. Grades, quality approval, distributors, the long-stop date and its price are agreed in advance. When an alert fires, the swap binds in hours | Pain 2 again, and removes our three biggest limits: lead time, quality approval and thin premium per deal | Medium: needs A to have worked at least on paper | Yes: premium recurs each year and is not earned only when a delay happens |
| C | **Delay data for pricing.** Every alert and swap records how late boxes really ran and how deep port stock was. Offered to underwriters to price delay below the deductible, and to pair with parametric cover, whose payout could fund a swap | Pain 3 | Low once A or B runs; nothing before | Yes, but only with volume |

MVP: A. It is the smallest thing that tests the two unknowns that matter, whether
identical stock is really at the port and whether a lender accepts the proposed cover.
It is what the Lab's ten weeks are planned around.

Next: B. It is the product a broker can place and a syndicate can budget for. We
present it as direction, not as something built.

Within B, a paid hold (proposed 2026-11-29, Udi's request). When a delay looks likely
but not yet certain, the plant pays a small fee for the distributor to set identical
stock aside, and releases it at no further cost if the boxes catch up; if the delay
holds, the hold becomes a swap. This lets us act on a probability rather than a
certain delay, so a 3 to 5 day warning can still end in a swap, and it gives the
distributor a fee even when no swap follows. The idea is borrowed from hotel-booking
optimisation, where free cancellation turns each booking into an option
(Mize, ynet, 27 Nov 2026, https://www.ynet.co.il/economy/article/yokra14970027).
Unlike that case, our return leg is not risk free, which is why the long stop exists.
Not built; the fee level and hold length are open, and whether distributors accept a
hold is a question for interviews. The POC is asked to show how many swaps a hold
saves at short warning (`poc/BACKLOG.md`, Product asks).
Two further directions from the same comparison, also not built and both for
co-design with underwriters and claims teams: a shared hold, where plants waiting for
the same grade at the same port on different vessels share one hold sized to expected
need; and settling the long stop in kind, by buying the same stock for the lender
when that costs less than a cash claim. The POC is asked to simulate both.

Later: C, and the mitigation route above the deductible (pain point 1).

The journey, for solution A: the plant's booking number is entered once. Each new
arrival estimate is compared with the plant's safety stock. Twelve days out the delay
outruns the stock and an alert fires. The matcher lists identical lots at the port and
says why each other lot was refused. A one-page term sheet shows lender, goods, dates,
yield, premium and fee. The plant accepts; the distributor releases stock on the
original date; the late boxes repay it. All of this runs today in the proof of concept
on invented data: `(cd poc && python3 -m steadpoc.demo)`.

What the syndicate would underwrite: `(cd poc && python3 -m steadpoc.longstop)` shows
a first pricing method. If the boxes pass the long-stop date the cover pays the agreed
value and the insurer takes over the boxes, so its net loss is a share of the value,
not all of it. On an exponential delay tail around the public September 2026 mean of 6.65 days, a long stop
at T+30 and a 15% net loss (assumptions), the method gives about $17,000 against our
$16,000 placeholder. It also shows how fragile that is: from under $2,000 with a long
stop at T+45 to over $100,000 at T+21 with a fatter tail. That spread is the point:
the long-stop date and the tail are what we ask underwriters to set with us. It is a
method, not a quote, and accumulation is not in it yet.

## 7b. AI across the swap, and signing plants up before the delay

Proposed by Udi on 2026-12-10. **Direction, not built**, except where a line says the
proof of concept already does part of it. All of it runs on mock or public data today.

**Where AI earns its place, and where it must not decide**

| Step | What AI would do (proposed) | What stays a rule or a person | In the POC today |
|---|---|---|---|
| Detect | Turn many signals into one number per plant and grade: the chance the delay outruns that plant's stock, and by how many days. Inputs: the vendor's arrival estimates and their revisions, vessel positions (AIS), transshipment-hub and berth congestion, and news of closures or casualties read by a language model. We do not compete on arrival estimates, which tracking vendors already sell; our model sits on top of them and adds the plant's consumption and stock | The alert threshold and the paid-hold trigger are set with the plant and the underwriter | A rule (`warning.py`): alert when the delay outruns safety stock. Beside it, a small statistical model tested on invented data (`stockoutrisk.py`): a probability of stockout per plant and grade, learned from how arrival estimates moved on past shipments; it lets the plant and underwriter choose an earlier alert at the cost of more false alerts. Not a result: real ETA revision history is needed to test it (`poc/DATA_AUDIT.md`, row D) |
| Match | Read messy distributor stock lists, certificates of analysis and the plant's approved-materials list, and turn them into clean records; rank candidate lots by release date, cost and counterparty | Identity is never loosened: producer, plant and grade code must match exactly, checked by a rule, and the plant's quality team approves the grade once, at onboarding | Exact-match rules on a strict CSV feed (`matching.py`, `stockfeed.py`). First reading step built on invented data (`normalise.py`): rule-based reading of a distributor's own stock list (other column names, tonnes or bags, port codes, day-first dates) into the strict feed, with similarity suggestions; a person approves any change to a producer, grade or port code, and near misses are held for them. Not a trained model; no time saving measured |
| Clear and paperwork | Fill a deal pack from one bound term sheet: delivery order request, customs transit (T1) and customs-warehouse data, loss payee endorsement, loan and netted-sale documents, collateral check on the late boxes, bind request to the broker or coverholder; track each step and chase what is late | Templates are written and approved by counsel; customs filings go through a licensed declarant or forwarder; cover is arranged under a broker or coverholder ([arranging cover is regulated](https://handbook.fca.org.uk/handbook/perg5)); a person signs | A one-page term sheet and a collateral check (`demo.py`, `collateral.py`). A rule-based deal pack (`dealpack.py`): one bound term sheet fills the placeholder papers (loan agreement, loss payee, bind request, delivery order, customs release, T1 return), marks what a named person must still supply, and tracks each step against its due day; templates wait for counsel; mock data. No time saving measured |
| Learn | Every alert, match and swap is logged with what happened, which becomes the delay and stock history solution C sells to underwriters | | Not built |

Why it matters for the pitch: AI is what could move a swap from 8 or more days of
paperwork to hours (our aim; no time saving is measured yet), which is what makes the standing swap line (solution B) possible,
and it is where delay data that underwriters lack gets made. What it does not do:
find stock that is not at the port, or replace the plant's quality approval.

**Onboarding: how a plant signs up before any delay (proposed)**

The product only works if the slow steps happen before the boxes are late. So a plant
joins once, ahead of time, and a swap later binds in hours.

1. **Way in.** A free stoppage-risk check: the plant (or its broker) shares an export
   of open purchase orders and its approved-materials list; we return which grades and
   lanes would stop the line, how often (simulated from public schedule data) and
   which distributors at the port hold those grades. AI does the reading and mapping.
   A first version runs in the proof of concept on invented orders (`onboarding.py`,
   simulated, rule-based, no trained model): it ranks grades and lanes by simulated
   stop risk, names distributors in a sample feed that hold the exact grade, and sends
   a misspelt grade code to a person instead of matching it. Global schedule data
   only, not per lane; every plant input is invented.
2. **Channels.** The plant's broker at cargo-policy renewal, where the pre-agreed loss
   payee clause and long stop are added; distributors, who already sell to these plants
   and gain a yield; and forwarders who already handle the plant's port release.
   Which channel works is a question for interviews; none has agreed.
3. **One-time setup.** Master swap agreement signed once; approved grades and
   distributors fixed; safety stock and usage per grade; a booking or bill of lading
   feed from the plant's ERP or forwarder; credit and identity checks; forwarder
   enrolled for digital port release; customs authorisations in place.
4. **Why sign early.** Speed (binds in hours, not 8 days), price agreed before any
   delay, access to a paid hold on port stock when a delay only looks likely, and
   first claim on scarce stock. Pricing would be a small yearly fee plus a fee per swap
   (to test; no price is set).
5. **Start small.** One port, one grade family, 3 to 5 distributors, so that a matched
   lot exists when the first alert fires.

Open questions for interviews: will a plant share purchase orders and stock levels,
will a distributor share its stock list, and who in the plant signs.

## 7c. Growth beyond sea delays, and autonomous fleets

Discussed with Udi on 2026-12-10. **Direction, not built.** For the Lab we stay on sea
delays, polymers, Rotterdam and Antwerp.

The engine travels wherever four things hold: the input is bought by spec code, a third
party holds identical stock near the plant, there is a predictable way to repay a loan,
and a stop costs far more than the swap.

| Next step | Why it fits | What changes |
|---|---|---|
| Supplier outages (contingent business interruption) | Braskem declared force majeure on European PP from 13 Oct 2026, Rhine low water cutting feedstock to Cologne and Schkopau, no end date ([Argus, 15 Oct 2026](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2891397-braskem-declares-force-majeure-on-pp-supply-in-europe)): our customer and grade, no ship involved | No late boxes repay the loan, so the purchase route and paid hold lead; a loan's tenor is longer and less certain |
| Rail and inland-waterway delays | One crossing, Malaszewicze, carries an estimated 85% to 90% of China-Europe rail; its September 2025 closure left more than 130 trains stuck ([UIRR, 24 Sep 2025](https://www.uirr.com/web-news/data-week-how-important-malaszewicze-china-europe-trade); [Table.Media, 23 Sep 2025](https://table.media/en/china/feature/border-closure-poland-blocks-chinas-most-important-rail-route)) | Same mechanism; a new tracking feed |
| Customs holds | 16,755 shipments, nearly $3.7 billion, detained under the US forced-labour law by August 2025, some "held for months", automotive parts among them ([CSIS, 29 Aug 2025](https://www.csis.org/analysis/assessing-impact-uyghur-forced-labor-prevention-act-after-three-years)) | Goods may never be released, so purchase route only |
| Other polymers and bulk chemicals | Same distributors, ports and plants | Plain expansion |
| Automotive parts and electronics | Highest downtime cost; identical by part number | Stock sits with carmakers and their suppliers, not distributors; counterfeit risk from brokers. Later |

Precedents, not markets: airlines pool and exchange spare parts (118 airline members
in the International Airlines Technical Pool in 2020,
[Aviation Week](https://aviationweek.com/mro/pooling-options-beyond-parts-are-expanding)),
and LNG traders swap cargoes by location to save shipping
([Poten](https://www.poten.com/?p=14236)).

**Autonomous fleets.** Where they stand: IMO adopted a non-mandatory MASS Code for
autonomous ships, effective 1 July 2026, with a mandatory code expected to be adopted by
1 July 2030 and in force on 1 January 2032
([IMO](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-mass-code.aspx)).
Aurora runs driverless trucks on US Sun Belt routes, more than 250,000 driverless miles
by January 2026
([Truckinginfo, 13 Feb 2026](https://www.truckinginfo.com/news/aurora-adds-1000-mile-driverless-run-from-fort-worth-to-phoenix)).
Germany issued its first permit for a cab-less Level 4 truck on public roads, Einride
for Lidl, in September 2026
([tech.eu, 15 Sep 2026](https://tech.eu/2026/09/15/einride-and-lidl-deploy-germanys-first-driverless-cab-less-truck-on-public-roads/)).
What it means for us, all proposed:

1. The need stays. Deep-sea delay comes from congestion, missed connections, weather
   and conflict, and ocean fleets stay crewed at least until the mandatory code.
2. Better signals. Autonomous ships and trucks stream position and planned route; that
   feeds the stockout model in section 7b and could add days of warning.
3. A faster last leg. Driverless hub-to-hub trucks between the port warehouse and the
   plant could run around the clock, cutting the time a swap needs after the alert.
4. New, correlated delay. A software fault, lost remote link or regulatory grounding can
   stop a whole autonomous fleet at once. That is an accumulation risk underwriters will
   price, and a case where stock on call matters more, not less.

Roadmap: nothing in the Lab. From 2027, read autonomous fleet data as a signal where
pilots run; around 2030 to 2032, as the mandatory code arrives, dispatch the last leg by
autonomous haulage and price fleet-wide outages with underwriters.

## 7d. War-time ready and agent-ready

Proposed by Udi on 2026-12-14. **Direction, not built**, except where a line says the
proof of concept already does part of it. Sources opened on 2026-12-14; the war
evidence is in `war_delay_evidence.md`.

**The idea in one line.** We start today with people and simple rules, and we design
every step so that, as plants, distributors and underwriters hand routine work to AI
agents, those agents can call a swap within limits people set in advance, in calm years
and in war years.

**Why war-time ready.** Wars have made sea delays longer and less predictable. Ships on
time fell from 62.1% in 2023 to 51.6% in January 2024 after the Red Sea diversions, and
to 46.6% in October 2026 during the Iran war (Sea-Intelligence, sources in
`war_delay_evidence.md`). In March 2026 European PP spot rose "around 40% across all
grades" in two weeks, and cargoes from west India took 37 days to ARA via the Cape
([ICIS, 18 Mar 2026](https://www.icis.com/explore/resources/news/2026/03/18/11189879/insight-global-chemical-prices-spike-at-fastest-pace-in-almost-20-years-as-europe-faces-q2-import-supply-crunch/)).
Euro area plants tried to build safety stocks, yet their stocks of purchases fell
([HCOB PMI, April 2026](https://www.pmi.spglobal.com/Public/Home/PressRelease/7fdcb7bd4bec4a9281c2b7098869b109);
[August 2026](https://www.pmi.spglobal.com/Public/Home/PressRelease/b0f45bd0a1fe40c484bd9e988e2aa430)).
A buffer drains just when it is needed. Stock on call at the port is a buffer the plant
does not have to own.

What changes in a war, all proposed:

| | Calm year | War year (systemic event) |
|---|---|---|
| Lead route | Loan (late boxes repay) or purchase | Purchase and paid hold; no loan whose repayment rides on a disrupted route |
| Why | Single-shipment delays: the lender's own boxes are on time | The lender's boxes are late too, so a loan's return leg is correlated with the event |
| Long stop | Priced per swap by delay cause | Declined on the affected route (the first method already declines a major disruption) and capped per event once a book limit exists (not built) |
| Price | Agreed in the swap line before the delay | Agreed before the delay: the swap line fixes the price formula, so the plant is not buying at the peak of a 40% spike. Whether distributors accept a pre-agreed formula in a war is a question for interviews |
| Signal | Carrier and tracking alerts | The same, plus a route-level switch when a route is disrupted (for example a closure or a mass diversion), set by a person, that moves every open alert on that route to the war-year column |

In the POC today (first cut, 15 Dec 2026, simulated, mock data, every mandate value
invented): a person, never a program, can switch a route to war year in
`mandate.py`. Requests on that route are then offered only a purchase or a paid hold;
open loans not yet bound are withdrawn and their limits freed; loans already bound stay
and are listed for a person to review. What evidence should trigger the switch is not
decided; today it is a person's call.

Honest limit found in the first cut: a plant short of cash on a war route is left with
a paid hold only, and a hold does not stop the line until someone finds the cash to turn
it into a purchase. Thin-cash plants are a weak point in a war year.

Honest limit: in a war, port stock of the grade may run out too. Whether distributors'
stock of our grades ran out in March 2026 is the first question for distributor
interviews; if it did, the purchase route also fails for the affected grades, and only
earlier holds help.

**Why agent-ready, and how far.** The evidence says agents are coming to supply chain
software, but people will keep the policy decisions:

- Gartner forecasts spend on supply chain software with agentic AI growing "from less
  than $2 billion in 2025 to $53 billion in spend by 2030", with 60% of enterprises
  using such software adopting agentic features by 2030
  ([Gartner, 7 Apr 2026](https://www.gartner.com/en/newsroom/press-releases/2026-04-07-gartner-forecasts-supply-chain-management-software-with-agentic-ai-will-grow-to-53-billion-in-spend-by-2030)).
- It also predicts that by 2030 "only 5% of organizations implementing some form of
  supply chain planning automation will make at least 10% of their planning decisions
  autonomously", and that "strategic decisions involving network design and inventory
  policy will continue to require human judgment", while replenishment and order
  prioritisation "offer greater automation potential"
  ([Gartner, 24 Sep 2026](https://www.gartner.com/en/newsroom/press-releases/2026-09-24-gartner-predicts-only-5-percent-of-organizations-will-make-at-least-10-percent-of-supply-chain-planning-decisions-autonomously-by-2030)).
- Payments already have a pattern for agents acting within limits a person signed:
  Google's open Agent Payments Protocol uses signed "mandates" that set "price limits,
  timing, and other conditions", after which an agent can complete the purchase
  ([Google Cloud, 16 Sep 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol)).
- The London market already binds by rules: a digital follow facility automates "risk
  selection, quoting and binding against pre-agreed" parameters set by the lead
  ([Insurance Business, 18 Aug 2026](https://www.insurancebusinessmag.com/uk/news/breaking-news/digital-follow-gets-done-deal-by-deal-as-lloyds-central-programme-falls-short-586424.aspx)).

That split fits our design exactly. The swap line (solution B) is the policy, set once
by people: approved grades and distributors, the stock level that triggers an alert,
price formulas, the long-stop terms and limits. Each swap is the routine decision an
agent could take inside it.

| Party | What people set once (the mandate) | What an agent could do inside it (proposed) | In the POC today |
|---|---|---|---|
| Plant | Grades, safety stock, maximum swap cost per day of stoppage avoided, buy or borrow | Its inventory or replenishment agent asks us for a hold or a swap when the stockout chance passes the agreed threshold, and accepts a term sheet inside the limits | A rule and a small statistical model raise the alert (`warning.py`, `stockoutrisk.py`); a simulated plant mandate (approved grades, cost cap, routes allowed, whether a program may ask) checks each request (`mandate.py`); a person accepts the term sheet |
| Distributor | Lots it will lend or sell, minimum fee, credit limits per plant | Its agent publishes stock, answers a hold request, releases on the agreed day | A strict stock feed and a reader for messy stock lists (`stockfeed.py`, `normalise.py`); a simulated distributor mandate (minimum fee, credit limit) that passes a request to the next distributor when one is full (`mandate.py`) |
| Underwriter | Long-stop terms, appetite by delay cause, per-swap and per-event limits, under a binder | A coverholder's rules engine binds the long stop inside those limits and declines outside them | A pricing method that declines a major disruption (`longstopcause.py`); a simulated underwriter mandate (appetite by cause, per-swap and per-event caps) that a request must pass (`mandate.py`); no binding |
| stead.ai | The rules, the audit trail, the deal pack | Matches, checks collateral, fills and tracks the papers | Exact-match rules, collateral check and deal pack (`matching.py`, `collateral.py`, `dealpack.py`) |

What stays with people, always: setting and changing the mandate; switching a route
into war-year mode; any match that loosens producer, plant or grade identity; signing
the master agreement; claims. Every agent action is logged against the mandate that
allowed it, so a person can see why a swap happened.

What we would build first, and when:

1. Today (POC, mock data): the same steps run by people and rules; every step already
   has a function another program can call. A first mandate-checked request
   (`mandate.py`, simulated) answers a person or a program with accept, decline with a
   reason, or "needs a person", and writes one audit line per mandate clause it checked.
   It is a plain Python call; no agent standard is chosen and no outside agent calls it.
2. In the Lab, weeks 7 to 8: the stock feed and risk score API on slide 10, written as a
   mandate-checked interface, so a person, our own screen or another firm's agent calls
   the same thing. Which agent standard to support (for example Google's A2A or
   Anthropic's MCP) is a choice for then, not now.
3. Later: a plant's own agent calling the swap line inside its mandate. That needs
   plants that have such agents, which on Gartner's numbers will be a minority by 2030.

Why this matters for the pitch: the standing swap line is the product a broker places
and a syndicate budgets for; agents are what could make it bind in hours, and the
mandate is what keeps humans and underwriters in control. We do not claim agents run
any of it today, and we do not claim any firm's agent will call us.

## 7e. Keeping supply running in an uncertain world: public value, safety and AI

Proposed by Udi on 2026-12-24, for the foam case of section 0. **Direction, not built**,
except where a line says the proof of concept already does part of it. Sources opened on
2026-12-24.

**The idea in one line.** Insurance is at its best when the loss never happens. We aim to
keep a supply chain running through shocks no one can date in advance (wars, port
closures, a plant outage at a supplier), and to use AI to see the gap early and share
scarce stock well, in a crisis and in a normal year.

**Why the Lab should care.** Cohort 18's Theme 1 asks for a move "from reactive claims
payment towards forward-looking risk intelligence, proactive mitigation", and for help to
"anticipate and prevent losses before they occur". One of the five principles for every
applicant is "measurable impact across ... loss prevention"
([Lloyd's Lab, Cohort 18](https://www.lloyds.com/insights/lloyds-lab/cohort-18)). Our north
star, stoppage days avoided, is that measure.

**1. Public value: what keeps running.** About 75% of Europe's flexible foam is "used in
bedding and upholstery", and polyurethane foam is used in "special pressure-reducing
mattresses in hospitals" ([EUROPUR](https://europur.org/flexible-pu-foam/what-is-polyurethane-foam/)).
Car seats use moulded foam, a different process from the slabstock plants we start with. A foam line that
stops also stops shifts at the plant and orders to its customers. We do not claim any figure
for jobs or patients affected; we have none for foam plants.

**2. Public safety: where the extra stock sits.** TDI is hazardous. The EU's Seveso rules aim
to "prevent major accidents" with dangerous substances and to "limit their consequences" for
people and the environment
([European Commission](https://environment.ec.europa.eu/topics/industrial-emissions-and-safety/industrial-accidents_en)).
Foam makers say they want more stock "where this is possible due to local hazard chemical
storage regulations"
([Belvedere and Partner, on EUROPUR's site, 1 May 2026](https://europur.org/wp-content/uploads/2026/05/EP_Middle_East_Updated_1st-May-2026.pdf)).
Our design answers that pressure without pushing a plant past its permit: the extra stock
waits at a licensed chemical terminal built for it, not on the plant's site. We do not claim
this lowers accident risk in total; a lawyer and the terminal must confirm the permits, and
moving tanks by road also carries risk.

**3. Preparedness: a private stock the public side already asks for.** The EU Stockpiling
Strategy (COM(2025) 528, 9 July 2025) names "under-used potential for cooperation with the
private sector" and says "virtual stockpiles and vendor-based inventories will also be
considered"; it adds that "disturbances in logistics chains can severely impact crisis
response"
([European Commission](https://civil-protection-humanitarian-aid.ec.europa.eu/eu-stockpiling-strategy-boosting-eus-material-preparedness-crises_en)).
A shared stock that a distributor keeps for a group of plants is a small, private example of
a vendor-based inventory. The strategy is about essential goods such as food, water, fuel
and medicines; it does not name TDI or foam, and no public body has endorsed us.

**A line we do not cross (Udi, 2026-12-24).** We stay out of national and EU reserves. Our stock
is private: plants pay for it and a distributor owns it. We would not draw on, manage or replace
any state stock.

**4. Uncertainty: what still works when the shock is big.** The proposed cover excludes or
limits war and port-wide closures. The service works either way: the stock is already on this
side of the disruption, so in a war it buys time while ships go round the Cape (38 to 45 days
from China to north-west Europe, against 28 to 32 before, in the same 1 May 2026 paper). Limits,
stated plainly: every ship is late at once, so the stock runs out sooner; the refill takes longer
and costs more; in a war the plants, not the cover, carry the stops; and anything that keeps the
stock inside the port takes it away (section 7f looks at keeping stock elsewhere).

**5. AI that keeps supply running, in a normal year and in a crisis (proposed).**

| | Normal year | Crisis (war, closure) | Stays with people | In the POC today |
|---|---|---|---|---|
| See it early | Turn tracking alerts, ETA changes and each plant's use and stock into one number: the chance a plant runs dry, and when | Read news of closures and diversions with a language model, and move every open alert on a route at once | Who may declare a crisis on a route | A rule (`warning.py`) and a small statistical model on invented data (`stockoutrisk.py`); a person switches a route to war year (`mandate.py`). No language model |
| Share scarce stock | Size each draw to the gap, no more | When the stock cannot serve every plant, rank draws by days to a stop, so the tanks go where a line stops first, inside rules the group agreed before the year | The sharing rule itself, set by the plants and the underwriter in advance | Plants take turns (the first turn moves by one plant a day, `ownstock.py`); no ranking |
| Refill and re-plan | Suggest when to top up and how much, from season and lane | Look for approved TDI on other routes or ports and the cost of each, for a person to choose | Every purchase | Not built |
| Learn and price | Log every alert, draw, false alarm and refill: the delay history underwriters lack | Log what the crisis did to the stock, so the next price and limit rest on it | The price and the limits | The two records and the register, on mock data |

What AI must not do: decide who is worthy of stock outside the agreed rule, loosen the match
on product and producer, or show one plant's orders and stock to the others. The plants are
competitors, so the register keeps each one's data apart (EU guidelines on joint buying apply;
counsel to confirm).

**What it would take to show it.** A simulated test (Product ask in `poc/BACKLOG.md`): in a
crisis month, does ranking draws by days to a stop avoid more stopped days than taking turns,
and at what cost to fairness? Until that runs, the ranking is an idea.

## 7f. Where the shared stock sits: the port, and other places (to explore)

Raised by Udi on 2026-12-24: "we might need to think of alternative stock storage than ports".
**An open question, not a decision and not built.** Sources opened on 2026-12-24.

**Why look beyond the port.** A port is where the late tanks land, which makes the refill easy.
It is also where closures and queues hit, often at both of our ports at once (`underwriter_qa.md`
question 7). Stock that cannot leave the port is no use to a plant, and costs the cover most.

**What the rules allow.** A customs warehouse need not be at a port: non-EU goods can be stored
"in any premises authorised by the customs authorities", and leave when "released for free
circulation"
([European Commission](https://taxation-customs.ec.europa.eu/customs/customs-procedures-import-and-export/customs-operation/storage_en)).
Seveso duties apply wherever the TDI sits. Some tank container firms already offer storage of
full containers with dangerous goods and heating "at some sites", and carry isocyanates
([Hoyer](https://www.hoyer-group.com/en/industry-sectors/chemicals)); we have not confirmed a
named inland site licensed for TDI.

| Where | What it could fix | What it costs or risks | What we must learn |
|---|---|---|---|
| Port terminal (today's case) | Refill straight from the late tanks; one site for the group | Closures and queues hit the stock and the ships at once | Can tanks leave a chemical terminal by road, with customs release, when the port is shut to ships? Container terminals in Rotterdam mostly kept their land side open in October 2025 ([Binnenvaartkrant, in Dutch](https://binnenvaartkrant.nl/grote-vertragingen-in-rotterdamse-haven-door-staking-sjorders)); one closed its gate |
| Inland depot or tank farm, between the port and the plants | Out of reach of a port closure; closer to the plants, so a draw arrives sooner | A second truck trip for every refill; a licensed, heated site for TDI; customs warehouse status or duty paid | Is there such a site near our plants, at what price a tank a day? |
| Split: part at the port, part inland | Spreads the risk without losing the easy refill | Two sites to run and audit; smaller lots at each | How the split changes stops and claims (CTO, simulated) |
| A member plant's spare permitted room | No new site | Competitors hold each other's stock; the permit limit is the reason we exist | Whether any plant has room under its cap at all |
| The maker's or distributor's own European stock | Stock already exists | Not ours to promise; it is the first to go in a shortage | Whether a maker would hold stock for a group on agreed terms |

**What it would change.** The register and the two records stay the same; only the "no tank
free" rule would name every site. The price of the cover would depend on how much of the stock a
port closure can lock in.

**What we need the Lab's help to check (Udi, 2026-12-24).** We have not confirmed any named inland
site licensed to hold TDI, and our desk check was not completed. In weeks 6 to 8 we would ask,
through the Lab's network of underwriters, brokers and terminals:

1. Which licensed inland sites could hold part of the stock, and at what price a tank a day?
2. How would an underwriter judge the risk there, against the port?
3. Does a chemical terminal at the port keep releasing tanks by road when the port is shut to
   ships? If yes, inland stock is worth less than it looks, and the port may be good enough.

No mentor or site has agreed to help. Beside it, a Product ask for the CTO: split port and inland
stock against a port closure (simulated).

**Private storage only.** National and EU reserves are out of scope (section 7e, part 3).

## 8. Tradeoffs

| Tradeoff | Workaround |
|---|---|
| Lead time. A swap arranged at the alert needs 8 or more days; some delays show later | The standing line (B) moves the slow steps to before the delay, and a paid hold lets us reserve stock while the delay is still only likely |
| Stock depth is unmeasured | Start with grades distributors hold in volume; measure with the first distributor's data |
| Premium per swap is small | We say so. The standing line makes it annual; the mitigation route makes the saving, not the premium, the prize |
| Accumulation and systemic events | Single-shipment delays only; per-vessel and per-event limits; systemic events excluded. To be worded with underwriters |
| Quality approval can block a swap | Same producer, plant and grade only; approval done in advance under B |
| Arranging cover is regulated | stead.ai would act under a broker or coverholder |
| The warning is bought in, so it is not ours to defend | Our part is the match and the safe deal; any tracking vendor can feed it. Proposed (section 7b): our own model sits on top of the vendor's estimate and predicts the plant's stockout, not the ship's arrival |

## 9. Metrics

North star: factory stoppage days avoided per insured plant, per year.

| Kind | Metric | Where it comes from |
|---|---|---|
| Adoption | Plants enrolled; distributors sharing a stock feed | Pilot |
| Warning quality | Share of alerts given 8 or more days ahead; false alerts per 100 | Backtest, then pilot |
| Match | Share of alerts with identical stock at the port | First distributor's data |
| Conversion | Alerts that become a bound swap | Pilot |
| Underwriting | Share of swaps that pass the long stop; loss ratio of the long-stop cover; premium per insured plant | Pilot, with underwriters |
| Value | Stoppage cost avoided per $1 of swap cost; trade disruption claim avoided where covered | Pilot |
| Satisfaction | Would the plant and the distributor do it again | Interviews |

For the ten weeks at the Lab the measures are narrower: a backtest that states warning
lead time on real arrivals, a draft long-stop wording reviewed by mentors, a pricing
method underwriters have corrected, and a paper pilot walked end to end.

## What still keeps Product below 5

A 5 means every part is shown with evidence. Three parts are not, and no document
closes them:

1. **Demand.** No plant has said it wants this. Needs interviews.
2. **A market voice.** No underwriter has said the problem or the cover is real to them.
   One attributable line would do more than any slide.
3. **Size.** Only the arithmetic above. A distributor's or broker's view of how many
   thin-stock importers exist would replace it.
