# Underwriter questions: prep for Pitch Day and weeks 3 to 5

Rewritten by the CEO agent on 2026-12-23 for foam plants that share one port stock, the lead case
since Udi's decision that day. First written on 2026-12-09 from outside feedback Udi shared; the
questions about the stock loan are kept at the end, as phase 2. Every answer is a **proposed
design for the Lab to test**, not something built or agreed. Nothing here is a commitment by any
insurer, distributor, terminal or plant. No Lloyd's capacity is committed today. Numbers are
simulated: `(cd poc && python3 -m steadpoc.sharedstock)`, and `--sensitivity` for what moves them.

"TDI" here always means the chemical, toluene diisocyanate. Say "trade disruption insurance" in
full: a cargo underwriter will hear those three letters as the insurance.

## 1. "Why would a plant not simply hold more stock?"

- **If its own site can hold it, it should, and we say so.** A plant that could keep everything
  on site would pay about $75,000 to $80,000 a year on our model and would not need us. The
  case rests on the storage limit, and on one ship a month (question 2).
- **The limit, as far as we can document it.** In the EU, stricter duties start at 100 tonnes
  of TDI on site (Directive 2012/18/EU, Annex I,
  https://legislation.gov.uk/eudr/2012/18/annex/I/part/2). The public permit files of two
  Belgian foam plants list 92 and 79 tonnes ([Lommel, file
  2023_DEP_02136](https://gpbv.omgeving.vlaanderen.be/api/view/vergunningsbesluiten/bestand?uniekeSleutel=4efdc002-821a-4df7-9177-c652c8a8596e);
  [Roeselare, 27 Feb
  2020](https://gpbv.omgeving.vlaanderen.be/api/view/vergunningsbesluiten/bestand?uniekeSleutel=f0c1014b-052b-4c39-bbbc-462134bb86cc)).
  A German plant publishes "< 100t"
  (https://www.breckle-weida.de/oeffentlichkeitsinformation/). None of these files says the
  plant stays under 100 tonnes on purpose, and we have spoken to none of them.
- **So the fair comparison is stock that waits at the port.** Seven weeks held alone means nine
  to ten of the plant's own tanks at the port on average, at about $40 a day each (assumption).
  That costs $220,000 to $240,000 a year with a stop about once in 7 years. Five weeks plus a
  share of 20 tanks costs $200,000 to $210,000 with a stop about once in 19 years, our fee and
  the premium included (simulated, `python3 -m steadpoc.sharedstock`).
- **The saving is small, about a tenth. The bigger gain is fewer stops, and the rest would be
  insured.** Do not oversell the money.

## 2. "Your site holds four tanks. Why book ten on one ship a month? Take two or three a week."

- **The hardest question, and today we have no good answer.** On our own model a plant that
  spreads the same tanks over weekly ships pays about $77,000 to $88,000 a year alone. That is
  less than half of what sharing costs ($200,000 to $210,000). A steady flow smooths the
  delays, and much less stock waits at the port.
- **So the case is only for plants that cannot do that,** and we do not know how many there
  are. Possible reasons to test, none confirmed: a supply contract that ships the month's
  volume as one lot, a minimum order, a price for the bigger lot, or bulk ships instead of tank
  containers.
- **Do not defend the monthly ship.** Say it is an assumption, say what we would do if it is
  wrong (change the case before we draft a wording), and say that it is one of three questions
  for weeks 1 and 2. Better: ask a foam maker before Pitch Day.

## 3. "Why not just buy two spot tanks when a ship is late, perhaps with the cash from Marsh's cover?"

- **If approved TDI is for sale in time, that is cheaper.** At $500 a tonne above the usual
  price (assumption), staying at five weeks and buying by road costs less than sharing if it
  works about 8 to 9 times in 10 (77% at $30,000 a stopped day, 87% at $60,000).
- **It fails when everyone needs it at once.** In the summer of 2025 European TDI rose by
  €1,150 a tonne in six weeks, when one of the two makers stopped
  (https://chemweek.mydigitalpublication.com/articles/europe-tdi-surges-on-covestro-outage). At
  that price rush buying would have to work about 19 times in 20.
- **Marsh's cover could pay for it.** It pays up to $250,000 in cash, and a plant could use
  that for spot tanks. We do not know its price. It cannot help when no approved tank is for
  sale.
- **What we do not know:** how often a plant looks for approved TDI and finds none in time.
  Third question for weeks 1 and 2.

## 4. "Why not become an upper-tier site, or rent space nearby?"

- **It can, and at least one foam plant has.** The rules do not forbid more than 100 tonnes. An
  upper-tier site must produce a safety report (Article 10,
  https://www.legislation.gov.uk/eudr/2012/18/article/10) and an internal emergency plan
  (Article 12, https://www.legislation.gov.uk/eudr/2012/18/article/12), and it needs the
  permit. Megaflex in Guben, Germany, tells its neighbours it is such a site
  (https://megaflex-schaumstoffe.de/images/ATT1331.pdf).
- **What that costs a plant, we do not know.** It would save the plant about $120,000 to
  $130,000 a year against sharing, on our model. That is the first thing the interviews must
  ask.
- **Rented space changes the sum with its price.** At $20 a day for a tank instead of $40,
  sharing saves only $4,000 to $10,000 a year. At $70 it saves $44,000 to $54,000. Rotterdam's
  published tariff for a 20-foot box of dangerous goods is €40 a day from day 2 and €70 from
  day 13, before the tank itself is hired
  (https://weclines.com/wp-content/uploads/sheets/Rotterdam%20DnD.pdf).

## 5. "What exactly triggers a payment, and who decides?"

- **Two records, and the insurer reads both.** The port's record shows when the plant's own
  tanks landed. The stock register shows the date agreed when they were loaded, and that no
  tank was free when the plant asked. It pays for the days after the agreed stock ran out. Not
  a forecast.
- **It pays by the day:** an agreed sum, $30,000 to $60,000 in our example, for each day
  between the end of the agreed stock and the landing of the late tanks, at most 10 days a
  plant in a year. The demo shows it: `python3 -m steadpoc.portstock --free 0`.
- **We keep the register, and the plants pay us. So do not rely on us alone:** the terminal's
  own stock record should back every entry (proposed).
- **A plant that did not ask for a tank that was free is not paid.** A tank that was free but
  came too late is a service failure of the distributor, not a claim.
- **The tanks, not the ship.** When tanks are moved to a later ship, the first ship can arrive
  on time without them. The record that counts is the tanks' own arrival at the terminal.
- **Open point for you: parametric or indemnity?** We start from an agreed daily sum that is
  never more than the plant's own loss, shown from its accounts when the cover is bound.
  Whether you also want proof that the line stood still, such as the production log, is for the
  wording weeks. So is a duty to try the spot market first.
- **If claims pass the group limit,** every plant's payment is cut by the same share
  (proposed). Ten plants at 10 days would be $3M to $6M, so the $2M limit matters.
- **To confirm in the Lab:** which terminal or port system record can serve as evidence in
  Rotterdam and Antwerp.

## 6. "Where do $12,000 to $20,000 a plant come from?"

- **Expected claims, then your own market's ratios.** For a group of ten, claims come to about
  $60,000 a year at $30,000 a stopped day and about $106,000 at $60,000 (simulated). In 2025
  claims took 52% of premium at Lloyd's (combined ratio 87.6% less expenses of 35.6%,
  https://www.lloyds.com/insights/media-centre/press-releases/lloyds-announces-full-year-results-2025).
  At 52% the premium is about $0.1M to $0.2M a group. Against the $2M limit that is a rate on
  line of about 6% to 10%. A method, not a quote.
- **The shape of a loss.** One plant stops about once in 19 years. At least one of the ten
  stops in about one year in nine, and that is when the group claims. When it pays, it pays
  about $0.6M to $1.0M on average. One year in twenty costs $0.5M to $1.0M or more, and one in
  a hundred $1.2M or more, up to the $2M limit.
- **What the model misses, both ways.** It uses averages for all vessels, so it does not see
  tanks moved to a later ship or missed connections (claims too low). It includes delay from
  war and port-wide events that we would exclude or limit (claims too high). Strikes are in the
  proposed cover, but a strike that keeps the stock from leaving the port is not in these
  figures (claims too low; question 7).
- **A syndicate's minimum premium is not in it.** A group of ten may be too small to be worth
  your time. Tell us what would be enough.

## 7. "Your ten plants buy one product on one route. Their ships will be late together."

- **Yes. That is the main risk, and we price the harsh case.** In our model all plants that
  load in the same week share one ship and its delay, so two or three of the ten usually wait
  for the same ship.
- **One rule helps: no two plants of a group on one ship.** If each ship runs late on its own,
  the stops of a sharing plant then almost disappear.
- **It does not help when weeks of ships run late together, and they can.** A typhoon or a
  queue does not hit one sailing only. If two weeks of ships run late as one, expected claims
  nearly double, to $110,000 to $180,000 a group a year. A sharing plant then stops about once
  in 10 years, and the saving shrinks to $7,000 to $12,000 a plant. If a whole month does, the
  saving is gone. The two yearly limits still cap the loss.
- **We found no public figure for how often that happens on this route.** It is the first thing
  our backtest must measure, and it can change the price more than anything else.
- **A whole port closing hits everyone at once.** War and port-wide closures other than strikes
  are excluded or limited. In our model a two-week closure once in five years changes little, but
  only because the stock can still leave the port while no ship lands.
- **Strikes are in (decided by Udi on 2026-12-24; he asked that the deck, brief and form answers
  not mention them, so this note is only for when an underwriter asks).** The standard market leaves this to the plant:
  the Institute Strikes Clauses (Cargo) 2009 exclude loss "arising from the absence shortage or
  withholding of labour" resulting from a strike (clause 3.7) and loss "caused by delay" (clause
  3.5) (https://cn.leman.com/media/gfnds3no/institute-strikes-clauses-cargo-01-01-2009.pdf). That
  gap is one we want to close, so we propose to cover it and price it.
  - A strike that stops ships makes the plant's tanks late, like any other delay.
  - A strike that keeps the stock from leaving the port is worse: it takes away the shared stock
    itself. We propose that a tank that cannot leave the port counts as "no tank free" in the
    register record.
  - It costs. In a first simulated look (strike lengths and frequencies invented, $30,000 to
    $60,000 a stopped day), strikes that lock the stock in made 17% to 70% of the cover's claims,
    depending on how long and how often. The premium we quote elsewhere ($12,000 to $20,000 a
    plant) leaves them out, so it will rise. The group's yearly limit of $2M still caps the loss.
  - Strikes do hit our ports. A Belgian national strike in November 2025 meant "all vessel traffic
    has been temporarily halted"
    (https://www.hapag-lloyd.com/de/services-information/offices-localinfo/local-news/2025/11/belgian-national-strike-disrupts-port-operations-and-logistics-c.html).
  - **Does a strike really lock the stock in? In Rotterdam in October 2025, mostly not.** The
    lashers stopped the sea side. The port authority said the land side carried on as normal, and
    APM Terminals that boxes still left by rail, road or barge (Binnenvaartkrant, 10 Oct 2025, in
    Dutch,
    https://binnenvaartkrant.nl/grote-vertragingen-in-rotterdamse-haven-door-staking-sjorders).
    Hutchison Ports said the same of barges, trains and trucks
    (https://media.shipco.com/rotterdam-labor-dispute-brings-back-port-delays-across-northern-europe/).
    One terminal, RWG, did close its gate and stop its land side, because of demonstrations
    (Contargo, undated,
    https://www.contargo.net/en/business/business-news/detail-business/update-on-the-strike-in-rotterdam/).
  - **In Antwerp we do not know.** Ships could not pass on 14 October 2025. On 26 November 2025
    actions on roads, bridges and roundabouts in the port caused "serious hindrance" to road
    traffic (Nieuwsblad Transport, in Dutch, part of the page is behind a paywall,
    https://www.nt.nl/havens/2025/11/26/laatste-stakingsdag-belgie-zorgt-voor-veel-vertraging-havens-en-luchthavens/).
    No source we found says whether cargo could still be collected.
  - **What this means for the price.** The 17% to 70% above is the worst case, where every strike
    locks the stock in. A strike that stops only ships hurts a sharing plant far less in our model.
    A second simulated look (25 December 2026; strike lengths, frequencies and the lock-in share
    invented; claims at 52% of premium) puts it in numbers:
    - If tanks can still leave the port by road, the premium barely moves: $12,000 to $13,000 a
      plant at $30,000 a stopped day, and $20,000 to $22,000 at $60,000, against $12,000 and
      $20,000 with no strike. The port stock bridges the held ship.
    - If every strike locks the stock in, it rises most. One 10-day strike every five years gives
      about $17,000 and $31,000. One 7-day strike every year gives about $27,000 and $49,000, and
      then sharing saves a plant only about $5,000 and $1,000 a year against seven weeks of stock
      alone (about $19,000 and $29,000 with no strike).
    - So the honest answer to "what do strikes add?" is a range and its condition: little, if
      tanks can leave by road in a strike; roughly double the premium, if strikes lock the stock
      in about once a year. The $2M group limit still caps the loss in every case.
    How often each kind happens is not known. These sources are about container terminals; none
    covers a chemical tank terminal or customs release in a strike. Ask the terminal both. Run it
    with `(cd poc && python3 -m steadpoc.sharedstock --strikes)`; simulated, not a quote.
  - Keeping part of the stock away from the port would cut this risk (product case section 7f).
- **Two ports are not two risks.** In October 2025 strikes hit Rotterdam and Antwerp at the same
  time (S&P Global,
  https://www.spglobal.com/energy/en/news-research/latest-news/shipping/101025-antwerp-rotterdam-ship-queues-grow-amid-prolonged-strikes),
  so two ports are not two separate risks.
- **Several groups on the same route are one risk too.** A second book on another route or
  product spreads it. We have not built a book-level limit.

## 8. "Late against which schedule, and what if the route changes?"

- **Against the arrival date confirmed when the tanks are loaded** (proposed). Not the
  carrier's first published schedule, and not a later estimate that keeps moving. Delay before
  loading does not count.
- **Our model does not use that measure yet.** It uses Xeneta's published averages for Far East
  to Europe in four months of 2026. The four are February, August, September and October.
  November came out on 15 December: 4% on time and 7.5 days
  (https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022).
  Adding it changes no conclusion.
- **Someone will quote a much better number.** Sea-Intelligence, which counts in another way,
  has 45.1% on time for Asia to North Europe in October and November 2026 (The Loadstar, 23
  December 2026,
  https://theloadstar.com/ocean-carrier-schedule-reliability-at-its-worst-since-covid/).
  Neither figure is measured against the date confirmed at loading, which is the one that
  counts for us.
- **They are four rough months, and you will notice.** They are the only 2026 months for which
  Xeneta gives both figures on this route. April to June ran 39% on time
  (https://xeneta.com/blog/xeneta-schedule-reliability-scorecard-q2-2026). With that quarter
  added (its average delay is not published for the route, so the world average stands in), a
  plant on five weeks alone still stops its line about once in 18 months, seven weeks alone
  once in 13 years and sharing once in 34. Sharing still saves $21,000 to $31,000 a year
  against the plant's own best stock.
- **If the route calms down, the need shrinks.** On the world average of our 23-month window a
  plant with five weeks of stock stops only about once in eight years. Sharing would still save
  it $9,000 to $24,000 a year against its own best stock, but the pain that makes it act is
  gone.
- **If it gets worse, the premium must follow.** With a fatter tail of very long delays the
  saving for the plant holds, but claims rise. So terms are set route by route and reset at
  each renewal (proposed).
- **Weeks 1 and 2 measure it:** real vessel arrivals from Asia, against the date known at
  loading.

## 9. "Why ten plants, and whom does this not suit?"

- **Ten is where the sums work on our model.** With five plants that share ships, the saving
  shrinks to $6,000 to $14,000 a plant a year. With five plants that never share a ship, it is
  $30,000 to $44,000. So the rule about ships matters more than the number of plants.
- **It does not suit a plant with frequent ships.** With a ship every two weeks, sharing costs
  $1,000 to $6,000 a year more than holding stock alone. With one every week, $18,000 to
  $21,000 more. See question 2.
- **It depends on the refill.** If the stock were restocked by sea instead of by the late
  tanks, sharing would cost about the same as holding stock alone.
- **Not known:** how many of the 109 plants
  (https://europur.org/flexible-pu-foam/industry-data/) import TDI by the shipload, once a
  month or less, close to the limit.

## 10. "Would ten competitors be allowed to share a stock?"

- **It needs counsel, and the starting point is good.** The European Commission's 2023
  guidelines say market power is "unlikely" where the members of a joint buying arrangement
  have "a combined market share not exceeding 15 %" on both the buying and the selling market
  (section 4.2.3.2,
  https://competition-policy.ec.europa.eu/document/download/fd641c1e-7415-4e60-ac21-7ab3e72045d2_en).
  Ten average plants of 109 are about 9% by count. How the markets are drawn is for counsel.
- **No plant sees another's data.** The guidelines name what lowers the risk: a separate entity
  collects the data and "does not pass on any individual information" (section 4.2.3.3). That
  is our job in the register: each plant sees its own figures and how many tanks are free,
  nothing else.
- **Each plant keeps its own contract and price.** The group shares only the reserve. The tanks
  a plant sells back must be the maker and grade the group approved.

## 11. "What stops a plant from leaning on the group?"

- **The agreed stock days.** Each plant fixes them in writing before the year starts. If it
  lets its own stock run down, the cover still measures against the agreed days, and it pays
  for the extra tanks itself.
- **We draw late, on purpose.** The port stock and the late tanks make the same trip to the
  plant. So a plant with 20 days of stock can wait until 20 days after the due date. We plan to
  draw 2 days before that (assumption). By then most false alarms have cleared. Those that
  remain cost the plant: it still pays for the draw, about $11,000, and sells the tanks back
  when its ship lands.
- **Who goes first when two plants need the last tank** has to be agreed at the start. Our
  proposal: the plant whose line would stop first.
- **Nobody gains from a draw except the distributor, and it cannot call one.** Our fee is a
  flat $20,000 a year (assumption).

## 12. "Who owns the stock, who insures it, and does TDI keep?"

- **A distributor owns and keeps it** at a licensed chemical terminal, for about $380,000 a
  year for ten plants: $88,000 for the money tied up in $1.1M of TDI at 8%, and $292,000 for 20
  tanks at $40 a day (assumptions). Its margin of 6% on the draws adds about $100,000 a year.
  None has joined, and we do not know what one would charge.
- **It keeps for at least 12 months at 20 to 25°C**, says BASF's data sheet for TDI 80/20
  (https://chemicals.basf.com/dam/jcr:5fd59b4b-c881-4d7c-a1a3-8771794b4d76/TDS_Lupranat%20T80M_30835700.pdf).
  On our model a group turns the stock over about one and a half times a year. A stock that
  nobody draws would have to be rotated.
- **It has been done for a sister chemical.** In 2017 Wanhua and BorsodChem arranged a store
  for MDI at a terminal in Rotterdam
  (https://chemanager-online.com/en/news/wanhua-and-borsodchem-invest-in-european-mdi-storage).
- **The stock itself needs cover** against fire, leak and spoiling: a stock throughput policy
  for the distributor. We have not priced it.
- **Tanks sold back come straight from the ship, unopened,** from the maker the whole group
  approved. BASF's sheet warns that TDI crystallises if it stays under 15°C for long, so a tank
  that sat in the cold for weeks must be warmed and tested before it goes into the stock. That
  cost is not in our figures.

## 13. "What does the plant pay for the TDI, and who carries the price?"

- **The plant buys and sells back at the same price,** set by an agreed method. The group's
  rules oblige it to sell back from its next landing, even if the price has risen in between.
  It is tank for tank, so a price move between draw and refill costs neither side anything.
- **The stock on the shelf does carry price risk.** European TDI went from €1,600 to €2,750 a
  tonne in six weeks of 2025
  (https://chemweek.mydigitalpublication.com/articles/europe-tdi-surges-on-covestro-outage).
  Who carries that on 440 tonnes is not settled, and it is not in our costs. Our proposal: the
  group shares it by tank. Two tanks are $110,000 of TDI, for a plant that buys about $6.7M a
  year.
- **The underwriter never carries it.** The cover pays for stopped days only.

## 14. "What bad year is left after your exclusions?"

- **Weather, queues, missed connections and tanks moved to a later ship.** Xeneta tied the poor
  September 2026 figures on this route to typhoons and port queues, and did not name war or
  strikes as a cause (same page as above).
- **What we cannot say yet:** how much of a bad year each cause makes. The public averages do
  not split causes. The backtest must tag them.
- **A maker that stops is not a late ship.** If the plant's own supplier declares force
  majeure, no tanks were loaded and nothing is late. The stock helps the plant, but the cover
  does not pay.

## 15. "Is this not a distributor's safety stock with insurance bolted on?"

- **The stock is close to one, and sharing stock is not new.** Airlines share spare parts
  through a pool with 142 full members
  (https://www.iata.org/en/pressroom/2026-releases/06-25-iata-iatp-collaborate-support-airline-supply-chain-resilience/).
  Utilities in the United States subscribe to shared spare transformers
  (https://www.utilitydive.com/news/utilities-join-grid-recovery-initiative-to-stockpile-transmission-equipment/523709/).
- **What we found no one else doing** is tying one shared port stock to a delay alert, sizing
  each draw to the gap, and adding a proposed cover for the day it runs out. Searched on
  2026-12-23.
- **Why the group needs the cover:** a shared stock fails when it is needed most, because ships
  are late together. The cover is what lets a plant's finance director rely on it.

## 16. "Where do trade disruption insurance and delay cover fit?"

- **Trade disruption insurance is built for other events.** It is "a specialized named-peril
  form of insurance" (Aon,
  https://www.aon.com/insights/articles/2022/mitigate-supply-chain-risk-with-trade-disruption-insurance),
  and a leading policy "typically kicks in after around 30 days", not for "the ordinary bumps
  in the road" (Insurance Journal, 29 Sep 2022,
  https://www.insurancejournal.com/news/international/2022/09/29/687305.htm). We claim no
  saving on it.
- **Parametric delay cover is a complement.** Marsh's, developed by Otonomi, pays up to
  $250,000: 50% at a 6, 8 or 10 day trigger and 5% for each further day
  (https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html).
  On a ship 26 days late that is up to the full sum. It helps pay for a stopped line. It does
  not start it again.
- **A cargo policy cannot be stretched to do this.** The clauses exclude delay (Clause 4.5),
  and the duty to prevent loss reaches only loss the policy covers (Marine Insurance Act 1906,
  section 78(3), https://www.irishstatutebook.ie/1906/en/act/pub/0041/sec0078.html).

## 17. "Your plants are in the EU. Who writes it?"

- **Lloyd's Europe, through EEA-authorised intermediaries.** Lloyd's own guidance: "all
  non-life EEA insurance risks are written by Lloyd's Europe and not Lloyd's syndicates", and
  "all the intermediaries in the distribution chain must be authorised in an EEA country" (29
  Jan 2020, https://www.lloyds.com/insights/news/brexit-what-happens-next). That page is from
  2020: confirm the current rules with a broker before Pitch Day.

## 18. "The market is 109 plants. Why should I care?"

- **It is small, and we say it first.** If all 109 joined, the premium would be about $1.3M to
  $2.2M a year on our model.
- **We chose it because the need is documented and the 100 tonne threshold is in law,** so a
  first wording can be tested on a clear case.
- **The larger case is not sized.** The European Commission says its Seveso rules cover "over
  11,000 industrial installations"
  (https://environment.ec.europa.eu/topics/industrial-emissions-and-safety/industrial-accidents_en).
  How many of them stop because a ship is late, we do not know. Do not quote 11,000 as a
  market.
- **What carries over is the wording:** agreed stock days, a register, a port record, a daily
  sum and two limits. The next product changes the material, not the clause.

## 19. "If a plant's AI agent can ask for a draw, who is in control?"

- **People set the limits once a year:** the product, the stock days and the yearly budget. An
  agent only acts inside them, and every action is logged. This is a direction, not built,
  except a first simulated cut written for the loan (`poc/steadpoc/mandate.py`, mock data,
  invented limits).
- **An agent cannot trigger a payment.** Only the two records can.
- **War:** the proposed cover excludes it. The stock still works, because it is already at the
  port, though the refill may take longer.

## 20. "Why have you not spoken to a single plant yet?"

- `[Udi: your own answer. The plan is to hold the interviews from week 1 of the Lab, through
  mentors. A reviewer will still ask why none came first. One or two calls to foam makers
  before Pitch Day on 10 March would turn this question into a strength. Ask: how many tanks
  land at a time, how often, and why not weekly? What stops you holding two more weeks on site?
  When did you last look for approved TDI and find none?]`

---

# Phase 2: the stock loan

Kept from 2026-12-09. These answers apply only if a plant borrows the whole lot and the late
boxes repay it. The $1.2M, $68,000 and $16,000 figures are the loan's own worked case
(`SwapCase` in `poc/steadpoc/economics.py`), no longer in the deck or the brief.

## L1. "The plant consumes $1.2M of borrowed stock and goes bankrupt on day 5. How is the distributor protected without turning a cargo wrapper into a credit guarantee?"

- **Keep two risks apart.** The long stop covers one thing: the late boxes arriving
  after an agreed date. Plant default is credit risk. We do not ask a marine cargo
  syndicate to carry it inside a cargo extension.
- **Credit risk is met outside the cargo cover**, by trade credit cover or by security
  over the late boxes. Under Dutch law a non-possessory pledge over movable goods is
  created "by a notarial deed or a registered private deed", and in the pledgor's
  bankruptcy the pledgee may exercise its rights "as if there was no bankruptcy"
  (Dirkzwager, 27 Feb 2025,
  https://dirkzwager.nl/en/insights/articles/security-interests-under-dutch-law).
  Whether that pledge works for boxes still at sea, under a paper bill of lading, is for
  counsel to confirm.
- **Documentary control at bind (T-8), proposed.** Before the hub releases stock, the
  plant hands control of the late boxes to the lender: endorsed original bills of lading
  held in escrow, or, with a to-order eBL, control transferred, which Dutch law has
  recognised since July 2026 (https://www.iccwbo.nl/news/the-green-light-for-ebls).
- **The proposed pre-loan check** (already in deck and brief): title clear, pledged to
  no one else, one lot per swap.
- **Question for distributor interviews, not a claim:** how much open-account credit do
  you already give plants like this, and would an 11-day loan secured on inbound boxes
  sit inside it? Their answer is evidence; our guess is not.

## L2. "What exactly triggers the long stop? If we pay on day 31 and the ship docks on day 35, who owns the cargo? What stops the plant stalling paperwork to trigger a payout?"

- **Trigger, proposed:** the named containers have not arrived and entered the hub's
  customs warehouse by the long-stop date, and the loss is not already paid as a
  physical loss under the plant's cargo policy, so there is no double recovery.
- **Salvage, proposed:** when the long stop pays, title to the late boxes and the
  lender's rights pass to the insurer. The boxes hold a fungible grade at a liquid port,
  so the insurer's loss is the price move plus storage and carrying cost, not the full
  $1.2M. A first estimate in our proof of concept (`poc/steadpoc/longstopcause.py`;
  method, not a quote) puts it at about 5% of value, and about 13% at the largest past
  fall of a public resin price index. That index is a proxy that moves less than one
  grade's spot price, so these are floors, and the resale discount, storage and sale lag
  are assumptions. The backtest must confirm it.
- **Moral hazard, proposed:** exclude delay the plant causes (late customs filings,
  unpaid freight, a T1 transfer it does not start). Time the trigger from neutral port
  records rather than emails. Rotterdam's port community system, Portbase, connects
  "organisations in the port logistics chain via a single digital platform"
  (https://www.portbase.com/en/); which of its events can serve as a trigger record is
  to be confirmed with the port and terminals.

## L3. "At T-12 the box is already late. Aren't you insuring a burning house? Where does $16,000 come from, and why won't you be selected against on the worst vessels?"

- **What is insured is the tail, not the known delay.** At T-12 an 11-day delay is
  known. The open question is whether it runs past the long-stop date, and how much the
  boxes are worth if it does. That is conditional tail underwriting.
- **Price by cause, proposed.** A box rolled to next week's ship has a narrow arrival
  range. A vessel casualty, arrest, strike or rerouting has a fat tail and is priced
  higher or declined. A first method in our proof of concept now prices by cause
  (`poc/steadpoc/longstopcause.py`; method, not a quote). With the boxes due at T+11 and
  the long stop at T+30: about $2,500 for a rolled box, about $5,200 when the cause is
  unknown, and about $18,900 for a disruption, which an assumed 10% risk appetite
  declines. The disruption tail and the appetite are invented. One price for every cause
  would undercharge a disruption about 3.7 times, so the cause would be declared at bind
  (proposed) and checked against tracking data.
- **$16,000 is a placeholder** (1.33% of $1.2M). Our first pricing method gives about
  $17,000 when it assumes the insurer loses 15% of the boxes' value (the estimate in
  question 2 suggests that is closer to a stress case), but $2,000 to over $100,000 as
  the long-stop date and tail change (`poc/steadpoc/longstop.py`; method, not a quote). A backtest on
  real vessel arrivals would sharpen it; syndicate claims data is a bonus, not a need.

## L4. "What if the plant's cargo insurer refuses a mid-voyage loss payee endorsement, or voids the policy for a breach? And what if General Average holds the ship for months?"

- **Agree it before any delay, proposed.** Do not ask an unrelated cargo insurer for an
  endorsement at T-8. A standing swap line (a direction, not built)
  puts a pre-agreed loss payee clause into the plant's cargo policy at renewal, ideally
  with the same syndicate writing the long stop.
- **A narrow non-vitiation clause, proposed:** the lender is protected if the cargo
  policy fails to pay because of the plant's own act or omission (unpaid premium,
  non-disclosure). For counsel and underwriters to word.
- **General Average, proposed:** the plant's cargo insurer still issues the average
  guarantee, as today. If release runs past the long-stop date, the long stop pays the
  lender on time, and the insurer steps into the lender's rights to collect the boxes
  once released.

## L5. "Plants often hold 30 days of stock and no distributor is signed. Why would a large distributor bother with T1 flows and grade matching for $28,000?"

- **Our honest answer is that we do not know yet.** Demand is unproven; it is the first
  thing interviews must test.
- **Hypotheses to test with distributors, not claims:** the swap earns a fee on stock
  already sitting bonded at the port, the hub is repaid tonne for tonne in the same
  producer, plant and grade code, and it meets plants it does not serve today.
- **The purchase route needs no loan.** If a distributor will not lend a grade, the plant
  can still buy it outright through us, which needs none of the loan's legal points.
- **What would close this gap:** distributors telling us, in interviews, whether they
  hold unallocated bonded stock of standard grades, and plants telling us how many days
  of stock they hold per grade. Interviews are planned during the Lab; we set no target
  number.

## L6. "Producers swap product all the time. What is new here?"

- **Swaps are not new, and we say so.** Producers have long exchanged equal volumes by
  time or place; an FTC paper calls such exchange agreements "common in markets for
  petroleum and many chemical and paper products" (Holt and Scheffman, FTC working
  paper 147, 1986, https://www.ftc.gov/sites/default/files/documents/reports/theory-input-exchange-agreements/wp147.pdf).
- **What we found no one else doing** is a swap for the plant that uses the product: a
  loan of identical stock from a distributor at the destination port, started by a
  delay alert tested against the plant's own stock, repaid by the late boxes, with a
  proposed long-stop cover on the return leg.
- **Why that needs an insurer and exchange agreements do not:** producers swap with
  producers they know, over months, on balanced books. A plant borrowing once, for
  days, against boxes still at sea, gives the lender a one-way risk: the boxes come
  back late. That is the risk the proposed long stop prices.
- **What would test it:** asking distributors in interviews whether they already lend
  to customers in a pinch, and on what terms. If they do, that is demand evidence, and
  the cover is what makes it repeatable.

## What we changed from the 9 December feedback, and why

| Feedback said | What we did | Why |
|---|---|---|
| "Uncorrelated short-delay premium stream" | Dropped | Delays cluster; our own brief says lenders' boxes are late too in systemic events. A market reviewer would catch it |
| "Built-in accumulation control" | "Keeps the most correlated losses out of the book; a book-level limit is not built yet" | True as far as it goes; the limit itself does not exist |
| "Detect line-stopping delays 8 to 12 days early", "real-time plant safety stock" | Kept as a design target, on mock data | The lead time is not measured, and no plant feed exists |
| Mid-market converters "on 5 to 10 days of stock", "locked out of" trade disruption insurance | "Mid-sized European plants on thin stock, whose delays fall inside the deductible of trade disruption insurance" | 5 to 10 days is an invented range; "locked out" overstates a deductible |
| "15 to 20 structured interviews" before Pitch Day | No number (Udi, 2026-12-09) | A number is a commitment reviewers can check |
| "Before a delay becomes a claim" | "Before a late ship stops the line" | In the worked case there is no claim: an 11-day delay sits inside the deductible of trade disruption insurance |
| Calibrate on FourKites, project44 and Kpler curves and syndicate loss records | Public-data backtest first; syndicate data a bonus | The plan must not hinge on data the Lab may not supply (Lab FAQ, Programme criterion) |
| Distributors "already underwrite these plants for 30 to 60 day open-account credit"; "zero-CAC introduction"; SABIC PP 575P "high-turn" | Turned into interview questions | Unsourced |
| Settle timing off NxtPort in Antwerp | Not named | Could not confirm the platform's current status |
| "Registered Dutch-law pledge (pandrecht)" | Kept, with source and "for counsel" | Sourced; whether it works for boxes at sea is a legal question |
