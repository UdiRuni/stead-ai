# POC backlog

Top item first. The CTO/DEV agent takes the first open item each day. The CEO/Product
agent may add to "Product asks", which always come before "Engineering". Items under "Parked"
are not open.

## Product asks: the shared port stock (the lead case)

These come from `agents/LLOYDS_LAB_SCORECARD.md` and close gaps a Lab reviewer will score. Udi decided
on 2026-12-23 that a purchase leads, that the stock loan is phase 2, and that the lead case is foam
plants that share one stock of TDI (the chemical) at the port. Where an item also has loan-only steps
(long stop, collateral, loan papers, war-year loans), skip those steps. The loan items are parked
further down.

### Strikes are in the cover: reprice, and try stock kept away from the port (CEO, 2026-12-24, Udi in chat)

Udi decided that strikes are in the proposed cover (not named in the pitch materials). The published
premium ($12k to $20k a plant) leaves out a strike that locks the port stock in. (a) Done 2026-12-25
(`sharedstock.strike_prices`, see Done). (b) Done 2026-12-26 (`sharedstock.depot_study`, see Done).
New from (b): (b1) the plant's own tank containers waiting at the port (5 a plant sharing, 9.5 alone)
are not locked in by a strike in the engine; a real strike would lock them too, so every strike row
is kind to both ways of working, and kinder to seven weeks alone. Add it to `play` (own stock beyond
`site_days` cannot be used on a locked day) and rerun `--strikes` and `--depot`; (b2) a named inland
site licensed for TDI, its price a tank a day and the truck cost port to depot replace the invented
$40 and $50 (the Lab's help, Udi decided 2026-12-24); (b3) whether a permit lets ten plants' TDI sit
at one inland site (the same Seveso tiers apply there).
(c) Done 2026-12-25 (`World.strike_lock_share`, see Done). Was: split strikes into two kinds: ships stop but tanks still leave by road, and nothing leaves. In
Rotterdam in October 2025 the land side mostly kept working (one terminal closed its gate), so
"every strike locks the stock in" is the worst case. Report the premium for a range of shares between
the two; the real share is not known.
New from (a) and (c): (d) the strike grid and the share are invented; a terminal or distributor
interview should say whether tanks left by road in the 2025 strikes, and Lloyd's or a broker how
often a strike stops a big European port. (e) The $2M group limit is already reached in about 2% of
years at $60k a stopped day with no strike, and in up to about 4% with strikes; a limit study
(what limit keeps the 1 in 100 year inside it) belongs with step (d) of the shared port stock item.

### Crisis sharing: rank draws by days to a stop, or take turns? (CEO, 2026-12-24, Udi in chat)

Udi wants the pitch to show AI that keeps supply running in a crisis as well as in a normal year
(product case 7e on the PR 26 branch). Today plants take turns when the port stock is short
(`ownstock.py`). Test, simulated, after the current top ask: in crisis months (many ships late
together, a closure, the strike lock-in), does a rule that gives each tank to the plant closest to
a stop avoid more stopped days for the group than taking turns, and how uneven are the stops
between plants? Report stopped days, the cover's claims and the worst plant's stops, for both rules.
Why it matters for the pitch: it is the one AI claim in 7e we could back with a number; until then
the materials call it an idea.

- [ ] Product: the shared port stock, next (decided by Udi, 2026-12-23). The engine is on main
      (`steadpoc/ownstock.py`). The published case is on the PR 26 branch (`sharedstock.py`,
      `portstock.py`, `DrawCase` in `economics.py`): wait for the merge, do not redo it on main. Two
      AI test readers found what can sink it, so take these in order:
      (a) weeks of ships late together (`World.shared_weeks`, on main). If two weeks of ships run
      late as one, the saving falls from $17,000 to $30,000 a plant to $7,000 to $12,000 and expected
      claims nearly double; if a month does, the saving is gone. We found no public figure for Far
      East to Europe. Measure it on real arrivals (backtest step 2) or find a published weekly series.
      Why first: it moves the price and the saving more than anything else;
      (b) one ship a month. A plant that spreads the same tanks over weekly ships pays $77,000 to
      $88,000 a year alone, against $200,000 to $210,000 for sharing. Only plants can tell us whether
      they can do that (Udi's calls, then interviews). Meanwhile build the other design:
      every tank of every plant lands in one common stock (`one_common_stock`, first look: $86,000 to
      $97,000 a plant with our fee, before a premium). What premium, which limits, who owns what, and
      what if all ten stop at once. Do not put it in `docs/`: Udi decides first;
      (c) rush buying (`rush_buying_must_work`). It beats sharing if it works 8 to 9 times in 10. Add
      a chance of finding approved TDI that falls when the whole route is late;
      (d) size and fairness: 10, 20 and 30 tanks for 5 and 10 plants against claims and the worst year;
      plants of different size; a cap on one plant's draws; who gets the last tank;
      (e) done 2026-12-24 on main (`strike_study`, see Done). Still open: how often a strike would
      really lock port stock in (no source says whether warehouse goods can leave by road during a
      port strike; ask a distributor or terminal); after the merge, show the published case in
      `sharedstock.py --sensitivity` (the numbers are in the 2026-12-24 log entry); whether the
      proposed cover takes strikes in or leaves them out (CEO and Udi);
      (f) November 2026 (Xeneta via FreightWaves: 4% on time, 7.5 days) into the published case at the
      next monthly update. It changes no conclusion, but it moves the numbers, so change code, deck and
      brief together and tell the CEO agent first;
      (g) log live arrival forecasts, to count false alarms.

- [ ] Product: October and November 2026 from Sea-Intelligence into
      `data/schedule_reliability_monthly.csv` (October 46.6% and 6.34 days, via Tradlinx; November 48.2%
      and 5.86 days, via The Loadstar, 23 Dec 2026,
      https://theloadstar.com/ocean-carrier-schedule-reliability-at-its-worst-since-covid/). October
      alone breaks ten pinned phase 2 tests, so send the new figures as a "For CEO" note first. Also
      note the gap between the scorekeepers: 45.1% on time for Asia to North Europe in October and
      November (Sea-Intelligence) against 4% for Far East to Europe in November (Xeneta). Find out how
      each counts; a reviewer will ask.

- [ ] Product: shared hold across plants, next (asked by Udi via CEO, 2026-11-29,
      from the Mize comparison). First cut done 2026-12-09 (`steadpoc/sharedhold.py`,
      see Done). Still open: (a) a shared hold placed on the early signal (the
      triggered hold of `holds.py`), not only a standing one; (b) the real chance that
      one event delays every vessel of a group, from arrival data (backtest step 2);
      10% and 25% are invented; (c) a plant short on the shared hold falls back on
      open-market stock (the no-hold route in `holds.py`); not counted yet, so the
      short rows are a worst case for the hold alone; (d) whether plants would share a
      hold and a distributor would sell one, and at what fee (interviews). Plants on
      the same vessel never share (shown in the study).

- [ ] Product: how often a delay outruns stock, next. First cut done 2026-11-30 (see
      Done). Still open: (a) days of stock per grade from plants (Udi's interviews);
      the model cannot supply it; (b) the real shape of the delay tail from arrival
      data (backtest step 2), which decides the 30 day share; (c) a first market size
      line needs shipments a year per lane or grade from a public source; do not
      invent one.

- [ ] Product: war-year delay buffer, next. First cut done 2026-12-16
      (`steadpoc/warbuffer.py`, see Done). Still open: (a) per lane: no public source
      gives delay by trade lane, so the buffers are global; needs per-vessel arrivals
      (backtest step 2) or a lane figure the CEO can source; (b) the tail shape decides
      the 99% buffer (war periods 16 to 35 days for the same averages); one published
      delay distribution (a histogram of days late) would pin it; the CEO agent could
      look for one; (c) open the Sea-Intelligence October 2026 release (press room 425)
      and its correction (419) in a browser; the agent's fetch was refused on
      2026-12-16, so October rests on Tradlinx; (d) add box-level delay (rolled boxes,
      missed transhipments) once a source exists.

- [ ] Programme: backtest step 2, real vessel arrivals from open data (the first
      Engineering item below, moved up). Slice 1 done 2026-11-21: the AIS port call
      extractor (`steadpoc/portcalls.py`), tested on invented reports. Blocked next:
      the AIS download hosts are not reachable from the agent sandbox (see
      DATA_AUDIT.md, "Step 2 progress"). Next slices: (a) a real port definition with
      its chart source: anchorages done 2026-11-24 (see Done), berth areas still
      open, needs a sourced chart or port map of the container terminals; (b) run real files once a host is reachable or a file is put
      in the repo; (c) feed the call list into the backtest. Why: pull request 2 says weeks 1 to 3 "extend
      our backtest with real vessel arrivals"; a first cut before 17 Jan makes that
      line evidence, not a promise.

- [ ] Product: warning lead time, next. First cut done 2026-11-29 (see Done). Still
      open: (a) a sourced figure for how many days a purchase from bonded stock takes
      (order, payment, release); 3 days is an assumption; (b) done 2026-12-05, stock
      that frees before the line stops, as a second view in the study (see Done);
      (c) done 2026-12-01, `--warning` on the demo (see Done). New: (d) count the
      route deadlines back from the stop date, not from T (a plant with 5 days of
      stock and 3 days of warning really has 8 days); this needs the loan timeline
      (alert, match, bind, release) to say whether the lender's lot can leave after
      T, so check the brief's wording with the CEO first; (e) the same second view
      on the demo (`--warning 3` with a lot freeing after T), only if the video needs it.

- [ ] Product: paid hold on port stock, next (asked by Udi via CEO, 2026-11-29).
      First cut done 2026-12-02 (`steadpoc/holds.py`, see Done). Still open:
      (a) a fee level and hold length a distributor would accept (interviews; 0.25% of
      held value is invented); (b) whether loan papers (agreement, collateral check,
      long stop) can be done during a hold, so a converted hold binds as a loan on
      short warning; this decides whether holds help plants that cannot buy (question
      for underwriters and counsel); (c) done 2026-12-08, `--hold` on the demo (see
      Done); (d) the early signal's real error, from ETA revision history (DATA_AUDIT.md
      row D); sd 3 days is invented. New: (e) the T-7 market event in the demo is
      invented; a distributor interview should say how fast port stock of one grade
      really moves (days a lot stays unsold), which decides how often a hold matters.

- [ ] Product: purchase route, next. Slice 1 done 2026-11-22 (`steadpoc/purchase.py`)
      and (a) done 2026-11-23 (demo term sheet section), see Done. Still open:
      (b) replace the assumed 8% cost of capital and 30 holding days with
      figures a plant or a public source gives; (c) first cut done 2026-11-28 on a
      public proxy (see Done). Still open in (c): a polypropylene-only or European
      spot series that may be stored in the repo, to replace the proxy; (d) done
      2026-12-03, price-move shares on the demo term sheet (see Done); (e) done
      2026-12-04, price risk on the short-warning purchase sheet (see Done); (f) done
      2026-12-06, price risk in the lead time study (see Done). New: (g) a stress
      that is not the index's own worst month: one grade's spot price swings more,
      so the 100% "still cheaper" row needs a sourced grade-level fall before it
      may be quoted as more than a floor.

- [ ] Product: re-shop the hold before the bind, next. First cut done 2026-12-23
      (`steadpoc/reshop.py`, see Done). Still open: (a) every price, haul cost, lot
      turnover and hold fee is invented; a distributor interview should say whether a
      held price is locked, whether a hold fee is refunded on a move, and whether a lot
      is split for a smaller need; (b) a real feed (STOCK_FEED.md) would carry price and
      warehouse location, which the matcher does not read today; (c) the hold fee is a
      share of the stock's value even on the loan route, so it is large next to a
      lender's fee per TEU; a loan-route hold fee set on the lender's fee would change
      the loan column; (d) moves within one distributor (a cheaper lot at the same hub)
      are treated as a re-price, not a re-shop, and never move the hold; (e) the
      collateral check and deal pack are assumed to redo in 1 day after a move
      (`freeze_days`); counsel should say how long; (f) `--reshop` on the demo or the
      video, only if the CEO wants it on screen.

- [ ] Product: AI across the swap and onboarding (Udi in chat, 2026-12-10; written up in
      `docs/application/product_framework.md` section 7b, PR 14). Why: shows reviewers
      how a swap moves from 8 days of paperwork to hours, and how plants sign up before
      any delay. Slices, mock or public data only, each labelled simulated:
      (a) first cut DONE 2026-12-12 on an invented history (`steadpoc/stockoutrisk.py`,
      see Done). Open from it: (a1) a real ETA revision history (DATA_AUDIT.md row D)
      to replace the invented one; nothing here is a finding until then; (a2) when a
      delay first shows in a vendor's estimate (onset around T-10 is invented, from
      `simulate.py`), which is the only pattern the models learn today; (a3) two
      inbound shipments of one grade at once (combined stock cover); (a4) alert
      cancellation and re-alert, not only the first alert; (a5) the CEO and Udi pick
      a threshold to show (20% or 50%), with the false alerts it costs;
      (b) DONE 2026-12-11, feed normaliser (`steadpoc/normalise.py`, see Done). Open
      from it: (b1) a real export from a distributor interview, to replace the invented
      sample and check the column synonyms; (b2) tonnes per TEU per grade and packing
      (24 t is invented), and big bags or octabins; (b3) a customs status column
      (bonded or duty paid) once the matcher needs it; (b4) a small step that writes a
      person's decision on a held row into the aliases file, with name and date;
      (b5) the strict feed wants lot ids unique across the file, so a list holding
      several distributors with the same lot id is refused there (kept, by design);
      (c) first cut DONE 2026-12-13, deal pack (`steadpoc/dealpack.py`, see Done). Open
      from it: (c1) counsel writes the real templates and field lists (every template
      is a placeholder; needs a person); (c2) a declarant or forwarder confirms the
      customs data sets (release, T1, customs-warehouse entry) and whether a transit
      guarantee applies; (c3) `--deal-pack` on the demo, only if the video needs it;
      (c4) done 2026-12-14: the built-in stock carries invented references (DEMO-...),
      so the default pack shows 0 missing (see Done, video-ready demo); (c5) a paid hold converted to a swap
      (`demo_hold`) has no pack yet; (c6) timing of the delivery order (1 day before
      release) is an assumption to ask a distributor;
      (d) first cut DONE 2026-12-18, onboarding stoppage-risk check
      (`steadpoc/onboarding.py`, see Done). Open from it: (d1) a real PO export and
      approved list from a plant interview, to check column names, statuses and
      whether plants keep safety stock per grade at all (all invented); (d2) delay
      by lane, not global (same gap as war-year buffer (a)); (d3) two arrivals of one
      grade inside one stock window drain one stock (same as a3); (d4) PO lines in
      tonnes or bags, not TEU (same as b2); (d5) run the export through `normalise.py`
      style reading (decimal commas, day-first dates) if real exports need it;
      (d6) a cost line per grade only once a sourced downtime cost exists (scorecard
      outside-reader question 3); none is shown today, on purpose.

- [ ] Product: mandate-checked swap API, next. First cut done 2026-12-15
      (`steadpoc/mandate.py`, see Done). Still open: (a) real mandate fields from a plant
      buyer, a distributor and an underwriter (interviews; every value is invented);
      (b) who may switch a war year and on what evidence (a person today, any person);
      a sourced trigger (JWC listed area, a carrier's war-risk surcharge) is for the
      CEO and Udi to pick; (c) a hold converted to a purchase is a new request today;
      link the two so the hold's lot moves to the purchase without a gap; (d) a bound
      loan on a war lane is only listed for review; what a person does then (top up
      the long stop, convert to a sale) is for counsel and underwriters; (e) `--mandate`
      on the demo or the video, only if the CEO wants it on screen; (f) pick an agent
      standard (A2A, MCP) only when a partner asks for one.

## Engineering

- [ ] Accumulation, next: put events into the Monte Carlo (chance an event happens and
      the days it adds), and an aggregate limit for the whole book. Needs a sourced
      event frequency first (for example port strikes or closures per year at
      Rotterdam and Antwerp); do not invent one.

- [ ] Backtest step 2 (see `poc/DATA_AUDIT.md` section 4): real per-vessel arrival and
      waiting times at one US port from Marine Cadastre AIS (CC0), with IMF PortWatch
      chokepoint transits as the warning signal. Check the PortWatch licence first.

- [ ] Backtest noise: report each month as the mean of several seeds with a range, so
      single months can be read, not only the trend.

- [ ] Sensitivity table: safety stock days by downtime cost per day, showing where a
      swap beats no action, air freight and delay cover. Output as CSV and as text.

- [ ] Parametric delay cover model that reproduces the published comparison (pays
      $137,500 to $187,500 on the worked case, $250,000 top limit, 6 to 10 day
      triggers). Find the published terms first; if they cannot be reproduced, write
      a "For CEO" note.

- [ ] Swap timeline as a state machine (alert, match, bind, release, return) with the
      customs limits checked, including the 90 day temporary storage limit.

- [ ] Stock feed, next: the simulation still draws random stock; let it read a feed
      (or several) instead. Open questions for distributors are listed in
      `poc/STOCK_FEED.md` (tonnes or bags, not TEU; customs status; promised lots).

- [ ] Replace the invented delay model with a replay of public schedule reliability
      data. Find sources that may be used and redistributed; record link and date.

- [ ] Command line tool, rest of it: the demo (`python3 -m steadpoc.demo`) walks an
      invented booking. Still open: read a booking, ETA updates and a stock feed from
      files. The stock feed part is done (`--stock-feed`, 2026-11-20); booking and ETA
      updates from files are still open.

- [ ] Demo: add the parametric delay cover row to the term sheet comparison once that
      model exists. (Long-stop date and method estimate added 2026-11-19.)

## Parked: the stock loan (phase 2)

Do not take these until Udi brings the loan back. Moved here unchanged on 2026-12-23.

- [ ] Product: lender fee band, next. First cut done 2026-12-17 (`steadpoc/feeband.py`,
      see Done). Still open: (a) a distributor interview for every floor input
      (handling, admin, share of the lot it would sell in the loan days, share lost
      for good, margin); all invented; the floor passes $28,000 when sell-through
      passes about 37%, so that one question matters most; (b) the costs left out of
      the floor (long stop paying late or short, quality of the returned lot, credit
      risk on the plant) need counsel and underwriters; (c) the price-risk charge uses
      a one-month resin index move for an 11-day wait (too high) on an all-resin index
      (too low); a grade-level spot series would settle it (same need as purchase
      item g); (d) how the surplus is split is a negotiation, not a model; the CEO and
      Udi pick what to say.

- [ ] Product: long stop priced by delay cause, and net salvage when it pays (CEO,
      2026-12-09, from underwriter_qa.md questions 2 and 3 in PR 10). First cut done
      2026-12-10 (`steadpoc/longstopcause.py`, see Done). Still open: (a) a sourced
      spread of disruption delays (casualty, arrest, strike, rerouting), or the real
      arrival tail from backtest step 2; the Lomax shape and mean are invented;
      (b) the October 2026 reliability row (46.6%, 6.34 days, logged by the CEO on
      2026-12-09) is not in `data/schedule_reliability_monthly.csv`; add it once the
      Sea-Intelligence release is opened and read; the demo's term sheet now prices the
      roll on the latest month in that file (2026-09), so adding October moves the
      demo's $2,544 too; recheck the brief's $2.5k to $5.2k when it lands;
      (g) `multivessel.py` still prices each vessel with longstop.py's 15% severity
      method; move it to the cause-priced method if the multi-vessel case is ever shown; (c) resale discount, sale lag and
      storage rate from a distributor interview (all invented); (d) who keeps a price
      rise on salvage (counsel and underwriters; default credits none); (e) how a
      cause is declared and checked at bind from tracking data; (f) settle in kind
      (the item below) can reuse `net_loss` for the cash side.

- [ ] Product: collateral check before a loan, next (asked by Udi, 2026-11-24;
      proposed in pull request 8). Slice 1 done 2026-11-25 (`steadpoc/collateral.py`,
      see Done); (a) done 2026-11-26, the check on the demo; (b) done 2026-11-27,
      split shipments (see Done). Still open: (c) ask counsel or a trade finance
      reader which document and register a real check would read (title transfer,
      pledge filing); until then the rules stay assumptions. Needs a person, so the
      agent cannot close it; (d) done 2026-12-07, a split shipment over several
      vessels (see Done). New: (e) a multi-vessel case on the demo
      (`--collateral multi-vessel`), only if the video needs it; (f) ask a lender
      (interviews) whether it accepts partial returns in kind and value shared by
      TEU, both assumptions today. Mock data only.

- [ ] Product: long stop, step 2. The first method is in `steadpoc/longstop.py`
      (2026-11-17). Still open: (1) replace the exponential tail with a tail fitted to
      real arrival data (needs backtest step 2, so it waits for that item below);
      (2) done 2026-11-18 and (3) done 2026-11-19, see Done. Why: accumulation is the
      first question a cargo underwriter will ask.

- [ ] Product: plant credit risk on a loan, next. First cut done 2026-12-22
      (`steadpoc/creditrisk.py`, see Done). From outside-reader question 2
      (2026-12-19) and Udi's open design decision (pledge alone or cover set up in
      advance). Still open: (a) a public default rate table by rating (S&P or Moody's
      annual study) to anchor the invented 0.5% to 20% grid; the S&P pages rendered
      empty to the agent on 2026-12-22, so the CEO agent or Udi could pull one;
      (b) every term is invented: unsecured recovery, chance a pledge fails, legal
      cost and days to enforce (counsel), premium and indemnity under a line set up in
      advance (a credit insurer or broker); (c) does the distributor already hold
      credit limits on its plant customers, and how fast is a per-swap limit
      (interview; decides whether cover can bind in the 2-day window); (d) joint
      default and late or lost boxes are taken as independent; a plant hit by the
      same disruption may be weaker; (e) the lender's fee owed at default is left
      out; (f) whether the credit cost is in the $28,000 or on top is Udi's call; on
      these inputs the fee band floor ($20,804) plus the expected credit cost still
      sits under $28,000, so no published number moves.

- [ ] Product: settle the long stop in kind, next. First cut done 2026-12-19
      (`steadpoc/inkind.py`, see Done). Still open: (a) the spot premium (3%),
      sourcing cost ($150/TEU) and the chance identical stock is free at the long stop
      (75%) are invented; a distributor interview should give the first two, and
      availability in a port-wide event (when the long stop pays) needs arrival data
      (backtest step 2) or a claims team's view; (b) whether a lender would sign a cover
      that lets the insurer choose cash or kind, and whether the agreed value stays
      fixed at bind (the option has no value if it floats), are for lenders, counsel
      and claims teams; (c) a grade-level spot series (same need as purchase (g) and
      fee band (c)) would change both how often in kind wins and how much forcing it
      costs; (d) the matching step that finds the replacement lot at the long stop
      could reuse `matching.py` on a feed once the demo needs it; (e) arrival day and
      price move are taken as independent; a port-wide event may move both.

- [ ] Long-stop premium: estimate the chance the late boxes pass a long-stop date from
      the delay distribution, price it, and compare with the $16,000 placeholder.

- [ ] Demo: warn when the long-stop date falls beyond the 90 day temporary storage
      limit, if that matters for the return leg; check the customs rule first.

## Done

- [x] 2026-12-26 Product: strikes in the cover, step (b), part of the stock at an inland depot.
      SIMULATED, DEPOT AND STRIKE GRID INVENTED. `ownstock.play` and `simulate` take `inland` (days
      of the lot at a depot a strike cannot lock in) and `reach_days` (depot to plant once the port
      shuts; `reachable_days` treats back-to-back strikes as one). Open days: port first, then depot,
      no delay (the warning covers the longer trip). Locked days: depot only, from `reach_days` after
      the port shut. Landings pay the depot back first. `Lot.inland_days`, `reach_days`,
      `trip_usd_per_tonne` ($50, invented); `Bill.trips`. Defaults keep every earlier number (tested
      against the slow engine, extended to the depot). `sharedstock.inland_stock`, `depot_study`,
      `depot_report`; run `(cd poc && python3 -m steadpoc.sharedstock --depot)`, about a minute.
      Findings: with no strike a depot only costs its trips (10 of 20 tanks inland: under $1k a plant
      a year; all 20: $3k). With one 7-day strike a year that locks the port, 10 tanks inland a day
      from the plants takes the premium from $27k-$49k to $14k-$24k (published $12k-$20k), stopped
      days a plant from 0.50 to 0.26 a year, and the saving against seven weeks alone from $5k-$1k
      back to $17k-$26k. 10 tanks inland, 1 day away, is the cheapest split in every strike row; a
      second day of trip costs $1k to $3k more. At $100 a tonne a trip the answer holds (10 inland
      still saves $12k-$25k in that row). 88 new tests.

- [x] 2026-12-25 Product: strikes in the cover, steps (a) and (c). SIMULATED, STRIKE GRID AND SHARE
      INVENTED. `World.strike_lock_share` (ownstock.py): of the strikes, the share that lock the port
      stock in; the rest stop ships only and tanks still leave by road. Default 1, so every earlier
      number is unchanged. `split_strikes()` draws one number a strike from its own stream, so on the
      same luck a larger share locks in a superset of strikes and the ships never move.
      `sharedstock.strike_prices()` keeps the published setups (five weeks plus 20 tanks for 10 plants,
      seven weeks alone) and the published cover, adds strikes on the ships of `three_ways()`, and
      reports premium at 52%, saving, 1 in 100 year claims and how often the $2M limit is reached. With
      no strike it returns the published case to the dollar (tested). Run
      `(cd poc && python3 -m steadpoc.sharedstock --strikes)`; `ownstock --strikes --lock-share 50`.
      63 tests in `test_strike_kinds.py` (split, slow engine, hand case, empty port stock, no limit,
      monotone in the share, refusals, command). Numbers in the 2026-12-25 log entry.
- [x] 2026-12-24 Product: a strike that locks the port stock in (shared port stock, step e). SIMULATED,
      STRIKE GRID INVENTED. `World.strikes_a_year` and `strike_days`: nothing lands and nobody can draw
      on the lot while a strike lasts (a closure still lets the lot be used). Strikes come from their
      own random numbers, so with and without them the ships are the same; with none, every number
      is as before. `strike_study()` fixes the setups before any strike and reports stopped days,
      saving, stopped days inside a strike and the share of the cover's claims the strikes add.
      Run `(cd poc && python3 -m steadpoc.ownstock --strikes --shared-ship 100)`. 50 tests in
      `test_ownstock_strikes.py` (hand-worked case, slow engine, no-strike regression); merge with
      the PR 26 branch checked: 3992 pass. Result in the log.
- [x] 2026-12-23 Product: the finance director's test, next steps (CEO agent). A limit in tonnes on
      site with the rest waiting in tank containers at the port (`--site-tonnes`), the shape of the delay
      tail (`--shape`), yearly limits per plant and group on the cover, and `World.shared_weeks`: ships
      due several weeks in a row can run late as one. 110 tests in `test_ownstock.py`.
- [x] 2026-12-23 Product: the finance director's test, first cut (Udi in chat; built by the CEO
      agent to review a critique he passed on). SIMULATED ON PUBLIC AVERAGES AND INVENTED COSTS,
      NOT A RESULT. `(cd poc && python3 -m steadpoc.ownstock [--quick] [--usd-per-tonne X]
      [--lot-days N] [--most-stock N] [--shared-ship P] [--closures N])`. Day by day: a plant
      with its own stock, against a lot at the port kept for one plant or shared by 3, 5 or 10,
      restocked by sea or refilled by the plants' late boxes (sold back). Each way of working
      picks its own cheapest stock on one set of ships and is priced on a fresh set.
      Findings (a $20M a year plant, one lot a month, after stead.ai's $20,000 and the premium;
      a stopped day $30,000 to $180,000): (1) the plant's own best stock is 18 to 27 days left
      when the next lot is due on global averages, 33 to 42 from the Far East (about 6 to 7
      weeks on average), never 5; (2) a lot kept for that plant alone costs it $27,000 to
      $45,000 a year MORE than its own stock, so changing the 5 days does not fix the case;
      (3) ten plants sharing one lot save $7,000 to $60,000 each if it is restocked by sea,
      $19,000 to $75,000 if the late boxes refill it; three plants lose at $30,000 a day;
      (4) with a lot every 11 days (33 a year, the published case) ten plants get -$7,000 to
      $38,000; (5) at $1,315 a tonne, polypropylene today, $5,000 to $53,000; (6) with half the
      lots on a shared ship and a two-week port closure every five years, -$2,000 to $62,000;
      (7) a Far East importer that cannot hold more than 21 days (about 4 weeks on average)
      stops about 0.9 times a year. Here even a lot for one plant pays ($19,000 at $30,000 a
      day, $199,000 at $60,000), and one shared by ten saves $105,000 to $120,000 and $295,000
      to $320,000. With a 28-day limit: $20,000 to $31,000 and $87,000 to $98,000. So the
      product pays where more stock is not possible, not where it is merely thin. The cover
      then pays for days stopped because the lot is empty: in (7), up to 19% of the group's
      years, for $1,000 to $21,000 of premium a plant at $60,000 a day. 95 tests, one of them a
      second engine written apart. Worked case and simulated run unchanged.
- [x] 2026-12-23 Product: re-shop the hold before the bind, first cut (Udi via CEO,
      2026-11-29). `steadpoc/reshop.py`, run `(cd poc && python3 -m steadpoc.reshop)`.
      A hold placed at T-12 reads each daily mock feed until the bind (T-8) and moves
      to another distributor only if the locked cost (charge plus haul) falls by more
      than a new hold fee plus $500, at most 2 moves, last move 1 day before the bind;
      a late hold if no stock at T-12; a direct bind if no hold. Same-grade rule and
      one counterparty from `matching.py`; fee from `holds.py`. Simulated on invented
      markets, 2,000 situations per route: holds moved 16% (purchase) and 8% (loan);
      net saving per hold $2,045 and $367; holding costs $1,166 and $1,787 more than
      waiting where waiting still finds stock, and 6% of held cases find nothing at
      the bind without the hold. A move never loses against keeping the hold, by
      construction. 97 tests. Commit c876eb5.
- [x] 2026-12-22 Product: plant credit risk on a loan, first cut (outside-reader
      question 2, 2026-12-19). INVENTED INPUTS, NOT A RESULT.
      `(cd poc && python3 -m steadpoc.creditrisk [--pd X] [--delay N] [--distress X]
      [--loans N])`. Compares four protections for the lender on the 11-day loan:
      none, a pledge over the late boxes, credit cover set up in advance, and both.
      Per swap: fixed cost, loss if the plant defaults, expected cost, worst single
      loss; breakeven annual default rates; longer loans; and an exact binomial
      1-in-100 and 1-in-1,000 loss on an illustrative book of 40 loans. Findings at
      an invented 2% a year: chance of default in 11 days 0.061%; expected cost per
      swap $548 unsecured, $1,574 pledge, $2,455 cover, $3,925 both, so on the average
      no protection looks cheapest; but one unsecured default costs $900,000 (32
      fees), a pledge that holds $34,781 (1.2 fees). On the book, the 1-in-100 loss
      is $900,000 unsecured, $94,781 with a pledge, $186,000 with cover; at 1 in
      1,000 a failed pledge shows ($960,000) and cover is lowest ($186,000). The
      pledge needs no outside decision before bind; cover only works with a limit
      set up in advance. Fee band floor plus expected credit cost: $21,352, under the
      $28,000 fee. 150 new tests. Worked case and simulated run unchanged.

- [x] 2026-12-19 Product: settle the long stop in kind, first cut (Udi via CEO,
      2026-11-29, from the Mize comparison). PUBLIC PROXY AND INVENTED COSTS, NOT A
      RESULT. `(cd poc && python3 -m steadpoc.inkind [--long-stop N] [--spot-premium X]
      [--sourcing USD] [--availability X])`. Compares, per delay cause of
      `longstopcause.py`, three rules when the long stop pays: cash only, in kind
      whenever identical stock is free, and the insurer's option (in kind only when
      cheaper). The late boxes are sold the same way under each, so only the payment
      at the long stop and its carry differ. Findings on the BLS resin index (93
      one-month windows) with invented costs: in kind is cheaper only when the index
      falls more than 3.4% from bind to the long stop, which happened in 7 of 93
      windows (8%); the insurer's option cuts the expected net loss by 1.9% at T+30
      (premium $2,544 to $2,496 for a roll), about 7% to 8% at T+45 or T+60; forcing in
      kind regardless costs about 63% more on average ($87,700 against $53,800) and
      $198,000 more in the worst window (+12.6%). The saving is mostly the lender's
      windfall under cash (it gets back the 40 TEU it lent), not new value, and it
      exists only because the agreed value is fixed at bind. With no spot premium and
      stock always free the option saves 15%. Honest read: a small lever, worth a
      co-design question for claims teams, not a selling point. 121 new tests. Worked
      case and simulated run unchanged.

- [x] 2026-12-18 Product: AI across the swap and onboarding, slice (d), onboarding
      stoppage-risk check (product_framework.md 7b, "way in"). SIMULATED, invented
      inputs. `(cd poc && python3 -m steadpoc.onboarding [--orders F] [--approved F]
      [--stock-feed F] [--on YYYY-MM-DD] [--recent N] [--horizon N] [--stock N]
      [--csv out.csv])`. Reads a plant's purchase-order export (ERP column names
      accepted, statuses, every line counted, skipped or left out with a reason and
      line number) and its approved-materials list with safety stock per grade; merges
      lines on one vessel and date into one arrival; ranks grade and lane by expected
      stop days, using `stockdays.py`'s exact model on the 23 public months (global,
      not per lane); lists distributors in a stock feed that hold the EXACT grade at
      the destination port and how many arrivals ONE of them could cover (lots never
      added across distributors; stock not yet free shown apart). Near-miss grade
      spellings are flagged for a person, never accepted. Sample (invented): 10 lines
      counted in 9 arrivals, 3 skipped, 1 left out; 0.96 expected stops on these
      orders; top risk SABIC Al Jubail PP 575P Jubail to Rotterdam, 15% per arrival at
      5 days of stock (months 11% to 22%), Hub C covers 2 of 3 arrivals; 30 days of
      stock gives 0.2%. 83 new tests. Worked case and simulated run unchanged.

- [x] 2026-12-17 Product: lender fee band, first cut (CEO, 2026-12-12, outside-reader
      question 2). SIMULATED. `steadpoc/feeband.py`, `python3 -m steadpoc.feeband`. The
      plant's ceiling (cheapest of stop, air, buy through stead.ai, buy direct, less
      premium and stead.ai fee) against the distributor's floor (handling, admin,
      margin on sales lost for good, waiting for cash and price risk on deferred
      sales; all invented), with a 95% resin index price charge (public proxy) for
      both sides. Findings on these inputs: floor about $20,800 (58% a year);
      $6,000 (17%) if the distributor would sell none of the lot in the loan days.
      $28,000 clears for a plant without cash or room ($180,000 a day: ceiling
      $350,000, set by air; $30,000 a day: $140,000). For a plant with cash and room
      it clears only if the plant prices the 95% resin fall on its extra lot (ceiling
      about $35,400); if it ignores price risk (ceiling -$8,100) or knows the holder
      and buys direct, no fee clears. The 77% a year is mostly fixed costs and
      missed sales spread over 11 days. 62 new tests. Worked case unchanged.

- [x] 2026-12-16 Product: war-year delay buffer, first cut (Udi in chat, 2026-12-14;
      `docs/application/war_delay_evidence.md` section 3). SIMULATED.
      `steadpoc/warbuffer.py`, `python3 -m steadpoc.warbuffer`: days of stock that cover
      delay at 90%, 95% and 99% of all shipments, for 2023 (calm), Jul 2025 to Jan 2026
      (lull), Jan 2024 (Red Sea), Jun to Dec 2024 (Cape routing), Jul to Sep 2026 and
      Sep to Oct 2026 (Iran war). Three readings per period: the note's formula on
      period averages, whole days with months pooled (POC rounding), and the worst
      single month; a gamma tail-shape check (k 0.5, 1, 2, exact incomplete gamma, no
      random draws); days released if a swap line covered delays past 90%; the note's
      cash arithmetic, labelled illustrative. Outcome (simulated): the note's figures
      reproduce to 0.1 day and the POC's whole-day count is within a day (2023: 18 days
      at 99%; Sep 2026: 26; Oct 2026: 25). Calm 18 days, war 21 to 26, so war adds
      about 3 to 8 days; a swap line past 90% releases about 13 to 15 days in war
      periods. Weak point: the tail shape moves the war 99% buffer from 16 to 35 days
      and the release from 9 to 25, more than the war itself; the published averages
      cannot show it. Full-year 2023 (62.1%, 4.83 days) opened today at
      Sea-Intelligence; Jan 2024 and Oct 2026 are the note's sources, not re-opened.
      Global, not per lane. 84 tests. Worked case untouched.
- [x] 2026-12-15 Product: mandate-checked swap API with a war-year switch (Udi in chat,
      2026-12-14; product_framework.md 7d). SIMULATED, mock data. `steadpoc/mandate.py`:
      a mandate per party (`PlantMandate`: approved grades, safety stock, max swap cost,
      routes in order of preference, cash limit, whether programs may ask;
      `DistributorMandate`: lends, sells, holds, lot list, minimum fee, credit limit,
      max loan days; `UnderwriterMandate`: appetite by cause, per-swap and per-event
      caps, long stop). One entry point, `SwapDesk.request()`, takes a request from a
      person or a program and returns accept (route, distributor, lots, cost), decline
      with the reason, or "needs a person"; every check writes an audit line naming the
      mandate clause. A person (never a program) can switch a lane to war year: loans
      on it are no longer offered, only purchase or paid hold; open loans on it are
      withdrawn and their stock, credit and per-event room freed; bound loans stay and
      are listed for a person. Also: bind, close, idempotent repeat requests, a reused
      id with other content is declined. Rule used: decline for hard rules (grade not
      approved, no need, no stock, outside appetite, not below the stoppage), needs a
      person for limits a person could lift (cost cap, cash, credit, caps, people-only
      mandates, war year leaving no allowed route). Costs reuse the published formulas
      (loan $68,000 on the worked case; purchase $31,890 from `purchase.py`; hold 0.25%
      = $3,000); the rolled cause uses Sea-Intelligence 2026-09 from the repo file,
      disruption and every mandate value are invented. Run
      `(cd poc && python3 -m steadpoc.mandate)` for an 11-step scripted mock run.
      120 new tests. Worked case and $68,000 unchanged.

- [x] 2026-12-14 Product: video-ready demo (CEO ask, 2026-12-13), all four parts.
      (1) The term sheet's "Method estimate" is now the cause-priced method of
      `longstopcause.py`, the same as slide 5 and the brief: "$2,544 if rolled to a
      later ship, as here (2.8% chance the boxes pass the long stop); $5,150 if cause
      unknown (5.7%)", Sea-Intelligence 2026-09 and the resin index proxy, "Assumptions,
      not a quote; not in the total". longstop.py's $17,230 is gone from the demo and the
      deal pack (the bind request's Premium shows the same two figures). The cause comes
      from the ETA update that raised the alert (`Feed.cause`); a feed with no cause
      prints cause unknown only. A cause over the invented 10% appetite prints
      "declined", not a price (a long stop at T+21 declines both). If a public file
      cannot be read the line says so and the placeholder stands. $16,000 and $68,000
      unchanged. (2) `python3 -m steadpoc.demo --video` (`steadpoc/demo_video.py`):
      four screens for the worked case, each at most 24 lines plus the prompt, 80
      columns, Enter to advance, the screen cleared between: warning with the ALERT
      line; match table with ">> CHOSEN" and every refusal reason; the four collateral
      pass lines; a short term sheet (parties, total and split, "No action" and "Swap",
      what makes the return leg safe) ending on the "nothing committed" line. Every
      screen carries the ILLUSTRATIVE banner. Other inputs give fewer screens (no alert:
      one; short warning: a short purchase sheet) and a refusal reason never gets cut: if
      it does not fit, it gets its own OUTCOME screen. `--no-pause` prints all at once,
      to check before filming. Every screen is cut from the same `Demo` as the full
      demo, so the two cannot disagree. (3) "annualised" on screen. (4) The default
      deal pack now shows 0 missing: the built-in stock has invented lot references.
      Command to film: `(cd poc && python3 -m steadpoc.demo --video)`. 74 new tests.

- [x] 2026-12-13 Product: AI across the swap, slice (c), deal pack.
      `(cd poc && python3 -m steadpoc.dealpack [--today -8] [--done collateral,agreement]
      [--stock-feed data/sample_stock_feed.csv --arrival 2027-03-01] [--warning 3]
      [--collateral pledged] [--html out/dealpack.html])`. From one bound term sheet,
      fills eight MOCK papers: collateral check record, swap agreement (loan and netted
      sale), loss payee endorsement request, bind request for the proposed long stop,
      delivery order request, customs release of the lent stock, return leg (T1 to the
      lender's customs warehouse, with the 90-day temporary storage end), and close.
      On short warning, a three-paper purchase pack (sale, delivery order, release).
      Each field is filled from the sheet, left to a named person (counsel, declarant,
      broker, signatures) or MISSING (data our records should hold, for example a lot
      with no distributor reference). Tracks each step against its due day (relative to
      T): done, ready, waiting, needs input, failed (collateral or accumulation refused),
      blocked; lists who to chase and what a late step costs. Worked case: 58 fields,
      48 filled, 10 for a person, 0 missing with the sample feed (2 missing on the
      built-in stock: lot references). Rule-based, no time saving measured or claimed,
      templates are placeholders until counsel writes them. 81 tests.

- [x] 2026-12-12 Product: AI across the swap, slice (a), stockout probability.
      `(cd poc && python3 -m steadpoc.stockoutrisk [--onset 10] [--slip 0] [--noise 0.6]
      [--stock 12] [--board-days 15] [--shipments 2000] [--seed 18])`. Turns each
      arrival-estimate update into a chance that the delay outruns the plant's safety
      stock and the expected stop days, per plant and grade, beside the rule's yes/no.
      Two learned models: normal (drift and spread per day of horizon, maximum
      likelihood) and empirical (past estimate errors per horizon band, delay shown or
      not, with fallbacks when a band is thin). Both equal the rule at the arrival day.
      Fitted on 2,000 invented shipments, scored on 2,000 others. SIMULATED, invented
      history (delay shows around T-10, sd 4; updates every 3 days from T-30; error 0.6
      days per sqrt(day)); final delays from Sea-Intelligence Sep 2026 (50.6%, 6.65 d).
      Headline on that invented history: 206 stockouts; rule alerts 69% of them at T-8
      or earlier with 182 false alerts; empirical model at 20% alerts 83% with 373
      false; at 50% 65% with 121 false. Empirical is well calibrated (Brier 0.074 vs
      rule 0.096); the normal model is not (it overstates 20% to 80% risks), a negative
      result worth keeping: delay news is lumpy, not a smooth drift. Risk board at T-15
      shows plants with 0 days of stock at 50% risk while the rule is quiet. 177 new
      tests. Simulated run unchanged.

- [x] 2026-12-11 Product: AI across the swap, slice (b), feed normaliser.
      `(cd poc && python3 -m steadpoc.normalise data/sample_messy_feed.csv --catalogue
      data/sample_catalogue.csv --aliases data/sample_aliases.csv --distributor "Hub E"
      --port Rotterdam --port Antwerp [--out clean.csv] [--match-date D])`. Reads a
      distributor's own export (delimiter, title lines, column synonyms, unit in the
      name, cell or a unit column, thousands separators and decimal commas, several
      date forms with day-month order from the caller or from one unambiguous date,
      status words, total lines) into the strict feed, then runs `stockfeed.parse_feed`
      on it. Never changes a producer, plant, grade or port on its own: exact text, or
      an alias a named person approved (optionally for one distributor, only to a
      catalogue code). Near misses are held with candidate codes; clean unrelated
      values pass unchanged (exact matching cannot misuse them). Rows only ever left
      out, never merged; quantities round down; so every failure undercounts. Each
      row ends ready, held or left out, never two. Assumptions (invented): 24 t per
      TEU (as the mock order in `collateral.py`), 25 kg bags; "tons" and "containers"
      never converted. ILLUSTRATIVE sample: 11 rows, 3 lots ready (80 TEU), 3 held,
      5 left out; one approved alias adds 40 TEU. Rule-based reading with similarity
      suggestions, not a trained model. 207 new tests. Simulated run unchanged.

- [x] 2026-12-10 Product: long stop priced by delay cause, with net salvage.
      `(cd poc && python3 -m steadpoc.longstopcause)`, flags `--long-stop`, `--delay`,
      `--shape`, `--mean-extra`, `--sale-lag`, `--storage`, `--discount`,
      `--credit-rises`, `--max-chance`, `--price-file`. Boxes expected at T+11, long
      stop T+30: the cover pays only on a further 19-day slip. Chance of that, by
      cause: rolled to the next sailing (public 2026-09: on time 50.6%, else
      exponential with 6.65 days) 2.8%, median of the 23 public months 1.2%
      (0.6% to 3.1%); cause unknown (`longstop.py` method) 5.7%; disruption (Lomax,
      INVENTED shape 2, mean +14 days) 18.0%, grid 6% to 42%. Net salvage, proposed
      design: insurer pays at the long stop, takes the boxes, sells 14 days after
      arrival (invented) at a 2% discount (invented), $10/TEU/day storage (invented),
      8% carry; price move from bind (T-8) to sale on the BLS resin proxy, rises not
      credited. Expected net loss 4.5% of value for a roll, 5.2% for a disruption
      (boxes come later: +31 days against +7), against the 15% `longstop.py`
      assumes; largest past index fall gives about 13%. Premium at 60% loss ratio:
      roll $2,544, cause unknown $5,150, disruption $18,854 and DECLINED by an
      invented 10% appetite (a T+42 long stop would bring it within). Charging every
      cause the cause-unknown price undercharges a disruption 3.7x: cause must be
      declared at bind. Method, not a quote. 59 new test functions (120 cases).
      $68,000 and $16,000 unchanged.

- [x] 2026-12-09 Product: shared hold across plants, first cut.
      `(cd poc && python3 -m steadpoc.sharedhold)`, flags `--plants`, `--window`,
      `--fee-rate`, `--target`, `--common-shock`, `--stock`, `--groups`, `--no-grid`.
      SIMULATED on the 23 public months, 9,200 groups of 4 plants (one grade, one
      port, each plant on its own vessel, one shipment per 30-day standing hold).
      A plant whose delay outruns its stock takes its whole need at T; its late
      boxes put it back at T plus the delay; first come, first served; need never
      split. 7.0 draws per 100 plant shipments; 5.7% of draws land while another
      plant's stock is out. A shared hold covering the largest plant's need (39 TEU
      on average) covers 95.7% of draws; covering the two largest (72 TEU, 60% of the
      120 TEU one hold per plant sets aside) covered all of them, so it is the
      smallest meeting the invented 1% service level; fee per plant $1,358 against
      $2,247 at the invented 0.25%. Grid: 8 plants need 33% of per-plant stock;
      purchase route (no refill) 49% at 8 plants; one event delaying every vessel in
      25% of periods (invented) pushes 4 plants back to 100% and 8 plants to 83%; all
      on one vessel, 100% everywhere (why plants on one vessel never share). Standing
      hold, not the triggered hold of `holds.py`; covered means stock was there, not
      a swap bound. 62 new test functions (233 cases). $68,000 unchanged.

- [x] 2026-12-08 Product: paid hold (c), `--hold` on the demo, for the video.
      `(cd poc && python3 -m steadpoc.demo --hold --warning 3)`, module
      `steadpoc/demo_hold.py`. An early signal at T-12 (deck target) estimates the
      delay; if it outruns the stock, identical stock free by T is set aside for a fee
      (0.25% of held value, invented: $3,000 on the worked case). At T-7 an INVENTED
      other buyer takes that stock unless it is on hold. The booking runs with and
      without the hold, side by side, with one line on what the hold did. ILLUSTRATIVE:
      3 to 7 days of warning, the hold saves the purchase ($31,890 + $3,000 fee against
      a $1,080,000 stoppage; without it, no stock); 8 to 11 days, the loan is decided
      before T-7, so the hold costs $3,000 and changes nothing (said on screen); 12 or
      more, no hold needed; under 3, released, fee paid. A plant that cannot buy gets no
      swap below 8 days even with a hold (stock, not paperwork). Boxes catching up:
      released, fee paid. `--hold-estimate N` sets the signal's estimate. Refuses
      `--stock-feed` (one snapshot cannot show stock at T-12 and later). Tested on a
      grid that a hold never loses a swap the plant would have had. The demo without
      `--hold` is byte for byte unchanged (tested). 40 new test functions (876 cases
      with the grid). $68,000 unchanged.

- [x] 2026-12-07 Product: collateral check (d), a split shipment over several
      vessels. `(cd poc && python3 -m steadpoc.multivessel)`. `check_multi` and
      `bind_multi` run the four checks of `collateral.py` over documents on several
      vessels, plus a fifth: every document names its vessel, every vessel has an
      expected day, after T (a part due by T is not late, refused) and before the
      long stop (T+30, assumption). `plan_repayment` gives the day each vessel repays
      its share in kind and what the lender is still owed (value shared by TEU,
      assumption); `repay_part` frees only that vessel's documents
      (`LotRegister.release_some`); `settle` claims the long stop on a missing
      vessel's part only. MOCK: 25 TEU due T+11 and 15 TEU due T+16 bind; lender's
      stock out 515 TEU-days against 640 if all came on the later vessel; long stop
      priced per vessel with the `longstop.py` method (not a quote) $24,473, between
      $17,230 (whole order due T+11) and $36,544 (due T+16), vessels assumed to slip
      independently. `check_split` still refuses two vessels (unchanged, tested). 73
      new tests. $68,000 unchanged.

- [x] 2026-12-06 Product: purchase route (f), price risk in the lead time study.
      `(cd poc && python3 -m steadpoc.leadtime)` now ends with a price-risk part for
      the swaps that only work by buying, read from the public proxy (BLS PPI
      WPU06621201, 2019-01 to 2026-10) over the 30-day holding period (assumption).
      SIMULATED shares, proxy prices: the index fell in 51 of 93 periods (55%),
      average fall 1.6%, largest 6.6%; expected price loss per purchase about $10,848
      on the $1,200,000 lot (rises counted as 0); per 100 delays about $749k at 3 days
      of warning (69 purchases) and $844k at 5 (78), $0 at 8 and 12 (loan, no price
      risk to the plant). If the largest past fall hit every purchase, 100% would
      still cost less than the stoppage, also at 90 days (largest fall 10.8%).
      Flags `--hold-days`, `--price-file`; missing or broken series says "not
      available" and the study runs on. Published strict table unchanged (tested).
      50 new tests. $68,000 unchanged.

- [x] 2026-12-05 Product: warning lead time (b), stock that frees before the line
      stops. `(cd poc && python3 -m steadpoc.leadtime)` now prints a second view under
      the published table: the same 1,652 simulated delays, but a lot that frees after
      T and no later than T plus the plant's own stock days also counts. Deadlines
      still count back from T; costs as in the strict view. SIMULATED. A swap of some
      kind at 3, 5, 8, 12 days: 79%, 81%, 83%, 85% (strict: 69%, 78%, 78%, 85%), so
      +10, +4, +5, +0 points. No stock in time: 21%, 19%, 17%, 15%. At 12 days nothing
      changes because every invented lot frees by day 12; the 15% left is no single
      distributor holding enough identical stock. Strict default unchanged, so the
      figures in pull request 10 stay right (tested). `classify`, `count` and `study`
      take `until_stop=True`. 42 new tests. $68,000 unchanged.

- [x] 2026-12-04 Product: purchase route (e), price risk on the short-warning
      purchase sheet (`demo --warning 3`). The "Price risk" row now reads the same
      public proxy (BLS PPI WPU06621201, 2019-01 to 2026-10) over the holding period:
      30 days, the index fell in 51 of 93 1-month periods (55%), average fall 1.6%
      (about $19,782 on the $1,200,000 lot), largest 6.6% (2026-06 to 2026-07, about
      $79,333), less than the $1,080,000 stoppage the purchase avoids. 90 days: 51 of
      91 (56%), average 3.6% (about $43,420), largest 10.8% (about $129,815). Says
      "assumption", "floor" and "Not a forecast". 0 holding days: no price risk, no
      series read. Missing, broken or too-short series: "not available" and the demo
      runs on. Loan term sheet unchanged. 37 new tests. $68,000 unchanged.

- [x] 2026-12-03 Product: purchase route (d), past price falls on the demo term
      sheet. New row "Past price falls" right after "The loan wins": on the public
      proxy (BLS PPI WPU06621201, 2019-01 to 2026-10) the index fell more than the
      3.0% break-even in 8 of 93 1-month periods (9%), largest fall 6.6%; with
      `--hold-days 90`, 32 of 91 3-month periods (35%) past 1.7%. Counts come from
      `pricemoves.py`, break-even from the same PurchaseCase as the row above, so
      flags (`--hold-days`, fee) move both. Wording keeps "floor" and "Not a
      forecast". No row when buying is not possible or no stoppage; "not needed"
      when the loan is cheaper with no price move; a missing, broken or too-short
      series gives "Not available" and the demo carries on. Short-warning purchase
      sheet unchanged. 28 new tests. $68,000 unchanged.

- [x] 2026-12-02 Product: paid hold on port stock, first cut.
      `(cd poc && python3 -m steadpoc.holds)`, flags `--hold-lead`, `--signal-sd`,
      `--margin`, `--fee-rate`. SIMULATED on the 23 public months, every shipment
      (23,000), 1,672 delays that outrun stock. An early signal at T-12 (deck target)
      with an invented error (sd 3 days) places a hold on identical stock; at
      certainty (3, 5, 8, 12 days before T) it converts or is released. Plant that
      can buy, swaps saved without and with holds: 69% to 83% at 3 days, 80% to 85%
      at 5 and 8, 86% both at 12 (equal by construction). Plant that cannot buy: 0%
      below 8 days with or without holds, because a hold does not shorten the loan
      paperwork; 72% only if the loan papers are done during the hold (assumption,
      shown as its own row). Cost: about 40 released holds per 100 delays at sd 3
      (0 at sd 0, 76 at sd 5), about $875 of released-hold fees per delay at the
      invented 0.25% fee. Never loses a swap (tested). 104 new tests. $68,000 unchanged.

- [x] 2026-12-01 Product: warning lead time (c), `--warning N` on the demo, for the
      video. `(cd poc && python3 -m steadpoc.demo --warning 3)`. The decisive ETA
      update comes N days before T. 8 days or more: the loan binds as before (match
      and bind move up to the alert after T-12, bind never later than T-8; 12 gives
      the published demo, byte for byte). 3 to 7 days: no loan; a purchase sheet
      instead (same lots, free by T, no collateral check, no long stop, cost from
      `purchase.py`, cash tied up shown). Under 3: nothing, the plant is told.
      Thresholds come from `leadtime.Routes`, and a test checks the demo agrees with
      the study at 0 to 14 days. Refusals: no cash, no room, dearer than the
      stoppage, no stock free by T. With `--stock-feed` and `--arrival`, feed days
      count from the alert day on short warning. The actual alert day decides: with
      very thin stock an earlier update alerts first. ILLUSTRATIVE; 3 day purchase
      time still an assumption. 85 new tests. $68,000 unchanged.

- [x] 2026-11-30 Product: how often a delay outruns stock (CEO ask, outside-reader
      question 2). `(cd poc && python3 -m steadpoc.stockdays)`, optional `--stock`,
      `--csv`. SIMULATED on the 23 usable public months, exponential delay shape
      assumed (as in the rest of the POC), exact formula, Monte Carlo check. Share of
      ALL shipments that would stop the line, average of months: 5 days of stock 15%
      (11% to 22% by month), 10 days 6.1%, 15 days 2.5%, 30 days 0.17% (about 1 in
      590). Tail check, same monthly mean: the 30 day share runs from 0.012% (lighter
      tail) to 0.77% (heavier), so it is an order of magnitude at best. Under the
      exponential a stop lasts about 5.9 days whatever the stock (no memory), an
      artefact of the assumption. 92 new tests. $68,000 unchanged.

- [x] 2026-11-29 Product: warning lead time sensitivity (CEO ask, outside-reader
      question 1). `(cd poc && python3 -m steadpoc.leadtime)` replays the 23 usable
      public months; each delay that outruns stock is drawn once and judged at 3, 5,
      8 and 12 days of warning. SIMULATED: 1,652 such delays. Loan binds: 0%, 0%,
      78%, 85%. Only the purchase works: 69%, 78%, 0%, 0%. No stock free by T: 31%,
      22%, 22%, 15%. Assumptions: loan bound by T-8 (brief), purchase needs 3 days
      (not sourced; sensitivity rows for 1, 2, 3 and 5 days at 2, 3 and 5 days of
      warning), plant has cash and room, stock free by T. With 2 days of warning
      nothing works unless a purchase can close in 2 days. 68 new tests. $68,000
      unchanged.

- [x] 2026-11-28 Product: purchase route (c), first cut on public data.
      `(cd poc && python3 -m steadpoc.pricemoves)` sets the purchase break-evens
      against BLS PPI WPU06621201 (US thermoplastic resins, monthly, Jan 2019 to Oct
      2026, public domain, via FRED, `poc/data/ppi_thermoplastic_resins_monthly.csv`).
      30-day hold: the price fell more than the 3.0% break-even (through stead.ai) in
      8 of 93 months (9%) and more than 5.0% (direct) in 3 of 93 (3%); worst -6.6%
      (Jun to Jul 2026). 90-day hold: 32 of 91 (35%) and 19 of 91 (21%). A PROXY, not
      polypropylene: an index of all thermoplastics moves less than one grade's spot
      price, so the shares are a floor. Break-evens read from `purchase.py`, not
      retyped. Series checks list every gap, duplicate, bad month or value. 54 new
      tests. $68,000 unchanged.

- [x] 2026-11-27 Product: collateral check, slice (b), split shipments.
      `check_split` and `bind_split` in `steadpoc/collateral.py` run the four checks
      over several bills of lading or delivery orders together: each names the
      order; together they carry exactly its TEU and tonnes; all on one vessel
      (assumption; more than one is refused, not handled); each held by the plant
      and free of security; the whole set tied to one swap at once, all or none,
      and freed together on repayment. One document gives exactly the single check.
      Demo: `--collateral split` (binds), `split-pledged`, `split-short`. Five split
      cases in `python3 -m steadpoc.collateral`. $68,000 unchanged. 81 new tests.
      Mock documents, a proposed check.

- [x] 2026-11-26 Product: collateral check on the demo, slice (a). The demo now runs
      the four checks at T-8, just before bind, as step 3 on screen and as a term
      sheet section after "Goods" (step 4 is the term sheet). `--collateral` picks a
      mock case: clean (default), pledged, mismatch, bank-holds, second-swap, released.
      A failing case shows every reason and "No swap: the late boxes cannot secure the
      loan", and points to the purchase route, which needs no such security. Refused
      earlier (no alert, no match, long stop, vessel limit, not worth it) means no
      check. $68,000 unchanged. 45 new tests. Mock documents, a proposed check.

- [x] 2026-11-25 Product: collateral check before a loan, slice 1.
      `(cd poc && python3 -m steadpoc.collateral)`: four checks before a loan binds,
      all run every time so a refusal lists every reason: the bill of lading or
      delivery order matches the order (booking, consignee, producer, plant, grade,
      TEU, tonnes within an assumed tolerance, default exact); the plant holds the
      original document; no security interest in force on the bind day; a lot
      register so one lot backs one live swap, freed on repayment. Five mock cases.
      62 new tests. Mock data, proposed check, not a live system.

- [x] 2026-11-24 Programme: backtest step 2, slice (a) part 1. Polygon port areas and
      positions as printed in a regulation (`Area`, `parse_dms` in `portcalls.py`);
      first real port file `data/ports/los_angeles_long_beach.json` with the six
      commercial anchorages of 33 CFR 110.214 (F and G as amended in 2025). Marked
      partial (no berths): `--check-port` describes it, a run refuses it. 47 new tests,
      including printed sub-anchorage centres falling inside the right polygon.

- [x] 2026-11-23 Product: purchase route on the demo term sheet. New section "Or the
      plant buys the stock outright (assumptions)" between the alternatives and the
      return leg: cost to the plant with each part, loan or purchase cheaper and why,
      when the loan wins (break-evens), what stead.ai earns on each. Blocked routes
      (no cash, no room) say the loan is the route; the swap is still offered. New
      demo flags `--hold-days`, `--price-change`, `--storage`, `--no-cash`,
      `--no-room`. The $68,000 loan rows are unchanged. 32 new tests.

- [x] 2026-11-22 Product: purchase route against loan route, slice 1.
      `(cd poc && python3 -m steadpoc.purchase)`: cost to the plant of buying the
      stock outright (capital and storage on the extra lot, spot premium, price move
      while held, fee) against the published $68,000 loan; what stead.ai earns on
      each; break-even price fall, holding days and storage rate; cash and room
      blockers; sensitivity table. On the brief's own "about $8,000 a month" the
      purchase is cheaper (about $32,000 through us, about $8,000 direct) unless the
      price of the extra lot falls more than about 3% (5% direct) while held, it is
      held over about 167 days, outside storage passes about $30 per TEU per day, or
      the plant lacks cash or room. All inputs assumptions. 37 new tests.

- [x] 2026-11-21 Programme: backtest step 2, slice 1. `steadpoc/portcalls.py` turns
      Marine Cadastre AIS CSV/ZIP files into port calls (arrival, first moored,
      waiting time, cut-off flags) and lateness against each vessel's own calling
      interval, using earlier calls only. `python3 -m steadpoc.portcalls --port
      PORT.json FILES --csv out.csv`. Every threshold is in `Rules`. 50 new tests,
      all on invented reports; no real AIS run yet (hosts blocked).

- [x] 2026-11-20 Programme: stock feed format and a sample feed. `poc/STOCK_FEED.md`
      (proposed CSV schema, nine columns), `steadpoc/stockfeed.py` (parser that lists
      every error and warning with its line number in one pass and returns no lots if
      any error), `poc/data/sample_stock_feed.csv` (ILLUSTRATIVE, the demo's lots),
      `python3 -m steadpoc.stockfeed FILE` to check a feed, and
      `python3 -m steadpoc.demo --stock-feed FILE`. 55 new tests.

- [x] 2026-11-19 Product: long stop, step 2 part (3). The demo term sheet now shows
      the long-stop date (T+30, assumption), the method estimate from `longstop.py`
      beside the $16,000 placeholder (never in the total), and the per-vessel limit
      check from `accumulation.py`. Two new "no swap" paths with plain reasons: boxes
      due on or after the long stop, and vessel limit full. New flags `--long-stop N`
      and `--vessel-exposure USD`. 19 new tests.

- [x] 2026-11-18 Product: long stop, step 2 part (2), accumulation,
      `(cd poc && python3 -m steadpoc.accumulation)`. Per-vessel and per-event limits
      on agreed value with a plain reason for every refusal; boxes on one vessel must
      share an arrival; expected loss from `longstop.py`; Monte Carlo with one slip
      per vessel against independent swaps; deterministic event stress. Simulated
      book, assumed limits. 36 new tests.

- [x] 2026-11-17 Product: first pricing method for the long stop,
      `(cd poc && python3 -m steadpoc.longstop)`. Chance of passing the long stop from
      an exponential tail on the public 6.65 days, net severity share, loss ratio, and
      a sensitivity table. Assumptions, not a quote. The $16,000 placeholder is
      unchanged. 7 new tests. Built by the CEO agent at Udi's request.
- [x] 2026-11-15 Seed: economics of the worked case, alert rule, same-grade matching,
      simulated end-to-end run, 14 tests.
- [x] 2026-11-16 Programme: data audit (`poc/DATA_AUDIT.md`) and a backtest that runs
      on public data only (`python3 -m steadpoc.backtest`, 28 sourced months in
      `poc/data/`), 25 new tests.
- [x] 2026-11-17 Team and video: demo command `(cd poc && python3 -m steadpoc.demo)`,
      from ETA updates to alert, to stock match with a reason for every refused lot, to
      a one-page term sheet. Text on screen, `--html out/demo.html` for a self-contained
      page, `--arrival YYYY-MM-DD` for calendar dates, `--delay 4` for the no-alert
      path. 30 new tests. Simulation now borrows the September 2026 figures (50.6%,
      6.65 days), as the brief does.
