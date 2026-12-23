# Draft application answers, Lloyd's Lab Cohort 18

Draft by the CEO agent, first written 2026-11-20, for Udi's approval. Nothing here is
submitted by an agent. Udi submits, after his own review.

**Rewritten 2026-12-23** after Udi's decisions that day: the bridge purchase is the lead
product; the plant pays for a normal year and the proposed cover pays in a bad one; no
interviews have been held, and they are planned during the Lab; no research citation is
claimed. Every figure comes from `poc/steadpoc/economics.py` and `annualcover.py`.

## Read this first

- **The six questions marked "Cohort 18 form" are real.** Udi pasted them from the form on
  2026-12-10. The other questions below are our guess, built from the three criteria and the
  sub-points in the scoring guidance hosted by Sonr (undated, not on lloyds.com; see the
  scorecard). They are there to prepare for Pitch Day and for any extra form field.
- **Word limits are the form's own:** 100 words for the company description, 250 for the
  others. The count is under each answer.
- **Check every figure again on the day you submit.** Sources were opened on 2026-12-23.
- **Gaps are left blank on purpose.** Where only Udi knows the answer (company details,
  funding, advisors), the answer says `[Udi: ...]`. We do not fill these in.

## Facts about the Lab worth keeping in mind (opened 2026-11-20)

- The Lab selects "approximately 10 teams from 150-200 global applications", and runs
  two cohorts a year
  (https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator).
- Cohort 18 dates (Cohort 18 page and Sonr's application page, opened 2026-12-09): open
  9 Dec 2026, close 17 Jan 2027 at 11:59pm GMT, Pitch Day selection notice 8 Feb (the
  accelerator page still says shortlist 5 Feb), Pitch Day 10 Mar, programme starts
  19 Apr, Demo Day 23 Jun 2027. Application support webinar 6 Jan 2027, 3 to 4 pm
  (https://www.lloyds.com/insights/lloyds-lab/cohort-18, https://sonr.global/lloyds-lab/).
- Cohort 18 has three themes. Ours is Theme 1, "Resilience in an Interconnected World":
  a shift from reactive claims payment to forward-looking risk intelligence and
  proactive mitigation, with "Predict-and-Prevent Capabilities" and "Supply Chain &
  Systemic Mapping" among its areas, and carriers and brokers differentiating beyond
  price, especially for underserved SMEs. Five cross-theme principles apply to every
  applicant (mapped below).
- The Cohort 16 handbook says "Insurance experience not required. We care about
  problem-solving, not pedigree." That is an earlier cohort's document, so we do not
  quote it in the answers, but it suggests our Team gap is about evidence of the work,
  not about CVs.
- No equity is taken (FAQ, above).

---

## Company basics

**Q (Cohort 18 form). Description of company (if you have an existing product, please describe it). 100 words.** (Product)

stead.ai keeps factories running when shipping runs late. Each year a plant reserves a
small lot of its exact grade with a distributor at the destination port. When late boxes
would stop the line, we spot the delay early, size the gap, and that lot is released before
stock runs out. We call it a bridge. The plant pays for a normal year. A proposed yearly
cover, which we want to word and price with Lloyd's underwriters, pays the extra cost in a bad
one. Our proof of concept runs one bridge end to end on mock data.

(98 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q (Cohort 18 form). Please describe your product clearly and concisely 250 words.** (Product)

stead.ai turns a late shipment from a stopped line into a small purchase at the port.

Reserve. Each year the plant fixes the exact producer, site, grade and packaging its quality
team has approved, and pays a distributor a yearly fee to keep that stock on call at
Rotterdam or Antwerp.

Detect and size. We combine container tracking with the plant's own stock and usage, so we
alert on the delays that matter: the ones that will stop a line. Then we size only the gap.
In our worked case (assumptions, not data), 20 containers run 11 days late, the plant holds 5
days of stock, and 8 containers fill the gap.

Release. The plant still has its own stock, so we wait as long as is safe. If the boxes are
still missing, the distributor releases the bridge before the line stops. The late boxes go
straight to the line when they land, and the next order is smaller. Nothing is rerouted at
sea.

Cover. The plant pays for the first five bridges of the year, about a normal year. A proposed
yearly cover pays the extra cost of the next five, up to $120,000, and only when the port's
record confirms the delay. That is the cover we want to build with Lloyd's underwriters.

Built today: a proof of concept that runs one bridge end to end on mock data, and a first
model of the yearly cover on 23 months of public schedule data.

(247 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q (Cohort 18 form). What is its unique selling point? 250 words.** (Product: innovation)

We keep the line running. Others warn, or pay after the stop; we reserve the right stock
before the boxes are late. We found no one else who ties reserved port stock to a delay alert
and a proposed cover for the bad year. Four things set us apart:

1. Stock before the stop, not cash after. A standard cargo policy excludes delay (Clause
4.5). A leading trade disruption policy typically starts after around 30 days. Parametric
cover, such as Marsh's, built by Lab alumnus Otonomi, triggers at 6 to 10 days. In our worked
case (assumptions, not data), a stop costing $180,000 to $1.08M becomes a $24,000 bridge,
$39,000 with yearly costs.

2. No new approval. Only the exact producer, site, grade and packaging the plant approved goes
into the reserve, so it goes straight onto the line.

3. Facts before money. We release only after the boxes miss their date, as late as is safe,
and the cover pays only on the port's record. We charge a flat yearly fee, so we gain nothing
from calling a bridge.

4. A cover built to last. The plant pays for a normal year; the proposed cover pays in a bad
one, with a hard limit per plant. Underwriters never own the stock or carry its price.

For Lloyd's, this is predict and prevent under Theme 1: a new yearly line on the plant's
existing cargo policy. It works beside parametric cover, whose cash could pay for a bridge.

(248 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q (Cohort 18 form). Describe your customers, or target customers and market size 250 words.** (Product: market size)

Customers. Our first target customers are European manufacturers that import polypropylene by
sea and cannot hold more stock all year: too little space or cash, or too many grades. Cargo
cover excludes their delays, and trade disruption cover is not built for ordinary ones, so
without parametric cover they carry the loss alone.

Distributors in Rotterdam and Antwerp would earn a yearly reserve fee and a margin on each
release; we aim to recruit three to five, and none has joined yet. Underwriters would gain a new
yearly line with a hard limit per plant. Brokers would gain a prevention service to offer at
renewal.

Market size. Global cargo premium reached $24.2 billion in 2025 (IUMI), and the standard cargo
clauses leave delay out. We start with one market: polypropylene imports into Europe, which
ChemOrbis projected at over 2 million tonnes for 2025. On our model, a first book of ten
plants is about $0.4 million of premium a year, and that whole market $3 million to $9 million,
depending on stock days. Lanes differ, so terms must be set lane by lane.

The bigger prize is repeating it. The same yearly terms can fit other polymers, chemicals and
parts bought by exact grade through the same ports. We have not sized those yet. A plant with 5
days of stock needs about five bridges in an average year, one with 10 days about two, and one
with 30 days almost none (simulated on public data).

(246 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q (Cohort 18 form). What would you like to do if you make it into the 10-week programme? 250 words.** (Programme)

We will use the ten weeks to turn a working proof of concept into a wording and a price method
that underwriters have shaped. The plan runs on public data, so we can start on day one.

Weeks 1 to 2, backtest. We add real vessel arrivals, lane by lane, to our backtest, which
replays 23 months of public schedule data, and start logging live arrival forecasts so we can
count false alarms.

Weeks 3 to 5, wording. With underwriters and counsel, we draft a manuscript wording: the agreed
stock days, the port record as trigger, the plant's five bridges, the yearly limit and the
exclusions. We aim for a wording a lead underwriter can review.

Weeks 6 to 8, supply. We ask distributors what a reserve needs: exact grade, packaging, fee and
refill time. We build the stock feed, starting from our sample, and the risk score an
underwriter would see.

Weeks 9 to 10, paper pilot. With mentors, we walk one late Rotterdam shipment through every
step, no goods moved. If a mentor can share live shipments, we follow those too.

From week 1, we hold our first interviews, through the Lab's network: underwriters, claims teams,
brokers, plants and distributors. They test the problem and the product as we build.

At Demo Day we will present a wording and a price method shaped by underwriters and ready for a
lead syndicate to review, plus a pilot plan.

(239 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q (Cohort 18 form). Do you already work with insurance companies? Tell us a little about your experience with insurers for the solution you're working on, or other solutions you've launched 250 words.** (Programme: traction within the insurance industry; Team)

Not yet, and the Lab is where we want to start. We plan to build the wording and pricing with
Lloyd's underwriters, claims teams and brokers from the first weeks, and to take what we learn
into the market.

Our experience sits right next to insurance: pricing and stopping losses on noisy signals, in
real time. Udi was lead product manager for risk products at PayPal, working on real-time fraud
detection, trust and safety, and machine learning risk systems, with more than 20 years in
fintech and telecom. Ronit holds a PhD from Cornell, where she worked as an algorithm developer,
and spent nearly six years leading product at Wix. Both of us work on stead.ai full time.

For this solution we have already done the groundwork an underwriter expects. We mapped where
delay falls today: the Clause 4.5 exclusion, the named perils of trade disruption cover, and why
sue and labour cannot fund a bridge (Marine Insurance Act 1906, section 78(3)). In simulation we
tested the obvious design, a cover for every bridge, and found it would only swap premium for
expected claims. So we redesigned it: the plant keeps a normal year, the proposed cover pays in a
bad one, with a hard limit per plant and a trigger from the port's record.

What we want from the Lab is the market's expertise in marine cargo, so the wording and price
are right from the start. We bring the product, the data method and full-time commitment.

(248 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for the bridge purchase and the yearly cover.)

**Q. Company name, website, country, stage, funding to date.**

stead.ai. Pre-seed, pre-revenue. `[Udi: website, country of incorporation, whether
incorporated yet, funding to date if any]`

**Q. Describe your company in one sentence.** (Product)

stead.ai keeps a factory running when its containers run late: a small lot of its exact grade
is reserved at the destination port before any delay, released to fill the gap, and backed by a
proposed yearly cover for the bad years.

**Q. What is your mission and vision?** (Product)

Mission: keep factories running when shipping runs late.

Vision: stock on call at the port, on terms agreed before the delay. The cure for a late
shipment can already be in a warehouse at the same port. What is missing is a reserve, an early
warning and a way to budget for the bad year. Insurance can supply the third, and gain what no
delay cover we found has today: a way to stop the loss, not only to pay for it.

North star: factory stoppage days avoided per insured plant, per year.

**Q. Who is it for, and what does each party get?** (Product: suitability to the
Lloyd's market)

| Who | What they get | Stage |
|---|---|---|
| A plant that imports polypropylene by sea and cannot hold more stock | Its line keeps running, at a cost it knows in advance: about $197,000 in a normal year for five bridges, or $39,000 a bridge, when one stop costs $180,000 to $1.08M (assumptions) | In the Lab |
| A distributor in Rotterdam or Antwerp | A yearly fee for the reserve (about $19,000) and a margin on each release (about $14,500) (assumptions) | In the Lab. None has joined; we aim to recruit 3 to 5 |
| A marine cargo underwriter | A new yearly line on an existing cargo policy: about $38,000 of premium a plant, a trigger from the port's record, a hard limit of $120,000 a plant a year (simulated, not a quote) | Wording and pricing co-designed in the Lab |
| The plant's broker | A prevention service to offer when the cargo policy renews | Next, after the Lab |
| Underwriters pricing delay | Records of how late boxes really ran, how many alerts were false and how deep port stock was, which we could not find for sale | Later, only with volume |

**Q. Which Lab theme does this fit?** (Product)

Theme 1, Resilience in an Interconnected World, under "Predict-and-Prevent
Capabilities" (https://www.lloyds.com/insights/lloyds-lab/cohort-18).

Cargo cover excludes delay (Institute Cargo Clauses, Clause 4.5). Trade disruption cover pays on
named perils, and a leading policy typically starts only after around 30 days. Parametric delay
cover pays cash once a delay passes its trigger. All three are reactive. stead.ai acts before
the stop: the stock is reserved at the port before any delay, an alert from bought-in tracking
sizes the gap, and the lot is released after the boxes miss their date and before the line stops. In our worked case
(assumptions, not data), a stop of $180,000 to $1.08M becomes a bridge costing $24,000 extra.
How early the warning comes is not measured yet, and our proof of concept runs on mock data.

**How we meet the five cross-theme principles** (same page)

| Principle | Our answer today | Honest gap |
|---|---|---|
| A clear market problem with a defined insurance use case | Delay excluded by Clause 4.5; the proposed yearly cover pays the extra cost of keeping the line running in a bad year | No underwriter or plant has yet told us they want it |
| Unlock new or fragmented data where claims history is thin | Joins container tracking, plant stock and distributor stock; every bridge records how late boxes ran and whether the alert was right | Distributor stock data is not yet available to us |
| Integrate into existing workflows | An add-on to the plant's cargo policy; port release and customs steps stay as they are; no bill of lading changes hands | Counsel must confirm the wording and the reserve contract |
| Measurable impact on loss prevention, claims or capacity | North star: factory stoppage days avoided per insured plant, per year | Measured only in simulation so far |
| Credible path to testing with Lloyd's participants | Weeks 1 to 2 run on public data; a paper pilot by Demo Day, no goods moved | No syndicate or distributor has agreed to anything |

---

## Product: does it solve a problem or create an opportunity for the Lloyd's market?

**Q. What problem are you solving?** (Product: suitability to the Lloyd's market)

A standard cargo policy pays nothing for delay: Institute Cargo Clauses, Clause 4.5, excludes it
even when an insured peril caused it. Trade disruption insurance covers named perils only, and a
leading policy typically starts after around 30 days. It is meant for catastrophic delay, "not
the ordinary bumps in the road" (Insurance Journal). In October 2026 only 46.6% of vessels
arrived on time, the lowest since September 2022, and late vessels were 6.34 days late on
average (Sea-Intelligence). So a plant with five days of stock and a shipment 11 days late
carries the whole stop itself. Parametric delay cover now exists (Marsh, built with Lab alumnus
Otonomi), and it pays cash once a delay passes its trigger, not stock.

Sources, opened 2026-12-23: ICC (A) 2009; Insurance Journal, 29 Sep 2022; Aon, Nov 2022;
Sea-Intelligence via Tradlinx, 2 Dec 2026; Marsh; Lloyd's Lab alumni page (links in the brief).

**Q. What is your product and how does it work?** (Product)

1. Reserve: each year the plant fixes its approved producer, site, grade and packaging, and
   pays a distributor to keep bridge stock on call at the port. The stock days and the proposed
   cover are agreed at the same time.
2. Detect and size: we buy container tracking (for example FourKites, project44 or Kpler) and
   compare each new arrival date with the plant's stock. We size only the gap, and use the
   warning to line up more when the gap is bigger than the reserve. Nothing is spent.
3. Release: the reserved lot and the late boxes make the same trip from the port, so a plant with
   five days of stock can wait up to five days after the due date and the lot still arrives in
   time. We plan to keep two days in hand (assumption). The worked reserve, 8 containers, fills a
   gap of up to six days: enough for about two bridges in three in our model. A longer delay needs
   a second purchase.
4. Late boxes: they go straight to the line when they land, and the plant orders 8 containers less
   later. That is why the resin itself is no extra cost.
5. Confirm: the insurer reads the port's record of when the boxes arrived. It decides whether the
   bridge counts, and for how many containers.

Dates are counted from the arrival date confirmed when the boxes are loaded, so delay before
loading does not count. Stock days are what the plant still holds when a shipment would normally
reach it. The resin is priced at an agreed market index on the day of release; the margin and the
fees are fixed for the year.

**Q. What is the proposed cover, and what is in it for the Lloyd's market?** (Product:
suitability to the Lloyd's market)

A new yearly line with a hard limit, on cargo policies the market already writes. Proposed, not
committed. It is an add-on to the plant's cargo policy, bound once a year. The plant pays for
bridges 1 to 5 of the year; the cover pays the extra cost of bridges 6 to 10, up to $24,000 each
and $120,000 a year.

On public schedule data (23 of the 28 months from June 2024 to September 2026), a plant with 5
days of stock and 33 shipments a year needs about five bridges in an average year. A cover for every bridge would face about $120,000 of
claims a year, so the plant would do better paying for them itself. With the plant keeping five,
expected claims are about $20,000 a plant a year, and a premium of about $38,000 matches the
Lloyd's market's 2025 combined ratio of 87.6%. A method, not a quote. The data are global
averages. On Xeneta's September 2026 figures for Far East to Europe, this plant would need about
19 days of stock, not 5, before we could cover it. So terms must be set lane by lane.

For ten plants that is about $0.4M of premium and never more than $1.2M of claims. Bad years hit
most plants together, which is why the yearly limit matters. We claim no saving on trade
disruption cover: ordinary delay sits outside it.

**Q. Does it hold up in a war, and in a world of AI agents?** (Product: suitability and innovation)

Proposed answer (Udi in chat, 2026-12-14; updated 2026-12-23; direction, with a first simulated
cut in the POC for the loan):

War first. Wars make delays worse: ships on time fell from 62.1% in 2023 to 46.6% in October
2026, during the Iran war (Sea-Intelligence). The proposed cover excludes war. The reserve does
not depend on the cover: the stock is already at the port and the price index is already agreed. What
changes is the refill, which may take longer.

Then agents. Gartner expects 60% of the enterprises that use supply chain software to adopt
agentic features by 2030, but inventory policy to stay with people. That is our design: people set the grades, the reserve,
the stock days and the yearly budget once, and an agent, the plant's or ours, can ask for a
release inside those limits. Only the port's record can trigger a payment. Today people and
rules run every step in our proof of concept, on mock data.

Sources: `war_delay_evidence.md` and product case section 7d (Sea-Intelligence via
FreshPlaza and Tradlinx; Gartner, 7 Apr and 24 Sep 2026). The Gartner pages were last opened on
2026-12-14.

**Q. Why is this new, and who else is doing it?** (Product: innovation)

Others warn, pay cash or scramble. FourKites and project44 warn, without supplying stock or cover. Marsh
and Otonomi pay cash once a delay passes its trigger; a plant could hold both, because that cash
could pay for a bridge. Flying the 96-tonne gap would cost about $336,000 at November's global
average spot rate of $3.50 a kg (Xeneta). Rush buying works if someone finds the exact grade in
time. Holding more stock is the strongest alternative: ten more days would cost our worked plant
about $44,000 a year before storage and cut its stops from about five a year to under one
(simulated). That is far cheaper than our $197,000. A plant with the room and cash should do that,
on site or in its own lot at the port. We start with plants that cannot.

Distributors already take call-off orders from regular customers. We found no one else who ties
reserved port stock to a delay alert, sizes it to the gap, releases it only after the due date and
adds a proposed cover for the bad year (searched 2026-12-23).

**Q. How big is the market?** (Product: market size)

Small to start, and we say so. Our first market is polypropylene imports into Europe, projected
above 2 million tonnes for 2025 (ChemOrbis, 5 Dec 2025). On our model, covering every tonne of
that would be about $9M of premium a year if every plant held 5 days of stock, and about $3M at 15
days: a ceiling, not a forecast. A first book of ten plants
is about $0.4M. The larger case is other polymers, chemicals and parts bought by exact grade
through the same ports, and we have not sized it. Stock days decide everything: in our
simulation a plant with 5 days of stock needs about five bridges a year, one with 10 days about
two, one with 15 days under one, and one with 30 days almost none. How many plants run that thin is what the interviews in
the Lab must find out.

**Q. What is the business model?** (Product)

A flat yearly subscription, $20,000 a plant in our worked case (assumption), and nothing per
bridge, so we gain nothing from calling one. A normal year costs the worked plant about $197,000:
five bridges $120,000, the reserve $19,000, our subscription $20,000, the premium about $38,000.
Not counted: false alarms, storing the reserve, and a reserve for a second grade. Five days of
stock is our stress case: on 10 days a normal year costs about $112,000 (two bridges), on 15 days
about $75,000 (one). The plant pays
the distributor for the stock, which it uses; the extra cost of a bridge is the distributor's
margin ($14,500, about 6%) and transport and storage ($9,500). Arranging
cover is regulated. For EU plants it would be written through Lloyd's Europe and arranged by an
EEA-authorised broker or coverholder.

---

## Team: do you have the skills and commitment to do what you claim?

**Q. Who is on the team and why are you the people to build this?** (Team: relevant
experience, quality of work)

Udi Bahat, CEO: lead PM for risk products at PayPal until November 2026 (real-time fraud
detection, trust and safety, ML risk systems), over 20 years in fintech, telecom, mobile security
and enterprise platforms, M.Sc. Computer Science, Reichman University, cum laude. Ronit Oren,
PhD, CTO: Cornell PhD and algorithm developer there, then nearly six years leading product at
Wix (Head of Product for the Wix CMS platform, GM of Wix Multilingual, Wix Stores).

We come from the loss side of payments: pricing and stopping losses in real time on noisy
signals. Built so far: a proof of concept that runs one bridge on mock data, from delay alert to
gap size, stock match, release and port record check, and a first model of the yearly cover on
23 months of public schedule data.

What we lack is experience in cargo insurance and polymer distribution. We say so, and an advisor
in each is still to be recruited. `[Udi: add named advisors only if they have agreed]`

**Q. How committed are you to the programme?** (Team: commitment)

Both founders work on stead.ai full time: Udi Bahat, CEO, and Ronit Oren, PhD, CTO.
We will be in London for the programme's in-person weeks and main events, and work
remotely between them. The Cohort 18 page encourages teams to spend the ten weeks
working from Lloyd's in London, with flexibility to suit their business needs
(https://www.lloyds.com/insights/lloyds-lab/cohort-18).

**Q. Have you spoken to customers or the market?** (Programme: traction within the
insurance industry)

Not yet. Interviews are part of what we ask of the Lab: from week 1 we plan to speak
with underwriters, claims teams, brokers, insured plants and distributors, met through mentors.
They are research that tests the problem, not sales calls. (Udi, 2026-12-23.)

---

## Programme: would your plan work at the Lloyd's Lab?

**Q. What will you do in the 10 weeks?** (Programme: realistic and achievable plan,
product development focus)

- Weeks 1 to 2, backtest: add real vessel arrivals, lane by lane, to our backtest, which replays
  23 months of public schedule data today (of the 28 from June 2024 to September 2026), and start
  logging live arrival forecasts to count false alarms. No mentor data is needed.
- Weeks 3 to 5, wording: draft a manuscript wording with underwriters and counsel (agreed stock
  days, port record trigger, the plant's five bridges, yearly limit, exclusions) that a lead
  underwriter can review.
- Weeks 6 to 8, supply: ask distributors what a reserve needs (exact grade, packaging, fee,
  release steps, refill time); build the stock feed, a sample if none has joined, and the risk score
  underwriters would use.
- Weeks 9 to 10, paper pilot: walk one late Rotterdam shipment through every step with mentors,
  no goods moved. Live shipments are a bonus. List what a first facility would need.

**Q. What do you need from the Lab?** (Programme)

Co-design, not customers. We want a marine cargo underwriter and a claims lead to shape the
wording and the price method with us, and a specialty broker to tell us how it would be placed.
We also ask for introductions for interviews: underwriters, claims teams, brokers, their insured
plants, and distributors. These are research interviews, not sales calls. Recruiting the
distributors and two advisors is our job.

**Q. What does success look like at Demo Day?** (Programme)

A draft wording reviewed by mentors, a price method underwriters have corrected, a first count
of false alarms, a paper pilot walked end to end, and a list of what a first facility would need.
No capacity is committed today, and we do not assume a lead will have signed.

**Q. What are the biggest risks?** (all three)

- Demand is unproven. Plants with 30 days of stock almost never need a bridge, and buyers on
  delivered terms leave the delay to the seller. No interviews have been held.
- Port stock is unmeasured. Exact grade, packaging and the reserve fee need a distributor's
  answer, and none has joined. If the reserve is not there, the line stops and the cover does not
  pay for the stop.
- The reserve can run out. Eight containers last six days, enough for about two bridges in three
  in our model. On a longer delay they buy six days to arrange a second purchase. How fast a
  distributor can refill the reserve is not known.
- Holding more stock is cheaper for a plant that can: about $44,000 a year for ten more days,
  before storage, against about $197,000. We serve plants that cannot, and we do not yet know how
  many there are.
- The claims model is thin. It uses global vessel averages: it misses boxes moved to a later ship
  and includes war and strikes the cover would exclude. A year as rough as August and September
  2026 throughout would cost about $55,000 a plant, more than the premium.
- Lanes differ. On Xeneta's September 2026 figures for Far East to Europe, 4% on time and 9.9 days
  late on average against the original schedule, the worked plant would need about 19 bridges a
  year and use up the cover every year. It could not be covered on these terms: it would need about
  19 days of stock first. So we count from the date confirmed at loading, and set terms lane by
  lane. That narrows the market, and by how much is not known.
- Bad years come together. The yearly limit bounds the book: $1.2M for ten plants.
- We lack cargo insurance and polymer distribution experience.

---

## What Udi needs to supply before submission

1. Company details: website, country, incorporation, funding to date.
2. Advisors: names only if they have agreed.
3. Re-check of every figure against its source on the day you submit.
