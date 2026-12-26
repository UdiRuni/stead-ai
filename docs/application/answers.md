# Draft application answers, Lloyd's Lab Cohort 18

Draft by the CEO agent, first written 2026-11-20, for Udi's approval. Nothing here is
submitted by an agent. Udi submits, after his own review.

**Rewritten 2026-12-23** after Udi's decisions that day: foam plants that share one port stock
are the lead case; the plants pay for a normal year and the proposed cover pays in a bad one; no
interviews have been held, and they are planned during the Lab; no research citation is claimed.
Every figure comes from `poc/steadpoc/economics.py` (`DrawCase`) and `sharedstock.py`.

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
- **Three words we use one way only.** TDI is the chemical, never the insurance: write "trade
  disruption insurance" in full. "Cover" is insurance; for material say "weeks of stock". A "draw"
  is what a plant buys from the port stock, a "refill" is what it sells back.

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

stead.ai keeps factories running when shipping runs late. We start with foam plants, which run
on TDI, a hazardous liquid that EU rules make hard to stockpile. Its ships from Asia run late.
About ten plants would share one stock at the port. When a ship is too late, a plant buys what
it lacks, and sells it back when its own tanks land. A proposed cover, which we want to word
and price with Lloyd's underwriters, pays in a bad year, when that stock runs out. Our proof of
concept runs one draw on mock data.

(97 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q (Cohort 18 form). Please describe your product clearly and concisely 250 words.** (Product)

stead.ai turns a late ship from a stopped line into a small purchase at the port.

Share. Ten foam plants that have approved the same TDI, the liquid that becomes foam, would pay
a distributor to keep 20 tank containers for them at a licensed terminal in Rotterdam or
Antwerp.

Detect and size. We combine container tracking with the plant's own stock, so we alert only on
delays that will stop a line. In our worked case (assumptions, not data), 10 tanks run 26 days
late, the plant has 20 days of stock, and 2 tanks fill the gap.

Draw. If the ship is still missing when stock runs low, the plant buys two tanks from the port
stock at an agreed price. The extra cost is $11,000, on top of its yearly share, against a stop
of $180,000 to $360,000.

Refill. When its own tanks land, the plant sells two back at the same price.

Cover. When too many ships are late at once, the stock can run out. Then a proposed cover pays
an agreed sum for each stopped day, up to 10 days a plant and $2 million a group a year. Two
records decide: the port's and the stock register. We want to build that cover with Lloyd's
underwriters.

Built today: a proof of concept that runs one draw on mock data, and a day-by-day model of ten
plants on public delay figures. No plant, distributor or terminal has joined yet.

(245 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q (Cohort 18 form). What is its unique selling point? 250 words.** (Product: innovation)

We keep the line running. Others warn, or pay after the stop; we put the right stock at the
port before the ship is late. We found no one else who ties one shared port stock to a delay
alert and a proposed cover for the day it runs out.

1. Stock, not only cash. A standard cargo policy excludes delay. A leading trade disruption
policy starts after around 30 days. Parametric cover, such as Marsh's, built by Lab alumnus
Otonomi, pays cash. None puts TDI in the tank.

2. Shared, so it is affordable. Each plant pays for two tanks and can draw on twenty. Simulated
on four rough months of 2026, a plant whose site is full pays $200,000 to $210,000 a year, with
a stop about once in 19 years. Holding more alone costs $220,000 to $240,000, with a stop once
in 7.

3. Forecasts prepare, facts decide. A plant draws only when its ship is still missing and stock
runs low. The cover pays on two records: the port's and the stock register. Our fee is flat.

4. A cover that can be priced. The plants pay for a normal year themselves. The cover pays only
when the shared stock is empty, about one year in nine for ten plants (simulated), with hard
limits.

This is predict and prevent: the stock prevents most stops, and the cover is for the rest.

(235 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q (Cohort 18 form). Describe your customers, or target customers and market size 250 words.** (Product: market size)

Customers. We start with European plants that make foam for mattresses and sofas from TDI, a
hazardous liquid, and get it by sea about once a month. EU rules get stricter once a site holds
100 tonnes. The permits of two Belgian plants list 92 and 79 tonnes: by our estimate, about 12
and 5 days of each plant’s own use. A paper on the site of their association, EUROPUR, says foam makers now need
at least 6 to 8 weeks of stock.

A distributor would earn a yearly fee for keeping the stock and a margin on each draw.
Underwriters would gain a new cover with hard limits, and brokers a prevention service to offer
at renewal. None has joined yet.

Market size. EUROPUR counts 109 plants that make this kind of foam in the EEA, Switzerland and
the UK. If all of them joined, the cover would bring $1.3 million to $2.2 million of premium a
year on our model, and our fees $2.2 million. That is a ceiling, not a forecast. A first group
of ten: $0.1 to $0.2 million of premium.

The larger case is other hazardous materials that are hard to stockpile. The EU's Seveso rules
cover over 11,000 sites. How many of them depend on late ships is not known, so we have not
sized it.

A plant with room on its own site, or a ship every week, does better alone. How many are left
is our first question.

(246 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q (Cohort 18 form). What would you like to do if you make it into the 10-week programme? 250 words.** (Programme)

We will use the ten weeks to turn a working proof of concept into a wording and a price method
that underwriters have shaped. The plan runs on public data, so we can start on day one.

Weeks 1 to 2, test the case. We ask foam plants whether the storage limit binds, why their TDI
comes monthly, and how often they can find approved TDI in time. We add real vessel arrivals
from Asia to our backtest, and start logging live forecasts.

Weeks 3 to 5, wording. With underwriters and counsel, we draft a manuscript wording: the agreed
stock days, the two records that trigger it, the agreed sum a day, the yearly limits, no two
plants of a group on one ship, and the exclusions.

Weeks 6 to 8, supply. We ask terminals and distributors what a shared stock needs: one approved
TDI, heated storage, a price and rules for selling tanks back. With the Lab's help, we check
whether part of it could sit inland. We turn our mock register into
one an underwriter could read.

Weeks 9 to 10, paper pilot. With mentors, we walk one late ship and one bad year through every
step, no goods moved.

All our interviews go through the Lab's network, from week 1: underwriters, claims teams,
brokers, plants and terminals.

At Demo Day we will present a wording and a price method shaped by underwriters and ready for a
lead syndicate to review, plus a pilot plan.

(247 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q (Cohort 18 form). Do you already work with insurance companies? Tell us a little about your experience with insurers for the solution you're working on, or other solutions you've launched 250 words.** (Programme: traction within the insurance industry; Team)

Not yet, and the Lab is where we want to start. We plan to build the wording and pricing with
Lloyd's underwriters, claims teams and brokers from the first weeks.

Our experience sits next to insurance: spotting and stopping losses on noisy signals. Udi was
lead product manager for risk products at PayPal, working on real-time fraud detection, trust
and safety, and machine learning risk systems, with more than 20 years in fintech and telecom.
Ronit holds a PhD from Cornell, where she worked as an algorithm developer, and spent nearly
six years leading product at Wix. Both of us work on stead.ai full time.

For this solution we have done some of the groundwork. We mapped where delay falls today, from
the Clause 4.5 exclusion to parametric cash. Then we tested our own ideas in simulation, and
dropped several. A cover for every late ship would only swap premium for expected claims. And a
plant that can simply hold more stock should do that. What was left is this application: plants
that cannot, one stock they share, and a cover that pays only when it runs out, with hard
limits and two records as the trigger.

What we want from the Lab is the market's expertise in marine cargo, so the wording and price
are right from the start. We bring the product, the data method and full-time commitment.

(230 words. Question pasted by Udi on 2026-12-10. Rewritten 2026-12-23 for foam plants sharing a port stock.)

**Q. Company name, website, country, stage, funding to date.**

stead.ai. Pre-seed, pre-revenue. `[Udi: website, country of incorporation, whether
incorporated yet, funding to date if any]`

**Q. Describe your company in one sentence.** (Product)

stead.ai keeps factories running when their ships run late: about ten plants would share one
stock at the port, a plant buys what it is short of and sells it back when its own tanks land,
and a proposed cover pays in a bad year, when that stock runs out. No plant has joined yet.

**Q. What is your mission and vision?** (Product)

Mission: keep factories running when shipping runs late.

Vision: stock on call at the port, on terms agreed before the delay. What a late plant needs
can already be waiting at the port. What is missing is a stock that several plants can afford
together, an early warning, and a way to budget for the year it runs out. Insurance can supply
the third, and gain what no delay cover we found has today: a way to stop the loss, not only to
pay for it.

North star: factory stoppage days avoided per insured plant, per year.

**Q. Who is it for, and what does each party get?** (Product: suitability to the
Lloyd's market)

| Who | What they get | Stage |
|---|---|---|
| A foam plant whose site is full and whose TDI comes by sea about once a month | Its line keeps running without storing more than its permit allows: about $200,000 to $210,000 a year, our fee and the premium included, against $220,000 to $240,000 for holding seven weeks of stock alone (simulated) | In the Lab |
| A distributor with space at a licensed terminal in Rotterdam or Antwerp | About $380,000 a year to own and keep 20 tanks, plus about $100,000 of margin on the draws (assumptions, simulated) | In the Lab. None has joined yet |
| A marine cargo underwriter | A cover that would pay in about one year in nine for a group of ten: about $0.1M to $0.2M of premium a year, and never more than $2M of claims (simulated, not a quote) | Wording and pricing co-designed in the Lab |
| The plants' brokers | A prevention service to offer when the cargo policy renews | Next, after the Lab |
| Underwriters pricing delay | Records of how late ships really ran, how many alerts were false and how fast the stock came back, which we could not find for sale | Later, only with volume |

**Q. Which Lab theme does this fit?** (Product)

Theme 1, Resilience in an Interconnected World, under "Predict-and-Prevent
Capabilities" (https://www.lloyds.com/insights/lloyds-lab/cohort-18).

Cargo cover excludes delay (Institute Cargo Clauses, Clause 4.5). Trade disruption insurance
pays on named perils, and a leading policy typically starts only after around 30 days.
Parametric delay cover pays cash once a delay passes its trigger. All three are reactive.
stead.ai acts before the stop: the stock is already at the port, an alert from bought-in
tracking sizes the gap, and the plant draws on the stock before its line stops. In our worked
case (assumptions, not data), a stop of $180,000 to $360,000 becomes a draw costing $11,000
extra. How early the warning comes is not measured yet, and our proof of concept runs on mock
data.

**How we meet the five cross-theme principles** (same page)

| Principle | Our answer today | Honest gap |
|---|---|---|
| A clear market problem with a defined insurance use case | Delay is excluded by Clause 4.5; the proposed cover pays an agreed sum for each day a line stops because the shared stock is empty | No underwriter or plant has yet told us they want it |
| Unlock new or fragmented data where claims history is thin | Joins container tracking, each plant's stock and the port stock; every draw records how late the ship ran and whether the alert was right | Plant and terminal data are not available to us yet |
| Integrate into existing workflows | An add-on to the cargo policy; port release and customs steps stay as they are; no bill of lading changes hands | Counsel must confirm the wording, the sale back and the competition rules for a group of buyers |
| Measurable impact on loss prevention, claims or capacity | North star: factory stoppage days avoided per insured plant, per year | Measured only in simulation so far |
| Credible path to testing with Lloyd's participants | Weeks 1 to 2 run on public data; a paper pilot by Demo Day, no goods moved | No syndicate, plant, distributor or terminal has agreed to anything |

---

## Product: does it solve a problem or create an opportunity for the Lloyd's market?

**Q. What problem are you solving?** (Product: suitability to the Lloyd's market)

A foam plant can lose its line to one late ship, and it cannot simply stockpile its way out.
The foam in mattresses and sofas is often made with TDI, a hazardous liquid. In the EU,
stricter duties start when a site holds 100 tonnes of it (Directive 2012/18/EU, Annex I). We
read the public permit files of two Belgian foam plants: they list 92 and 79 tonnes. By our
estimate, at full output, that is about 12 days of use for one and under 5 for the other.

A very late ship outlasts that. In November 2026, 4% of ships from the Far East to Europe were
on time and the average delay was 7.5 days (Xeneta, via FreightWaves; Sea-Intelligence counts
differently and gets 45% for Asia to North Europe). The average ship does not stop a line; the
long tail does. A paper on the site of EUROPUR, the foam makers' association, says they used to
plan for 4 to 6 weeks and now need at least 6 to 8 weeks of stock, "where this is possible due
to local hazard chemical storage regulations". There is little to fall back on: only two TDI
makers are left in Europe, and when one stopped in July 2025 the price rose from €1,600 to
€2,750 a tonne in six weeks (Chemical Week).

Insurance does not fill the gap. A standard cargo policy pays nothing for delay (Institute
Cargo Clauses, Clause 4.5), even when an insured peril caused it. Trade disruption insurance
covers named perils, and a leading policy typically starts after around 30 days. Parametric
delay cover (Marsh, built by Lab alumnus Otonomi) pays cash once a delay passes its trigger. It
does not put TDI in the tank.

Sources, opened 2026-12-23: the links are in the brief and in `underwriter_qa.md`.

**Q. What is your product and how does it work?** (Product)

1. Share: about ten plants that have approved the same TDI, from the same maker, would pay a
   distributor to own and keep 20 tank containers at a licensed, heated terminal in Rotterdam
   or Antwerp. Each plant fixes in writing how many days of its own stock it keeps, and the sum
   a stopped day costs it. The proposed cover is agreed at the same time, before any ship is
   late.
2. Detect and size: we buy container tracking (for example FourKites, project44 or Kpler) and
   compare each new arrival date with the plant's stock. We size only the gap. Nothing is
   bought. The warning gives time to check the port stock, to line up more if it is not enough,
   and to book the release.
3. Draw: the port stock and the late tanks make the same trip to the plant, so the plant can
   wait almost until its own stock ends. We plan to keep two days in hand (assumption). If the
   tanks are still missing, it buys what it needs, at a price set by an agreed method.
4. Refill: when its own tanks land, the plant sells the same number back at the same price. The
   group's rules oblige it to. The tanks come straight from the ship, unopened, and are tested
   before they go into the stock. It is tank for tank, so the TDI itself is no extra cost, and
   the stock is ready for the next plant.
5. Confirm: the insurer reads two records. The port's record shows when the plant's own tanks
   landed, so a tank moved to a later ship counts as late. The stock register shows the agreed
   date and whether a tank was free. The cover pays only for days after the agreed stock ran
   out, with no tank free.

In the worked case (assumptions, not data), a plant waits for 10 tanks worth $550,000. The ship
is 26 days late. The plant has 20 days of stock left when the ship is due: 12 in its own tanks
and 8 waiting at the port. (That is five weeks on average, counting half the month a ship
brings.) The gap is 6 days, or 44 tonnes, so 2 tanks. The extra cost is $11,000: a $6,600
margin for the distributor and $4,400 for release, transport and storage. The stop it avoids
would cost $180,000 to $360,000.

**Q. What is the proposed cover, and what is in it for the Lloyd's market?** (Product:
suitability to the Lloyd's market)

A small new cover with two hard limits, for a loss that cargo policies exclude. Proposed, not
committed. It is bound once a year for a group of about ten plants, before any ship is late. It
pays each plant an agreed sum for each day its line stops because the port stock is empty:
$30,000 to $60,000 a day in our example, for at most 10 days a plant and $2M a group in one
year.

It pays rarely, because the plants carry the normal year themselves. On our model a group of
ten would claim in about one year in nine. Expected claims are about $60,000 to $106,000 a
year. A premium of about $0.1M to $0.2M, or $12,000 to $20,000 a plant, keeps claims at 52% of
premium, as in the Lloyd's market in 2025 (combined ratio 87.6%, expenses 35.6%). A method, not
a quote. One year in a hundred would cost $1.2M or more, up to the $2M limit.

The main danger is that ships are late together, so we priced a harsh case: all plants that
load in the same week share one ship. One rule would cut the risk: no two plants of a group on
one ship. It cannot help when a typhoon or a queue holds up weeks of ships at once. If two
weeks of ships run late as one, expected claims about double. Weeks 1 and 2 measure how often
that happens.

**Q. Does it hold up in a war, and what does it do for the public and with AI?** (Product: suitability and innovation; Theme 1)

Proposed answer (Udi in chat, 2026-12-14 and 2026-12-24; a direction, not built):

Insurance is at its best when the loss never happens. Our aim is to keep a supply chain running
through shocks no one can date: wars, closures, a supplier's outage.

War first. Wars make delays worse: ships on time fell from 62.1% in 2023 to 46.6% in October
2026, during the Iran war (Sea-Intelligence), and ships from China to north-west Europe take
38 to 45 days round the Cape, against 28 to 32. The proposed cover excludes war. The stock still
helps, because it is already at the port. But it runs out sooner, and the refill takes longer.

The public side. Their foam goes into mattresses and sofas, and polyurethane foam into pressure-reducing
mattresses in hospitals. TDI is hazardous, so the extra stock waits at a licensed chemical terminal, not on
the plant's site. The EU's Stockpiling Strategy asks for more work with the private sector,
including "vendor-based inventories"; ours is a small private example. It does not name foam,
no public body backs us, and we would not draw on or replace any national reserve.

Then AI. Today a rule and a small statistical model raise the alert, on mock data. Next, AI
would rank draws by days to a stop when the stock cannot serve everyone, read news of closures
for a whole route, and log every draw as the delay history underwriters lack. People set the
sharing rule and the limits in advance, and no plant sees another's orders or stock.

(About 230 words.)

Sources: `war_delay_evidence.md`; product case sections 7d and 7e (Sea-Intelligence via
Tradlinx; Belvedere and Partner, 1 May 2026; EUROPUR; European Commission, COM(2025) 528), all
reopened on 2026-12-24 except the 2023 figure (FreshPlaza, opened 2026-12-14).

**Q. Why is this new, and who else is doing it?** (Product: innovation)

Sharing stock is not new. Airlines share spare parts through a pool with 142 full members
(IATA, 25 June 2026), and utilities in the United States subscribe to shared spare
transformers. Holding stock near the customer is not new either.

What we found no one else doing is tying one shared port stock to a delay alert, sizing each
draw to the gap, and adding a proposed cover for the day the stock runs out (searched
2026-12-23).

Others warn, pay cash or scramble. FourKites and project44 warn, without supplying stock. Marsh
and Otonomi pay cash, up to $250,000, once a delay passes its trigger; a plant could hold both.
Rush buying works if someone has approved TDI to sell: at $500 a tonne above the usual price it
costs less than sharing if it works about 8 to 9 times in 10. A plant with room on its own
site, or with a ship every week, does better alone, at about $75,000 to $88,000 a year. For a
plant with neither, the strongest alternative is more tanks that wait at the port. On our model
that costs $220,000 to $240,000 a year, against $200,000 to $210,000 for sharing, and its line
stops about once in 7 years, against once in 19. We put that comparison in the deck ourselves.

**Q. How big is the market?** (Product: market size)

Small to start, and we say so. EUROPUR counts 109 plants that make this kind of foam in the
EEA, Switzerland and the UK, about 900,000 tonnes a year. If all of them joined, the premium
would be about $1.3M to $2.2M a year on our model, and our own fees about $2.2M. That is a
ceiling, not a forecast. A first group of ten is $0.1M to $0.2M of premium and $0.2M of fees.

The larger case is other hazardous materials that are hard to stockpile. The European
Commission says its Seveso rules cover over 11,000 industrial sites. We have not sized how many
of them depend on late ships. For scale only: global cargo premium was $24.2 billion in 2025
(IUMI), and the standard cargo clauses leave delay out.

**Q. What is the business model?** (Product)

A flat yearly fee, $20,000 a plant in our worked case (assumption), and nothing per draw, so we
gain nothing from calling one. A year costs a plant that shares about $200,000 to $210,000 on
our model: $113,000 for its own stock, $38,000 for its share of the port stock, $16,000 for its
draws, $20,000 for us and $12,000 to $20,000 of premium. The own stock is a cost it has today
on our model: staying at five weeks and doing nothing costs $350,000 to $580,000 a year once
lost days are counted.

Not counted: false alarms, testing and insuring the port stock, a syndicate's minimum premium,
and moves in the TDI price while the stock waits. Arranging cover is regulated. For EU plants
it would be written through Lloyd's Europe and arranged by an EEA-authorised broker or
coverholder.

---

## Team: do you have the skills and commitment to do what you claim?

**Q. Who is on the team and why are you the people to build this?** (Team: relevant
experience, quality of work)

Udi Bahat, CEO: lead PM for risk products at PayPal until November 2026 (real-time fraud
detection, trust and safety, ML risk systems), over 20 years in fintech, telecom, mobile
security and enterprise platforms, M.Sc. Computer Science, Reichman University, cum laude.
Ronit Oren, PhD, CTO: Cornell PhD and algorithm developer there, then nearly six years leading
product at Wix (Head of Product for the Wix CMS platform, GM of Wix Multilingual, Wix Stores).

We come from fighting fraud losses in payments: spotting and stopping them in real time on
noisy signals. Built so far: a proof of concept that runs one draw on mock data, from delay
alert to gap, stock register, draw, refill and the two records the cover would read, and a day-
by-day model that runs ten plants through thousands of simulated years on public delay figures.
That model told us where the idea does not work, and we changed the product because of it.

What we lack is experience in cargo insurance and chemical distribution. We say so, and an
advisor in each is still to be recruited. `[Udi: add named advisors only if they have agreed]`

**Q. How committed are you to the programme?** (Team: commitment)

Both founders work on stead.ai full time: Udi Bahat, CEO, and Ronit Oren, PhD, CTO.
We will be in London for the programme's in-person weeks and main events, and work
remotely between them. The Cohort 18 page encourages teams to spend the ten weeks
working from Lloyd's in London, with flexibility to suit their business needs
(https://www.lloyds.com/insights/lloyds-lab/cohort-18).

**Q. Have you spoken to customers or the market?** (Programme: traction within the
insurance industry)

Not yet. Interviews are part of what we ask of the Lab: from week 1 we plan to speak
with underwriters, claims teams, brokers, foam plants, terminals and distributors, met through
mentors. They are research that tests the problem, not sales calls. (Udi, 2026-12-23.)

---

## Programme: would your plan work at the Lloyd's Lab?

**Q. What will you do in the 10 weeks?** (Programme: realistic and achievable plan,
product development focus)

- Weeks 1 to 2, test the case: ask foam plants whether the storage limit binds and what it
  would take to go above 100 tonnes, why their TDI comes on one ship a month, and how often
  they can find approved TDI in time. If the answers are against us, change the case first. Add
  real vessel arrivals from Asia to our backtest, to see how often whole weeks of ships run
  late together, and log live forecasts to count false alarms. No mentor data is needed.
- Weeks 3 to 5, wording: draft a manuscript wording with underwriters and counsel (agreed stock
  days, the two records, the sum a day, yearly limits, no two plants on one ship, exclusions)
  that a lead underwriter can review.
- Weeks 6 to 8, supply: ask terminals and distributors what a shared stock needs (one approved
  TDI, heated storage, a price, rules for selling tanks back). Check with the Lab's help whether
  part of the stock could sit at a licensed inland site. Turn our mock register into one an
  underwriter could read.
- Weeks 9 to 10, paper pilot: walk one late ship and one bad year through every step with
  mentors, no goods moved. Live shipments are a bonus. List what a first group and a first
  facility would need.

**Q. What do you need from the Lab?** (Programme)

Co-design, not customers. We want a marine cargo underwriter and a claims lead to shape the
wording and the price method with us, and a specialty broker to tell us how it would be placed.
We also ask for introductions for interviews: underwriters, claims teams, brokers, their
insured plants, terminals and distributors. These are research interviews, not sales calls.
One thing we have not settled, and want help to check: which licensed inland
sites could hold part of the stock, and how an underwriter would judge the risk there against
the port. Finding the group, the distributor and two advisors is our job.

**Q. What does success look like at Demo Day?** (Programme)

A draft wording reviewed by mentors, a price method underwriters have corrected, a first count
of false alarms, a paper pilot walked end to end, and a list of what a first group and a first
facility would need. No capacity is committed today, and we do not assume a lead will have
signed.

**Q. What are the biggest risks?** (all three)

- Demand is unproven. The case rests on the storage limit: a plant that could keep it all on
  its own site would pay about $75,000 to $80,000 a year on our model, and would not need us.
  We do not know how many plants the limit really binds, or what it would cost them to go above
  100 tonnes. No interviews have been held.
- Weekly ships would beat us. We model a plant that gets ten tanks on one ship a month. If it
  can spread them over weekly ships, it pays about $77,000 to $88,000 a year alone on our
  model, less than half of what sharing costs. Why plants would not do that is the second
  question for the interviews.
- Rush buying may be good enough. If approved TDI can be found in time about 8 to 9 times in
  10, at $500 a tonne above the usual price, it costs less than sharing. At the prices of
  summer 2025 it would have to work nearly always.
- Sharing needs a group. About ten plants must accept the same maker's TDI. With five plants
  that share ships, the saving almost disappears ($6,000 to $14,000 a plant a year). Nobody has
  joined.
- Ships are late together. The two limits cap the claims, and a rule that no two plants of a
  group load on one ship helps when ships run late one by one. If whole weeks of ships run late
  as one, claims about double and most of the saving goes.
- The refill carries the business case. If the stock is restocked by sea instead of by the late
  tanks, the saving is gone. A plant's bank and a customs declarant must confirm that the sale
  back works.
- The saving depends on what storage costs. We assume $40 a day for a tank at the port. At $20
  it shrinks to $4,000 to $10,000 a plant a year; at $70 it grows to $44,000 to $54,000.
- Our model is thin. It uses averages for four rough months of 2026 on one route; April to June
  were better, with 39% of ships on time. It misses tanks moved to a later ship, and it
  includes war, which the cover would exclude. If the route runs like the world average
  again, a plant on five weeks of stock stops only about once in eight years.
- Competitors would share a stock. EU competition rules treat joint buying as unlikely to be a
  problem when the group's share is not above 15% of the buying and of the selling market.
  Counsel must check that, and the register shows each plant only its own data.
- We lack cargo insurance and chemical distribution experience.

---

## What Udi needs to supply before submission

1. Company details: website, country, incorporation, funding to date.
2. Advisors: names only if they have agreed.
3. Re-check of every figure against its source on the day you submit.
