# Underwriter questions: prep for Pitch Day and weeks 3 to 5

Rewritten by the CEO agent on 2026-12-23 for the bridge purchase and the yearly cover, the
lead product since Udi's decision that day. First written on 2026-12-09 from outside
feedback Udi shared; the questions about the stock loan are kept at the end, as phase 2.
Every answer is a **proposed design for the Lab to test**, not something built or agreed.
Nothing here is a commitment by any insurer, distributor or plant. No Lloyd's capacity is
committed today. Numbers are simulated: `(cd poc && python3 -m steadpoc.annualcover)`.

## 1. "Why does the cover not pay for every bridge?"

- **Because it would be trading dollars.** On 23 months of public schedule data, a plant with
  5 days of stock and 33 shipments a year needs about five bridges in an average year. At
  $24,000 each that is about $120,000 of claims. The premium would have to be higher still,
  so the plant would do better paying for the bridges itself.
- **So the plant keeps a normal year** (bridges 1 to 5) and the cover pays in a bad one
  (bridges 6 to 10, up to $120,000 a plant a year). In market terms: $120,000 in excess of
  $120,000, in the yearly aggregate.
- **It pays something in about four years in ten** on our model. If you want a rarer event,
  raise the plant's share: with six bridges kept, it pays in about 23 years in 100, expected
  claims fall to about $11,000 and the premium to about $21,000
  (`python3 -m steadpoc.annualcover --plant-pays 6`).
- **Counting bridges is the simple version.** Counting dollars may be better: the plant keeps
  the first $120,000 of confirmed bridge costs, the cover pays the next $120,000. Then a small
  bridge uses up only its own cost, and a plant cannot burn its share on five cheap ones.
- **After the fifth bridge the plant has less reason to hold back.** The port record and the
  sizing rule still limit what counts. A share of each covered bridge could also stay with
  the plant. For underwriters to set.

## 2. "What exactly triggers a payment, and who decides?"

- **The port's arrival record decides, and the insurer reads it.** Not a forecast, and not us:
  we size the gap, call the release and log every step. A bridge counts only if the late
  boxes' recorded arrival is later than their date by more than the stock days agreed in
  writing at the start of the year.
- **The record also sets the size.** The cover pays only for the containers that the recorded
  delay needed. If we released 8 and the delay needed 4, the plant pays for the other 4 and
  keeps them (`python3 -m steadpoc.bridge --port-delay 8 --bridges-so-far 5`).
- **The plant cannot move the line afterwards.** If it lets its stock run down, the test is
  still measured against the agreed days.
- **We release late to cut false alarms, and those that remain stay with the plant.** The
  reserved lot and the late boxes make the same trip from the port. So a plant with 5 days of
  stock can wait until 5 days after the due date, and by then a delay longer than its stock is a
  fact. We plan to keep 2 days in hand (assumption). With no tracking at all, about 3 in 10 of the
  boxes still missing on day 3 would land by day 5 in our model. Tracking should cut that. By how
  much is not measured; weeks 1 and 2 start the log.
- **We gain nothing from calling a bridge.** Our fee is a flat $20,000 a year (assumption).
- **The boxes, not the ship.** When boxes are moved to a later ship, the first ship can arrive
  on time without them. The record that counts is the boxes' own arrival at the terminal.
- **To confirm in the Lab:** which terminal or port system record can serve as evidence in
  Rotterdam and Antwerp.

## 3. "Where does $38,000 come from?"

- **Expected claims are about $20,000 a plant a year** (0.8 bridges paid at $24,000).
- **Break-even is about $31,000** at the Lloyd's market's 2025 expense ratio of 35.6%, and
  about **$38,000** gives the market's 2025 combined ratio of 87.6%
  (https://www.lloyds.com/insights/media-centre/press-releases/lloyds-announces-full-year-results-2025).
  That is about 0.19% of the $20M of goods shipped. A method, not a quote.
- **The data window:** 23 of the 28 months from June 2024 to September 2026. February to June
  2025 are missing, because we found no published average delay for them. October 2026 is not in
  it yet. Adding it would lift expected
  claims to about $21,000 and the premium to about $41,000.
- **We cost every bridge at the full $24,000, and that leans high for you.** Sized to its own
  gap, the average bridge in the same model costs about $16,700 from the reserve alone, so
  claims would be about 30% lower. The plant's own bill still holds: with a second purchase for
  the longer delays its average bridge costs about $23,500.
- **For scale:** all cargo premium in 2025 was $24.2B (IUMI,
  https://www.ajot.com/news/marine-cargo-insurance-market-continues-to-soften-reports-iumi) on
  $26.3T of goods exports (UNCTAD and WTO,
  https://unctad.org/news/unctad-wto-trade-data-highlights-shifting-global-trends-ahead-key-ministerial-talks),
  about 0.09%. So this add-on costs about twice the average cargo premium. Say it before
  they do: it buys down a loss the cargo policy excludes, for plants on thin stock.
- **What the model misses, both ways.** It uses vessel averages, so it does not see boxes
  moved to a later ship or missed connections (claims too low). It includes delay from war,
  strikes and port-wide events that we would exclude or limit (claims too high).

## 4. "Late against which schedule, and on which lane?"

The weakest point of the whole price. Raise it before they do.

- **Against the arrival date confirmed when the boxes are loaded** (proposed). Not the
  carrier's first published schedule, and not a later estimate that keeps moving.
- **So delay before loading does not count.** Boxes left behind at the origin port get a new date.
  The plant knows about that delay weeks ahead and has to plan for it another way.
- **Our model does not use that measure yet.** It uses global averages against published
  schedules, because that is what is public.
- **The lane changes everything.** On Far East to Europe, Xeneta found 4% of ships on time in
  September 2026 and an average delay of 9.9 days across all vessels
  (https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-september-2026), counted
  against the original schedule. On those figures our worked plant would need about 19 bridges
  a year, the cover would be used up every year, and no sensible premium exists
  (`python3 -m steadpoc.annualcover --on-time 4 --avg-late 9.9`).
- **So we would not cover that plant on that lane.** It would need about 19 days of real stock
  first, not 5. The agreed stock days are the stock the plant really holds, never a number
  written up to make the cover fit.
- **Terms are set lane by lane** (proposed). That narrows the market: plants on thin stock and the
  worst lanes, who feel the problem most, are the ones we cannot cover. Say so.
- **Weeks 1 and 2 measure it:** real vessel arrivals, lane by lane, against the date known at
  loading.

## 5. "What bad year is left after your exclusions?"

- **Weather, queues, missed connections and boxes moved to a later ship.** Xeneta tied the poor
  September 2026 figures on this trade to typhoons and port queues, and did not name war or
  strikes as a cause (same page as above).
- **What we cannot say yet:** how much of a bad year each cause makes. The public averages do
  not split causes. The backtest must tag them.
- **How far "port-wide" reaches is for underwriters to set.** Our starting point: a closure of
  the destination port is limited, while weather and queues along the way stay covered, inside
  the yearly limit.

## 6. "All your plants will have their bad year together."

- **Yes, and we price it that way.** Plants share the same months in the model. For ten
  plants, claims pass about $360,000 one year in ten and about $504,000 one year in a
  hundred, against about $0.4M of premium.
- **The yearly limit is the real protection:** ten plants can never cost more than $1.2M.
- **A year as rough as August and September 2026 throughout** would cost about $55,000 a
  plant, more than the premium. So the plant's share would be reset at each renewal from the
  latest public reliability figures (proposed).
- **Two ports are an accumulation.** In October 2025 separate strikes hit Rotterdam and
  Antwerp at the same time (S&P Global, 10 Oct 2025,
  https://www.spglobal.com/energy/en/news-research/latest-news/shipping/101025-antwerp-rotterdam-ship-queues-grow-amid-prolonged-strikes).
  War, strikes and port-wide events are excluded or limited, and a second port region would
  spread the rest.

## 7. "Why would a plant not simply hold more stock, or keep its own lot at the port?"

- **If it has the room and the cash, it should.** Ten more days would cost our worked plant
  about $44,000 a year in capital at 8%, before storage, and on our model it would cut stops
  from about five a year to under one. Its own 8 containers in a port warehouse would cost about
  $19,000 a year in capital, plus storage. Both are far below our $197,000. We put the first in
  the deck and the brief ourselves.
- **We start with plants that cannot:** no space, no spare cash for the whole year, or too many
  grades to stock each one deeply. A bridge needs room and cash for some weeks at a time, not
  all year. How many such plants there are is what the interviews in the Lab must find out.
- **What would change the sum:** a lower margin than our assumed 6%, or one reserve that serves
  several plants. Both are questions for distributors.
- **A mix is likely best:** a few more days of stock and a bridge for the long tail.

## 8. "Your model has this plant stopped about 30 days a year today. Name one."

- **We cannot, and we do not claim it exists.** Five stops of about six days is what the model
  gives if nobody acts. No plant sits through that. It pays for air freight, rush buys or more
  stock instead.
- **Five days of stock is our stress case.** The same plant on more stock, keeping a normal
  year's bridges each time (simulated):

  | Stock days | Bridges a year | The plant keeps | Premium | The plant's normal year | Market ceiling |
  |---|---|---|---|---|---|
  | 5 | 5.0 | 5 | $38,000 | $197,000 | about $9M |
  | 10 | 2.0 | 2 | $25,000 | $112,000 | about $6M |
  | 15 | 0.8 | 1 | $12,000 | $75,000 | about $3M |
- **The number that matters is what plants spend today to avoid stops.** We do not have it. It
  is the first question for the interviews.

## 9. "What if the reserved stock is not there when the plant calls?"

- **Then the line stops and this cover does not pay for the stop.** It pays the extra cost of
  a bridge, nothing else. We say so.
- **The reserve contract carries that risk, proposed:** the distributor confirms the lot each
  week, replaces it after a release, and pays an agreed sum if it cannot deliver.
- **It can also run out.** Eight containers last six days: enough for about two bridges in
  three on our model. That is what the early warning is for: it gives time to line up a second
  purchase, and the demo says how many containers and by when
  (`python3 -m steadpoc.bridge --estimate 14`). One late shipment is one bridge, however many
  purchases it takes, so the $24,000 cap holds.
- **One reserve covers one delay at a time.** A second delay before the refill is a gap, and
  the distributor's own refill also comes by sea. How long it takes is not known.
- **One reserve holds one grade.** The worked plant uses 20 containers of its main grade every
  15 days, so about 24 of its 33 lots a year are that grade. If the other nine are one second
  grade, it needs a reserve of about 3 containers, about $7,000 a year more, which our $197,000
  leaves out.
- **Not measured:** how much exact-grade stock distributors hold at either port. No
  distributor has joined.

## 10. "What does the plant pay for the resin?"

- **An agreed market index on the day of release** (proposed). The margin and the fees are fixed
  for the year; the resin price is not. The plant carries any price move until its own orders
  shrink; the underwriter never does.
- **The resin is not an extra cost,** because the plant uses it and orders 8 containers less
  later. It does need the cash and the room until then. We assumed three weeks of extra storage.
  If the next orders have already sailed, it is longer, and the $9,500 is too low.
- **Which index, and whether distributors accept it,** is a question for the interviews.

## 11. "Is this not a call-off order with insurance bolted on?"

- **The reserve is close to one, and we say so.** Distributors already take call-off orders
  (for example Resinex, https://resinex.com/en-GB/our-services).
- **What we found no one else doing** is tying it to a delay alert, sizing it to the gap,
  releasing it only after the due date, and adding a proposed cover for the bad year. Searched
  on 2026-12-23.
- **Delay cover is a complement.** Marsh's parametric cover, developed by Otonomi, pays 50% of
  the limit at a 6, 8 or 10 day trigger and 5% for each further day
  (https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html).
  That cash could pay for a bridge; it does not find or reserve the stock.

## 12. "Where does trade disruption cover fit?"

- **It does not, and we no longer claim savings on it.** Trade disruption insurance is
  "a specialized named-peril form of insurance" (Aon,
  https://www.aon.com/insights/articles/2022/mitigate-supply-chain-risk-with-trade-disruption-insurance),
  and a leading policy "typically kicks in after around 30 days", not for "the ordinary bumps
  in the road" (Insurance Journal, 29 Sep 2022,
  https://www.insurancejournal.com/news/international/2022/09/29/687305.htm). Our bridges are
  for the ordinary bumps.
- **Sue and labour cannot fund a bridge either:** it reaches only loss the policy covers
  (Marine Insurance Act 1906, section 78(3),
  https://www.irishstatutebook.ie/1906/en/act/pub/0041/sec0078.html), and the cargo clauses
  exclude delay (Clause 4.5).

## 13. "Your plants are in the EU. Who writes it?"

- **Lloyd's Europe, through EEA-authorised intermediaries.** Lloyd's own guidance: "all
  non-life EEA insurance risks are written by Lloyd's Europe and not Lloyd's syndicates", and
  "all the intermediaries in the distribution chain must be authorised in an EEA country"
  (29 Jan 2020, https://www.lloyds.com/insights/news/brexit-what-happens-next). That page is
  from 2020: confirm the current rules with a broker before Pitch Day.

## 14. "If a plant's AI agent can ask for a release, who is in control?"

Direction, not built, except a first simulated cut in the proof of concept
(`poc/steadpoc/mandate.py`, mock data, invented limits, written for the loan).

- **People set the limits once a year:** grades, the reserve, stock days and the yearly
  budget. An agent only acts inside them, and every action is logged.
- **An agent cannot trigger a payment.** Only the port's arrival record can.
- **War:** the proposed cover excludes it. The reserve still works, because the stock is already
  at the port, though the distributor may take longer to refill it.

## 15. "Why have you not spoken to a single plant yet?"

- `[Udi: your own answer. The plan is to hold the interviews from week 1 of the Lab, through
  mentors. A reviewer will still ask why none came first. Two or three calls before Pitch Day on
  10 March would turn this question into a strength.]`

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
| Mid-market converters "on 5 to 10 days of stock", "locked out of TDI" | "Mid-sized European plants on thin stock, whose delays fall inside the TDI deductible" | 5 to 10 days is an invented range; "locked out" overstates a deductible |
| "15 to 20 structured interviews" before Pitch Day | No number (Udi, 2026-12-09) | A number is a commitment reviewers can check |
| "Before a delay becomes a claim" | "Before a late ship stops the line" | In the worked case there is no claim: an 11-day delay sits inside the TDI deductible |
| Calibrate on FourKites, project44 and Kpler curves and syndicate loss records | Public-data backtest first; syndicate data a bonus | The plan must not hinge on data the Lab may not supply (Lab FAQ, Programme criterion) |
| Distributors "already underwrite these plants for 30 to 60 day open-account credit"; "zero-CAC introduction"; SABIC PP 575P "high-turn" | Turned into interview questions | Unsourced |
| Settle timing off NxtPort in Antwerp | Not named | Could not confirm the platform's current status |
| "Registered Dutch-law pledge (pandrecht)" | Kept, with source and "for counsel" | Sourced; whether it works for boxes at sea is a legal question |
