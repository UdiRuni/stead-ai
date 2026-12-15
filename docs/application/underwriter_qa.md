# Underwriter questions: prep for Pitch Day and weeks 4 to 6

Draft by the CEO agent, 2026-12-09, for Udi's approval. Built from outside feedback Udi
shared on 2026-12-09 and checked against our house rules. These are the six questions a
marine cargo underwriter, a TDI underwriter, a claims lead and coverage counsel are most
likely to ask. Every answer is a **proposed design for the Lab to test**, not something
built or agreed. Nothing here is a commitment by any insurer, distributor or plant.
No Lloyd's capacity is committed today.

What we changed from the feedback, and why, is at the end.

## 1. "The plant consumes $1.2M of borrowed stock and goes bankrupt on day 5. How is the distributor protected without turning a cargo wrapper into a credit guarantee?"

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
  counsel to confirm in weeks 4 to 6.
- **Documentary control at bind (T-8), proposed.** Before the hub releases stock, the
  plant hands control of the late boxes to the lender: endorsed original bills of lading
  held in escrow, or, with a to-order eBL, control transferred, which Dutch law has
  recognised since July 2026 (https://www.iccwbo.nl/news/the-green-light-for-ebls).
- **The proposed pre-loan check** (already in deck and brief): title clear, pledged to
  no one else, one lot per swap.
- **Question for distributor interviews, not a claim:** how much open-account credit do
  you already give plants like this, and would an 11-day loan secured on inbound boxes
  sit inside it? Their answer is evidence; our guess is not.

## 2. "What exactly triggers the long stop? If we pay on day 31 and the ship docks on day 35, who owns the cargo? What stops the plant stalling paperwork to trigger a payout?"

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

## 3. "At T-12 the box is already late. Aren't you insuring a burning house? Where does $16,000 come from, and why won't you be selected against on the worst vessels?"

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
  the long-stop date and tail change (`poc/steadpoc/longstop.py`; method, not a quote). Weeks 1 to 3 extend the
  backtest on public data. Syndicate claims data would sharpen it but is a bonus, not a
  need.

## 4. "What if the plant's cargo insurer refuses a mid-voyage loss payee endorsement, or voids the policy for a breach? And what if General Average holds the ship for months?"

- **Agree it before any delay, proposed.** Do not ask an unrelated cargo insurer for an
  endorsement at T-8. The standing swap line (deck slide 8, a direction, not built)
  puts a pre-agreed loss payee clause into the plant's cargo policy at renewal, ideally
  with the same syndicate writing the long stop.
- **A narrow non-vitiation clause, proposed:** the lender is protected if the cargo
  policy fails to pay because of the plant's own act or omission (unpaid premium,
  non-disclosure). For counsel and underwriters to word in weeks 4 to 6.
- **General Average, proposed:** the plant's cargo insurer still issues the average
  guarantee, as today. If release runs past the long-stop date, the long stop pays the
  lender on time, and the insurer steps into the lender's rights to collect the boxes
  once released.

## 5. "Plants often hold 30 days of stock and no distributor is signed. Why would a large distributor bother with T1 flows and grade matching for $28,000?"

- **Our honest answer is that we do not know yet.** Demand is unproven; it is the first
  thing interviews must test.
- **Hypotheses to test with distributors, not claims:** the swap earns a fee on stock
  already sitting bonded at the port, the hub is repaid tonne for tonne in the same
  producer, plant and grade code, and it meets plants it does not serve today.
- **The purchase route needs no loan.** If a distributor will not lend a grade, the plant
  can still buy it outright through us, which needs none of the loan's legal points.
- **What would close this gap:** distributors telling us, in interviews, whether they
  hold unallocated bonded stock of standard grades, and plants telling us how many days
  of stock they hold per grade. Interviews run from now to Pitch Day; we set no target
  number.

## 6. "Producers swap product all the time. What is new here?"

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

## 7. "If a plant's AI agent can call a swap, who is binding our long stop, and what stops it binding in a war?"

Added 2026-12-14 (Udi in chat). Direction, not built, except a first simulated cut in
the proof of concept (`poc/steadpoc/mandate.py`, 15 Dec 2026, mock data, invented limits).

- **People set the limits; an agent only acts inside them.** The swap line is agreed
  once: grades, distributors, price formulas, long-stop terms, per-swap and per-event
  limits. Payments already work this way: Google's open Agent Payments Protocol has a
  person sign a mandate with "price limits, timing, and other conditions" before an
  agent can buy (https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol).
- **Binding stays under a binder and a coverholder's rules**, the way a digital follow
  facility binds "against pre-agreed" parameters set by the lead
  (https://www.insurancebusinessmag.com/uk/news/breaking-news/digital-follow-gets-done-deal-by-deal-as-lloyds-central-programme-falls-short-586424.aspx).
  You set the appetite by delay cause; outside it, the rules decline.
- **In a war the long stop is declined on the disrupted route.** A person switches the
  route to war-year mode; open alerts then offer only the purchase route or a paid
  hold, which carry no return leg. Our first pricing method already declines a major
  disruption (method on public data, not a quote). In the simulated cut, only a person
  can throw that switch; a program that tries is refused, and loans already bound stay
  bound and go to a person for review.
- **Every agent action is logged against the mandate that allowed it,** so a claims
  team can see why a swap bound.
- **What would test it:** whether a lead would delegate a long stop with these limits,
  and what per-event cap it would set. That is wording and method work for the Lab.

## What we changed from the feedback, and why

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
