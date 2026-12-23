# stead.ai video for the Lloyd's Lab Cohort 18 application

First draft 2026-11-19. **Rewritten 2026-12-23** for the bridge purchase and the yearly cover
(Udi's decisions that day). Udi records it; the agents do not produce video. The Lab's FAQ
asks for a video under 5 minutes.

Spoken text: about 680 words without the optional segment. With the pauses on the demo
screens that is about 4 min 42 s at a calm 150 words a minute, so time it before recording. If
it runs over 4:45, cut the war and AI agent paragraph in section 5 first.
`video_script_2min30.md` is the short cut.

Serves all three criteria: Team (founders on camera, a proof of concept shown, not
described), Product (one concrete bridge, the Lloyd's use case in plain words), Programme (the
10-week ask, read as co-design).

Rules for recording: say only what is written here, or check a change against the house rules
in `CLAUDE.md`. Never say or show that any insurer, syndicate, distributor or customer is
committed. Call the cover "proposed" every time. The demo runs on mock data and every figure
in it is an assumption: every screen says "ILLUSTRATIVE, MOCK DATA" on its second line, so keep
it in view.

## Shot list and script

Timings are cumulative and approximate. "Slide N" means the short deck,
`docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx`.

### 1. The hook (0:00 to 0:30). Udi on camera, plain background

> A car-parts factory in Europe is waiting for twenty containers of plastic pellets. Nine
> days before they are due, they are moved to a later ship. They will arrive eleven days
> late, and the plant holds five days of stock. Finding the exact same grade in time is a
> gamble. What if it were already reserved, at the port? I'm Udi Bahat, CEO of stead.ai. Our
> mission is to keep factories running when shipping runs late.

Caption on screen: "Illustrative case: polypropylene pellets for car parts. Assumptions, not data."

### 2. The gap for the market (0:30 to 1:03). Slide 2 full screen, voice-over

> A standard cargo policy excludes loss caused by delay, even when an insured peril caused
> it. That is Clause 4.5 of the Institute Cargo Clauses. Trade disruption cover is built for
> catastrophic delay, not for the ordinary late ship. Parametric cover, such as Marsh's,
> built by Lab alumnus Otonomi, pays cash once a delay passes its trigger. That helps, but the
> line still stops. And delay is common: in October, fewer than half of container ships
> arrived on time, according to Sea-Intelligence.

### 3. What we do (1:03 to 1:37). Slide 3, then slide 4

> stead.ai does three things. We reserve: at the start of the year, the plant pays a
> distributor to keep a small lot of its exact grade on call at the port. We detect and size:
> we buy in container tracking, alert only when a delay outruns the plant's stock, and size
> just the gap. And we release: once the containers miss their date, that lot goes to the
> plant, before the line stops. When the late containers land, they go straight to the line.

### 4. The demo (1:37 to 2:52). Screen recording of the proof of concept

Command, run from the `poc` folder: `python3 -m steadpoc.bridge --video`. Four screens, Enter
to advance. Use a large terminal font.

Screen 1. Pause on the ALERT line:

> This is our proof of concept, running one bridge on mock data. The plant has reserved eight
> containers for the year. Now the tracking updates. Two days late, then four: no alert,
> because five days of stock cover it. Then eleven days late, and the engine raises an alert:
> the line would stop for six days.

Screen 2. Pause on ">> RESERVED FOR THE PLANT":

> It sizes the gap: eight containers, not twenty. The reserve matches the producer, site and
> grade the factory has approved, so it needs no new quality approval. Every other lot at the
> port is turned down, with a reason.

Screen 3. Pause on "-> RELEASED on T+3" and "Extra cost":

> Until now nothing has been spent. Three days after the due date, the containers are still not
> there. We waited as long as was safe; now the lot is released. The bridge costs twenty-four thousand
> dollars extra, against a stop of at least a hundred and eighty thousand.

Screen 4:

> Last, the port's record, which the insurer reads. It confirms the delay, so this bridge
> counts. It is the first of the year, so the plant pays.

Optional, 10 to 15 seconds, if time allows: run
`python3 -m steadpoc.bridge --video --bridges-so-far 5` and show screen 4.

> And here is the same delay late in a bad year. The plant has already paid for five. This
> one falls to the proposed cover.

A second option, for the question "what if the delay grows?": `--estimate 14`, screen 3. The
reserve lasts six days; the engine says how many more containers are needed, and by when.

### 5. What is in it for syndicates (2:52 to 3:48). Slide 5, then slide 6

> Here is what we want to build with you. A cover for every bridge would not work: on public
> schedule data, a plant like this would need about five a year, and we would only trade
> dollars. So the plant pays for a normal year. A proposed yearly cover pays the extra cost of
> the next five, with a hard limit, and only on the port's record. We charge a flat fee, so we
> gain nothing from calling a bridge. These figures are simulated on global averages, and lanes
> differ. Setting the terms lane by lane is the work we want to do with you.
>
> The proposed cover excludes war, but the reserve still works in one: the stock is already at
> the port. And when plants hand routine decisions to AI agents, people still set the limits.

Caption on screen: "Worked case: assumptions, not data. Simulated on 23 months of public
schedule data. Proposed cover; no capacity is committed."

### 6. Team (3:48 to 4:11). Udi on camera; Ronit on camera if she records a line

> We come from the loss side of payments. I led risk products at PayPal, in real-time fraud
> detection and machine learning risk systems. Ronit Oren, our CTO, has a PhD from Cornell,
> where she also developed algorithms, and nearly six years leading product at Wix. What we
> lack is cargo insurance experience. That is why we want the Lab.

If Ronit records her own line, she says the third sentence in the first person instead, and
Udi drops it.

### 7. The ask (4:11 to 4:42). Slide 10, then Udi on camera to close

> In ten weeks we will test our model on real vessel arrivals, draft the wording with
> underwriters and counsel, ask distributors what a reserve needs, and walk one late
> Rotterdam shipment through every step on paper. We have not held interviews yet. We want to
> hold them here, through the Lab's network. By Demo Day we want a wording and a price method
> a lead syndicate can review. We both work on this full time. Thank you.

End card, 3 seconds: "stead.ai. Keeping factories running when shipping runs late."

## Facts said out loud, and their sources (opened 2026-12-23)

| Line | Source |
|---|---|
| Cargo policy excludes loss caused by delay, even if an insured peril caused it (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://cn.leman.com/media/lq5kz2jr/institute-cargo-clauses-a-01-01-2009.pdf |
| Trade disruption cover is for catastrophic delay, "not the ordinary bumps in the road" | Insurance Journal, 29 Sep 2022, https://www.insurancejournal.com/news/international/2022/09/29/687305.htm |
| Marsh's parametric cover, triggers of 6, 8 or 10 days | Marsh, https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html |
| Otonomi is a Lab alumnus | Lloyd's, https://www.lloyds.com/insights/lloyds-lab/programmes-and-initiatives/lloyds-lab-accelerator/alumni/otonomi |
| Fewer than half of ships on time in October 2026 (46.6%) | Sea-Intelligence via Tradlinx, https://www.tradlinx.com/blog/posts/october-reliability-46-6-or-24-depending-on-the-measure |
| $24,000 extra; a stop of at least $180,000 (6 days at an assumed $30,000 a day) | `poc/steadpoc/economics.py`; assumptions |
| About five bridges a year; lanes differ | `poc/steadpoc/annualcover.py`, simulated on public global averages; Xeneta, September 2026: Far East to Europe 4% on time, https://www.xeneta.com/blog/xeneta-schedule-reliability-scorecard-september-2026 |
| Demo output | `poc/steadpoc/bridge.py`, run 2026-12-23; mock data |
| Team lines | Slide 9, as Udi supplied them |
| Video under 5 minutes | Lloyd's Lab FAQ, https://www.lloyds.com/insights/lloyds-lab/faqs (as recorded in the scorecard; the page would not open on 2026-12-23) |

## Before recording: checks for Udi

1. Run the demo the day you record (`--video --no-pause` prints all four screens). If its
   wording changed, re-read section 4 against it.
2. If a newer Sea-Intelligence month is out, update the October figure in section 2 and on
   slide 2 together.
3. Read the script aloud once with a timer.
