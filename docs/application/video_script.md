# stead.ai video for the Lloyd's Lab Cohort 18 application

First draft 2026-11-19. **Rewritten 2026-12-23** for foam plants that share one port stock (Udi's
decision that day). Udi records it; the agents do not produce video. The Lab's FAQ asks for a
video under 5 minutes.

Spoken text: about 690 words without the optional segment. With the pauses on the demo screens
that is about 4 min 44 s at a calm 150 words a minute, so time it before recording. If it runs over
4:45, cut the war and AI agent paragraph in section 5 first. `video_script_2min30.md` is the short
cut.

Serves all three criteria: Team (founders on camera, a proof of concept shown, not described),
Product (one concrete late ship, the Lloyd's use case in plain words), Programme (the 10-week ask,
read as co-design).

Rules for recording: say only what is written here, or check a change against the house rules in
`CLAUDE.md`. Never say or show that any insurer, syndicate, distributor, terminal or plant is
committed. Call the cover "proposed" every time. The demo runs on mock data and every figure in it
is an assumption: every screen says "ILLUSTRATIVE, MOCK DATA" on its second line, so keep it in view.

Say "T, D, I" for the chemical. For the insurance, always say "trade disruption insurance" in full: a
cargo underwriter hears the same three letters as the insurance.

## Shot list and script

Timings are cumulative and approximate. "Slide N" means the short deck,
`docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx`.

### 1. The hook (0:00 to 0:33). Udi on camera, plain background

> The foam in your mattress is often made with a liquid called TDI. It is hazardous, so a foam
> factory cannot simply pile it up. Now picture one that is waiting for ten tanks of it from
> Asia. The ship will be twenty-six days late, and the factory has twenty days of stock. What if ten
> factories like this one shared a spare stock at the port? I'm Udi Bahat, CEO of stead.ai. Our mission is to
> keep factories running when shipping runs late.

Caption on screen: "Illustrative case. Assumptions, not data."

### 2. The gap for the market (0:33 to 1:05). Slide 2 full screen, voice-over

> One Belgian foam plant's permit allows ninety-two tonnes. By our estimate, that is about twelve days
> of use. In November, only four percent of ships from the Far East to Europe were on time,
> according to Xeneta. A standard cargo policy excludes loss caused by delay. Trade disruption
> insurance is built for catastrophic events, not for the ordinary late ship. Parametric cover,
> such as Marsh's, built by Lab alumnus Otonomi, pays cash. That helps, but the line still stops.

### 3. What we do (1:05 to 1:39). Slide 3, then slide 4

> stead.ai does three things. We share: about ten plants would pay a distributor to keep one stock of the
> same TDI at a licensed port terminal. None has joined yet. We detect and size: we buy in container tracking, and alert only when
> a delay outruns a plant's own stock. And we draw and refill: the plant buys what it is short of, and
> sells the same amount back when its own tanks land. So the stock is ready for the next late ship.

### 4. The demo (1:39 to 2:49). Screen recording of the proof of concept

Command, run from the `poc` folder: `python3 -m steadpoc.portstock --video`. Four screens, Enter to
advance. Use a large terminal font.

Screen 1. Pause on the ALERT line:

> This is our proof of concept, running one late ship on mock data. Six days late, then fourteen: no
> alert, because twenty days of stock cover it. Then the tanks are moved to a later ship. Twenty-six
> days late, and the engine raises an alert: the line would stop for six days.

Screen 2. Pause on ">> APPROVED BY THE GROUP":

> It sizes the gap: two tanks, not ten. The register shows what is free in the port stock.

Screen 3. Pause on "-> DRAWN" and "Extra cost":

> We waited as long as was safe. Two days before the plant's own stock ends, its tanks are still not
> there, so it draws two. That costs eleven thousand dollars extra, on top of its yearly share, against a
> stop of at least a hundred and eighty thousand. When its own tanks land, two go back into the stock.

Screen 4:

> Last, the two records the insurer reads: the port's, and the stock register. This time there is
> nothing to pay, because the line never stopped.

Optional, 10 to 15 seconds, if time allows: run
`python3 -m steadpoc.portstock --video --free 0` and show screen 4.

> And here is the same late ship in a bad year. The other plants have emptied the stock, the line
> stops for six days, and the proposed cover pays.

### 5. What is in it for syndicates (2:49 to 3:48). Slide 5, then slide 6

> Here is what we want to build with you. A cover for every late ship would not work, because late
> ships are normal now. So the plants pay for the normal year themselves, by sharing the stock. A
> proposed cover pays an agreed sum a day, only when that stock is empty and a line stops, with hard
> limits. In our simulation, a group of ten would claim in about one year in nine. For a plant
> whose site is full, sharing costs a little less than holding more alone, and its line stops less than
> half as often. We charge a flat fee, so we gain nothing from a draw or a claim.
>
> The proposed cover excludes war. The stock can still help in one, because it is already at the port.
> And when plants hand routine decisions to AI agents, people still set the limits.

Caption on screen: "Assumptions, not data. Simulated on four rough months of 2026. Proposed cover; no
capacity is committed."

### 6. Team (3:48 to 4:13). Udi on camera; Ronit on camera if she records a line

> We come from fighting fraud losses in payments. I led risk products at PayPal, in real-time fraud
> detection and machine learning risk systems. Ronit Oren, our CTO, has a PhD from Cornell,
> where she also developed algorithms, and nearly six years leading product at Wix. What we
> lack is experience in cargo insurance and chemical distribution. That is why we want the Lab.

If Ronit records her own line, she says the third sentence in the first person instead, and
Udi drops it.

### 7. The ask (4:13 to 4:44). Slide 10, then Udi on camera to close

> In ten weeks we will ask plants if they really need this, test our model on real vessel arrivals,
> draft the wording with underwriters and counsel, and walk one late ship through every step on
> paper. We have not held interviews yet. We want to hold them here, through the Lab's network. By Demo Day we want a wording and a price method a lead syndicate can review.
> We both work on this full time. Thank you.

End card, 3 seconds: "stead.ai. Keeping factories running when shipping runs late."

## Facts said out loud, and their sources (opened 2026-12-23)

| Line | Source |
|---|---|
| Foam for mattresses is often made with TDI, a hazardous liquid | EUROPUR: about 50% of this foam goes into mattresses, https://europur.org/flexible-pu-foam/faq/ ; TDI is a named dangerous substance in Directive 2012/18/EU, Annex I, https://legislation.gov.uk/eudr/2012/18/annex/I/part/2 |
| One Belgian plant's permit allows 92 tonnes | Flemish permit file 2023_DEP_02136 (four tanks of 23 tonnes), https://gpbv.omgeving.vlaanderen.be/api/view/vergunningsbesluiten/bestand?uniekeSleutel=4efdc002-821a-4df7-9177-c652c8a8596e . "About twelve days" is our estimate: 8,000 tonnes of foam a year, a third of it TDI |
| 4% of ships on time, Far East to Europe, November 2026 | Xeneta, as reported by FreightWaves, 15 Dec 2026, https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022 . Sea-Intelligence counts differently: 45.1% for Asia to North Europe, October and November (The Loadstar, 23 Dec 2026) |
| Cargo policy excludes loss caused by delay (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://cn.leman.com/media/lq5kz2jr/institute-cargo-clauses-a-01-01-2009.pdf |
| Trade disruption insurance is for catastrophic delay, "not the ordinary bumps in the road" | Insurance Journal, 29 Sep 2022, https://www.insurancejournal.com/news/international/2022/09/29/687305.htm |
| Marsh's parametric cover pays cash | Marsh, https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html |
| Otonomi is a Lab alumnus | Lloyd's, https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator/alumni/otonomi |
| $11,000 extra; a stop of at least $180,000 (6 days at an assumed $30,000 a day) | `poc/steadpoc/economics.py` (`DrawCase`); assumptions |
| One year in nine; a little cheaper; stops less than half as often | `poc/steadpoc/sharedstock.py`; simulated: $200,000 to $210,000 a year and a stop once in 19 years, against $220,000 to $240,000 and once in 7 |
| Demo output | `poc/steadpoc/portstock.py`, run 2026-12-23; mock data |
| Team lines | Slide 9, as Udi supplied them |
| Video under 5 minutes | Lloyd's Lab FAQ, https://www.lloyds.com/insights/lloyds-lab/faqs (as recorded in the scorecard; the page would not open on 2026-12-23) |

## Before recording: checks for Udi

1. Run the demo the day you record (`--video --no-pause` prints all four screens). If its
   wording changed, re-read section 4 against it.
2. If a newer Xeneta month is out, update the November figure in section 2 and on slide 2 together.
3. Read the script aloud once with a timer.
