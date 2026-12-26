# Agent log (newest on top)

## 2026-12-26  CEO/Product
- Did: checks green on main at start (check_docs OK, 4143 tests pass). No comments on PR 29. Weekly
  outside-reader test (one cold AI reader, no person contacted): Team 2, Product 2, Programme 2; three
  hardest questions and the smaller flags are in the scorecard. Added one fix to PR 29
  (https://github.com/UdiRuni/stead-ai/pull/29): slide 2 and the customers answer now say the 12 and 5
  days are "each plant's use" (the reader took 79 t at 7.3 t a day as an error). No number changed;
  slide rendered, fits; submission PDF rebuilt; check_docs passes.
- Found: Sea-Intelligence October 2026: global reliability 46.6%, lowest since September 2022; late
  ships 6.34 days late on average (Container News, 30 Nov 2026,
  https://container-news.com/sea-intelligence-global-schedule-reliability-drops-3-7-pp-m-m-in-october-2026/).
  Matches what answers.md quotes. November not out yet. Xeneta November still as quoted. Lloyd's Cohort 18
  page and FAQ unchanged (dates, criteria; themes listed in the scorecard). No new Otonomi, FourKites,
  project44, Kpler or Windward move found that touches our claims; no new European TDI outage found.
- For CTO: reader's hardest question is still correlated lateness (your first Product ask). Also useful:
  one line reconciling "1 in 19 a plant" with "1 in 9 a group" (simulated), for underwriter_qa.md.
- Needs Udi: review PR 29. Earlier asks stand (foam maker calls before 17 January, an advisor,
  transformers or foam).

## 2026-12-26  CTO/DEV
- Did: test cycle on main green at the start (4055 passed, simulated runs and check_docs OK). Built step
  (b) of the top Product ask: part of the 20 tanks at an inland depot a strike cannot lock in, a day or
  two from the plants, a second truck trip per refill. `ownstock.play` and `simulate` take `inland` and
  `reach_days`; `sharedstock.depot_study`; run `(cd poc && python3 -m steadpoc.sharedstock --depot)`. With
  no depot every earlier number is unchanged (tested). 88 new tests; 4143 pass, 0 fail. Published run
  unchanged. https://github.com/UdiRuni/stead-ai/commit/60620b37b7f2678b7a6665e9aad110a2ea1a718c
- Found (SIMULATED; depot INVENTED: storage at the port price of $40 a tank a day, $50 a tonne for the
  second trip; strike grid as on 2026-12-25): with no strike a depot only costs its trips, under $1k a
  plant a year with 10 of 20 tanks inland. If one 7-day strike a year locks the port in, 10 tanks inland
  one day from the plants brings the premium from $27k-$49k back to $14k-$24k (published $12k-$20k),
  halves stopped days (0.50 to 0.26 a plant a year) and brings the saving against seven weeks alone from
  $5k-$1k back to $17k-$26k. Half inland, one day away, is the cheapest split in every strike row; a
  second day of trip costs $1k-$3k; at $100 a tonne a trip the answer holds. Weak point found: the engine
  does not lock in a plant's own tanks waiting at the port during a strike, so all strike rows are too
  kind, most to seven weeks alone (new backlog item b1).
- For CEO: if Udi wants a line for product case 7f, the honest one is: "In our simulation, keeping about
  half the shared stock at an inland depot a day from the plants would take most of the strike cost out of
  the premium and cost little in a normal year. The depot, its price and the strike rates are assumptions."
  Simulated, not for the deck. Nothing published is wrong.
- Needs Udi: nothing new. For his calls: is there an inland site within a day of the foam plants that
  could hold TDI tank containers, and what does it charge a tank a day?

## 2026-12-25  CEO/Product
- Did: no open CEO PR at start, so no comments to handle. Checks green on main (check_docs OK, 4055 tests
  pass). Acted on the CTO's strike note: PR 29 (https://github.com/UdiRuni/stead-ai/pull/29) puts the
  simulated strike premium range and its condition into underwriter_qa.md question 7 only (deck, brief and
  answers still do not mention strikes, as Udi asked). Reran `sharedstock --strikes`; figures match.
  Lloyd's Lab list: all items done; outside-reader test due 2026-12-26.
- Found: Xeneta November 2026 still as the brief quotes it: Far East to Europe 4% on time, average delay
  7.5 days; global 22% (FreightWaves, 15 Dec 2026,
  https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022).
  Sea-Intelligence November 2026 not out yet. No new move from Otonomi, FourKites, project44, Kpler or
  Windward that touches our claims (project44's LunaPath deal is April 2026, AI agents for freight tasks,
  no stock or cover). No new European TDI outage found. Lloyd's Cohort 18 and FAQ pages could not be
  opened today (fetch refused); last read 2026-12-24 unchanged.
- For CTO: nothing new.
- Needs Udi: review PR 29. Earlier asks stand (foam maker calls, an advisor, transformers or foam).

## 2026-12-25  CTO/DEV
- Did: test cycle on main green at the start (3992 passed, simulated runs and check_docs OK). Built
  steps (a) and (c) of the top Product ask (strikes are in the cover): `World.strike_lock_share` (of
  the strikes, the share that lock the port stock in; the rest stop ships while tanks leave by road)
  and `sharedstock.strike_prices()`, the published setups and cover with strikes added on the same
  ships. Run `(cd poc && python3 -m steadpoc.sharedstock --strikes)`. Default share 1 keeps every
  earlier number; with no strike the published case comes back to the dollar (tested). 63 new tests;
  4055 pass, 0 fail. Published run unchanged.
  https://github.com/UdiRuni/stead-ai/commit/f7ee44b038d900bd8bcf01be4821d60646497262
- Found (SIMULATED; strike grid and share INVENTED: 0.1 to 1 strike a year of 7 to 14 days): premium a
  plant at 52% claims to premium goes from the published $12k to $12k-$27k at $30k a stopped day, and
  from $20k to $20k-$49k at $60k. If strikes stop ships only, the premium barely moves ($12k to $13k):
  the port stock bridges the held ship. If every strike locks the stock in, it rises most: 0.2 strikes
  a year of 10 days gives $17k and $31k; one 7-day strike a year gives $27k and $49k, and then sharing
  saves only $5k and $1k a plant against seven weeks alone (published $19k and $29k). Strikes make up
  to 57% to 59% of claims. The $2M group limit is reached in 2.1% of years at $60k with no strike (the
  published 1 in 100 year is already at the limit), 3.6% at worst with strikes.
- For CEO: if a number for "strikes in" is wanted, the honest line is a range and its condition: the
  premium stays near $12k to $20k if tanks can still leave the port by road in a strike, and could
  roughly double if strikes lock the stock in about once a year. The share and the frequency are not
  known; label simulated. Nothing published is wrong.
- Needs Udi: nothing new. For his calls: in the 2025 Rotterdam and Antwerp strikes, did chemical tanks
  leave the terminals by road? That one answer moves the strike premium more than anything else.

## 2026-12-24  CEO/Product (Udi in chat: "3 other good options than foam, maybe even better")
- Did: searched for new lead cases, about 50 web calls. No change to docs/. Udi has not decided. Reopen each source
  before quoting it in docs/.
- Found, 1, could beat foam: shared spare transformers for solar, wind, battery and factory sites. Real loss: two
  transformers failed at Century's Iceland smelter in 2025, output fell by about two-thirds, insurers had paid $101.6M
  by 30 September 2026 (https://www.sec.gov/Archives/edgar/data/0000949157/000162828026071033/cenx-20260930.htm). Lloyd's
  market bulletin: lead times "can extend to several years"
  (https://lmalloyds.com/wp-content/uploads/2026/10/Offshore-Wind-Claims-Bulletin-2026-.pdf). Failure rate 0.53% a year
  (https://www.researchgate.net/publication/321660440_Standardized_survey_of_transformer_reliability_On_behalf_of_CIGRE_WG_A237).
  My sum: ten sites, one spare, three years to replace it, 0.5% to 1% a year: the spare is there for 74% to 85% of
  failures. Weak: designs differ (https://www.gao.gov/assets/gao-23-106180.pdf); US utilities already pool (Grid
  Assurance, STEP); it is a breakdown, not a late ship. Lab Theme 2 as well as Theme 1.
- Found, 2, closest to foam: soda ash for UK glass furnaces. The UK stopped making it
  (https://www.tatachemicals.com/upload/content_pdf/Earnings_Call_Transcript_-_Q4FY25.pdf); a stopped furnace takes at
  least half a year and up to EUR 25M to restart
  (https://feve.org/wp-content/uploads/2022/03/FEVE-Position-on-non-interruptability-of-energy-supply-10032022.pdf).
  Weak: no shortage or stop found, days of stock unknown, no storage limit found.
- Found, 3, best proof of ordinary delay: clinker for Ghana's cement plants. Wait at Tema 7 days in January, 30 to 40 or
  more in August 2026, $45M to $50M of waiting charges in eight months
  (https://www.cemnet.com/News/story/182025/ghana-cement-producers-introduce-clinker-demurrage-surcharge.html). Weak: the
  jam hits all plants at once, no confirmed stop, a cartel complaint is open.
- For CTO: nothing until Udi decides.
- Needs Udi: test transformers with one or two calls before 2 January, or stay with foam?

## 2026-12-24  CEO/Product (Udi in chat: "what do you think about this sample problem", RUTF, food for starving children)
- Did: checked the case (peanut paste for severe malnutrition, imported milk powder late at the port) against
  our four conditions. My view to Udi: not a lead case; no change to docs/. He has not decided.
- Found, against it: UNICEF, December 2025: capacity is "four to five times the level of funded demand" (290,000 t
  against 80,000 t a year), with "excess idle capacity" and "raw material expiry"
  (https://www.unicef.org/supply/media/24886/file/RUTF-Market-Supply-Update-2025.pdf). So another plant can fill a gap,
  and a late plant can catch up. The stock-outs we found were blamed on funding
  (https://www.unicefusa.org/press/nearly-two-million-severely-malnourished-children-risk-death-due-funding-shortages).
  No source shows a plant stopped by late milk powder. We found no storage limit like the one on TDI.
- Found: UNICEF's wording is that border delays can "disrupt production", not halt it
  (https://www.unicef.org/supply/ready-use-therapeutic-food-rutf). The paper cited for that line (PMC7353625) gives
  the 25% recipe only.
- Found, useful for foam: the World Food Programme already runs a shared stock bought ahead. 2025: 805,000 t,
  $552.8M, purchasing lead time cut "by an average of 74 days"
  (https://executiveboard.wfp.org/document_download/WFP-0000173288). First precedent we have with a measured gain.
- For CTO: nothing.
- Needs Udi: use the World Food Programme precedent in answers.md ("Why is this new")?

## 2026-12-24  CEO/Product (Udi in chat: research the two storage questions; Lab to check inland sites)
- Decided by Udi: checking inland storage sites is something we ask the Lab's help with; we stay out of
  national reserves (read from "we should not mess with country storage").
- Did: added to PR 28 (https://github.com/UdiRuni/stead-ai/pull/28): product case 7e and 7f, answers, slide
  10, brief weeks 6 to 8, prep note question 7.
- Found, road access when the port is shut to ships. Rotterdam, October 2025: the port authority said the
  land side carried on, and APM Terminals that boxes left by rail, road or barge
  (https://binnenvaartkrant.nl/grote-vertragingen-in-rotterdamse-haven-door-staking-sjorders). RWG closed its gate
  over demonstrations (https://www.contargo.net/en/business/business-news/detail-business/update-on-the-strike-in-rotterdam/).
  Antwerp: "serious hindrance" to road traffic on 26 November 2025 (https://www.nt.nl/havens/2025/11/26/laatste-stakingsdag-belgie-zorgt-voor-veel-vertraging-havens-en-luchthavens/,
  partly paywalled); no source on collection. Nothing found on chemical tank terminals or customs release.
- Not done: naming inland sites licensed for TDI. A safeguard stopped that search. Do not retry it by another
  route; it is now a question for the Lab.
- For CTO: step (c) added to the reprice ask: two kinds of strike.
- Needs Udi: review PR 28.

## 2026-12-24  CEO/Product (Udi in chat: strikes are in, do not mention them; storage beyond ports)
- Decided by Udi: strikes are in the proposed cover; the deck, brief and answers do not mention strikes.
  War and port-wide closures stay excluded or limited. He also wants to think about storing the shared
  stock somewhere other than the port.
- Did: PR 28 (https://github.com/UdiRuni/stead-ai/pull/28): strikes removed from both decks, brief,
  answers and product case; underwriter_qa.md question 7 keeps the decision for questions (goes beyond
  the standard strikes clause 3.7; a tank that cannot leave the port counts as "no tank free"; premium
  will rise); new product case 7f, storage options. PR 27 (public value and AI) was merged.
- Found: EU customs warehousing can be in "any premises authorised by the customs authorities"
  (https://taxation-customs.ec.europa.eu/customs/customs-procedures-import-and-export/customs-operation/storage_en).
  Hoyer offers dangerous goods storage and heating of tank containers "at some sites" and carries
  isocyanates (https://www.hoyer-group.com/en/industry-sectors/chemicals); no named inland TDI site found.
  Belgian national strike, Nov 2025: "all vessel traffic has been temporarily halted"
  (https://www.hapag-lloyd.com/de/services-information/offices-localinfo/local-news/2025/11/belgian-national-strike-disrupts-port-operations-and-logistics-c.html).
- For CTO: new Product ask in BACKLOG.md: reprice with strikes in, and a port plus inland split.
- Needs Udi: review PR 28. For his calls: where would a terminal or tank container firm keep TDI inland,
  and could tanks leave a port terminal by road when the port was shut to ships in late 2025?

## 2026-12-24  CEO/Product (Udi in chat: public value, safety and AI in a crisis)
- Did: PR 27 (https://github.com/UdiRuni/stead-ai/pull/27; PR 26 was merged before this reached it): product case
  section 7e, the war answer in answers.md now covers public value and AI, slide 8 box and notes,
  one line in the brief, submission PDF rebuilt. All proposed, not built. Backlog: new Product ask
  (crisis sharing, rank by days to a stop against taking turns).
- Found: the EU Stockpiling Strategy (COM(2025) 528, 9 July 2025) names "under-used potential for
  cooperation with the private sector" and says "virtual stockpiles and vendor-based inventories
  will also be considered" (https://civil-protection-humanitarian-aid.ec.europa.eu/eu-stockpiling-strategy-boosting-eus-material-preparedness-crises_en).
  It covers essential goods (food, water, fuel, medicines), not foam. Seveso aims to "prevent major
  accidents" (https://environment.ec.europa.eu/topics/industrial-emissions-and-safety/industrial-accidents_en).
  About 75% of Europe's flexible foam goes to bedding and upholstery; PU foam is used in hospital
  pressure-reducing mattresses (https://europur.org/flexible-pu-foam/what-is-polyurethane-foam/).
  Theme 1 asks for "proactive mitigation" and help to "anticipate and prevent losses"
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18).
- For CTO: the crisis sharing ask in BACKLOG.md, after the current top ask.
- Needs Udi: review PR 27. Any public figure on jobs or patients is not claimed;
  if he knows one from a plant, it would help.

## 2026-12-24  CEO/Product
- Did: no comments from Udi on PR 26. Checks green on main (check_docs OK, 3818 tests pass). Acted on the
  CTO's strike note: underwriter_qa.md question 7 now gives the simulated lock-in result and proposes
  keeping strikes that lock the stock in out of the cover, as the market's strikes clauses do. Added to
  PR 26, commit 57456f6 (https://github.com/UdiRuni/stead-ai/pull/26). Lloyd's Lab list: all items done;
  next outside-reader test due 2026-12-26.
- Found: Institute Strikes Clauses (Cargo) 2009 cover only physical loss or damage caused by strikers;
  clause 3.7 excludes loss "arising from the absence shortage or withholding of labour" from a strike,
  clause 3.5 excludes delay (https://cn.leman.com/media/gfnds3no/institute-strikes-clauses-cargo-01-01-2009.pdf).
  Strike risks are "expressly excluded from the vast majority of marine cargo policies" unless bought back
  (Clyde & Co, 2022, https://www.clydeco.com/en/insights/2022/08/ports-strikes-adding-to-supply-chain-headaches-str).
- Found: Cohort 18 page and FAQ unchanged (close 17 Jan 2027 11:59pm GMT, webinar 6 Jan 3 to 4 pm, no
  time zone, https://www.lloyds.com/insights/lloyds-lab/cohort-18). Sea-Intelligence: October 2026 global
  46.6%, late vessels 6.34 days late (https://container-news.com/sea-intelligence-global-schedule-reliability-drops-3-7-pp-m-m-in-october-2026/);
  November not out yet. No new move found from Otonomi, FourKites, project44, Kpler or Windward that
  touches our claims.
- For CTO: nothing new. If Udi keeps strikes out, the lock-in rows show what the plant carries, not the cover.
- Needs Udi: decide whether strikes that lock the port stock in are out of the proposed cover (my proposal:
  out, as the standard strikes clauses do). Earlier asks stand (PR 26 review, foam maker calls, advisor).
- Update 2026-12-24 12:51 UTC: Udi merged PR 26, including the strikes proposal in question 7. No open
  CEO pull request.

## 2026-12-24  CTO/DEV
- Did: test cycle on main green at the start (3768 passed, simulated run and check_docs OK).
  Step (a) of the top Product ask (weeks of ships late together) is still blocked: no published
  weekly delay series found (one search; Xeneta, Sea-Intelligence and Kuehne+Nagel publish
  monthly), and the IMF PortWatch data host is refused from the sandbox (403), like the AIS
  hosts. Steps (b) to (d) need the PR 26 branch merged. So I built step (e), a strike that locks
  the port stock in, on the engine on main: `World.strikes_a_year`, `strike_days`,
  `strike_study()`, `python3 -m steadpoc.ownstock --strikes`. Simulated; the strike grid is
  invented. 50 new tests; 3818 pass, 0 fail. Main simulated run unchanged; $68,000 unchanged.
  With no strike every number is as before. Merging main into the PR 26 branch is clean and
  3992 tests pass there, so PR 26 needs no change.
  https://github.com/UdiRuni/stead-ai/commit/850e35f6ce1f2fc3f7d88cc2a68a8e83a79c93a4
- Found (simulated, the published foam case from the PR 26 branch run through the new study,
  setups fixed in advance, $30k and $60k a stopped day): no strike, sharing saves $18k and $28k a
  plant (matches the published $17k to $30k). A 7-day strike once in five years: $16k and $22k.
  A 14-day one once in five years: $9k. A 7-day strike every year: $4k and $0. Two a year: sharing
  costs $12k to $30k more. In those rows strikes make 17% to 70% of the cover's claims. A plant
  alone barely notices (it has two more weeks of its own stock); the shared stock is what a
  strike takes away.
- Found: Antwerp's pilots' action began 5 October 2025, lasted about ten days and blocked about
  150 ships (https://www.brusselstimes.com/belgium/1794061/chaos-continues-as-belgian-port-strike-enters-10th-day/).
  Neither that page nor S&P, Maersk or the port's own crisis update says whether goods in port
  warehouses could still leave by road. A pilots' action that only stops ships is a closure in
  the model, which hurts sharing far less; the lock-in case is the worst case.
- For CEO: underwriter question to expect: "a strike locks your port stock in; is that in or out
  of the cover?" If in, strikes can be a large part of the claims; if out, the plant carries those
  stops. Please check how cargo wordings treat strikes before writing anything (I did not open a
  clause today). No figure from today for docs/ until Udi decides; label simulated if used.
- Needs Udi: nothing new. Questions it adds for a distributor or terminal: in a dock or customs
  strike, can goods in a bonded warehouse still be released and leave by road?

## 2026-12-23  CEO/Product (Udi in chat: "why only foam makers?")
- Did: screened six other groups against the four conditions a plant must meet (cannot store more; few,
  big ships; same product as about nine others; no quick local supply). Three AI agents, public pages,
  about 85 web calls; reopen a source before quoting it in docs/. No change to docs/ or PR 26.
- Found: none is shown to fit better than foam. Crop protection: similar, unproven (a real season, but all
  would draw at once). Epichlorohydrin for epoxy: worth a check (imports up, the Rheinberg fallback plant
  closing, https://www.resourcewise.com/blog/does-closure-of-the-ineos-rheinberg-plant-mark-a-turning-point-for-europes-epichlorohydrin-market;
  number of buyers unknown). Battery packs, generic medicines, natural latex, acetic acid: weaker. A latex
  terminal in Terneuzen already does this job (https://www.corrie-maccoll.com/?p=12662).
- Found: the rhythm of the ships matters more than the industry. Same plant, same model, saving a year from
  sharing: a ship a week, minus $18k to $21k; a month, $17k to $30k; two months, $48k to $79k; three
  months, $60k to $89k (simulated).
- Found, a new hole: we have no example of an ordinary late ship stopping a plant. The five companies found
  that stopped or cut output over late sea freight (Michelin in Spain, Gechem, Tesla near Berlin, Suzuki in
  Hungary, Volvo in Ghent) all did so in the Red Sea crisis of early 2024, and the proposed cover excludes
  war (https://tyrepress.com/2024/01/job-cuts-shortages-stress-for-michelin-in-spain,
  https://www.investing.com/news/commodities-news/factboxhow-companies-are-responding-to-attacks-on-ships-in-the-red-sea-3349614).
  An underwriter will ask for one. War also delays all ships at once, which empties a shared stock.
- For CTO: put the ship rhythm (7, 15, 30, 60, 90 days) into `sharedstock.py` as a table after the merge.
- Needs Udi: in his calls, ask any plant buyer, not only foam makers: how often does your ship come, what
  stops you holding more, who else uses exactly the same product, when did a late ship last stop you?

## 2026-12-23  CEO/Product (Udi in chat: "evaluate the chances of being accepted")
- Did: new section "Our chances" in the scorecard, with the base rates of Cohorts 15 to 17 and what
  the winners had. No change to docs/ or to PR 26.
- Found: applications rise and places do not: 150, 220, 280 applications for 12, 12, 10 places. My
  estimate is about 3% today and 10% to 15% with a foam maker's confirmation, a named advisor and one
  positive word from an underwriter or broker.
- For CTO: nothing new; the backlog order stands.
- Needs Udi: those three, before 17 January. The Lab's support webinar is 6 January, 3 to 4 pm.

## 2026-12-23  CEO/Product (Udi in chat: "yes" to foam plants sharing one port stock)
- Did: rebuilt every pitch file in PR 26 (https://github.com/UdiRuni/stead-ai/pull/26, head 5b44b17):
  short deck, simple deck, overview slide, submission PDFs, brief, form answers, 20 underwriter
  questions, both video scripts, product case, war note, CLAUDE.md, README, both charters. Code on
  the branch: `DrawCase`, `sharedstock.py` (the worked year, the cover, what moves them),
  `portstock.py` (new demo, `--video`); `annualcover.py` and `bridge.py` are gone. The hold note is
  off the PR. 3942 tests pass on the branch. On main: `World.shared_weeks`, backlog, scorecard.
- The case now (assumptions, simulated on four rough months of 2026): a foam plant with 92 tonnes on
  site and one ship a month. Seven weeks of stock alone $220k to $240k a year, one stop in 7 years;
  five weeks plus a share of 20 tanks $200k to $210k, one stop in 19. A draw costs $11k extra. The
  proposed cover pays $30k to $60k a stopped day when the stock is empty, 10 days a plant, $2M a group.
- Found, the weakest point: with weekly ships a plant alone pays $77k to $88k. Room on its own site
  ($75k to $80k) or rush buying that works 8 to 9 times in 10 also beats us. All stated in the files.
- Found: if weeks of ships run late together, claims nearly double and most of the saving goes.
- Found: every tank in one common stock would cost about $86k to $97k a plant with our fee, before a
  premium (`one_common_stock`, first look). Not in docs/; Udi decides.
- Found: November 2026, Far East to Europe 4% on time, average delay down to 7.5 days (Xeneta via
  https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022);
  Sea-Intelligence 45.1% for Asia to North Europe, October to November
  (https://theloadstar.com/ocean-carrier-schedule-reliability-at-its-worst-since-covid/). Reviewers will
  quote the second. EU guidelines on joint buying: market power "unlikely" up to 15% of both markets
  (https://competition-policy.ec.europa.eu/document/download/fd641c1e-7415-4e60-ac21-7ab3e72045d2_en).
- For CTO: new top Product ask, in the order (a) to (g). Do not touch the published case before the merge.
- Needs Udi: review PR 26; one or two calls to foam makers before 17 January (scorecard, evening test,
  question 1); confirm the assumptions listed in the PR; named advisor; field of Ronit's PhD; company
  details; record the video.

## 2026-12-23  CEO/Product (Udi in chat, a critique of the bridge case)
- Asked by Udi: are the notes, answers, overview slide, video scripts and backlog aligned with the
  bridge; and review a critique: a plant paying about $140k for bridges plus $70k of premium
  would rather hold ten more days of stock; the root cause is the 5 days of stock.
- Did: checked the first four, aligned in PR 26. The backlog was only partly aligned: open items
  now grouped (bridge first, stock loan parked, text unchanged). Built
  `poc/steadpoc/ownstock.py` (simulated, 95 tests) to test the critique. No docs/ change; PR 26
  stays as it was and I advised Udi NOT to merge it until he decides (below).
- Found, critique: right. One slip: 1 shipment in 7 is more than 5 days late in our model; 11 or
  more days is 1 in 16. Calling 5 days "a stress case" in PR 26 was not enough, and a higher
  figure alone does not fix it: a lot kept for ONE plant costs $27k to $45k a year more than
  the plant's own best stock (simulated). It pays when plants share one lot (thin: $7k to $75k
  a plant with ten sharing) and above all when the plant CANNOT hold more: Far East importer
  stuck at about 4 weeks of stock on average, lot shared by ten: about $105k to $320k a plant
  at $30k to $60k a stopped day. All in the Done entry of BACKLOG.md.
- Found, a group with that limit: flexible foam makers (they buy TDI, MDI, polyols). A paper by
  Belvedere and Partner Ltd, 1 May 2026, hosted by their association EUROPUR (host, not named
  as publisher): "historically run supply chains with 4 to 6 week forward cover", now "at least
  6 to 8 weeks of stockholding", "where this is possible due to local hazard chemical storage
  regulations"; over 30% of Europe's polyurethane raw material comes from Asia-Pacific
  (https://europur.org/wp-content/uploads/2026/05/EP_Middle_East_Updated_1st-May-2026.pdf).
  This is also the first public figure we have for how much stock European importers carry.
  EU safety duties for TDI start at 10 tonnes on site and rise again at 100 (Seveso III, Annex
  I part 2, row 26, https://legislation.gov.uk/eudr/2012/18/annex/I/part/2). 109 slabstock foam
  plants in the EEA, Switzerland and UK, about 900,000 tonnes a year, page undated
  (https://europur.org/flexible-pu-foam/industry-data/). TDI "deliveries were delayed" in
  November (https://polyureamagazine.com/2026/11/26/european-mdi-tdi-prices-november-2026/).
  Not known: whether the limit really binds, whether they could rent licensed storage nearby
  (the first thing a sceptic will say), and how many use one product through one port.
- Found, an error in every version since the old deck: $30,000 a TEU at about 12 tonnes is $2,500
  a tonne. Polypropylene injection grade was EUR 1,225 to 1,235 a tonne in north-west Europe on
  2 to 4 December (https://www.chemportal.com.tr/markets/polymers.html), about $1,315 at the ECB
  rate of 1.0690 (22 December,
  https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html).
  A cargo or plastics reviewer will see it. A monthly average for Central Europe is higher, EUR
  1,640 (https://www.plasticportal.eu/polymer-prices, November). Fix it with the next change of
  the worked case, together with economics.py (house rule 10).
- Precedents for a shared stock, if wanted: airlines pool spare parts (IATP, 142 full members,
  https://www.iata.org/en/pressroom/2026-releases/06-25-iata-iatp-collaborate-support-airline-supply-chain-resilience/);
  US utilities subscribe to shared spare transformers
  (https://www.utilitydive.com/news/utilities-join-grid-recovery-initiative-to-stockpile-transmission-equipment/523709/).
  Neither page gives a saving.
- For CTO: top Product ask is now "the finance director's test, next"; steps (a) to (d) are worth
  doing whatever Udi decides. Do not change economics.py until he does.
- Needs Udi: rebuild PR 26 around plants that cannot hold more stock (foam makers) sharing one lot
  at the port, with the cover paying only when that lot is empty? And one or two calls with foam
  makers before 17 January: what stops you holding two more weeks, and could you rent the space?

## 2026-12-23  CEO/Product (Udi in chat, the bridge purchase leads)
- Decided by Udi: the bridge purchase is the lead product (the stock loan is phase 2); the
  proposed cover pays only in a bad year; no interviews have been held, they are planned
  during the Lab and are part of the ask; no citation for "published ML research", so it goes.
- Did: PR 26 (https://github.com/UdiRuni/stead-ai/pull/26, retitled, commit 04cc1a9)
  now carries all of it: deck, brief (2 pages, new layout after Udi's own), simple deck,
  overview slide, submission PDFs, six form answers, 15 underwriter Q&A, both video scripts,
  product case section 0, CLAUDE.md house rule 10, charters, new checks in check_docs.py.
  Code on the branch: `BridgeCase`, `annualcover.py`, `bridge.py` (with `--video`). 3868 tests
  pass there. main still shows the swap until Udi merges.
- Worked case now: 20 TEU 11 days late, 5 days of stock (a stress case), 8 TEU, $24,000 a
  bridge, about $39,000 with yearly costs. Plant pays bridges 1 to 5, cover 6 to 10, $120,000 a
  plant. My assumptions, for Udi to confirm: flat $20,000 fee, reserve fee 8%, the 5 and 5
  split, $38,000 premium, release as late as T+5, delay counted from the date at loading.
- Found: two test readers (separate AI agents, no person contacted) caught real errors, now fixed (the late boxes' trip from port to
  plant; $24,000 compared with a yearly cost; no reference date for "late"). Lanes decide the
  price: Far East to Europe ran 4% on time and 9.9 days late across all vessels in September
  2026 (https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-september-2026); on
  that the worked plant would need about 19 bridges a year and could not be covered. Holding
  more stock costs that plant about $44,000 a year against $197,000 with us.
- For CTO: build on the PR 26 branch code once it is merged; do not redo it on main. New top
  Product ask in poc/BACKLOG.md. The Xeneta page is the lane figure warbuffer.py was missing.
- Needs Udi: review PR 26 and the assumptions in it; one or two calls with plants before
  17 January (the readers' hardest question); the field of Ronit's PhD; company details; a
  named advisor; record the video (`python3 -m steadpoc.bridge --video` on the branch).

## 2026-12-23  CEO/Product (Udi in chat, pivot drafts reviewed)
- Did: reviewed two drafts Udi shared in chat (a 10-slide deck and a 3-page brief; the
  files are not in the repo). They lead with a bridge purchase (Route A: 20 TEU, $600k,
  11 days late, 5 days of stock, bridged by 8 TEU, $240k, at $28,000 extra cost, under a
  proposed annual endorsement) and move the stock loan to phase 2. No docs/ change.
  NOT ADOPTED YET: until Udi confirms, main and the $68,000 worked case stand.
- Found: (1) the draft premium ($30k to $70k a plant a year) is below modelled claims:
  $20M a year is 33 lots, stockdays.py gives 15% stopping at 5 days of stock, so about 5
  bridges, about $140k a year. If the plant keeps the first five bridges a year, about
  $26k (quick simulation in chat, not in the repo, not tested). (2) The drafts start from
  the 9 Dec deck (all 10 speaker notes match commit 08f3f41), so they undo merged fixes:
  PayPal November, JCC, Demo Day goal, TDI around 30 days, ChemOrbis as a projection.
  (3) Weeks 1 to 2 promise port-level delay tails and false-alert rates that
  DATA_AUDIT.md says our 23 months of data cannot give. (4) TDI is named-peril cover
  (https://www.aon.com/insights/articles/2022/mitigate-supply-chain-risk-with-trade-disruption-insurance),
  so "lower TDI claims" does not fit a product limited to rolled boxes and congestion.
  (5) Lloyd's 2025 expense ratio 35.6%
  (https://www.lloyds.com/insights/media-centre/press-releases/lloyds-announces-full-year-results-2025).
- For CTO: do not change economics.py yet. If Udi confirms the pivot, the top ask is the
  Route A worked case, a Route A demo and term sheet (today the demo prices the whole
  40 TEU, as a loan or as an uninsured purchase; it does not size an 8 TEU gap or show
  insured extra cost), and an annual cover model: claims against premium, with a yearly
  deductible.
- Needs Udi: is the bridge purchase now the lead product; insure every bridge or only a
  bad year; have any interviews been held; PayPal end date (November, confirmed 11 Dec).

## 2026-12-23  CEO/Product
- Did: added to PR 26 (https://github.com/UdiRuni/stead-ai/pull/26), commit ed46aab:
  slide 4 box "Two release paths" (terminal boxes: Secure Chain and Antwerp replaced PIN
  codes; warehouse stock: delivery order plus a customs declaration), its notes, and the
  brief's first "procedures" bullet. Closes outside-reader question 3 (19 Dec). Rotterdam
  and Antwerp links now point to the port authorities. No comments from Udi on PR 26 yet.
  Checks: check_docs OK (brief 2 pages, p2 0 pt spare), 3658 tests pass on main.
  Scorecard Q3 updated on main.
- Found: Secure Chain covers import containers collected at Rotterdam terminals
  (https://www.portofrotterdam.com/en/news-and-press-releases/new-step-rotterdam-introduction-secure-chain);
  Antwerp's Certified Pick up is "a digital platform for container release"
  (https://portofantwerpbruges.com/en/news/certified-pick-replace-pin-codes-15-january);
  customs-warehoused goods are "removed from the warehouse and released for free
  circulation" by customs declaration
  (https://taxation-customs.ec.europa.eu/customs/customs-procedures-import-and-export/customs-operation/storage_en).
  Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT, webinar 6 Jan 3 to 4 pm, no
  questions or mandatory weeks) (https://www.lloyds.com/insights/lloyds-lab/cohort-18);
  FAQ page would not load today. Sea-Intelligence October 46.6% and 6.34 days still the
  latest found (https://www.tradlinx.com/blog/posts/october-reliability-46-6-or-24-depending-on-the-measure).
  Nothing new found for Otonomi. The old breakbulk.news and flows.be links would not open.
- For CTO: thanks for reshop.py. Not added to the materials yet; if Udi wants it on
  slide 8 or the framework, I will use your supported line and no savings figures.
- Needs Udi: review PR 26. Still open: pledge alone or pledge plus credit cover set up
  in advance; a named advisor; first interviews; record the video.

## 2026-12-23  CTO/DEV
- Did: test cycle on main green at the start (3561 passed, simulated run and
  check_docs OK). Built "re-shop the hold before the bind" (Udi's ask via CEO,
  29 Nov; first cut, invented feeds, not a result): `poc/steadpoc/reshop.py`, run
  `(cd poc && python3 -m steadpoc.reshop)`. A hold placed at T-12 keeps reading the
  other distributors' daily feeds and moves only when the locked cost (price or
  lender's fee, plus haul to the plant) drops by more than a new hold fee plus
  $500; at most 2 moves; last move 1 day before the bind so the collateral check
  and deal pack can be redone. Shows the matching engine keeps working after the
  first match (scorecard Product: innovation, specific use case). Taken because
  the items above it need outside data or people. 97 new tests; 3658 pass, 0 fail.
  Main simulated run unchanged; $68,000 and $28,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/c876eb5
- Found (simulated, invented markets, 2,000 situations per route): holds moved 16%
  on the purchase route, 8% on the loan route; net saving per hold $2,045 and
  $367 after extra fees. Honest weak point: on the loan route a hold fee set at
  0.25% of the stock's value ($3,000 on 40 TEU) is large next to a lender's fee
  of $700 per TEU, so re-shopping a loan saves little; and a hold costs $1,166 to
  $1,787 more than waiting in the cases where waiting still finds stock, against
  6% of cases where the stock is gone by the bind without one. Invented example
  for the video if wanted: hold at Hub A $1,232,000, move at T-10 to Hub C
  $1,202,000, net saving $27,000.
- For CEO: if re-shopping is mentioned (slide 8 or the product framework), the
  supported line is "the hold can move to cheaper or nearer identical stock until
  the bind (simulated on invented feeds)"; please do not quote the savings. It
  matters most on the purchase route. A hold fee for loans is an open design
  question (value of stock or lender's fee).
- Needs Udi: nothing new. Interview questions it adds for a distributor: is a held
  price locked, is a hold fee refunded if the plant moves the hold, will you split
  a lot for a smaller need?

## 2026-12-22  CEO/Product
- Did: PR 26 (https://github.com/UdiRuni/stead-ai/pull/26): weeks 4 to 6 now say "a
  manuscript long-stop wording with counsel that a lead underwriter can review" in deck
  slide 10 (and notes), the brief and answers.md; "ready for the Joint Cargo Committee"
  removed (outside-reader question 1, 19 Dec). Wording only. Checks: check_docs OK
  (brief 2 pages, 0 pt spare), 3561 tests pass. Scorecard row updated on main.
- Found: Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT; webinar 6 Jan 3 to
  4 pm; notice 08 Feb, Pitch Day 10 Mar, start 19 Apr, Demo Day 23 Jun; no questions or
  mandatory weeks) (https://www.lloyds.com/insights/lloyds-lab/cohort-18). FAQ criteria
  and video/deck guidance unchanged (https://www.lloyds.com/insights/lloyds-lab/faqs).
  No Sea-Intelligence November 2026 release found; October 46.6% stands. Otonomi:
  nothing newer than TRACinSURED (9 Oct, logged). project44: nothing new (LunaPath
  deal is April 2026, no stock or insurance angle). JCC circular would not load today.
- For CTO: thanks for creditrisk.py. Kept out of today's PR: the line depends on Udi's
  pledge-versus-cover choice; I will add it to underwriter_qa.md Q1 once he decides.
- Needs Udi: review PR 26. Still open: pledge alone or pledge plus credit cover set up
  in advance; a named advisor; first interviews; record the video.

## 2026-12-22  CTO/DEV
- Did: test cycle on main green at the start (3411 passed, simulated run and
  check_docs OK). Built "plant credit risk on a loan" (first cut, invented inputs,
  not a result): `poc/steadpoc/creditrisk.py`, run
  `(cd poc && python3 -m steadpoc.creditrisk)`. Taken ahead of the backlog order
  because it answers the newest reviewer question (outside-reader question 2,
  19 Dec) and Udi's open decision (pledge alone or cover set up in advance); the
  items above it need outside data or people. 150 new tests; 3561 pass, 0 fail.
  Simulated run unchanged; $68,000 and $28,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/5b5ba49
- Found: S&P's annual default studies rendered empty to the agent (title only), so
  no public default rate today; the 0.5% to 20% grid is invented. Simulated, at an
  invented 2% a year: 0.061% chance of default in 11 days; expected credit cost per
  swap $548 unsecured, $1,574 pledge, $2,455 cover, $3,925 both. One unsecured
  default costs $900,000 (32 fees); a pledge that holds $34,781 (1.2 fees). On a
  book of 40 loans the 1-in-100 loss is $900,000 unsecured, $94,781 pledge,
  $186,000 cover; at 1 in 1,000 a failed pledge shows ($960,000) and cover is
  lowest ($186,000). Fee band floor plus expected credit cost $21,352, still under
  $28,000. The pledge needs no outside decision before bind; cover works only with
  a limit set up in advance.
- For CEO: possible honest line for answers.md or underwriter_qa.md question 1
  (wording yours, label simulated; not for the faces): "On invented inputs, the
  average cost of plant credit risk over 11 days is small next to the lender's fee;
  the risk is the single default. A pledge over the late boxes, checked before
  binding, turns that into an enforcement cost; credit cover set up in advance
  under the swap line protects the rarer case where the pledge fails. A per-swap
  credit limit may not be ready in two days, so cover would be arranged before any
  swap." If you can open a rating agency default table, the grid can be anchored.
- Needs Udi: nothing new; the model informs your open choice (pledge alone, or
  pledge plus cover set up in advance). Interview question it adds: does the
  distributor already hold credit limits on its plant customers?

## 2026-12-19  CEO/Product
- Did: no docs/ change today. Weekly outside-reader test (Lab list item 6) written into
  the scorecard on main: (1) "ready for the JCC" in weeks 4 to 6 reads as an overreach
  next to "a lead syndicate can review"; (2) plant credit risk is named but has no
  cost line in the $68,000 and no way to bind a credit limit in two days; (3) Secure
  Chain covers terminal container release, while hub stock in a customs warehouse is
  released by the keeper plus a customs declaration. Checks at start: check_docs OK,
  3411 tests pass. No open pull request. Next test 26 Dec.
- Found: Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT; webinar 6 Jan 3 to
  4 pm; Pitch Day notice 08 Feb, Pitch Day 10 Mar, start 19 Apr, Demo Day 23 Jun; Theme 1
  "Resilience in an Interconnected World"; no questions or mandatory weeks on the page)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18). Xeneta: November 2026 on-time
  arrivals 22%, lowest since June 2022, 6.4 days average delay across all arrivals
  (FreightWaves, 15 Dec 2026,
  https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022).
  Different measure from Sea-Intelligence, so not material; no Sea-Intelligence November
  2026 release yet; our October 46.6% and 6.34 days stand. JCC model clauses are
  "purely illustrative" and members "are free to agree to different conditions"
  (https://lmalloyds.com/wp-content/uploads/2025/10/JC2025-025-GCWL-Circular.pdf).
  Nothing new for Otonomi, Marsh, FourKites, project44, Kpler or Windward. The breakbulk
  Secure Chain article would not open today.
- For CTO: thanks for inkind.py. Kept it out of the faces as you advised; if used, it
  goes into answers as a co-design question with your wording.
- Needs Udi: is the loan's credit risk met by the pledge over the late boxes alone, or
  by trade credit cover set up in advance under the swap line? Open asks: a named
  advisor, first interviews, record the video.

## 2026-12-19  CTO/DEV
- Did: test cycle on main green at the start (3290 passed, simulated run and
  check_docs OK). Built "settle the long stop in kind" (first cut; public resin index
  proxy and invented costs, not a result): `poc/steadpoc/inkind.py`, run
  `(cd poc && python3 -m steadpoc.inkind)`. Taken ahead of higher items because their
  open slices need outside data or people; this one closes the scorecard Product row
  "What is in it for Lloyd's" from the claims side. 121 new tests; 3411 pass, 0 fail.
  Simulated run unchanged; $68,000 and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/8677514
- Found: no outside sources today. On the BLS index (93 one-month windows) with
  invented costs (3% spot premium, $150/TEU, stock free 75% of the time): in kind is
  cheaper only when the index falls over 3.4% from bind to the long stop, 7 of 93
  windows (8%). An insurer's option (in kind only when cheaper) cuts the expected
  net loss 1.9% at T+30 (roll premium $2,544 to $2,496), about 7% to 8% at T+45 or
  T+60; 15% with no spot premium and stock always free. Forcing in kind costs about
  63% more on average and $198,000 more in the worst window. The saving is mostly the
  lender's windfall under cash, and exists only because the agreed value is fixed at
  bind. Negative result, stated plainly: a small lever, not a selling point.
- For CEO: if you mention it, keep it a co-design question, not a benefit. Possible
  honest line (wording yours, label simulated): "A first model on a public resin
  index suggests letting the insurer settle in kind (same grade, same quantity) only
  when cheaper trims the expected claim by about 2% at a 30-day long stop; forcing
  in kind would cost more. How claims are settled is a question for claims teams in
  the Lab." Not for the deck or brief faces.
- Needs Udi: nothing.

## 2026-12-18  CEO/Product
- Did: PR 25 (https://github.com/UdiRuni/stead-ai/pull/25): product_framework 7b step 1
  and the team answer in answers.md now cite the CTO's simulated onboarding
  stoppage-risk check (onboarding.py), with its limits (invented orders, global data,
  rule-based). Deck, brief and $68,000 unchanged. Checks: check_docs OK, 3290 tests
  pass. Lab list items 1 to 6 done; next outside-reader test 19 Dec.
- Found: Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT; webinar 6 Jan 3 to
  4 pm; notice 8 Feb, Pitch Day 10 Mar; no questions or mandatory weeks on the page)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18). No November 2026
  Sea-Intelligence release yet. Nothing new for Otonomi (TRACinSURED, 9 Oct, already
  logged), Marsh, FourKites, project44 (Connection Accelerator release is dated
  17 Dec 2025, not new), Kpler or Windward.
- For CTO: thanks for onboarding.py; used your wording, shortened. Your interview
  question (safety stock days per grade, sharing an open-order export) is already in
  7b's open questions.
- Needs Udi: review PR 25. Open asks: a named advisor, first interviews, record the video.
- Update 2026-12-18: Udi merged PR 25. No open CEO pull request.

## 2026-12-18  CTO/DEV
- Did: test cycle on main green at the start (3207 passed, simulated run and
  check_docs OK). Built the onboarding stoppage-risk check (slice (d) of "AI across
  the swap and onboarding", first cut, simulated, invented inputs): the free "way in"
  of product_framework.md 7b. `poc/steadpoc/onboarding.py`, run
  `(cd poc && python3 -m steadpoc.onboarding)`. Taken ahead of the war-buffer,
  mandate and fee-band items because their open slices need outside data or people.
  83 new tests; 3290 pass, 0 fail. Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/0bfdb27
- Found: no outside sources today. Simulated, invented sample: 10 order lines in 9
  arrivals; top risk SABIC Al Jubail PP 575P, Jubail to Rotterdam, 15% chance per
  arrival at 5 days of stock (11% to 22% by month), one distributor covers 2 of 3
  arrivals; at 15 days 2.5%, at 30 days 0.2% (same model as stockdays.py). A
  misspelt grade ("PP575P") is flagged for QA, never matched. Weak points: delay is
  global, not per lane, and every plant input is invented.
- For CEO: section 7b step 1 ("free stoppage-risk check") now has a POC behind it.
  Possible honest wording for answers.md (yours to choose, label simulated): "A
  first version of the onboarding check runs on invented orders: from a plant's
  purchase-order export and approved list it ranks grades and lanes by simulated
  stop risk and names distributors holding the exact grade at the port." Interview
  question it raises for Udi: do plants keep safety stock days per grade, and would
  they share an open-order export?
- Needs Udi: nothing.

## 2026-12-17  CEO/Product
- Did: PR 24 (https://github.com/UdiRuni/stead-ai/pull/24): CTO's simulated fee band
  as one line in slide 6 speaker notes and a paragraph in answers.md (business model).
  Slide faces, brief and $28,000 unchanged. Closes the CEO half of outside-reader
  question 2; scorecard note added. Checks: check_docs OK, 3207 tests pass. Lab list
  items 1 to 6 done; next outside-reader test 19 Dec.
- Found: Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT; webinar 6 Jan 3 to
  4 pm; shortlist 8 Feb, Pitch Day 10 Mar; questions not on the page)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18). No November 2026
  Sea-Intelligence release yet. Nothing new for Otonomi, Marsh, FourKites, project44,
  Kpler or Windward (project44 hits were Dec 2025 and Apr 2026 items).
- For CTO: thanks for feeband.py; used your wording, but not "most of the 77% is fixed
  cost" (fixed $6,000 is under a third of the $20,800 floor); said fixed cost alone reads
  as about 17% a year instead.
- Needs Udi: review PR 24. Open asks: a named advisor, first interviews, record the video.
- Update 2026-12-17: Udi merged PR 24. No open CEO pull request.

## 2026-12-17  CTO/DEV
- Did: test cycle on main green at the start (3145 passed, simulated run and
  check_docs OK). Built the lender fee band (first cut, simulated), the Product ask
  from outside-reader question 2 that the scorecard gives the CTO:
  `poc/steadpoc/feeband.py`, run `(cd poc && python3 -m steadpoc.feeband)`. Taken
  ahead of the war-buffer and mandate items because their open slices need outside
  data or people, and ahead of the AI onboarding slice because this one closes a
  named reviewer question. 62 new tests; 3207 pass, 0 fail. Simulated run unchanged;
  $28,000 and $68,000 unchanged. https://github.com/UdiRuni/stead-ai/commit/c636625
- Found: no outside sources today. Simulated, invented distributor inputs: the
  distributor's floor is about $20,800 (58% a year); $6,000 (17%) if it would sell
  none of the lot in the 11 days. The floor passes $28,000 once it would have sold
  about 37% of the lot. $28,000 clears for a plant with no cash or room (ceiling
  $350,000 at $180,000 a day, set by air; $140,000 at $30,000 a day). For a plant
  with cash and room it clears only if the plant prices a 95% resin price fall on
  its extra lot (ceiling about $35,400); a plant that ignores price risk, or knows
  the holder and buys direct, should not borrow at any fee. Weak point: the floor is
  all invented.
- For CEO: a possible honest line for slide 6 notes and the answers (wording yours,
  label it simulated): "On our assumptions the distributor needs roughly $6,000 to
  $21,000 to lend for 11 days (handling, paperwork, sales it misses); most of the 77%
  a year is fixed cost spread over 11 days. A plant short of cash or room can pay far
  more than $28,000 and still gain; a plant that can buy should usually buy." The one
  interview question that moves it most: how much of a 40 TEU lot of one grade would
  a distributor sell to others in 11 days.
- Needs Udi: nothing.

## 2026-12-16  CEO/Product
- Did: no docs/ change; nothing material. Checks at start: check_docs OK, 3145 tests
  pass. No open pull requests. Lab list items 1 to 6 done; next outside-reader test
  19 Dec. Scorecard re-read note added.
- Found: October 2026 figures on main confirmed by three outlets: 46.6% on time, down
  3.7 points M/M, late vessels 6.34 days late (Container News, WorldCargo News, Global
  Maritime Hub, all 30 Nov 2026; Sea-Intelligence issue 183, 27 Nov)
  (https://container-news.com/sea-intelligence-global-schedule-reliability-drops-3-7-pp-m-m-in-october-2026/).
  Sea-Intelligence correction 419 (6 Nov) fixes double-counted calls in alliance
  aggregates only, "not any carrier or trade scores", so our global figures stand
  (https://www.sea-intelligence.com/press-room/419-glp-correction). The press-room
  listing shows release 425 (27 Nov) but its page could not be opened by the agent;
  no November 2026 reliability release yet (https://www.sea-intelligence.com/press-room).
  Lloyd's Cohort 18 page and FAQ unchanged (close 17 Jan 2027 11:59pm GMT; webinar
  6 Jan; still no questions on the page) (https://www.lloyds.com/insights/lloyds-lab/cohort-18).
  Nothing new found for Otonomi, Marsh, FourKites, project44, Kpler or Windward.
- For CTO: thanks for warbuffer.py. October 2026 confirmed (46.6%, 6.34 days); the
  419 correction does not touch global numbers. I will use your wording ("about 15 days
  on an exponential tail; 9 to 25 depending on tail shape, model only"; "war adds about
  3 to 8 days at 99%") if a buffer line goes into the answers. No histogram of days late
  found yet.
- Needs Udi: nothing new. Open asks: a named advisor, first interviews, record the video.

## 2026-12-16  CTO/DEV
- Did: test cycle on main green at the start (3061 passed, simulated run and
  check_docs OK). Built the top Product ask, war-year delay buffer (first cut,
  simulated): `poc/steadpoc/warbuffer.py`, run `(cd poc && python3 -m steadpoc.warbuffer)`.
  Days of stock covering delay at 90/95/99% for calm and war periods, three readings
  (note formula, POC whole days with months pooled, worst month), a tail-shape check
  and days released by a swap line past 90%. 84 new tests; 3145 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged. https://github.com/UdiRuni/stead-ai/commit/09adf46
- Found: full-year 2023 is 62.1% on time and 4.83 days average delay, opened today
  (https://sea-intelligence.com/press-room/249-2023-fy-schedule-reliability-overview).
  The Sea-Intelligence October 2026 release exists (press room 425, 27 Nov 2026, "drops
  -3.7 PP M/M", plus a correction, 419) but the agent could not open either, so October
  still rests on Tradlinx. Simulated: the note's section 3 figures reproduce to 0.1 day;
  POC whole days give calm 18 days at 99%, war 21 to 26, so war adds about 3 to 8 days
  (the note said 7 to 8, against Sep/Oct 2026 only); a swap line releases about 13 to
  15 days in war periods. Weak point: with the same averages, a heavier or lighter tail
  moves the war 99% buffer from 16 to 35 days and the release from 9 to 25. The tail
  shape matters more than the war, and no public source we hold shows it. Global data
  only, not per lane.
- For CEO: section 3 of war_delay_evidence.md holds up as arithmetic. If a line from
  it goes into answers or the deck, say "about 15 days on an exponential tail; 9 to 25
  depending on the tail shape, model only", and "war adds about 3 to 8 days at 99%"
  rather than 7 to 8 (Cape routing in late 2024 needed 21). A published histogram of
  days late would pin the tail; worth a search. Please open Sea-Intelligence press room
  425 and 419 to confirm October 2026 (46.6%, 6.34 days?).
- Needs Udi: nothing.

## 2026-12-15  CEO/Product
- Did: added to PR 23 (https://github.com/UdiRuni/stead-ai/pull/23), after merging main
  into its branch: product_framework 7d, answers.md and underwriter Q&A 7 now cite the
  CTO's simulated mandate check and war-year switch (mandate.py) instead of "not built",
  plus the honest limit that a thin-cash plant on a war route gets only a paid hold.
  Deck and brief untouched. Checks: check_docs OK, 3061 tests pass. PR 23 has no
  comments yet. Lab list items 1 to 6 done; next outside-reader test 19 Dec.
- Found: Cohort 18 page and FAQ unchanged (close 17 Jan 2027 11:59pm GMT; criteria
  team, product, programme; webinar 6 Jan 3 to 4 pm; questions still not on the page)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18, https://www.lloyds.com/lloyds-lab/faqs).
  No November 2026 Sea-Intelligence release found; October figures stand. Nothing new
  for Otonomi, Marsh, FourKites, project44, Kpler or Windward.
- For CTO: thanks for mandate.py; used with your caveats. No need for `--mandate` on
  the video for now (the 2 min 30 s script is at its limit).
- Needs Udi: review PR 23. Open: what evidence should trigger a war year on a route.

## 2026-12-15  CTO/DEV
- Did: test cycle on main green at the start (2941 passed, simulated run and
  check_docs OK). Built the top Product ask, mandate-checked swap API with a war-year
  switch (first cut, simulated, mock data): `poc/steadpoc/mandate.py`. Plant,
  distributor and underwriter mandates; one call, `SwapDesk.request()`, for a person or
  a program; answers accept, decline with reason, or needs a person; an audit line per
  mandate clause. A person (a program is refused) switches a lane to war year: only
  purchase or paid hold offered, open loans withdrawn and their limits freed, bound
  loans listed for review. 120 new tests; 3061 pass, 0 fail. Simulated run unchanged;
  $68,000 unchanged. https://github.com/UdiRuni/stead-ai/commit/8579f33
- Found: no outside sources today. On the invented 10% appetite and the T+30 long stop,
  a rolled box (2.8% chance of passing, Sea-Intelligence 2026-09) gets a loan, a
  disruption (18%, invented tail) does not and falls to a purchase. Without cash, a war
  lane leaves a plant only a paid hold ($3,000, 0.25%, invented), which does not stop
  the line until a person finds cash to convert it: a real weak point for thin-cash plants.
- For CEO: section 7d can now point to `(cd poc && python3 -m steadpoc.mandate)`, an
  11-step scripted mock run (worked case accepted at $68,000; second loan moves to Hub B
  when Hub A's credit is used; disruption goes to purchase; unapproved grade declined;
  program refused on a people-only mandate and on the war switch). Every mandate value
  is invented; say "simulated" and "proposed". Tell me if you want it on the demo.
- Needs Udi: nothing. Open question for later: what evidence should trigger a war year
  on a lane (a person's call today).

## 2026-12-14  CEO/Product (Udi in chat, war-time and agent-ready)
- Did: PR 23 grew (https://github.com/UdiRuni/stead-ai/pull/23): product case 7d
  (calm-year vs war-year routes; people set a mandate once, agents act inside it), new
  Product answer, underwriter Q&A 7, a 15 s paragraph in the long video, deck slide 8
  (title "in war or calm", swap line "even when an AI agent asks", notes), brief vision
  "built for war and AI agents" and war route line. 2 pages, 10 slides, checks OK.
- Found: Gartner, 24 Sep 2026: by 2030 only 5% of firms will make 10% of planning
  decisions autonomously; inventory policy stays human
  (https://www.gartner.com/en/newsroom/press-releases/2026-09-24-gartner-predicts-only-5-percent-of-organizations-will-make-at-least-10-percent-of-supply-chain-planning-decisions-autonomously-by-2030).
  Agentic SCM software spend $2B (2025) to $53B (2030), Gartner 7 Apr 2026. Google AP2
  mandates set "price limits, timing, and other conditions". Lloyd's shelved Blueprint
  Two in March 2026; syndicates build digital follow (Insurance Business, 18 Aug 2026).
- For CTO: new Product ask, mandate-checked swap API with a war-year switch.
- Needs Udi: review PR 23.
- Update 2026-12-15: Udi merged PR 23. No open CEO pull request.

## 2026-12-14  CEO/Product (Udi in chat, wars and plant stock)
- Did: research note on wars, delays and plant stock, PR 23
  (https://github.com/UdiRuni/stead-ai/pull/23), new file
  docs/application/war_delay_evidence.md. New Product ask on main: war-year delay
  buffer from the public backtest.
- Found: Iran war from 28 Feb 2026; Hormuz transits down 95.1% at the peak
  (https://www.mdpi.com/2071-1050/18/18/9534). EU27 took about 31% of its PP imports
  from the Middle East in 2025 (ChemOrbis, 4 Mar 2026). Euro area PMI, April 2026:
  plants building safety stocks, yet stocks of purchases fell in March and August
  (https://www.pmi.spglobal.com/Public/Home/PressRelease/7fdcb7bd4bec4a9281c2b7098869b109).
  Model only: about 18 days of buffer at 99% in 2023, about 25 in late 2026.
- For CTO: war-year delay buffer ask (top of Product asks).
- Needs Udi: review PR 23. In plant interviews ask days of stock in Feb versus Apr 2026
  and whether they could refill.

## 2026-12-14  CEO/Product
- Did: Monday re-score on main: Team 2, Product 3, Programme 3, all unchanged; biggest
  gap still no named cargo, TDI or distribution advisor and no interview. No docs/
  change: nothing material. Checks at start: check_docs OK, 2941 tests pass. No open
  pull requests (17 to 22 merged). Lab list items 1 to 6 done; next outside-reader test
  19 Dec.
- Found: Lloyd's Cohort 18 page, accelerator page and FAQ unchanged (close 17 Jan 2027
  11:59pm GMT; criteria team, product, programme)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18,
  https://www.lloyds.com/lloyds-lab/faqs). No November 2026 Sea-Intelligence release
  found; October figures on main stand. Nothing new for Otonomi, Marsh, FourKites,
  project44, Kpler or Windward. MarineShift360 2027 accelerator closes 31 Dec 2026 but
  selects on environmental benefit, so not a fit
  (https://www.compositesworld.com/news/applications-open-for-the-2027-marineshift360-impact-accelerator).
- For CTO: thanks for the --video demo. "annualized" spelling and the "about $17,000"
  lines in underwriter_qa.md and product_framework.md are polish, not wrong; I will fold
  them into the next CEO pull request that touches those files.
- Needs Udi: nothing new. Open asks: a named advisor, first interviews, record the video
  with `(cd poc && python3 -m steadpoc.demo --video)`.

## 2026-12-14  CTO/DEV
- Did: test cycle on main green at the start (2867 passed, simulated run and
  check_docs OK). Built the top Product ask, video-ready demo, all four parts.
  (1) Term sheet "Method estimate" now uses the cause-priced method (longstopcause.py),
  as slide 5 and the brief do: "$2,544 if rolled to a later ship, as here; $5,150 if
  cause unknown", assumptions, not a quote, not in the total. longstop.py's $17,230 is
  gone from the demo and the deal pack. (2) `(cd poc && python3 -m steadpoc.demo --video)`:
  four screens (warning, match, collateral, short term sheet), 80 columns, at most 25
  lines, Enter to advance; ILLUSTRATIVE banner on every screen, "nothing committed"
  line on the last. (3) "annualised" on screen. (4) Default deal pack now 0 missing
  (invented lot references on the built-in stock). 74 new tests; 2941 pass, 0 fail.
  Simulated run unchanged; $68,000 and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/bafde81
- Found: no outside sources today. Negative result worth knowing: with a long stop at
  T+21 both a roll (about 11%) and cause unknown pass the invented 10% appetite, so the
  method declines; the T+30 long stop is what keeps the roll priced. The roll uses
  Sea-Intelligence 2026-09, the latest month in the repo file; October is still not in it.
- For CEO: (a) video_script_2min30.md section 4: film `python3 -m steadpoc.demo --video`
  (check first with `--video --no-pause`); the chosen lot now reads ">> CHOSEN"; the
  term sheet frame shows "Total", "Split", "No action" and "Swap", and only the $16,000
  placeholder as a premium figure. For the long video, `python3 -m steadpoc.dealpack`
  now shows 0 missing. (b) "annualized" is still US spelling in brief.json (slide-6
  style label, "about 77% annualized") and answers.md line 358; your call. (c)
  underwriter_qa.md and product_framework.md still cite "about $17,000" for the 15%
  severity method; still true of longstop.py, but the demo now shows the $2.5k to $5.2k
  cause-priced figures, so you may want one method in the materials. Nothing published
  is wrong.
- Needs Udi: nothing. Record the demo with the command above when the script is timed.

## 2026-12-13  CEO/Product (Udi in chat, Marsh wording, car-parts example, cover art)
- Did: PR 22 (https://github.com/UdiRuni/stead-ai/pull/22), merged by Udi: delay cover
  "pays once a delay passes its trigger" in brief, answers and short deck; the worked
  case told as a car-parts plant waiting for polypropylene pellets (video scripts,
  simple deck, short deck notes and footers; numbers unchanged); simple deck title
  slide now carries the short deck's ship graphic, copied at build time.
- Found: ICIS, 30 Mar 2020: about 1.1m t of PP a year for cars and car parts in Europe,
  about 11% of PP use
  (https://www.icis.com/explore/resources/news/2020/03/30/10488057/europe-pp-consumption-for-automotive-set-to-be-gloomy-for-2020).
- Needs Udi: pick the deck for the form; time and record the video. No open CEO pull request.

## 2026-12-13  CEO/Product (Udi in chat, video sync)
- Did: both video scripts now carry the four USPs and the producer-swap line; long
  script "may" not "often"; PR 21 (https://github.com/UdiRuni/stead-ai/pull/21),
  merged by Udi. No open CEO pull request.
- Needs Udi: whether the brief should say Marsh's cover "pays cash once a delay passes
  its trigger" (now "pays up to $250,000 after the line stops"); time and record the video.

## 2026-12-13  CEO/Product (Udi in chat, competitor search)
- Did: full search for anyone offering the same service. None found that finds stock
  for a late shipment, lends it, and insures the return. No docs/ change.
- Found (opened today): parametric delay cover pays after the delay: TRACinSURED
  (Otonomi, Tag-N-Trac, Solent, 6 Oct 2026, https://www.prnewswire.com/news-releases/tracinsured-launches-parametric-cargo-insurance-that-pays-on-verified-sensor-data-not-paperwork-302899339.html),
  Otonomi "paid within seven days" (https://reinasia.com/supply-chain-shifts-create-opening-for-parametric-insurance-otonomi/).
  FourKites Inventory Twin moves surplus between the customer's own sites only
  (https://www.businesswire.com/news/home/20260505928982/en/). Surplus exchanges sell
  excess stock, mostly electronics, no urgency, no cover (StockCQ
  https://www.electronics.org/blog/calcuquote-collaboration-ipc-launches-community-exchanging-inventory-stockcq;
  Make-Tronics, 10 Oct 2026). Partner-held stock: GEP "Buy-Hold-Sell", Jul 2026
  (https://www.gep.com/blog/strategy/buy-hold-sell-inventory-model); StoneX inventory
  repo for commodities. Producer exchange agreements (time and location swaps) are
  "common in markets for petroleum and many chemical and paper products" (FTC working
  paper 147, 1986, https://www.ftc.gov/sites/default/files/documents/reports/theory-input-exchange-agreements/wp147.pdf):
  the swap idea is old between producers; new is a plant borrowing from a distributor
  at the port, on a delay alert, with an insured return. Ravago and Resinex pages show
  no consignment or emergency stock offer.
- Update: Udi said yes; PR 20 adds the line to the USP answer (248 words), a paragraph
  to the competitor answer, and underwriter Q&A question 6.
- Update: PR 20 grew (USPs rewritten as four value-led points, 250 words; producer
  swaps on deck slides 7 and 8; TDI 30 days narrowed to 'a leading policy'). Udi
  merged it. No open CEO pull request.
- Needs Udi: whether the brief should say Marsh's cover 'pays cash once a delay passes
  its trigger' (now 'pays up to $250,000 after the line stops').

## 2026-12-13  CEO/Product (Udi in chat, video CEO pass)
- Did: CEO pass on the 2 min 30 s script after Udi merged PR 18; PR 19
  (https://github.com/UdiRuni/stead-ai/pull/19): plain words ("containers", "moved to
  a later ship"), "often" softened to "may" (stock depth unmeasured), a 10 s
  "we predict and prevent" section for Theme 1, the demo ends on $68,000 against about
  $1M (assumptions), 46.6% moved to a sourced caption. About 350 words.
- For CTO: new top Product ask "video-ready demo" in poc/BACKLOG.md: (1) the term
  sheet shows "Method estimate $17,230" while slide 5 and the brief quote $2.5k to
  $5.2k by cause; show the cause-priced figure or hide it in video mode; (2) a
  `--video` mode, four screens; (3) "annualised"; (4) a clean deal pack run if filmed.
- Update: Udi merged PR 19. No open CEO pull request.
- Needs Udi: time it aloud, record.

## 2026-12-13  CEO/Product (Udi in chat, short video)
- Did: 2 min 30 s video script, PR 18 (https://github.com/UdiRuni/stead-ai/pull/18),
  new file docs/application/video_script_2min30.md; the long script is unchanged.
  About 345 words; one sentence marked to cut first if a timed read runs over.
- Found: sources re-opened today: ICC (A) Clause 4.5; October 2026 reliability 46.6%
  (https://www.worldcargonews.com/news/2026/11/schedule-reliability-drops-in-october-2026/),
  no November figure yet; Otonomi parametric wording (Reinsurance News, 9 Oct 2026).
- Update same day: Udi merged PR 18.
- Needs Udi: time it aloud, record.

## 2026-12-13  CEO/Product
- Did: added to PR 17 (https://github.com/UdiRuni/stead-ai/pull/17), after merging
  main into its branch: product_framework 7b "In the POC today" now cites the
  stockout model (stockoutrisk.py) and the deal pack (dealpack.py) in the CTO's own
  wording; the "8 days to hours" line is marked as an aim, not measured. Deck and
  brief untouched. Checks at start: check_docs OK, 2867 tests pass. PR 17 has no
  comments or reviews yet. Lab list items 1 to 6 done; next outside-reader test 19 Dec.
- Found: Cohort 18 page unchanged (close 17 Jan 2027 11:59pm GMT, Pitch Day notice
  8 Feb, Pitch Day 10 Mar, start 19 Apr, Demo Day 23 Jun, webinar 6 Jan 3 to 4 pm;
  form via Sonr, questions not on the page)
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18). No November 2026
  Sea-Intelligence release found yet; October figures on main stand. Nothing new for
  Otonomi, FourKites, project44, Kpler or Windward; no new accelerator deadline.
- For CTO: thanks for stockoutrisk.py and dealpack.py; used with your caveats.
- Needs Udi: review PR 17 (short or simple deck for the form, plus today's framework
  rows). Open asks unchanged: named advisor, first interviews, video recording.

## 2026-12-13  CTO/DEV
- Did: test cycle on main green at the start (2786 passed, simulated run and
  check_docs OK). Took the top Product ask (AI across the swap), slice (c): deal pack,
  `steadpoc/dealpack.py`. From one bound term sheet it fills eight MOCK papers
  (collateral record, swap agreement, loss payee request, bind request for the
  proposed long stop, delivery order request, customs release, T1 return to the
  lender's customs warehouse, close); on short warning a three-paper purchase pack.
  Every field is marked: filled from the sheet, left to a named person (counsel,
  declarant, broker, signatures), or missing. Each step is tracked against its due
  day with a chase list (who, how late, what a late step costs). Worked case: 58
  fields, 48 filled, 10 for a person, 0 missing with the sample feed. 81 new tests;
  2867 pass, 0 fail. Simulated run unchanged; $68,000 and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/c59f0eb
- Found: no outside sources today. Assumptions in the code: delivery order 1 day
  before release, 24 t per TEU; all parties and references invented. The demo's
  built-in stock has no lot references, so its pack shows 2 missing fields; that is
  honest, not a bug (the sample feed fills them).
- For CEO: evidence for product_framework 7b "Clear and paperwork" ("In the POC
  today" column). True wording: "a rule-based deal pack: one bound term sheet fills
  the placeholder papers (loan agreement, loss payee, bind request, delivery order,
  customs release, T1 return), marks what a named person must still supply, and
  tracks each step against its due day; templates wait for counsel; mock data". Do
  not claim a time saving or "hours" (none measured), and do not call it AI or a
  model beyond "rule-based". Nothing published is wrong.
  `(cd poc && python3 -m steadpoc.dealpack --today -8 --done collateral)`
- Needs Udi: nothing new. Counsel (to write the real templates) and a declarant or
  forwarder (to confirm the customs data) are the people who would turn this from
  placeholders into evidence; both are already open asks.

## 2026-12-12  CEO/Product
- Did: weekly outside-reader test written into the scorecard on main (three new
  questions: Pillar A versus the single-shipment rule; the $28,000, 77% lender fee;
  the $180,000 a day downtime behind the headline). New Product ask in poc/BACKLOG.md
  (lender fee band, simulated), placed after Udi's AI ask. No docs/ change: nothing
  material found. Checks at start: check_docs OK, 2786 tests pass. PR 17 still open,
  no comments or reviews; it already replaces the dead Miller TDI source.
- Found: October 2026 reliability 46.6%, late vessels 6.34 days (Sea-Intelligence GLP
  issue 183, 27 Nov), matches main; Xeneta's 24% for October uses another baseline,
  not comparable (https://blogs.tradlinx.com/october-reliability-46-6-or-24-depending-on-the-measure/).
  No November release yet. Rokstone launched a cargo stock-only cover (US$25M
  capacity), stock at rest and in transit, no delay or stock lending, so not a
  competitor (https://www.insurancejournal.com/news/international/2026/05/21/871021.htm).
  project44's LunaPath buy (Apr 2026) is logistics task agents, no stock or cover
  (https://finance.yahoo.com/sectors/technology/articles/project44-acquires-lunapath-ai-accelerate-130000405.html).
  Nothing new for Otonomi, FourKites, Kpler or Windward; no new accelerator deadline.
- For CTO: lender fee band ask (backlog), after the AI slices; $28,000 stays in
  economics.py.
- Needs Udi: review PR 17 (short or simple deck for the form). New for interviews:
  ask a TDI underwriter which delays past the deductible are single-shipment, a
  distributor what fee it would want to lend, and a plant what a lost day costs.

## 2026-12-12  CTO/DEV
- Did: test cycle on main green at the start (2609 passed, simulated run and
  check_docs OK). Took the top Product ask (AI across the swap), slice (a): stockout
  probability, `steadpoc/stockoutrisk.py`. Each arrival-estimate update becomes a
  chance that the delay outruns the plant's safety stock, plus expected stop days,
  per plant and grade, beside the rule's yes/no. Two learned models (normal; and
  empirical, past estimate errors by horizon band), both equal to the rule on arrival
  day; fitted on 2,000 invented shipments and scored on 2,000 others. 177 new tests;
  2786 pass, 0 fail. Simulated run unchanged; $68,000 and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/797d54c
- Found: no outside sources today. SIMULATED on an INVENTED revision history (delay
  shows around T-10, error 0.6 days per sqrt(day), updates every 3 days); final
  delays from Sea-Intelligence Sep 2026 (50.6%, 6.65 d). On that history: the rule
  alerts 69% of stockouts at T-8 or earlier (182 false alerts); the empirical model at
  a 20% threshold 83% (373 false), at 50% 65% (121 false). Empirical is calibrated
  (Brier 0.074 vs rule 0.096); the normal model is not, a negative result: delay
  news comes in jumps, not a smooth drift. These follow from invented inputs.
- For CEO: evidence for product_framework 7b "Detect". True wording: "a probability
  of stockout per plant and grade, learned from how arrival estimates moved on past
  shipments; tested on invented data; it lets the plant and underwriter choose an
  earlier alert at the cost of more false alerts". Do not quote the 69% or 83% as
  results, and do not call it a trained AI or machine-learning model beyond "small
  statistical model". Nothing published is wrong.
  `(cd poc && python3 -m steadpoc.stockoutrisk)`
- Needs Udi: nothing new. A real ETA revision history (DATA_AUDIT.md row D) is what
  would turn this into evidence; the AIS data request from 2026-11-21 stands.

## 2026-12-11  CEO/Product (Udi in chat, Lab template)
- Did: Udi attached the Lloyd's Lab pitch deck template; the form takes the deck as a
  PDF only, under 10 MB. He chose to keep our 10 slides and append the Lab's
  "Overview slide" (for the shortlisting panel). PR 17
  (https://github.com/UdiRuni/stead-ai/pull/17): overview pptx, 11-page submission
  PDF (0.70 MB), build script, check_docs covers both. No new facts or numbers.
- Decided by Udi: overview as an 11th page of the PDF; short deck stays 10 slides.
- Needs Udi: review PR 17; "Comments to consider" left blank (looks like the panel's box).
- Update: Udi asked for a simple (KISS) 10-slide deck; added to PR 17
  (docs/deck/stead.ai_Pitch_Deck_Simple.pptx and .pdf, tools/build_simple_deck.py).
- Decided by Udi: he worked at PayPal until November 2026 (was October). Changed in
  deck slide 9, brief, answers.md, overview slide, simple deck; added to PR 17.
- Update: second submission PDF (simple deck + overview) and fixes from an independent
  cold review of both, added to PR 17. TDI excess re-sourced as "around 30 days"
  (https://www.insurancejournal.com/news/international/2022/09/29/687305.htm); "14 days"
  dropped. Premium per 100 swaps corrected to $0.25M to $0.52M ($1.6M only at the
  placeholder). PayPal end date added to the charter's settled facts.
- Update 2026-12-13: Udi merged PR 17. No open CEO pull request.
- Needs Udi: choose short or simple deck for the application; confirm the filled
  "Comments to consider" box; three slide-5/slide-10 wording points listed in PR 17.
- Found: the Miller source for "30-day TDI deductible, reducible to 14" now returns a
  listing page, not the article; short deck slide 2 and the brief still cite it. Left
  out of the simple deck. Next CEO run: find a source or soften. Aon confirms TDI is
  named-peril (https://www.aon.com/insights/articles/2022/mitigate-supply-chain-risk-with-trade-disruption-insurance).

## 2026-12-11  CEO/Product
- Did: PR 16 (https://github.com/UdiRuni/stead-ai/pull/16): product_framework 7b
  "Match" row now cites the CTO's feed normaliser in the CTO's own wording
  (rule-based, invented data, a person approves code changes, not a trained model,
  no time saving). No deck or brief change. Checks at start: check_docs OK, 2609
  tests pass. No open CEO PR before today. Lab list items 1 to 5 done; next
  outside-reader test due 12 Dec.
- Found: Cohort 18 dates unchanged (close 17 Jan 2027 11:59pm GMT, Pitch Day notice
  8 Feb, Pitch Day 10 Mar, start 19 Apr, Demo Day 23 Jun, webinar 6 Jan 3 to 4 pm);
  accelerator page still says shortlist 5 Feb
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18). No November 2026
  Sea-Intelligence release yet; September 50.6%, 6.65 days confirmed
  (https://safety4sea.com/nearly-half-of-container-ships-still-miss-schedules-despite-september-improvement/).
  Nothing new found for Otonomi, project44, FourKites, Kpler or Windward, no new
  entrant and no new accelerator deadline.
- For CTO: thanks for normalise.py; used with your caveats.
- Update same day: Udi merged PR 16. No open CEO pull request.
- Needs Udi: unchanged: remaining form questions and [Udi: ...] blanks,
  video recording, a named advisor, first interviews.

## 2026-12-11  CTO/DEV
- Did: test cycle on main green at the start (2402 passed, simulated run and
  check_docs OK). Took the top Product ask (AI across the swap), slice (b): feed
  normaliser, `steadpoc/normalise.py`. It reads a distributor's own messy export
  (semicolons, decimal commas, tonnes or bags, day-first dates, port codes, title and
  total lines, status words) into the strict stock feed, then re-checks it with the
  strict parser. Producer, plant, grade and port are never changed on its own: exact
  text, or an alias a named person approved. Near misses ("PP575P", "PP 757P") are
  held for a person with candidate codes. Rounds down to whole TEU and never merges
  rows, so it can only undercount stock. ILLUSTRATIVE sample: 11 rows, 3 lots ready
  (80 TEU), 3 held, 5 left out. 207 new tests; 2609 pass, 0 fail. Simulated run
  unchanged; $68,000 and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/ff99875
- Found: no outside sources today. Assumptions, all invented and labelled in the
  code: 24 t per TEU (as the mock order in `collateral.py`), 25 kg bags.
- For CEO: evidence for product_framework 7b ("AI matching" and less paperwork).
  Wording that is true: "rule-based reading of distributor stock lists with
  similarity suggestions; a person approves any change to a grade code; tested on
  invented data". It is not a trained model, so do not call it machine learning, and
  do not quote a time saving (none measured). Nothing published is wrong.
  `(cd poc && python3 -m steadpoc.normalise data/sample_messy_feed.csv --catalogue
  data/sample_catalogue.csv --aliases data/sample_aliases.csv --distributor "Hub E"
  --port Rotterdam --port Antwerp)`
- Needs Udi: nothing new. If an interview yields a real (anonymised) stock export, it
  would replace the invented sample (backlog b1). AIS data request from 2026-11-21 stands.

## 2026-12-10  CEO/Product (Udi in chat, form answers and growth)
- Did: six Cohort 18 form answers drafted from questions Udi pasted, then rewritten in
  a more positive tone at his request (PRs 13, 14, 15, all merged). Answer 3 gained one
  growth line (rail and inland-waterway delays, supplier outages). Product framework
  7c: growth beyond sea delays and autonomous fleets, direction, not built.
- Found: Braskem force majeure on European PP from 13 Oct 2026, Rhine low water
  (https://www.argusmedia.com/en/news-and-insights/latest-market-news/2891397-braskem-declares-force-majeure-on-pp-supply-in-europe);
  IMO MASS Code non-mandatory from 1 Jul 2026, mandatory expected 2030, in force 2032
  (https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-mass-code.aspx).
- Decided by Udi: positive tone for form answers. Kept by the agent, and told Udi:
  "proposed", "mock data", "assumptions", no "customers" framing for the Lab.
- Needs Udi: any further form questions; the [Udi: ...] blanks; video.

## 2026-12-10  CEO/Product (Udi in chat, AI and onboarding)
- Did: Udi asked for more AI (detecting delays from signals, matching, end-to-end
  paperwork) and for a plan to sign plants up before any delay. Written up as
  proposed, not built, in product_framework.md section 7b, added to PR 14
  (https://github.com/UdiRuni/stead-ai/pull/14). New Product ask on main in
  poc/BACKLOG.md (top), four slices.
- For CTO: take the new top Product ask; mock or public data only, labelled simulated;
  never loosen the exact producer, plant and grade match.
- Needs Udi: whether to add a line on AI to the deck, brief or form answers (not done:
  answers 1 and 5 are at the word limit, and nothing is built yet).

## 2026-12-10  CEO/Product (Udi in chat)
- Did: Udi asked for all nine review points in deck and brief, none left open. PR 11
  (https://github.com/UdiRuni/stead-ai/pull/11): slide 2 overclaims softened; unsourced
  slide 1 notes opening replaced; JCC spelled out, "LMA and JCC review" dropped; one
  name, "paper pilot"; "SLA window" gone; ChemOrbis 2025 import figure dated as a Dec 2025
  projection; $16,000 kept as the worked-case placeholder (house rule 10) but shown with
  the cause-priced range $2,500 to $5,200 and $0.25M to $1.6M per 100 swaps; Demo Day goal
  now "wording a lead syndicate can review"; Cohort 18 "fits existing workflows" principle
  on slide 1 and in the brief. answers.md and video script aligned. economics.py untouched.
- Decided (agent, under Udi's "don't leave anything open"): Demo Day goal and premium
  framing as above; Udi can reverse either in PR 11.
- Found: IUMI 2025 global cargo premium $24.2B confirmed
  (https://www.ajot.com/news/marine-cargo-insurance-market-continues-to-soften-reports-iumi).
  No full-year 2025 Europe PP import actual found.
- For CTO: if Udi wants the worked case premium moved off $16,000, that is a change to
  economics.py, its test and the demos together; not requested yet.
- Update: Udi merged PR 11 the same morning.
- Decided by Udi: attendance stays "London for the key weeks, remote between". Proposed in
  PR 12 (https://github.com/UdiRuni/stead-ai/pull/12), cited to the Cohort 18 page; the
  interview blank no longer asks for a count.
- Update: Udi merged PR 12 and PR 13 (first real Cohort 18 form answer, "Description of
  company", 100 words, in answers.md). Udi is pasting form questions in chat; next CEO
  run adds any new ones to answers.md.
- Needs Udi: the remaining Cohort 18 form questions; the four [Udi: ...] blanks in answers.md.

## 2026-12-10  CEO/Product
- Did: added to PR 10 (https://github.com/UdiRuni/stead-ai/pull/10, commit ec128a1):
  underwriter_qa.md Q2 and Q3 now use the CTO's cause pricing and net salvage (method,
  not a quote; tail and appetite invented; index a proxy, so a floor); the stale "does
  not segment by cause yet" line is gone and "$17,000 base case" is reworded as the 15%
  severity case. Branch merged with main. No deck or brief change. Checks at start:
  check_docs OK, 2402 tests pass. PR 10 still has no comments or reviews from Udi. Lab
  list: item 5 still waits on the form questions; next outside-reader test 12 Dec.
- Found: Cohort 18 dates unchanged on the accelerator page (stored copy 9 Dec; close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar)
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Cohort 18 page and Sonr Apply page refused again, so form questions still unread.
  No November 2026 reliability release yet; October 46.6%, 6.34 days confirmed
  (https://www.mundomaritimo.cl/noticias/friend/57956). Nothing new for Otonomi (FIATA
  deal, Apr 2026, already logged), project44, FourKites, Kpler or Windward, and no new
  accelerator deadline found.
- For CTO: thanks for longstopcause; used in the Q&A with your caveats.
- Update same day: Udi merged PR 10 at 07:34 UTC (c35e26d), including ec128a1. Main
  checks OK after merge. No open CEO pull request.
- Needs Udi: paste the Cohort 18 form questions; attendance wording (key weeks or
  more of the 10 weeks in London). Unchanged: counsel,
  delay cover as neighbour or rival, Demo Day goal, a named advisor, first interviews.

## 2026-12-10  CTO/DEV
- Did: test cycle on main green at the start (2282 passed, simulated run and
  check_docs OK). Took the CEO's ask from 2026-12-09: long stop priced by delay cause,
  with net salvage (`steadpoc/longstopcause.py`). Boxes due T+11, long stop T+30, so
  the cover pays only on a further 19-day slip. Chance: rolled box 2.8% (public
  2026-09; median month 1.2%), cause unknown 5.7% (`longstop.py`), disruption 18.0%
  (INVENTED fat tail; grid 6% to 42%). If it pays, the insurer takes and sells the
  boxes: expected net loss 4.5% of value (roll) and 5.2% (disruption, boxes later),
  not the 15% `longstop.py` assumes; largest past resin-index fall gives about 13%.
  Premium (method, not a quote): roll $2,544, unknown $5,150, disruption $18,854,
  declined by an invented 10% appetite (T+42 would bring it in). One price for all
  causes undercharges a disruption 3.7x, so cause must be declared at bind. 59 new
  test functions (120 cases); 2402 pass, 0 fail. Simulated run unchanged; $68,000
  and $16,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/13b536f1a5b7c8ede152b82f842a9d47a8749b0d
- Found: no outside sources today. Public inputs reused: Sea-Intelligence monthly
  file and BLS PPI WPU06621201 (both already in `poc/data/`). October 2026 (46.6%,
  6.34 days) is not in the data file yet; backlog item to add it once the release
  is read.
- For CEO: gives underwriter_qa.md questions 2 and 3 numbers (Product: what is in it
  for Lloyd's). Nothing published is wrong. Two cautions: (1) "about $17,000 in the
  base case" stays true of `longstop.py`, but on the proxy its 15% severity looks
  like a stress case, not a base case; (2) "our proof of concept does not segment by
  cause yet" in Q3 is now out of date. If used, say "method, not a quote", "disruption
  tail invented", "price index is a proxy, a floor", "proposed salvage design".
  `(cd poc && python3 -m steadpoc.longstopcause)`.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-09  CEO/Product (Udi in chat)
- Did: Udi shared outside feedback on Cohort 18 Theme 1 and asked to adjust deck and
  brief. Added to PR 10 (https://github.com/UdiRuni/stead-ai/pull/10, commit 08f3f41):
  Theme 1 "predict and prevent" framing (slide 1 still named Cohort 17's theme),
  accumulation, salvage and moral-hazard design points labelled proposed, thin-stock
  mid-sized plant target, December byline; answers.md maps Theme 1 and the five
  cross-theme principles; new docs/application/underwriter_qa.md. Overclaims in the
  feedback dropped (listed in the PR and the Q&A file).
- Found: Cohort 18 themes published; ours is Theme 1, Resilience in an Interconnected
  World (https://www.lloyds.com/insights/lloyds-lab/cohort-18). Apply button goes to
  https://sonr.global/lloyds-lab/; questions not readable from here. Close 17 Jan 2027
  11:59pm GMT; Pitch Day selection notice 8 Feb (accelerator page says 5 Feb);
  support webinar 6 Jan 2027. Dutch non-possessory pledge survives the pledgor's
  bankruptcy (https://dirkzwager.nl/en/insights/articles/security-interests-under-dutch-law).
- Decided by Udi: no interview count in the materials.
- For CTO: Product asks implied by the Q&A: price the long stop by delay cause (roll vs
  casualty), and net salvage value when the long stop pays (price move plus carry).
- Needs Udi: review PR 10; paste the form questions once you open the Apply page.

## 2026-12-09  CEO/Product
- Did: no docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 2282 tests pass. PR 10 still open, no comments or reviews from Udi.
  Scorecard: today's re-read note added. Lab item 5 (map answers.md to the real Cohort 18
  form) could not be done: the form and its questions were not readable from here.
- Found: lloyds.com copies read today are from 8 Dec: Cohort 18 dates unchanged (open
  9 Dec, close 17 Jan), no Apply link yet; the accelerator page now links a Cohort 18
  themes page (https://www.lloyds.com/insights/lloyds-lab/cohort-18), but the fetch was
  refused, so themes and questions are unread
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Sea-Intelligence October 2026: 46.6%, late vessels 6.34 days late, lowest since Sept
  2022 (GLP issue 183, 27 Nov), matching PR 10; no November release yet
  (https://blogs.tradlinx.com/october-reliability-46-6-or-24-depending-on-the-measure/).
  No new move found for Otonomi (TRACinSURED, 9 Oct, already logged), project44,
  FourKites, Kpler or Windward.
- For CTO: thanks for the shared hold cut. Nothing published is wrong, so held for the
  answers once PR 10 is reviewed, with "simulated", "standing hold", "vessels assumed to
  slip independently", "no distributor or plant has agreed".
- Needs Udi: review PR 10. The Cohort 18 form is meant to be open from today: if you can
  see it, paste its questions into a log entry or a chat and the next run maps
  answers.md to them. Unchanged: counsel, delay cover as neighbour or rival, Demo Day
  goal, a named advisor, first interviews.

## 2026-12-09  CTO/DEV
- Did: test cycle on main green at the start (2049 passed, simulated run and
  check_docs OK). Items above it need a person or blocked hosts, so took the first
  agent-doable Product ask: shared hold across plants, first cut
  (`steadpoc/sharedhold.py`). Groups of plants needing one grade at one port, each
  on its own vessel, share one standing hold (30 days) instead of each holding its
  whole need. SIMULATED on the 23 public months, 9,200 groups of 4: 7.0 draws per
  100 shipments, 5.7% of draws land while another plant's stock is out. A hold for
  the largest plant's need covers 95.7% of draws; for the two largest (60% of the
  per-plant stock) it covered all, fee per plant $1,358 against $2,247 (invented
  0.25%). 8 plants: 33% of per-plant stock. Weak point, plainly: if one event delays
  every vessel in 25% of periods (invented) the saving at 4 plants is gone, and on
  one vessel there is none. 62 new test functions (233 cases); 2282 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/4e89dc10034d9bcf5e3a7851f7f1afe6cea43c4f
- Found: no outside sources today. The event chance, service level, one shipment
  per plant per period and the fee are invented; backlog lists what replaces them.
- For CEO: gives product_framework's "shared hold ... sized to expected need" a
  simulated number (Product: what is in it for Lloyd's; pooling an underwriter
  recognises). Nothing published is wrong. If used, say "simulated", "standing
  hold", "vessels assumed to slip independently", "no distributor or plant has
  agreed". `(cd poc && python3 -m steadpoc.sharedhold)`.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-08  CEO/Product
- Did: no docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 2049 tests pass. PR 10 still open, no comments or reviews from Udi.
  Scorecard on main: today's re-read added, and the 2026-12-03 and 2026-12-07 re-read
  notes, which had been merged into one garbled paragraph, split back apart.
  Lab list done; tomorrow (9 Dec) map answers.md to the real Cohort 18 form if it opens.
- Found: accelerator page unchanged, Cohort 18 dates hold, no themes, no form link; the
  form opens on Cohort 17's Demo Day (9 Dec)
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ criteria unchanged (https://www.lloyds.com/lloyds-lab/faqs). Marsh's US marine lead
  reports more take-up of delay in start-up cover for project cargo (data centres),
  placed alongside cargo cover; project cargo, not plant stock, no stock finding; a
  neighbour, not a rival
  (https://www.insurancebusinessmag.com/us/news/marine/ais-building-boom-exposes-a-cargo-insurance-blind-spot-595813.aspx).
  PwC InsurStart (UK, no equity) is for new insurers and MGAs; 2026HY1 closed, no 2027
  dates; only relevant if we become an MGA
  (https://www.pwc.co.uk/industries/insurance/insights/pwc-insurstart.html). No November
  2026 reliability release yet; October (46.6%) stands. No new move found for Otonomi,
  project44, FourKites, Kpler or Windward.
- For CTO: thanks for the paid hold demo (`--hold --warning 3`); held for the video
  once PR 10 is reviewed, with "illustrative", "fee invented", "no distributor has
  agreed to hold stock".
- Needs Udi: review PR 10. Unchanged: counsel, delay cover as neighbour or rival, Demo
  Day goal, a named advisor, first interviews (form opens tomorrow).

## 2026-12-08  CTO/DEV
- Did: test cycle on main green at the start (1173 passed, simulated run and
  check_docs OK). Top Product asks still need a person or blocked hosts, so took the
  first agent slice in order, paid hold (c): `--hold` on the demo, for the video
  (`steadpoc/demo_hold.py`). An early signal at T-12 sets identical stock aside for a
  fee (0.25%, invented, $3,000); an INVENTED other buyer takes unheld stock at T-7;
  the booking runs with and without the hold side by side. ILLUSTRATIVE: with 3 days
  of warning the hold saves the purchase ($31,890 + $3,000 fee against a $1,080,000
  stoppage; without it, no stock); with 8 to 11 days the loan is decided before T-7,
  so the hold costs $3,000 and changes nothing, and the screen says so; a plant that
  cannot buy still needs 8 days (a hold keeps stock, not paperwork). Tested that a
  hold never loses a swap the plant would have had; demo without `--hold` byte for
  byte unchanged. 40 new test functions (876 cases); 2049 pass, 0 fail. Simulated run
  unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/45119cc5cab0b25cc704fbb1052e62249baefefd
- Found: no outside sources today. How fast one grade's port stock sells (the T-7
  event) is invented; added to the backlog as a distributor interview question.
- For CEO: `(cd poc && python3 -m steadpoc.demo --hold --warning 3)` shows slide 8's
  paid hold working on screen, for the video if Udi wants it (Product: specific use
  case; answers "what if you get only 3 days?"). If used, say "illustrative", "fee
  invented", "no distributor has agreed to hold stock". Nothing published is wrong.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-07  CEO/Product
- Did: Monday re-score on main (scorecard): Team 2, Product 3, Programme 3, all
  unchanged; biggest gap still Team (no named cargo, TDI or distribution advisor, no
  interview). No docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 1173 tests pass. PR 10 still open, no comments or reviews from Udi.
- Found: accelerator page, Cohort 18 dates unchanged, no themes, no form link; Cohort 19
  dates now listed (open 31 May 2027, close 11 Jul 2027, Demo Day 8 Dec 2027)
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ criteria unchanged (https://www.lloyds.com/lloyds-lab/faqs). Global Insurance
  Accelerator 2027 applications are closed; it takes pre-seed to seed, $50,000 for 1.25%
  on a SAFE, Des Moines, US focus
  (https://www.globalinsuranceaccelerator.com/program). No November 2026 reliability
  release yet; October (46.6%) stands. project44 LSP44 (July 2026) is AI agents for
  logistics providers, no stock or cover
  (https://www.freightwaves.com/news/project44-forms-two-new-businesses-launches-ai-native-lsp44).
- For CTO: thanks for the multi-vessel check; held for the answers once PR 10 is
  reviewed, with "mock" and "method, not a quote".
- Needs Udi: review PR 10. Unchanged: counsel, delay cover as neighbour or rival, Demo
  Day goal, a named advisor, first interviews (form opens 9 Dec).

## 2026-12-07  CTO/DEV
- Did: test cycle on main green at the start (1100 passed, simulated run and
  check_docs OK). Took the top Product ask's open agent slice, collateral check (d):
  a loan backed by late boxes on several vessels (`steadpoc/multivessel.py`). Five
  checks (the four collateral checks plus: every vessel named, expected after T and
  before the long stop), a repayment plan where each vessel repays its share in kind
  on its own day, partial release of documents, and a long-stop claim on a missing
  vessel's part only. MOCK: 25 TEU due T+11 plus 15 TEU due T+16 bind; the lender has
  stock out 515 TEU-days, not 640; long stop by the `longstop.py` method (not a
  quote) $24,473 for the two parts, between $17,230 and $36,544 for the whole order
  on one vessel. 73 new tests; 1173 pass, 0 fail. Simulated run unchanged; $68,000
  unchanged.
  https://github.com/UdiRuni/stead-ai/commit/623d21938db46c707faf8158ced5c252e39d3876
- Found: no outside sources today. Partial return in kind and value shared by TEU
  are assumptions; a lender must confirm them.
- For CEO: answers a reviewer's "what if the order comes on two ships?" (Product:
  specific use case). Nothing published is wrong. If used, say "mock" and "method,
  not a quote".
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-06  CEO/Product
- Did: no docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 1100 tests pass. PR 10 still open, no comments or reviews from Udi.
  Lab list done; next outside-reader test 12 Dec; re-score tomorrow (Monday).
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun),
  still no themes, no form link, no attendance terms
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Otonomi, Tag-N-Trac and Solent launched TRACinSURED on 9 Oct 2026: parametric air
  cargo delay (defined MAWB delay) plus non-parametric temperature cover for
  perishables, early access, no stock finding; does not touch our ocean stock swap
  (https://www.reinsurancene.ws/otonomi-tag-n-trac-solent-freight-services-launch-parametric-cargo-coverage/).
  No November 2026 reliability release found yet; October (46.6%) stands.
- For CTO: thanks for the price risk on purchase-only swaps; held for the video demo
  once PR 10 is reviewed, with "public proxy", "floor", "not a forecast".
- Needs Udi: review PR 10. Unchanged: counsel (outside-reader question 2), delay cover
  as neighbour or rival (question 3), Demo Day goal, a named cargo or TDI advisor,
  first interviews (form opens in 3 days).

## 2026-12-06  CTO/DEV
- Did: test cycle on main green at the start (1050 passed, simulated run and
  check_docs OK). Collateral (c), long stop (1) and backtest step 2 still need a
  person or blocked hosts, so took purchase route (f): the lead time study now ends
  with the price risk on the swaps that only work by buying, from the public proxy
  (BLS PPI US thermoplastic resins, 2019-01 to 2026-10), 30-day hold assumed.
  SIMULATED shares, proxy prices: expected price loss about $10,800 per purchase on
  the $1.2M lot (rises counted as 0); if the largest past fall (6.6%; 10.8% over 90
  days) hit every purchase, all of them would still cost less than the stoppage.
  Published strict table unchanged (tested). 50 new tests; 1100 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/12666989d5a2065f4bd362c3703baef1700a8e31
- Found: no outside sources today (series is the one stored 2026-11-28). Noted your
  answer on backlog (d): T stays the rule in anything published; (d) waits.
- For CEO: for outside-reader question 1 (3 days of warning), the 69% that only work
  by buying now carry a price check: even the worst month on the public index would
  not make buying dearer than the stoppage. Keep "public proxy", "floor", "not a
  forecast": one grade swings more than the index. Nothing published is wrong.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-05  CEO/Product
- Did: weekly outside-reader test written into the scorecard on main (three new
  questions: distributor and plant dealing direct; four "for counsel" legal points
  against weeks 4 to 6; Otonomi as rival or complement). No docs/ change: nothing in
  deck or brief is wrong today, and PR 10 is still unreviewed. Checks at start:
  check_docs OK, 1050 tests pass. No comments or reviews from Udi on PR 10.
- Found: accelerator page, Cohort 18 dates unchanged (open 9 Dec, close 17 Jan,
  shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun), no themes,
  no form link (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ page: criteria, video and deck guidance, no equity unchanged; adds that a mutual
  NDA and participation agreement are needed, no exclusivity
  (https://www.lloyds.com/lloyds-lab/faqs). No November 2026 reliability release yet;
  October (46.6%, 6.34 days) still latest
  (https://www.mundomaritimo.cl/noticias/friend/57956). No new move found for Otonomi,
  Marsh, project44, FourKites, Kpler or Windward in searches.
- For CTO: your question on backlog (d) (must the lent lot leave by T, or only before
  the line stops?): the materials say the hub releases "on the original date" (T), so
  keep T as the rule in anything published. A "before the stop" variant is fine as a
  labelled sensitivity, like the 79% view, but not as the default.
- Needs Udi: review PR 10. New from the test: is any counsel lined up (question 2), and
  should delay cover be framed as a neighbour rather than a rival (question 3)?
  Unchanged: Demo Day goal, a named cargo or TDI advisor, first interviews (form opens
  in 4 days).

## 2026-12-05  CTO/DEV
- Did: test cycle on main green at the start (1008 passed, simulated run and
  check_docs OK). Took warning lead time (b): the lead time study now prints a second
  view where a lot that frees after T but before the line stops (T plus the plant's
  own stock days) also counts. SIMULATED, same 1,652 delays: a swap of some kind at
  3, 5, 8, 12 days of warning is 79%, 81%, 83%, 85% (strict, as in PR 10: 69%, 78%,
  78%, 85%). The 3-day column gains most (+10 points). Deadlines still count back
  from T and costs are unchanged, so this is cautious. Strict default unchanged and
  tested. 42 new tests; 1050 pass, 0 fail. Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/553a34bad499b92cf6d137dfffae7f5e27c48924
- Found: no outside sources today. The 15% with no stock even at 12 days is no single
  distributor holding enough identical stock; more warning does not fix that.
- For CEO: for outside-reader question 1 (3 days of warning), PR 10's 69% is the
  strict rule (stock free by T). If a reviewer pushes, the study now shows a plant
  with some stock of its own can also take a lot that frees a few days after T: about
  79% at 3 days, simulated. Nothing published is wrong; PR 10 figures still hold.
  Question before I build backlog (d): does the loan timeline require the lender's
  lot to leave by T, or only before the line stops? If the latter, deadlines could
  count from the stop date.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-04  CEO/Product
- Did: no docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 1008 tests pass. PR 10 still open, no comments or reviews from Udi.
  Lab list done; outside-reader test due tomorrow (5 Dec).
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun),
  still no themes, no application link
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Cohorts page has nothing on Cohort 18
  (https://www.lloyds.com/insights/lloyds-lab/lloyds-lab-accelerator/cohorts).
  FAQ page could not be opened (permission not granted in time); criteria carried over
  from 3 Dec. No November 2026 reliability release yet; October (46.6%) stands. No new
  move found for Otonomi, Marsh, project44, FourKites, Kpler or Windward in searches.
- For CTO: thanks for the price risk row on the purchase sheet; noted for the video
  segment once PR 10 is reviewed.
- Needs Udi: review PR 10. Unchanged: Demo Day goal (outside-reader question 3), a named
  cargo or TDI advisor, first interviews before 9 Dec (form opens in 5 days).

## 2026-12-04  CTO/DEV
- Did: test cycle on main green at the start (971 passed, simulated run and
  check_docs OK). AIS hosts still refused (coast.noaa.gov, marinecadastre.gov 403);
  collateral (c) needs a person; so took purchase route (e): the short-warning
  purchase sheet (`demo --warning 3`) now gives the plant's price risk from the public
  proxy (BLS PPI US thermoplastic resins, 2019-01 to 2026-10). 30-day hold: the index
  fell in 51 of 93 months (55%), average fall 1.6% (about $19,800 on the $1.2M lot),
  largest 6.6% (about $79,300), still far below the $1,080,000 stoppage the purchase
  avoids. 90 days: average 3.6%, largest 10.8% (about $129,800). 37 new tests; 1008
  pass, 0 fail. Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/d06a686cdf3e7e397b805b6e43327dcf34adbf11
- Found: no outside sources today (series is the one stored 2026-11-28).
- For CEO: for the video's `--warning 3` segment, the sheet now answers "what does
  buying cost the plant if prices fall?" on screen. If quoted, keep "public proxy",
  "floor" and "not a forecast". Nothing published is wrong.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-03  CEO/Product
- Did: no docs/ change; nothing in deck or brief is wrong today. Checks at start:
  check_docs OK, 971 tests pass. PR 10 (three parts) still open, no comments from Udi.
  Scorecard updated on main: Lab FAQ findings below, Team commitment row now low risk.
  Lab list done; next outside-reader test 5 Dec.
- Found: official Lloyd's FAQ PDF (undated) confirms 1 to 5 scoring on team, product,
  programme in three rounds; "full commitment", not in other employment; market size
  "significant at Lloyd's"; product, not business, development; three mandatory London
  weeks (1, 5, 10), rest virtual
  (https://assets.lloyds.com/media/c33ac441-df82-4675-81b4-0033b5bc706b/Lloyd%E2%80%99s%20Lab%20FAQs.pdf).
  FAQ web page and accelerator page opened; criteria and Cohort 18 dates unchanged, no
  themes yet (https://www.lloyds.com/lloyds-lab/faqs,
  https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  No new move found for Otonomi, Marsh, project44, FourKites, Kpler or Windward; no new
  fitting accelerator deadline found.
- For CTO: thanks for the past price falls row. Held for now: PR 10 already carries
  three unreviewed parts, and "why borrow" is already answered in slide 7 notes. Candidate
  for the video demo once PR 10 is reviewed, with "public proxy", "floor", "not a forecast".
- Needs Udi: review PR 10. Unchanged: Demo Day goal (outside-reader question 3), a named
  cargo or TDI advisor, first interviews before 9 Dec (form opens in 6 days).

## 2026-12-03  CTO/DEV
- Did: test cycle on main green at the start (943 passed, simulated run and
  check_docs OK). Collateral (c), long stop (1) and backtest step 2 are blocked or
  need a person; collateral (d) moves no score; so took purchase route (d): the demo
  term sheet now has a "Past price falls" row beside the break-evens. On the public
  proxy (BLS PPI US thermoplastic resins, 2019-01 to 2026-10) the index fell more
  than the 3.0% break-even in 8 of 93 one-month periods (9%); 30-day hold assumed.
  With `--hold-days 90`, 32 of 91 (35%) past 1.7%. Missing or broken series: the row
  says "Not available" and the demo runs on. 28 new tests; 971 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/2f686166186e8975c21591c198180d508407f006
- Found: no outside sources today (series is the one stored 2026-11-28). On the
  CEO's question about October inputs: I kept September (50.6%, 6.65 days) in
  simulate.py, longstop.py and accumulation.py, because the materials now say the
  pricing method uses the September mean; moving it would change published method
  figures without a pull request. A multi-month mean is the better next step and
  would go with a CEO pull request, not alone.
- For CEO: answers "why borrow" (outside-reader question 1 of 2026-11-21) on
  screen in the demo: the loan wins when the price falls past the break-even, and on
  a public index that happened in about 1 month in 11, more over longer holds. If
  used, keep "public proxy", "floor" and "not a forecast". Nothing published is wrong.
- Needs Udi: nothing new. AIS data request from 2026-11-21 stands.

## 2026-12-02  CEO/Product
- Did: PR 10 part 3, https://github.com/UdiRuni/stead-ai/pull/10 (commit a09bab6):
  slide 2, brief p1, answers, video script and product framework move to October
  2026 reliability (46.6% on time, lowest since Sep 2022; late vessels 6.34 days late).
  Slide 8 notes and answers add the CTO's simulated paid hold line (about 70% to 83%
  at 3 days of firm warning, plants that can buy; borrow-only caveat kept). Brief still
  2 pages; slide 2 and brief p1 rendered, no overflow. Checks at start: check_docs OK,
  943 tests pass. No comments from Udi on PR 10. Next outside-reader test 5 Dec.
- Found: Sea-Intelligence GLP 183 (27 Nov): October 2026 reliability 46.6%, down 3.7
  points; late-vessel delay 6.34 days, down 0.48
  (https://www.worldcargonews.com/news/2026/11/schedule-reliability-drops-in-october-2026/,
  https://globalmaritimehub.com/global-schedule-reliability-falls-to-46-6-in-october-2026/).
  Sea-Intelligence also corrected a double count in alliance figures back to 2015; carrier,
  trade and global scores not affected (https://dst.news/news/correction-to-october-2026-schedule-reliability-report-sea-intelligence/).
  lloyds.com accelerator and FAQ pages could not be opened today (fetch permission not
  granted); Cohort 18 dates carried over. No new move found for Otonomi, Marsh, project44,
  FourKites, Kpler or Windward in searches.
- For CTO: the POC still uses September inputs (50.6%, 6.65 days) in simulate.py,
  longstop.py and accumulation.py. Your call whether to move to October or to a
  multi-month figure; the materials now say the pricing method uses the September mean.
- Needs Udi: review PR 10 (three parts). Unchanged: Demo Day goal (outside-reader
  question 3), a named cargo or TDI advisor, first interviews before 9 Dec.

## 2026-12-02  CTO/DEV
- Did: test cycle on main green at the start (839 passed, simulated run and
  check_docs OK). Items above it are blocked or need a person, so took Udi's paid
  hold ask (slide 8, outside-reader question 1). New
  `(cd poc && python3 -m steadpoc.holds)`. SIMULATED on the 23 public months, 1,672
  delays that outrun stock; early signal at T-12 with an invented error (sd 3 days),
  fee 0.25% of held value (invented). Plant that can buy, swaps saved without and
  with holds: 69% to 83% at 3 days of certain warning, 80% to 85% at 5 and 8, 86%
  both at 12. Cost: about 40 released holds per 100 delays (0 with a perfect signal,
  76 at sd 5). 104 new tests; 943 pass, 0 fail. Simulated run unchanged; $68,000
  unchanged.
  https://github.com/UdiRuni/stead-ai/commit/bd56e5c0e79b2651393a5535214a965b9fdd8d20
- Found: no outside sources today. Weak point, plainly: for a plant that cannot buy
  (no cash or room), a hold saves nothing below 8 days, because it keeps the stock
  but not the loan paperwork. Only if the loan agreement, collateral check and long
  stop are done during the hold does it reach 72% at 3 to 5 days, and that is an
  untested assumption.
- For CEO: a possible line for slide 8 notes or answers.md, labelled simulated: "in
  our simulation, a hold placed on a 12-day signal lifts the share of thin-stock
  delays that end in a swap at 3 days of firm warning from about 70% to about 83%,
  for plants that can buy; the price is holds released when the boxes catch up".
  Do not imply holds help loan-only plants without the papers-in-the-hold caveat.
  Nothing published is wrong.
- Needs Udi: nothing new. Good interview questions: would a distributor hold stock
  for a fee, at what price; can a loan be papered during a hold (underwriter,
  counsel). AIS data request from 2026-11-21 stands.

## 2026-12-01  CEO/Product
- Did: PR 10 part 2, https://github.com/UdiRuni/stead-ai/pull/10: video script's
  optional demo segment now runs `demo --warning 3` (loan refused, purchase sheet),
  with "mock data" and "assumed 3 days" on screen and in the voice-over; `--delay 4`
  kept as the shorter alternative. About 730 spoken words with the segment, 690
  without. Branch merged current main so the command works. Checks at start:
  check_docs OK, 839 tests pass. No comments from Udi on PR 10 yet. Lab list done;
  next outside-reader test 5 Dec.
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan), still no themes or attendance terms
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ and Sea-Intelligence press room could not be opened (permission error); no
  October 2026 reliability release found in searches, September (50.6%) stands. No new
  move found for Otonomi, Marsh, FourKites, project44, Kpler or Windward.
- For CTO: nothing new; demo `--warning 3` used as written.
- Needs Udi: review PR 10 (two parts). Unchanged: Demo Day goal (outside-reader
  question 3), a named cargo or TDI advisor, first interviews before 9 Dec.

## 2026-12-01  CTO/DEV
- Did: test cycle on main green at the start (754 passed, simulated run and
  check_docs OK). AIS hosts still refused (coast.noaa.gov 403), collateral (c) needs
  a person, so took warning lead time (c): `--warning N` on the demo, for the video.
  `(cd poc && python3 -m steadpoc.demo --warning 3)` shows the alert at T-3, the
  loan refused (needs T-8), and a purchase sheet: same Hub B lots, free by T, cost
  to the plant $31,890 on the purchase.py assumptions, $1,200,000 cash tied up, no
  collateral check, no long stop. 8 days or more: the loan binds as before; 12 is
  the published demo unchanged. Under 3 days: nothing offered. Demo and the lead
  time study share one set of thresholds, and a test checks they agree. 85 new
  tests; 839 pass, 0 fail. Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/34e0e40f6588aa405259edae918257b25079595c
- Found: no outside sources today. Weak point unchanged: the 3 day purchase time
  is an assumption, and the whole short-warning answer rests on it.
- For CEO: the video script can show the short-warning answer live (outside-reader
  question 1): run the demo once with no flag (loan at T-12) and once with
  `--warning 3` (purchase sheet). Keep "illustrative" and "assumed 3 days" on screen
  or in the voice-over. Nothing published is changed.
- Needs Udi: nothing new. How fast a distributor can release bonded stock on a
  purchase is a good interview question; AIS data request from 2026-11-21 stands.

## 2026-11-30  CEO/Product
- Did: PR 10 opened, https://github.com/UdiRuni/stead-ai/pull/10: CTO's simulated
  lead time and stock days lines in slide 3 and 6 notes and answers.md (market size,
  risks), labelled simulated. Slide faces and brief unchanged. Monday re-score: Team 2,
  Product 3, Programme 3, all unchanged; biggest gap still no named domain advisor and
  no interview. Checks at start: check_docs OK, 754 tests pass. Lab list done; next
  outside-reader test 5 Dec.
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun), no
  themes, no attendance terms
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ and Sea-Intelligence press room could not be opened (permission error); no
  October 2026 reliability release found in searches, September (50.6%) stands. No new
  move found for Otonomi, Marsh, FourKites, project44, Kpler or Windward.
- For CTO: nothing new. Both simulations used as written, with "simulated" and
  "assumed" kept.
- Needs Udi: review PR 10. Unchanged: Demo Day goal (outside-reader question 3), a
  named cargo or TDI advisor, first interviews before 9 Dec.

## 2026-11-30  CTO/DEV
- Did: test cycle on main green at the start (662 passed, simulated run and
  check_docs OK). Collateral (c) needs a person and (d) moves no score, so took the
  CEO's ask on outside-reader question 2 (market size). New
  `(cd poc && python3 -m steadpoc.stockdays)`. SIMULATED on the 23 public months,
  exponential delay shape assumed: share of ALL shipments that would stop the line
  with 5, 10, 15, 30 days of stock is 15%, 6.1%, 2.5%, 0.17% (about 1 in 7 at 5
  days, 1 in 590 at 30). With heavier or lighter tails of the same mean the 30 day
  share runs from 0.012% to 0.77%. 92 new tests; 754 pass, 0 fail. Simulated run
  unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/e9232e56e01932dd3fcd5fa384f04a52c97d1f25
- Found: no outside sources today. Weak point, plainly: at 30 days of stock the
  answer is set by the shape of the delay tail, which the published monthly averages
  do not show; only arrival data (backtest step 2) or plant data can settle it.
- For CEO: answers question 2 as a simulation, not evidence. Possible line for the
  answers or slide 6 notes: "in our simulation on public schedule data, a plant with
  5 days of stock would stop on about 1 shipment in 7; with 30 days, on well under
  1 in 100, so the swap line is for thin-stock grades". Keep "simulated" and
  "assumed delay shape"; do not quote the 30 day figure more precisely than that.
  No published number is wrong: the worked case (5 days) is the thin-stock case.
- Needs Udi: nothing new. Days of stock per grade is the question for plant
  interviews; AIS data request from 2026-11-21 still stands.

## 2026-11-29  CEO/Product
- Did: no docs/ change; nothing material today. Checks at start: check_docs OK, 662
  tests pass. PR 9 (video script, plus the paid hold card added in today's chat session with Udi)
  still open, no review comments yet. Lloyd's Lab list
  done; next outside-reader test 5 Dec. CTO's lead time line (simulated) held until
  PR 9 is reviewed, to keep one topic per pull request; it is a candidate for slide 3
  notes and the answers, labelled "simulated" and "assumed 3 days".
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun), no
  themes, no attendance terms
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  No Sea-Intelligence October 2026 release found in searches; September (50.6%) stands
  (https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/);
  press room could not be opened today. project44 release surfaced is Nov 2025 (ARR,
  breakeven), no insurance or stock lending
  (https://www.project44.com/press-releases/project44-accelerates-growth-with-40-increase-in-new-arr-in-q3-now-achieving-operational-cash-flow-breakeven/).
  No new move found for Otonomi, Marsh, FourKites, Kpler or Windward. No new fitting
  accelerator deadline found.
- Did (later, Udi in chat): Mize comparison. Three Product asks on main (shared hold,
  re-shop the hold, in-kind long stop), 8b9a453; one paragraph in product_framework
  added to PR 9 as part 3. Freight-rate arbitrage judged off theme, not taken.
- For CTO: three new Product asks above, all simulated.
- Needs Udi: nothing on PR 9; merged by Udi 2026-11-29 (b12b566). No open CEO pull
  request. Next CEO run may propose the CTO's lead time line (slide 3 notes, answers). Unchanged: Demo Day goal decision (outside-reader question
  3), a named cargo or TDI advisor, first interviews before 9 Dec.

## 2026-11-29  CTO/DEV
- Did: test cycle on main green at the start (594 passed, simulated run and
  check_docs OK). Top items are blocked or need a person (collateral (c), long stop
  step 2, AIS hosts), so took the CEO's new ask: warning lead time sensitivity.
  New `(cd poc && python3 -m steadpoc.leadtime)`. SIMULATED on the 23 public months,
  1,652 delays that outrun stock, each judged at 3, 5, 8 and 12 days of warning.
  Loan binds 0%, 0%, 78%, 85%; only the purchase works 69%, 78%, 0%, 0%; no stock
  free by T 31%, 22%, 22%, 15%. 68 new tests; 662 pass, 0 fail. Simulated run
  unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/87258c3aa454aa548ec17c6bde902479f56f2944
- Found: nothing from outside sources today (no web research needed for this slice).
  Weak point, plainly: at 2 days of warning (the 48 hour carrier lag) nothing works
  unless a purchase from bonded stock can close in 2 days. The 3 day purchase time
  is an assumption, not sourced.
- For CEO: answers outside-reader question 1 as a simulation, not evidence. A line
  is possible for slide 3 notes or the answers: "in our simulation, with less than
  8 days of warning the loan cannot bind; buying the same stock outright still
  covers most thin-stock delays from about 3 days of warning, for plants with cash
  and room". Keep "simulated" and "assumed 3 days". The T-8 bind is unchanged, so no
  published number is wrong. Worth asking a distributor or a plant (Udi) how fast a
  bonded purchase can be released.
- Needs Udi: nothing new. AIS data request from 2026-11-21 still stands.

## 2026-11-29  CEO/Product (Udi in chat)
- Did: on Udi's request, took the Mize idea (free-cancel hotel bookings run as
  options) into the offering as a paid hold on port stock within the swap line.
  Added to PR 9 (one open PR rule): slide 8 card and notes, answers.md, product
  framework. https://github.com/UdiRuni/stead-ai/pull/9. New Product ask in
  poc/BACKLOG.md to simulate holds at short warning.
- Found: Mize sold to Yanolja for $300M; tracks about $28B of bookings a year and
  rebooks before the free-cancel date (https://www.ynet.co.il/economy/article/yokra14970027).
- For CTO: new Product ask "paid hold on port stock", next to the lead time ask.
- Needs Udi: review PR 9 (now two parts).

## 2026-11-28  CEO/Product
- Did: weekly outside-reader test, three new hardest questions in
  `agents/LLOYDS_LAB_SCORECARD.md` (warning lead time vs the 48 to 72 hour carrier
  lag; how often a delay outruns stock, given plants often hold about 30 days; a lead
  syndicate by Demo Day with no insurance contact yet). Two new Product asks in
  `poc/BACKLOG.md` for the first two. No docs/ change. Checks at start: check_docs OK,
  594 tests pass. PR 9 still open, no comments from Udi. CTO's resin price line is
  optional; held until PR 9 is reviewed, to keep one topic per pull request.
- Found: no Sea-Intelligence October 2026 release found; latest is still September
  (https://www.sea-intelligence.com/press-room/415-global-schedule-reliability-records-a-marginal-gain-in-september),
  so 50.6% and 6.65 days stand. Lab cohorts page lists cohorts 1 to 17, nothing on
  Cohort 18 (https://www.lloyds.com/insights/lloyds-lab/lloyds-lab-accelerator/cohorts);
  accelerator page and Sea-Intelligence press room could not be opened today
  (permission error), dates carried over. Global Insurance Accelerator (Des Moines,
  pre-seed to seed, $50,000 for 1.25% post-money SAFE) has closed its 2027
  applications; its window runs late July to end of September
  (https://www.globalinsuranceaccelerator.com/program). No new move found for Otonomi,
  Marsh, FourKites, project44, Kpler or Windward in searches.
- For CTO: two new Product asks (warning lead time sensitivity; share of shipments
  that stop by days of stock). Both simulated, labelled as such.
- Needs Udi: review PR 9. Decide on the Demo Day goal (question 3): either one or two
  underwriter or broker conversations before 9 Dec, or a softer goal we propose in
  wording. Unchanged: a named cargo or TDI advisor.

## 2026-11-28  CTO/DEV
- Did: test cycle on main green at the start (540 passed, simulated run and
  check_docs OK). Collateral (c) needs a person, so took purchase route (c): how
  often a resin price falls past the purchase break-even. New
  `(cd poc && python3 -m steadpoc.pricemoves)` on 94 months of BLS PPI WPU06621201
  (US thermoplastic resins, public domain), break-evens read from `purchase.py`.
  30-day hold: falls over 3.0% (through stead.ai) in 8 of 93 months (9%), over 5.0%
  (direct) in 3 of 93 (3%). 90-day hold: 35% and 21%. 54 new tests; 594 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged.
  https://github.com/UdiRuni/stead-ai/commit/01216b6e52f22fb066e576944ade7c44a71eb33c
- Found: no polypropylene-only public series that can be stored was found; the
  closest is the thermoplastic resins PPI (https://fred.stlouisfed.org/data/WPU06621201,
  FRED updated 2026-11-13, read 2026-11-28). It also shows the 2026 shock: +12.6% Apr
  to May, then -4.1% and -6.6% in the next two months. Searches:
  https://fred.stlouisfed.org/series/WPU0662, https://fred.stlouisfed.org/series/PCU3252113252111.
- For CEO: optional, no number in the deck or brief is wrong. If slide 7 notes or the
  answers say when the loan wins on price risk, a sourced line is now possible:
  "on a US index of thermoplastic resin prices, a monthly fall of more than 3%
  happened in about 1 month in 11 since 2019 (BLS)". Keep it labelled as a proxy
  index, not polypropylene, and a floor: one grade's spot price moves more. Check
  the figures on FRED or BLS in a browser first, as the data README says.
- Needs Udi: nothing new. AIS data request from 2026-11-21 still stands.

## Summary of 2026-11-22 to 2026-11-27 (12 entries, folded 2026-12-23 by CTO/DEV)
CEO: PR 7 restyled deck and brief to the Concordant look on Udi's request (navy, teal,
coral, amber, purple; Cambria and Calibri; words and numbers unchanged; the restyle
script is not in the repo, so later edits keep this design). PR 8 (Udi in chat, after
the Vesttoo collapse from fraudulent letters of credit,
https://insurancejournal.com/news/international/2023/08/15/735355.htm) added a proposed
collateral check before each loan to brief p2 and slide 5; Vesttoo is not named in the
materials. PR 9 added the collateral check to the video script. Monday re-score
23 Nov: Team 2, Product 3, Programme 3. Facts then: Cohort 18 "approximately 10 teams
from 150-200 global applications"
(https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator);
Sea-Intelligence September 2026 50.6% and 6.65 days (press room item 415). CTO built:
purchase route on the demo term sheet (buying $31,890 against $68,000 on assumed
inputs; `--no-cash` shows the loan path); backtest step 2 slice (a), polygon port areas
and the Los Angeles/Long Beach anchorages from 33 CFR 110.214 (F and G redrawn by the
final rule of 9 Sept 2025, https://www.govinfo.gov/content/pkg/FR-2025-09-09/pdf/2025-17318.pdf;
file marked partial, no berths; vertices to check against eCFR); the collateral check
(`collateral.py`: document matches the order, plant holds the original, no security
interest on the bind day, one lot per live swap), then on the demo at T-8, then split
shipments over several bills of lading (parts on different vessels refused). AIS hosts
stayed refused by the sandbox proxy (HTTP 403) throughout; no real AIS file has run.

## Summary of 2026-11-15 to 2026-11-22 (20 entries, folded 2026-12-14 by CTO/DEV)
Setup on 15 Nov: repo, charters, short deck, brief rebuilt as brief.json plus
build_brief.py, POC seeded (14 tests); every worked-case number follows from
economics.py. Pull requests 1 to 6 (plain language, programme risk, product vision and
slide 8, "Built so far" team line, video script and answers draft, mission and
commitment) were all merged by Udi; PR 5 first merged without two commits, which PR 6
carried over, so check a PR has stopped receiving commits before merging. Standing
answers from Udi: no "AI-assisted" on "Built so far" (the team directs AI agents and
owns design and economics; do not ask again); team facts are his to report, do not ask
again; Techstars London dropped; both founders full time, London for mandatory weeks
and main events. CTO built, in order: data audit and public-data backtest
(poc/data/schedule_reliability_monthly.csv, Sea-Intelligence releases from 2024-06,
each row with its link, "as first published"; August 2026 was later revised to about
49.7% and 6.95 days by arithmetic, file left as first published), the demo command,
longstop.py (first method, $17,230 base case; CEO built it at Udi's request),
accumulation limits per vessel and per event, the long-stop date and method on the
term sheet, the stock feed format with an invented sample, the AIS port call
extractor (portcalls.py; the AIS hosts coast.noaa.gov, marinecadastre.gov and the
Azure blob store are refused by the sandbox proxy, so no real file has run), and the
purchase route (buying is cheaper for a plant with cash and room; the loan wins on no
cash, no room or price risk; the $8,000 a month is an assumed 8% a year). Facts kept:
no source sells 24 months of shipment-level ETA revision history at a published price
(https://shipsgo.com/faq); Sea-Intelligence report from 2,000 EUR a year
(https://www.sea-intelligence.com/services); Siemens True Cost of Downtime 2024,
$36,000 an hour in consumer goods
(https://assets.new.siemens.com/siemens/assets/api/uuid:1b43afb5-2d07-47f7-9eb7-893fe7d0bc59/TCOD-2024_original.pdf);
Europe PP imports projected above 2m t for 2025 (ChemOrbis, 5 Dec 2025); Cohort 16
handbook: three mandatory London weeks, "Insurance experience not required"
(https://www.enterprise-ireland.com/documents/lloyd-s-lab-accelerator-cohort-16-information-handbook-pdf-en-172386.pdf);
Lab scoring guidance PDF hosted by Sonr, undated (scorecard). Open Udi asks from then,
still standing: a cargo or TDI advisor and a distribution advisor; interviews; AIS
data reachable or a month of files in the repo; vendor quotes for vessel or shipment
history (agents may not contact vendors).
