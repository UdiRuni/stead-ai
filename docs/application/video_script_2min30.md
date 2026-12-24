# stead.ai video, 2 minute 30 second cut

First asked for by Udi on 2026-12-13. **Rewritten 2026-12-23** for foam plants that share one port
stock (Udi's decision that day). `video_script.md` is the long version, under 5 minutes. Udi
records; the agents do not produce video.

**The one idea a viewer must leave with:** ten plants share one stock at the port, the plant whose
ship is late draws only what it is short of, and a proposed cover pays in the bad year when that
stock runs out.

Spoken text: about 360 words, about 2 min 24 s at a calm 150 words a minute, which leaves a few
seconds for the pauses on the demo screens. Time it aloud. If it runs over 2:30, cut the sentence
marked [cut first].

Rules for recording (from `CLAUDE.md`): say only what is written here. Never say or show that any
insurer, syndicate, distributor, terminal or plant is committed. Call the cover "proposed". Every
demo screen says "ILLUSTRATIVE, MOCK DATA" on its second line: keep that line in view. Say "T, D, I"
for the chemical, and "trade disruption insurance" in full.

"Slide N" means the short deck, `docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx` (or the
same slide in the simple deck, if Udi picks that one for the form).

## 1. Hook (0:00 to 0:28). Udi on camera

> The foam in your mattress is often made with a liquid called TDI. It is hazardous, so a factory
> cannot simply pile it up. This one waits for ten tanks from Asia. The ship is twenty-six days late.
> The factory has twenty days of stock. What if ten factories shared a spare stock at the port? I'm Udi
> Bahat, CEO of stead.ai. We keep factories running when shipping runs late.

Caption: "Illustrative case. Assumptions, not data."

## 2. The gap (0:28 to 0:46). Slide 2, voice-over

> In November, only four percent of ships from the Far East to Europe were on time. A standard cargo
> policy excludes loss caused by delay. [cut first] Trade disruption insurance is not built for the
> ordinary late ship. Parametric cover pays cash, but the line still stops.

Caption: "Xeneta, November 2026: 4% on time, Far East to Europe."

## 3. What we do (0:46 to 1:04). Slide 3, voice-over

> We predict and prevent. About ten plants would pay for one stock at a licensed port terminal. When a
> delay would stop a line, we size the gap, and the plant draws just that much. When its own tanks
> land, it sells the same back.

## 4. The demo (1:04 to 1:44). Screen recording

Command, from the `poc` folder: `python3 -m steadpoc.portstock --video`. Four screens, Enter to
advance. Large terminal font.

Screen 1:

> Here is our proof of concept, on mock data. Six days late, then fourteen: no alert, the stock
> covers it. Twenty-six days late: an alert. The line would stop for six days.

Screen 2:

> The gap needs two tanks, not ten.

Screen 3:

> We waited as long as was safe. Now the plant draws two tanks. That costs eleven thousand dollars
> extra, on top of its yearly share, against a stop of at least a hundred and eighty thousand.

Screen 4:

> Two records decide if the cover pays. Here, nothing to pay.

Pause on: the ALERT line; ">> APPROVED BY THE GROUP"; "-> DRAWN" and "Extra cost"; the last two
lines, which end "... plant is committed today."

Caption: "Mock data. Assumptions, not data."

## 5. For Lloyd's (1:44 to 2:05). Slide 5, voice-over

> Covering every late ship would not work: they are normal now. So the plants pay for a normal
> year, by sharing the stock. A proposed cover pays for each day a line stops because that stock is
> empty, with hard limits. That is the cover we want to word and price with you.

Caption: "Simulated: about one year in nine for a group of ten. Proposed cover; no capacity is
committed."

## 6. Team and ask (2:05 to 2:29). Udi on camera

> Ronit Oren, our CTO, holds a PhD from Cornell and led product at Wix. I led risk products
> at PayPal. We both work on this full time. In the Lab we will hold our first interviews, test our
> model on real vessel data, and co-design the wording with underwriters, so that by Demo Day a
> lead syndicate can review it. Thank you.

End card, 3 seconds: "stead.ai. Keeping factories running when shipping runs late."

## What changed on 2026-12-23, and why

| Change | Why |
|---|---|
| Plastic pellets for car parts became TDI for foam | A plant that can hold more stock should. TDI is a case where a permit caps what a site holds |
| One plant's reserve became a stock ten plants share | One plant's own reserve costs more than it saves. Shared by ten, each pays for two tanks and can draw on twenty |
| The late tanks now refill the stock | Without that, our model shows no saving |
| $24,000 against $180,000 became $11,000 against $180,000 | The new worked case, and still the low end of the stop, so nobody can call it cherry-picked |
| The cover pays by the stopped day, not by the bridge | The shared stock carries the normal year; the cover is for the day it is empty |
| "hold our first interviews" in the ask | Udi, 2026-12-23: none held yet; they are part of what we ask of the Lab |

## Facts said or shown, and their sources (opened 2026-12-23)

| Line | Source |
|---|---|
| Foam for mattresses is often made with TDI, a hazardous liquid | EUROPUR, https://europur.org/flexible-pu-foam/faq/ ; Directive 2012/18/EU, Annex I, https://legislation.gov.uk/eudr/2012/18/annex/I/part/2 |
| 4% of ships on time, Far East to Europe, November 2026 | Xeneta, as reported by FreightWaves, 15 Dec 2026, https://www.freightwaves.com/news/global-container-ship-schedule-reliability-falls-to-22-lowest-since-june-2022 |
| Cargo policy excludes loss caused by delay (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://cn.leman.com/media/lq5kz2jr/institute-cargo-clauses-a-01-01-2009.pdf |
| Trade disruption insurance is for catastrophic delay, "not the ordinary bumps in the road" | Insurance Journal, 29 Sep 2022, https://www.insurancejournal.com/news/international/2022/09/29/687305.htm |
| Parametric cover pays cash once a delay passes its trigger (6, 8 or 10 days) | Marsh, https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html |
| $11,000 extra; a stop of at least $180,000 (6 days at an assumed $30,000 a day) | `poc/steadpoc/economics.py` (`DrawCase`), tested in `poc/tests/test_worked_case.py`; assumptions, not data |
| One year in nine | `poc/steadpoc/sharedstock.py`; simulated on four rough months of 2026 on one route |
| Demo output | `poc/steadpoc/portstock.py`, run 2026-12-23; mock data |
| Team lines | Slide 9, as Udi supplied them |

## Before recording

1. Run the demo the day you record (`--video --no-pause` prints all four screens) and check
   section 4 against it.
2. If a newer Xeneta month is out, update the November caption here, in `video_script.md` and on
   slide 2 together.
3. Read it aloud once with a timer.
