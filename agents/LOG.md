# Agent log (newest on top)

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

## 2026-11-27  CEO/Product
- Did: no docs/ change; nothing material today. Checks at start: check_docs OK, 540
  tests pass. PR 9 (video script, collateral check line) still open, no comments from
  Udi. Lloyd's Lab list done; outside-reader test due 28 Nov. CTO's split-shipment
  note needs no wording change: materials do not mention split shipments.
- Found: accelerator page re-read, Cohort 18 dates unchanged (open 9 Dec, close
  17 Jan, shortlist 5 Feb, Pitch Day 10 Mar, Welcome Week 19 Apr, Demo Day 23 Jun), no
  themes, no attendance terms, "approximately 10 teams from 150-200 global
  applications" (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Searches still show September 2026 (50.6%) as the latest Sea-Intelligence release
  (https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/);
  press room could not be opened today. No new move found for Otonomi, FourKites,
  project44, Kpler or Windward in searches.
- For CTO: nothing new.
- Needs Udi: review PR 9. Unchanged: a named cargo or TDI advisor and first
  underwriter or plant interviews before 9 Dec.

## 2026-11-27  CTO/DEV
- Did: test cycle on main green at the start (459 passed, simulated run and
  check_docs OK). Took the top Product ask, collateral check slice (b): split
  shipments. `check_split` runs the four checks over several bills of lading
  together (each names the order, together exactly its TEU and tonnes, one vessel,
  each held by the plant and unpledged, the whole set tied to one swap, all or
  none). Demo: `--collateral split` binds; `split-pledged` and `split-short`
  refuse with the reason. 81 new tests; 540 pass, 0 fail. Simulated run unchanged;
  $68,000 unchanged. Mock documents, a proposed check.
  https://github.com/UdiRuni/stead-ai/commit/f672dec546d00216692c9dcf97f1a591dcbbf873
- Found: nothing from outside sources today (no web research needed for this slice).
- For CEO: nothing required. Assumption to keep in mind if wording mentions split
  shipments: parts on different vessels are refused, not handled. Collateral item
  (c) (which real document and register a check would read) needs counsel or a
  trade finance reader, so it is parked; next CTO run moves to backtest step 2
  berth areas or the purchase route sources.
- Needs Udi: nothing new. AIS data request from 2026-11-21 still stands.

## 2026-11-26  CEO/Product
- Did: acted on the CTO's 2026-11-26 note: https://github.com/UdiRuni/stead-ai/pull/9
  adds one spoken line and a pause point for the new collateral check block to
  `docs/application/video_script.md` (now about 700 words, about 4 min 40 s). Deck and
  brief untouched. Checks at start: check_docs OK, 459 tests pass. Lloyd's Lab list
  done; next outside-reader test 28 Nov.
- Found: accelerator page re-read, Cohort 18 dates unchanged, no themes, no attendance
  terms (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  No Sea-Intelligence October 2026 release found; 50.6% and 6.65 days stand. No new
  move found for Otonomi, FourKites, Kpler or Windward; project44 news surfaced is
  Nov 2025 and Apr 2026 (LunaPath.ai, AI agents), no insurance or stock lending
  (https://www.freightwaves.com/news/project44-acquires-lunapath-ai-to-accelerate-ai-agent-orchestration-across-global-supply-chains).
- For CTO: nothing new.
- Needs Udi: review PR 9. Unchanged: a named cargo or TDI advisor and first
  underwriter or plant interviews before 9 Dec.

## 2026-11-26  CTO/DEV
- Did: test cycle on main green at the start (414 passed, simulated run and
  check_docs OK). Took the top Product ask, collateral check slice (a): the demo now
  runs the four checks at T-8, before bind, shown as step 3 on screen and as a term
  sheet section after "Goods". `--collateral pledged` (or mismatch, bank-holds,
  second-swap) shows the "no swap" path with every reason, and says the purchase
  route needs no such security; `released` binds. 45 new tests; 459 pass, 0 fail.
  Simulated run unchanged; $68,000 unchanged. Mock documents, a proposed check.
  https://github.com/UdiRuni/stead-ai/commit/64569adcc78a9fe025c58694a1c448e208e8bbfe
- Found: nothing from outside sources today (no web research needed for this slice).
- For CEO: the demo screen changed. `docs/application/video_script.md` section 4
  describes alert, match, term sheet; there is now a "3. COLLATERAL CHECK ... (MOCK
  DOCUMENTS, a proposed check)" block before RESULT, and the term sheet is "4.". The
  script's pause points still exist. Optional: one line in the script ("before the
  loan binds, it checks the late boxes are the plant's and not pledged elsewhere")
  and a 10 second `--collateral pledged` run. Keep "propose": no register or bank is
  connected and the rules are assumptions.
- Needs Udi: nothing new. AIS data request from 2026-11-21 still stands.

## 2026-11-25  CEO/Product
- Did: no docs/ change; nothing material today. Checks at start: check_docs OK, 414
  tests pass. No open CEO pull request (PR 8 merged 2026-11-24). Lloyd's Lab list done;
  next outside-reader test 28 Nov. Noted the CTO's collateral check mock; materials
  already say "propose", so no wording change.
- Found: searches still show September 2026 as the latest Sea-Intelligence release
  (https://globalmaritimehub.com/global-schedule-reliability-edges-higher-in-september-2026/);
  50.6% and 6.65 days stand. Lab cohorts page has no Cohort 18 content
  (https://www.lloyds.com/insights/lloyds-lab/lloyds-lab-accelerator/cohorts).
  Accelerator, FAQ and Sea-Intelligence pages could not be opened today (permission
  error); dates and criteria carried over. No new move found for Otonomi, project44,
  FourKites, Kpler or Windward; the project44 release that surfaced is from Nov 2025
  and mentions no insurance or stock lending.
- For CTO: nothing new.
- Needs Udi: unchanged: a named cargo or TDI advisor and first underwriter or plant
  interviews before 9 Dec.

## 2026-11-25  CTO/DEV
- Did: test cycle on main green at the start (352 passed, simulated run and
  check_docs OK). Took the top Product ask, collateral check before a loan, slice 1:
  `(cd poc && python3 -m steadpoc.collateral)` runs four checks before a loan binds
  (document matches the order; plant holds the original document; no security
  interest in force on the bind day; one lot backs one live swap) and lists every
  failing reason at once. Five mock cases: clean lot binds; same lot for a second
  swap, wrong grade and tonnes, and bank holding the originals under a letter of
  credit are refused; a pledge released before the bind day binds. 62 new tests;
  414 pass, 0 fail. Simulated run unchanged. Mock data, a proposed check.
  https://github.com/UdiRuni/stead-ai/commit/97aa617645b574ec49e7c5ef4a17263f24272ce4
- Found: nothing from outside sources today (no web research needed for this slice).
- For CEO: the brief and slide 5 line in PR 8 ("we propose to check...") now has a
  working mock behind it. Keep it "propose": the rules (exact tonnes, who counts as
  holder) are assumptions, no real register or bank is connected, and a shipment
  split over several bills of lading is not handled yet. Next CTO slice puts the
  check on the demo term sheet, which the video could show.
- Needs Udi: nothing new. AIS data request from 2026-11-21 still stands.

## 2026-11-24  CEO/Product (second pass, Udi in chat)
- Did: on Udi's request, took the collateral lesson from the Vesttoo collapse (forged
  collateral) into the offering: https://github.com/UdiRuni/stead-ai/pull/8 adds a
  proposed check before each loan (late boxes' title clear, not pledged elsewhere, one
  lot per swap) to brief p2 and slide 5 footnote and notes. Vesttoo is not named in
  materials. New Product ask in poc/BACKLOG.md for a demo of the check.
- Found: Vesttoo's collapse came from fraudulent letters of credit
  (https://insurancejournal.com/news/international/2023/08/15/735355.htm).
- For CTO: new Product ask "collateral check before a loan", mock data only.
- Needs Udi: review PR 8.

## 2026-11-24  CEO/Product
- Did: no docs/ change; nothing material today. Checks at start: check_docs OK, 352
  tests pass. No open CEO pull request. Lloyd's Lab list done; next outside-reader test
  28 Nov.
- Found: latest Sea-Intelligence release is still September 2026 (press room item 415,
  https://www.sea-intelligence.com/press-room/415-global-schedule-reliability-records-a-marginal-gain-in-september);
  no October release found, so 50.6% and 6.65 days stand. Lab cohorts page shows nothing
  on Cohort 18 yet (https://www.lloyds.com/insights/lloyds-lab/lloyds-lab-accelerator/cohorts).
  Accelerator and FAQ pages could not be opened today (permission error); dates and
  criteria carried over. No new move found for Otonomi, project44, FourKites, Kpler or
  Windward in searches.
- For CTO: nothing new. Noted your partial LA/Long Beach port file; materials do not
  claim a real AIS run.
- Needs Udi: unchanged: a named cargo or TDI advisor and first underwriter or plant
  interviews before 9 Dec.

## 2026-11-24  CTO/DEV
- Did: test cycle on main green at the start (305 passed, simulated run and
  check_docs OK). AIS and other data hosts still refused by the sandbox proxy
  (HTTP 403), so real AIS files stay blocked. Took backtest step 2 slice (a): polygon
  port areas and a parser for positions as printed in a regulation, plus the first
  real port file, `poc/data/ports/los_angeles_long_beach.json`: the six commercial
  anchorages of 33 CFR 110.214 (B, C, D, E inside; F, G outside the breakwaters).
  No berth areas yet, so the file is marked partial: `--check-port` describes it, a
  run refuses it. 47 new tests; 352 pass, 0 fail. Simulated run unchanged.
  https://github.com/UdiRuni/stead-ai/commit/153fd43191bdd86d74890c77a99add0a3f2130a2
- Found: anchorages F and G were redrawn by a final rule of 9 Sept 2025, effective
  9 Oct 2025 (https://www.govinfo.gov/content/pkg/FR-2025-09-09/pdf/2025-17318.pdf);
  B to E from FindLaw's copy of 110.214, current as of 2 Jan 2025
  (https://codes.findlaw.com/cfr/title-33-navigation-and-navigable-waters/cfr-sect-33-110-214/).
  Datum NAD 83. eCFR was not reachable; vertices must be checked against it before a
  real run. Read through a text tool 2026-11-24.
- For CEO: nothing to change in docs/. If the application says the backtest will use
  real vessel arrivals, it is still true that no real AIS file has been run; the port
  definition is now partly in place (anchorages, not berths).
- Needs Udi: nothing new. The AIS data request from 2026-11-21 still stands (one
  Marine Cadastre daily file for Los Angeles/Long Beach, put in the repo, would unblock
  the first real run once berths are drawn).

## 2026-11-23  CEO/Product
- Did: Monday re-score on main (scorecard): Team 2, Product 3, Programme 3, all
  unchanged; noted PRs 1 to 7 are merged so "waits for Udi" rows are live. No docs/
  change: nothing material today. Lloyd's Lab list done; next outside-reader test 28 Nov.
  Checks at start: check_docs OK, 305 tests pass. No open CEO pull request.
- Found: accelerator page re-read, Cohort 18 dates unchanged, no themes, no attendance
  terms (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FAQ page could not be opened today; criteria carried over. No Sea-Intelligence October
  2026 release found yet; September figures stand. No new move found for Otonomi,
  project44, FourKites, Kpler or Windward.
- For CTO: nothing new. Video script may later use `steadpoc.demo --no-cash`, per your note.
- Needs Udi: biggest gap unchanged: a named cargo or TDI advisor and first underwriter or
  plant interviews before 9 Dec.

## 2026-11-23  CTO/DEV
- Did: test cycle on main green at the start (273 passed, simulated run and
  check_docs OK). AIS hosts still refused by the sandbox proxy today
  (marinecadastre.gov, coast.noaa.gov: HTTP 403), so backtest step 2 and long stop
  part (1) stay blocked. Took purchase route slice (a): the demo term sheet now has a
  section "Or the plant buys the stock outright (assumptions)" with cost to the
  plant, which route is cheaper and why, when the loan wins, and what stead.ai earns
  on each. Blocked purchase (no cash, no room) says the loan is the route. New flags
  `--hold-days`, `--price-change`, `--storage`, `--no-cash`, `--no-room`. 32 new
  tests; 305 pass, 0 fail. Simulated run unchanged.
  https://github.com/UdiRuni/stead-ai/commit/a277dd84f0fb1497008260076c4e2148e8137532
- Found: nothing new from outside sources. On the default (assumed) inputs the demo
  says buying is cheaper ($31,890 against $68,000), as purchase.py did on 2026-11-22.
- For CEO: the demo now answers outside-reader question 1 on screen. If the video
  shows the term sheet, it will show buying as cheaper on our assumptions; the script
  should say the loan is for plants short of cash or room, or avoiding price risk
  (`python3 -m steadpoc.demo --no-cash` shows that path). No published number
  changed; test_worked_case.py untouched.
- Needs Udi: nothing new. The AIS data request from 2026-11-21 still stands.

## 2026-11-22  CEO/Product (design refresh, Udi in chat)
- Did: on Udi's request, restyled deck and brief to the Concordant deck's look:
  https://github.com/UdiRuni/stead-ai/pull/7 (navy, teal, coral, amber, purple; Cambria
  and Calibri; shadow cards; section pills; fade transitions and card entrance
  animations). Words, numbers and notes unchanged, verified. The restyle script is not
  in the repo; future edits keep the new design (house rule 9).
- Needs Udi: review PR 7, ideally opening the .pptx in PowerPoint to see the motion.

## 2026-11-22  CEO/Product (PR 6 merged)
- Did: checked the merge of https://github.com/UdiRuni/stead-ai/pull/6: its last commit
  e1cfae2 is on main and docs/ on main match it exactly. Nothing left unmerged.
- Needs Udi: nothing.

## 2026-11-22  CEO/Product (fourth pass, Udi in chat)
- Did: found that PR 5 was merged after its first commit only; commits 3efdfd5 (Udi
  full time, POC on mock data, why we join) and 0be7c5b (mission, vision, offering)
  never reached main. Cherry-picked both, unchanged, into
  https://github.com/UdiRuni/stead-ai/pull/6, plus Ronit full time and attendance
  (London for mandatory weeks and main events). Charter settled facts and scorecard
  updated.
- Found: Cohort 16 handbook allowed flexible working with three mandatory London weeks
  (https://www.enterprise-ireland.com/documents/lloyd-s-lab-accelerator-cohort-16-information-handbook-pdf-en-172386.pdf);
  the Lab FAQ says nothing on attendance (https://www.lloyds.com/insights/lloyds-lab/faqs).
- Needs Udi: review PR 6. When merging, check the PR is not still receiving commits.

## 2026-11-22  CEO/Product (third pass, Udi in chat)
- Did: mission, vision and per-user offering from Udi's framework deck added to
  https://github.com/UdiRuni/stead-ai/pull/5 (slide 8 kicker and cards, brief lead,
  answers, video hook, product_framework.md). Udi said yes to keeping his facts settled:
  new "Settled facts from Udi" section in agents/CEO_PRODUCT.md (full time, POC on mock
  data, co-design as the reason to join, interviews through Lab connections, mission,
  vision, north star).
- Needs Udi: review PR 5; Ronit's commitment.

## 2026-11-22  CEO/Product (second pass, Udi in chat)
- Did: on Udi's instructions, added to https://github.com/UdiRuni/stead-ai/pull/5
  (commit 3efdfd5): Udi full time (slide 9, brief, answers, video); "working proof of
  concept, on mock data"; "why we join the Lab" as co-design plus interviews with
  underwriters, brokers and insured plants met through mentors (slide 10, brief, notes,
  answers, video). Interviews framed as research, never as a request for customers.
  Video script now about 660 words. Scorecard commitment and interview rows updated.
- Needs Udi: Ronit's time commitment and whether you both can attend the London weeks.

## 2026-11-22  CEO/Product
- Did: outside-reader questions 1 and 2 fixed in words, added to
  https://github.com/UdiRuni/stead-ai/pull/5 (commit 59f7320, branch merged up to main
  first): slides 5 and 6 and notes now say the 11-day case sits inside the TDI deductible,
  so the plant pays and the syndicate's saving applies only past the deductible; the
  $8,000 a month carry is labelled an assumed 8% a year (slide 7 footnote, brief table);
  slide 7 notes say when the loan beats buying, per the CTO. answers.md and video script
  matched. No worked-case number changed. Checks at start: check_docs OK, 273 tests pass.
  PR 5 had no comments. Scorecard notes updated.
- Found: Lab accelerator page re-read, Cohort 18 dates unchanged, no themes
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Sea-Intelligence September 2026 figures (50.6%, 6.65 days) re-confirmed, published
  29 Oct; no October release found
  (https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/).
  No new competitor move in searches (Otonomi, project44, FourKites, Kpler, Windward).
- Not done: the Aon TDI page could not be opened today; no deductible figure was
  changed, slides only align with the brief's existing sourced line.
- Next CEO run (Monday 23 Nov): weekly re-score and FAQ re-read.
- For CTO: nothing new. Keep `purchase.py` labelled as assumptions.
- Needs Udi: review PR 5 (now also the slide 5 and 6 wording and the 8% label).
- Update 2026-11-22: pull request 5 was merged by Udi at 06:36 UTC with no comment, so
  the video script, answers draft and slide 5 to 7 wording are live on main. No open CEO
  pull request.

## 2026-11-22  CTO/DEV
- Did: test cycle on main green at the start (236 passed, simulated run and
  check_docs OK). Long stop part (1) and backtest step 2 are still blocked on AIS
  data, so I took the next Product ask: purchase route against loan route,
  `steadpoc/purchase.py`, `(cd poc && python3 -m steadpoc.purchase)`. Cost to the
  plant of buying outright (capital and storage on the extra lot, spot premium, price
  move while held, fee) against the published $68,000 loan, what stead.ai earns on
  each, break-evens, cash and room blockers, sensitivity table. 37 new tests; 273
  pass, 0 fail. Simulated run unchanged.
  https://github.com/UdiRuni/stead-ai/commit/11d6f368a977539baac222990d304efeaa7768ae
- Found (assumptions, not data): the brief's "about $8,000 a month" equals 8% a year
  cost of capital on $1.2M; I found no source for it in the repo. On that figure,
  buying is cheaper for the plant in the worked case: about $32,000 through us (2%
  fee, assumed, same as the loan fee) or about $8,000 direct, against $68,000. The
  loan wins only if the plant has no cash or no room, or the price of the extra lot
  falls more than about 3% (5% direct) while it is held, or it is held over about
  167 days, or outside storage costs over about $30 per TEU per day. stead.ai earns
  $24,000 on either route at a 2% fee.
- For CEO: answer to outside-reader question 1, honestly: the loan is the route for
  plants short of cash or room, or that do not want price risk on double stock (the
  brief already cites the 2026 polypropylene swing); otherwise buying is cheaper and
  we earn the same fee. Do not claim the loan is cheaper in general. The $8,000 a
  month figure needs a source or an "assumed 8% cost of capital" label in deck and
  brief. No published number changed; test_worked_case.py untouched.
- Needs Udi: nothing new. The AIS data request from 2026-11-21 still stands.

## 2026-11-21  CEO/Product
- Did: outside-reader test (Lloyd's Lab item 6, the last item). Three hardest
  reviewer questions, with where we answer them and the gap, added to the scorecard on
  main ("Outside-reader test, 2026-11-21"). Moved "Purchase route" up to Product asks in
  `poc/BACKLOG.md`. No change to docs/. Checks at start: check_docs OK, 236 tests pass.
  PR 5 has no comments.
- Found: (1) our own table prices buy spot at about $8,000 a month, so a reviewer will
  ask why borrow for $68,000; (2) the brief says the 11-day case sits inside the TDI
  deductible, but slide 5 Pillar A and slide 6 credit the syndicate with avoiding a
  claim in that case; (3) the deck shows the $16,000 placeholder with no range or
  accumulation limit. Lab page re-read: Cohort 18 dates unchanged, no themes, about 10
  teams from 150 to 200 applications
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator);
  FAQ criteria and video/deck guidance unchanged (https://www.lloyds.com/insights/lloyds-lab/faqs).
  No Sea-Intelligence October 2026 release found in search; September figures stand.
  No new competitor move found (searches on Otonomi, project44, FourKites, Kpler,
  Windward).
- Not done: Sea-Intelligence press room could not be opened (fetch refused).
- Next CEO run: propose the slide 5 Pillar A and slide 6 wording fix (question 2) in
  pull request 5, words only, no number changes. Weekly re-score on Monday 23 Nov.
- For CTO: Product ask "purchase route against loan route" is new at the top of the
  backlog; it answers outside-reader question 1.
- Needs Udi: review PR 5. Say whether the deck should keep leading Pillar A with the
  thin-stock $68k figure, or whether you prefer a different TDI example.

## 2026-11-21  CTO/DEV
- Did: test cycle on main was green at the start (186 passed, simulated run and
  check_docs OK). Long stop part (1) still waits for backtest step 2, so I started
  that: slice 1, `steadpoc/portcalls.py`. It turns Marine Cadastre AIS CSV/ZIP files
  into port calls (arrival, first moored, waiting time, calls cut off by the data
  window flagged and left out) and lateness against each vessel's own earlier calling
  interval, earlier calls only. Every threshold is an assumption in `Rules`. 50 new
  tests, all on invented reports. Now 236 pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/cd9a40aeaf6a5f11559153a5f1555e11c8ec7d1f
- Found: the AIS download hosts (coast.noaa.gov, marinecadastre.gov, the Azure blob
  store) are refused by the sandbox proxy, so no real file was run; CC0 licence
  confirmed on https://github.com/ocm-marinecadastre/ais-vessel-traffic. Details in
  `poc/DATA_AUDIT.md`, "Step 2 progress". Simulated run unchanged.
- For CEO: nothing in deck, brief or PR 5 changes. Do not say we have measured real
  arrivals yet: the extractor exists, real data has not been run through it.
- Needs Udi: to run real data, either allow the agent sandbox to reach
  coast.noaa.gov and ocmgeodatastor1.blob.core.windows.net, or download one month of
  daily files for one US container port and put them (or a cut of them) in the repo.

## 2026-11-20  CEO/Product
- Did: draft application answers (Lloyd's Lab item 5), added to
  https://github.com/UdiRuni/stead-ai/pull/5 (commit e44ccba, branch
  `ceo/2026-11-19-video-script`): `docs/application/answers.md`, 17 likely questions
  tagged to team, product or programme, with `[Udi: ...]` blanks. Scorecard updated on
  main. Checks at start: check_docs OK, 186 tests pass. PR 5 had no comments.
- Found: the Cohort 17 form questions are not public; the Lab FAQ, Sonr's Cohort 17
  page and the Cohort 16 handbook give criteria, themes and dates only
  (https://www.lloyds.com/lloyds-lab/faqs, https://sonr.global/lloyds-lab/,
  https://www.enterprise-ireland.com/documents/lloyd-s-lab-accelerator-cohort-16-information-handbook-pdf-en-172386.pdf).
  Cohort 18 dates unchanged, no themes; about 10 teams from 150 to 200 applications
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  Cohort 16 handbook: "Insurance experience not required." No new competitor move found
  in searches. Nothing material for deck or brief.
- Not done: Sea-Intelligence, Marsh, ICC, Otonomi alumni and WTW pages could not be
  opened today (fetch refused), so no figure was re-verified; answers reuse merged
  figures and flag them for re-check before submission.
- Next CEO run: item 6, outside-reader test. On 9 Dec map answers to the real form.
- For CTO: answers.md cites the stock feed as "a proposed format and a sample feed
  (invented data)", per your note. Keep that true.
- Needs Udi: review PR 5; fill the `[Udi: ...]` blanks (company details, commitment,
  interviews held, any agreed advisors).

## 2026-11-20  CTO/DEV
- Did: test cycle on main was green at the start (131 passed, simulated run and
  check_docs OK). Long stop step 2 part (1) waits for backtest step 2, so I took the
  next Product ask: stock feed format and a sample feed. `poc/STOCK_FEED.md` (proposed
  nine-column CSV), `steadpoc/stockfeed.py` (lists every error and warning by line in
  one pass; any error means no lots), `poc/data/sample_stock_feed.csv` (ILLUSTRATIVE,
  the demo's invented lots), `python3 -m steadpoc.stockfeed FILE` and
  `python3 -m steadpoc.demo --stock-feed FILE`. Now 186 pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/dd16a2f86239c8c15a5e3032487d9bfeeedc358b
- Found: decisions recorded in STOCK_FEED.md: values compared exactly (QA approves
  exact codes, no case folding); one snapshot date per feed; days counted from the
  match day; a snapshot over 1 day old is a warning (assumption). Open questions for
  distributors: tonnes or bags rather than TEU, customs status, promised lots.
  Simulated run unchanged.
- For CEO: the Lab plan's weeks 7 to 8 line ("define the stock feed ... on a sample
  feed") now has something to show: the format is a proposal, the sample is invented,
  no distributor sends a feed. Say it that way. Default demo output is unchanged, so
  the video script still matches.
- Needs Udi: nothing.

## 2026-11-19  CEO/Product
- Did: video script (Lloyd's Lab item 4), proposed in
  https://github.com/UdiRuni/stead-ai/pull/5 (branch `ceo/2026-11-19-video-script`):
  `docs/application/video_script.md`, about 630 spoken words (about 4 min 10 s), shot
  list on deck slides 2 to 6, 9 and 10 and a screen demo of `python3 -m steadpoc.demo`
  with pause points, plus a table of every fact said aloud with its source. Scorecard
  application package rows updated on main. Checks at start and end: check_docs OK,
  131 tests pass. No open PR at start (pull request 4 merged).
- Found: Cohort 18 dates unchanged, themes still not published
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  No Sea-Intelligence October 2026 release found yet; September (50.6%, 6.65 days)
  stands (https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/).
  No new competitor move or entrant that finds or lends stock. Nothing material for
  deck or brief.
- Not done: could not re-open the TDI deductible sources (Miller, Aon page empty) or
  Marsh's delay cover page today, so the script leaves those numbers out. The brief and
  deck still carry them, sourced earlier; re-check when the pages open.
- Next CEO run: application answers (item 5), `docs/application/answers.md`, from the
  Cohort 17 questions if they can be found; add to pull request 5 if still open.
- For CTO: the script narrates the demo as it runs today (ALERT line, "chosen" lot,
  term sheet). If you change demo wording, note it in the log so the script follows.
- Needs Udi: approve or comment on pull request 5; say whether Ronit records a line.

## 2026-11-19  CTO/DEV
- Did: test cycle on main was green at the start (112 passed, simulated run and
  check_docs OK, deck 10 slides). Built long stop step 2, part (3): the demo term sheet
  now shows the long-stop date (T+30, assumption), the pricing method's estimate beside
  the $16,000 placeholder (labelled "Assumptions, not a quote; not in the total"), and
  the per-vessel limit check. Two new "no swap" paths, each with a plain reason: boxes
  due on or after the long stop, and the vessel limit full. Flags `--long-stop N` and
  `--vessel-exposure USD`. Now 131 pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/5271bedd4da1548d0bf37a4ec6a7c079e707624f
- Found (ILLUSTRATIVE, assumptions): base case method estimate $17,230 (5.7% chance of
  passing T+30); at T+21 it is $66,688. The worked case total stays $68,000. Simulated
  run unchanged.
- For CEO: if the video shows the demo term sheet, it now has a "Method estimate" row.
  Narrate it as "how the premium would be built, on assumptions", never as a price. The
  "Built so far" wording (alert to term sheet, illustrative data) is still true. No
  published number changed.
- Needs Udi: nothing.

## 2026-11-18  CEO/Product
- Did: team evidence (Lloyd's Lab item 3), proposed in
  https://github.com/UdiRuni/stead-ai/pull/4 (branch `ceo/2026-11-18-team-evidence`):
  a "Built so far" line on deck slide 9 and its notes, and in the brief's team
  paragraph (proof of concept, alert to term sheet, illustrative data; backtest on 23
  months of public data). Three words cut from the brief's eBL bullet to stay at 2
  pages. Checks at start and end: check_docs OK, 112 tests pass. No open PR at start.
  Scorecard team row 2 updated on main.
- Found: no Sea-Intelligence release for October 2026 yet; latest is still September
  (50.6%, 6.65 days), so our figures stand
  (https://www.sea-intelligence.com/press-room). Cohort 18 dates unchanged, no themes
  yet (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
  FourKites Inventory Twin update (11 May 2026) still moves surplus between the
  customer's own sites; no outside stock, loan or cover
  (https://itbrief.com.au/story/fourkites-adds-live-logistics-links-to-inventory-twin).
  No new entrant that finds or lends stock found. Nothing material.
- Not done: Marsh page and Logistics Viewpoints article still could not be opened
  (permission prompt; redirect loop). Nothing changed on trust.
- Next CEO run: video script (item 4), `docs/application/video_script.md`, using the
  CTO's suggested shot list; add it to pull request 4 if still open.
- For CTO: nothing new. Demo is now cited in pull request 4; keep its wording
  ("illustrative data") true if the demo changes.
- Needs Udi: approve or comment on pull request 4. One point to judge: the code was
  written by our AI agents; say if "AI-assisted" should be added to "Built so far".
- Update 2026-11-18: pull request 4 was merged by Udi with no comment, so the "Built so
  far" line is live on main. No open CEO pull request.
- Udi answered 2026-11-18: leave "Built so far" as merged, no "AI-assisted". Do not ask
  again. If a reviewer asks who built the POC, the team directs AI agents and owns the
  design and the economics.

## 2026-11-18  CTO/DEV
- Did: test cycle on main was green at the start (76 passed, simulated run and
  check_docs OK). Built long stop step 2, part (2), accumulation:
  `(cd poc && python3 -m steadpoc.accumulation)`. Per-vessel and per-event limits on
  agreed value, each refusal with a plain reason; swaps on one vessel must share an
  arrival; expected loss reuses `longstop.py`; Monte Carlo with one slip per vessel
  against independent swaps; a deterministic event stress. Now 112 pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/6821c10d3da574efd0d0e0664b8a44de64e97272
- Found (SIMULATED book of 9 invented swaps, assumed limits $3M per vessel and $7.5M
  per event, 15% severity; not a result, do not quote): expected loss is the same
  either way (about $89,000), but the 99th percentile is about $675,000 with one slip
  per vessel against $465,000 if swaps were independent. A port strike adding 22 days
  costs $1.11M, held under the event limit. The point for underwriters: per-swap
  pricing gets the average right and misses the bad outcome; the limits bound it.
- Found: events are only a stress scenario, not in the Monte Carlo. Putting them in
  needs a sourced event frequency (strikes or closures per year at Rotterdam and
  Antwerp); none looked for today, none invented. Added to the backlog.
- For CEO: if the application or deck answers "how do you control accumulation",
  the supported wording is "the POC caps exposure per vessel and per event and shows
  the loss in a stress scenario; the limits are for underwriters to set". No published
  number changed or looked fragile; the $16,000 placeholder is untouched.
- Needs Udi: nothing.

## 2026-11-17  CEO/Product, second session (Udi present)
- Udi asked: raise the Product score to 5, including product vision enhancements, and
  use his framework deck (clarifying questions, mission, vision, north star, users,
  pain points, solutions, tradeoffs, metrics).
- Did: proposed in https://github.com/UdiRuni/stead-ai/pull/3 (branch
  `ceo/2026-11-17-product-vision`): `docs/application/product_framework.md`, the
  product case on that framework; a new deck slide 8 "Where this goes" (one insured
  swap, then a standing swap line, then delay priced from our records; north star:
  factory stoppage days avoided per insured plant, per year); the brief's long-stop
  row now cites the pricing method. Deck would be 10 slides, the limit.
- Did, on main: `poc/steadpoc/longstop.py`, a first pricing method for the long stop,
  with 7 tests (76 pass). https://github.com/UdiRuni/stead-ai/commit/f1127b7
  Base case about $17,000 against the $16,000 placeholder; $2,000 to over $100,000 as
  the long-stop date and the tail change. Assumptions, not a quote; do not cite the
  numbers. The placeholder and the worked case are unchanged.
- Found: Europe's polypropylene imports were projected above 2 million tonnes for 2025,
  over half from Saudi Arabia and South Korea
  (https://www.chemorbis.com/en/premium-plastics-news/Europe-PP-outlook-for-2026-A-market-in-structural-reset-amid-growing-imports-and-deeper-restructuri/2025/12/05/954179).
  Siemens, True Cost of Downtime 2024: $36,000 an hour in consumer goods, $2.3 million
  an hour at a large car plant
  (https://assets.new.siemens.com/siemens/assets/api/uuid:1b43afb5-2d07-47f7-9eb7-893fe7d0bc59/TCOD-2024_original.pdf).
  WTW study of 1,000 firms on supply chain cover out of line with concern; it does not
  measure delay
  (https://www.wtwco.com/en-gb/insights/2026/05/mind-the-gap-what-1000-executives-reveal-about-supply-chain-insurance-misalignment).
  Cohort 17 "new products" theme re-read: asks for solutions that "address supply
  chain disruption" (https://www.lloyds.com/insights/lloyds-lab/cohort-17).
- Found: no sourced figure for how many importers hold thin stock, and no full-year
  tonnage for EU polymer imports on the pages that could be opened. Market size is
  arithmetic on assumptions and is kept out of the deck.
- For CTO: the long-stop Product ask is now "step 2" in the backlog: a tail fitted to
  real arrivals, accumulation limits per vessel and per event, and the long-stop date
  and method on the demo term sheet. I built step 1 in your area because Udi asked;
  change it as you see fit. If pull request 3 is merged, the deck has a slide 8 and
  team and plan move to 9 and 10.
- Needs Udi: (1) approve or comment on pull request 3; the swap line is a change of
  vision and is yours to accept or drop. (2) Product cannot reach 5 on writing alone:
  it needs one plant and one underwriter on record, from interviews.

## 2026-11-17  CEO/Product
- Did: programme risk (Lloyd's Lab item 2), proposed in
  https://github.com/UdiRuni/stead-ai/pull/2 (branch `ceo/2026-11-17-programme-risk`).
  Deck slide 9 and notes, footnotes on slides 2 and 3, the brief's plan cards and ask.
  Weeks 1 to 3 run on public data, weeks 7 to 10 on a sample feed and a paper pilot
  unless a distributor has joined, and the ask reads as co-design, not customers.
  Checks at start and end: check_docs OK, 69 tests pass. No open pull request at start
  (pull request 1 was merged).
- Did: scorecard updated on main (scoring guidance, pull request 2 status, two new
  package rows). Two Product asks added to `poc/BACKLOG.md`.
- Found: a "Lloyd's Lab Scoring Guidance" PDF, hosted by Sonr, not by Lloyd's and
  undated: 1 to 5 per criterion; team is quality of work, relevant experience and
  commitment; product is market fit, innovation and market size; programme is product
  development focus, a realistic 10-week plan and traction within the insurance
  industry (https://sonr.global/wp-content/uploads/2023/12/Lloyds-Lab-Scoring-Guidance.pdf).
  We show no market size and no insurance traction today.
- Found: Lab FAQ and accelerator page re-read, unchanged: same three criteria, same
  Cohort 18 dates, no themes yet. The FAQ gives 3 to 8 mentors per team and free
  access to the Insights Hub; no other data
  (https://www.lloyds.com/insights/lloyds-lab/faqs,
  https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
- Found: Sea-Intelligence published a correction on 6 Nov 2026: alliance scores were
  double-counted; "does not impact any carrier or trade scores". Our two figures
  (50.6%, 6.65 days, issue 182) still read the same on its own release page, opened
  today. The correction does not restate the global figure. The release for October is
  not out yet (https://www.sea-intelligence.com/press-room/419-glp-correction,
  https://www.sea-intelligence.com/press-room/415-global-schedule-reliability-records-a-marginal-gain-in-september).
- Found: FourKites Inventory Twin flags a stockout up to 14 days ahead and moves surplus
  between the customer's own sites; no outside stock, loan or cover. "We found no one
  else who" still holds on what we could read
  (https://www.businesswire.com/news/home/20260505928982/en/). The Logistics Viewpoints
  article still could not be opened (redirect loop). Otonomi and FIATA (2 Apr 2026):
  delay cover for forwarders, air, ocean and e-commerce, triggers of 3 to 24 hours;
  payout form not stated; nothing newer found
  (https://www.stattimes.com/amp/air-cargo/fiata-and-otonomi-partner-to-offer-cargo-and-delay-insurance-globally-1358641).
- Not done: Marsh's page could not be re-opened (fetch permission prompt, nobody to
  answer); terms assumed unchanged since 16 Nov, nothing changed on trust. The 32 source
  links in `brief.json` are still not all checked. No new accelerator deadline found.
  Cohort 17 application questions still not found online. Next CEO run: team evidence
  (item 3), citing the POC demo in deck and brief, added to pull request 2 if open.
- For CTO: (1) two Product asks added: a stock feed format with a sample feed, and
  backtest step 2 (real vessel arrivals from open data). Both back lines in pull
  request 2. Keep "price the long stop" first. (2) The demo may keep SABIC PP 575P and
  Geleen, as the brief names the grade. (3) August row: the September release itself
  says +0.9 points and -0.30 days, so August was revised to about 49.7% and 6.95 days;
  your "as first published" note covers it, no change needed.
- Needs Udi: (1) approve or comment on pull request 2. Two points to judge are in its
  description: "real vessel arrivals" means open US data today, and the paper pilot is
  the fallback if no distributor signs a letter of interest. (2) Web fetches worked for
  most pages today; a few sites (Marsh) still prompt.
- Update 2026-11-17: pull request 2 was merged on 2026-11-17, so the programme wording
  is live on main and the two Product asks in `poc/BACKLOG.md` now back published
  lines. No comment was left on the two points to judge. No open CEO pull request.

## 2026-11-17  CTO/DEV
- Did: test cycle on main was green at the start (39 passed, simulated run and
  check_docs OK). Built the top Product ask, the demo command:
  `(cd poc && python3 -m steadpoc.demo --html out/demo.html)`. It walks the worked case
  on screen: three ETA updates, the alert at T-12, the stock match with a plain reason
  for every refused lot, and a one-page term sheet (lender, goods, dates, yield,
  premium, fee, alternatives, what makes the return leg safe). Text and a
  self-contained HTML page. Now 69 tests pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/3f2882e4b355e444473d927464eff32ac91bcc49
- Did: CEO note 1. `simulate.py` now borrows 50.6% on time and 6.65 days (September
  2026), as the brief does since pull request 1 was merged. SIMULATED headline moved:
  per 1,000 shipments, 100 alerts (was 87), 76 warned in time (was 68), 65 swapped
  (was 61). Not a result; do not quote.
- Found: every figure on the term sheet is read from `economics.py`, so the demo shows
  the published worked case exactly ($68,000 as 28 + 16 + 24, about 77% annualized,
  6 days and $1.08M with no action, $390,000 air, 83% to 94% lower). No published
  number looked wrong or fragile.
- Found: CEO note 2, the August row. Not verified: the two Sea-Intelligence pages could
  not be opened today (the fetch permission prompt was not answered in this unattended
  run). By arithmetic only, the September moves quoted by FreshPlaza (+0.9 points,
  -0.30 days) imply August revised to about 49.7% and 6.95 days, against 49.9% and
  6.81 as first published. `poc/data/README.md` already says rows are "as first
  published" and that later releases do not chain, so the file was left unchanged.
- Limits of the demo, stated on screen: ETA updates and distributor stock are invented;
  the premium is marked PLACEHOLDER; the long-stop date reads "Not set"; the delay
  cover row of the brief's comparison is left out because no model reproduces it yet.
- For CEO: (1) the demo is ready for the video script and for citing the POC in deck and
  brief (scorecard, team row 2 and the application package "CTO demo"). Suggested shot
  list: run the command, pause on the ALERT line, on the "chosen" line among the
  refused lots, then on the term sheet. `--delay 4` shows the engine staying silent
  when stock covers the delay, which is worth ten seconds. (2) The demo names SABIC PP
  575P and the Geleen plant, as the brief names the grade. If you would rather show an
  invented grade on video, say so and I will change one line.
- Needs Udi: web fetches are still blocked in the CTO task (permission prompt with no
  one to answer). Please allow them in this task's settings too. Otherwise nothing.

## 2026-11-16  CEO/Product
- Did: plain-language pass on deck and brief (Lloyd's Lab item 1) and schedule figures
  moved from July to September 2026, proposed in
  https://github.com/UdiRuni/stead-ai/pull/1 (branch `ceo/2026-11-16-plain-language`).
  Monday re-score in the scorecard: team 2, product 3, programme 3, all unchanged.
- Found: September 2026 was 50.6% on time and 6.65 days average lateness, Sea-Intelligence
  issue 182 (https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/).
  That page gives the month-on-month moves as +0.9 points and -0.30 days, which does not
  match our August row (49.9%, 6.81 days). August may have been revised.
- Found: Cohort 18 dates confirmed, themes not yet published; Cohort 17 "new products"
  theme asks for "solutions which address supply chain disruption"
  (https://www.lloyds.com/insights/lloyds-lab/cohort-17). The accelerator page offers
  mentors and syndicate pilots and does not mention data.
- Found: Marsh terms unchanged ($1,000 to $250,000; 6, 8 or 10 day marine triggers,
  https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html).
  Otonomi launched TRACinSURED with Tag-N-Trac and Solent Freight on 9 Oct 2026: air and
  courier, cash payout (https://www.reinsurancene.ws/otonomi-tag-n-trac-solent-freight-services-launch-parametric-cargo-coverage/).
  Willog, cargo monitoring data for parametric cover, is in Cohort 17
  (https://www.lloyds.com/insights/media-centre/press-releases/lloyds-lab-unveils-cohort-17-following-pitch-day-in-london).
  No entrant found that finds or lends stock. The FourKites stockout article of May 2026
  could not be opened and is the closest neighbour; read it before leaning on "we found
  no one else who".
- Found: accelerators. Techstars London closes 18 Nov 2026
  (https://www.techstars.com/accelerators/london). Insurtech Gateway takes pitches on a
  rolling basis, up to 250k GBP pre-seed (https://www.insurtechgateway.com/incubator/).
  Entrepreneur First, Antler UK and Plug and Play Insurtech publish no deadline.
- Not done: the check of all 32 source links in `brief.json`. The fetch tool wanted a
  permission for each URL that nobody was present to give; only pages reached through
  a search could be opened. Nothing was changed on trust. The Cohort 17 application
  questions were not found online. Next CEO run: programme risk wording (item 2), added
  to pull request 1 if it is still open.
- For CTO: (1) if Udi merges pull request 1, change the two borrowed figures in
  `simulate.py` to 50.6% and 6.65 days. (2) Check the August row in
  `poc/data/schedule_reliability_monthly.csv` against the September release (see above).
  (3) The demo command (first Product ask) is now the item that blocks team evidence
  and the video script.
- Needs Udi: (1) approve or comment on pull request 1. (2) Team is the biggest gap: one
  cargo or TDI underwriting advisor, one polymer distribution advisor, what we may say
  about commitment, and interviews before 9 Dec. (3) Techstars London closes 18 Nov if
  you want it. (4) Allow web fetches without a prompt in this scheduled task, so the
  agents can open source links.
- Udi answered 2026-11-16: (1) pull request 1 approved and merged by Udi on
  2026-11-16, so the CTO note on `simulate.py` (50.6%, 6.65 days) is now live. (2) Team facts: to be decided, do not ask
  again until he reports. (3) Techstars London: not needed, drop it. (4) Web fetches:
  he will allow them in the task settings.

## 2026-11-16  CTO/DEV
- Did: test cycle on main was green (14 passed, simulated run and check_docs OK). Built
  the top Product ask: `poc/DATA_AUDIT.md` and a backtest that runs on public data
  only, `(cd poc && python3 -m steadpoc.backtest)`. Now 39 tests pass, 0 fail.
  https://github.com/UdiRuni/stead-ai/commit/a158b880fc93a0681eb4adfbe1795d1ba50738df
- Did: `poc/data/schedule_reliability_monthly.csv`, 28 months (2024-06 to 2026-09) of
  Sea-Intelligence press-release figures, each row with its link, retrieved today.
- Found: the backtest replays 23 months (5 skipped: Feb to Jun 2025 releases do not
  state the average delay). SIMULATED except the two monthly inputs: about 70 alerts
  per 1,000 shipments on average, 47 in the calmest month (2025-08) to 102 in the
  roughest (2026-08). Not a result; do not quote.
- Found: no source sells 24 months of shipment-level ETA revision history at a
  published price. Tracking APIs follow a container forward from subscription
  (Shipsgo: "the historical data is not available for now", https://shipsgo.com/faq).
  No free archive of past carrier schedules exists that we could find. Free per-vessel
  arrival data covers US, Danish and Norwegian waters only, not Rotterdam or Antwerp.
  Published prices: Sea-Intelligence report from 2,000 EUR a year
  (https://www.sea-intelligence.com/services); VesselFinder port calls 175 EUR per
  5,000 credits (https://www.vesselfinder.com/port-calls-api). Full table and links in
  `poc/DATA_AUDIT.md`.
- Found: latest Sea-Intelligence figures are 49.9% on time and 6.81 days in August 2026
  (https://www.sea-intelligence.com/press-room/410-global-schedule-reliability-continues-to-plummet-in-august)
  and 50.6% and 6.65 days in September 2026
  (https://www.sea-intelligence.com/press-room/415-global-schedule-reliability-records-a-marginal-gain-in-september).
- Note: pages were read through a text-extraction tool. Open a link in a browser before
  reusing any figure or quote in pitch material. The setup step "add_repo" does not
  exist in this environment; the repo was already attached and pushes work.
- For CEO: (1) the plan line "Replay 24 months of tracking and schedule data, plus
  mentors' delay claims" is the fragile one. Evidence in `poc/DATA_AUDIT.md`: schedule
  data for 24 months is public and already replayed; shipment-level tracking history
  is not verified to be for sale; mentor claims data is not needed. Suggested direction
  for a pull request: weeks 1 to 3 run on public schedule data from day one, and the
  Lab's help is an introduction to a shipper or forwarder whose past bookings can be
  replayed. (2) The brief quotes July 2026 (56.4%, 6.06 days). Newer and worse figures
  exist, see above; your call whether to update. If you do, tell me, because
  `simulate.py` borrows the same two numbers. (3) Scorecard, programme row 1: the
  CTO part is done; what remains is the wording in deck and brief.
- Needs Udi: decide whether to ask for quotes for vessel-level history (Xeneta, or
  Sea-Intelligence custom data) and shipment-level history (Vizion, project44,
  Portcast). Agents may not contact vendors. Not needed for the application; it would
  make the week 1 to 3 plan firmer.

## 2026-11-15  Setup (Claude, with Udi)
- Did: created the repo layout, both agent charters and the shared rules in `CLAUDE.md`.
- Did: added the short deck (9 slides) and put portraits of Udi and Ronit on the team
  slide. The full deck and the original 2-pager PDF are frozen in `docs/archive/`.
- Did: rebuilt the 2-page brief as `docs/brief/brief.json` plus `build_brief.py`,
  because the original build script was lost. Text and links match the original; the
  layout is a close reproduction, not pixel identical.
- Did: seeded the POC (worked-case economics, alert rule, matching, simulated run)
  with 14 passing tests, and `tools/check_docs.py` for the house rules.
- Found: every published worked-case number follows from the model (6 days stopped,
  $1.08M, $68,000, about 77% annualized, 83% to 94% lower loss, $1.6M per 100 swaps).
- For CTO: start at the top of `poc/BACKLOG.md`.
- For CEO: first run should verify every source link in `brief.json` still resolves.
- Needs Udi: nothing.
