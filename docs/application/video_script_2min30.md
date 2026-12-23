# stead.ai video, 2 minute 30 second cut

First asked for by Udi on 2026-12-13. **Rewritten 2026-12-23** for the bridge purchase and
the yearly cover (Udi's decisions that day). `video_script.md` is the long version, under 5
minutes. Udi records; the agents do not produce video.

**The one idea a viewer must leave with:** reserve the stock at the port before any ship is
late, release only what fills the gap, and let a proposed yearly cover pay in a bad year.

Spoken text: about 360 words, about 2 min 22 s at a calm 150 words a minute, which leaves a few
seconds for the pauses on the demo screens. Time it aloud. If it runs over 2:30, cut the
sentence marked [cut first].

Rules for recording (from `CLAUDE.md`): say only what is written here. Never say or show
that any insurer, syndicate, distributor or customer is committed. Call the cover
"proposed". Every demo screen says "ILLUSTRATIVE, MOCK DATA" on its second line: keep that line
in view.

"Slide N" means the short deck, `docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx` (or the
same slide in the simple deck, if Udi picks that one for the form).

## 1. Hook (0:00 to 0:24). Udi on camera

> A car-parts factory in Europe is waiting for twenty containers of plastic pellets. They
> are moved to a later ship, and will arrive eleven days late. The plant has five days of
> stock. What if the same pellets were already reserved for it, at the port? I'm Udi Bahat,
> CEO of stead.ai. We keep factories running when shipping runs late.

Caption: "Illustrative case: polypropylene pellets for car parts. Assumptions, not data."

## 2. The gap (0:24 to 0:42). Slide 2, voice-over

> A standard cargo policy excludes loss caused by delay. Trade disruption cover is not built
> for the ordinary late ship. [cut first] Parametric cover pays cash, but the line still
> stops. And delay is common: in October, fewer than half of container ships arrived on time.

Caption: "Sea-Intelligence, October 2026: 46.6% on time."

## 3. What we do (0:42 to 0:57). Slide 3, voice-over

> We predict and prevent. Before any ship is late, the plant reserves a small lot of its
> exact grade at the port. When a delay would stop the line, we size the gap and release
> just that much.

## 4. The demo (0:57 to 1:41). Screen recording

Command, from the `poc` folder: `python3 -m steadpoc.bridge --video`. Four screens, Enter to
advance. Large terminal font.

Screen 1:

> Here is our proof of concept, on mock data. Two days late, then four: no alert, the stock
> covers it. Eleven days late: an alert. The line would stop for six days.

Screen 2:

> The gap needs eight containers, not twenty. The reserved lot is an exact match, so the
> plant needs no new approval.

Screen 3:

> Three days after the due date, they are still not there. We waited as long as was safe; now the
> lot is released. It costs twenty-four thousand dollars extra, against a stop of at least a hundred
> and eighty thousand.

Screen 4:

> Then the port's record confirms the delay.

Pause on: the ALERT line; ">> RESERVED FOR THE PLANT"; "-> RELEASED on T+3" and "Extra cost";
the last two lines, which end "... or customer is committed today."

Caption: "Mock data. Assumptions, not data."

## 5. For Lloyd's (1:41 to 2:03). Slide 5, voice-over

> Covering every bridge would not work: on public data, this plant would need about five a
> year. So the plant pays for a normal year, and a proposed yearly cover pays the extra cost
> in a bad one, with a hard limit. That is the cover we want to word and price with you.

Caption: "Simulated on 23 months of public schedule data. Proposed cover; no capacity is
committed."

## 6. Team and ask (2:03 to 2:27). Udi on camera

> Ronit Oren, our CTO, holds a PhD from Cornell and led product at Wix. I led risk products
> at PayPal. We both work on this full time. In the Lab we will test our model on real vessel
> data, hold our first interviews, and co-design the wording with underwriters, so that by
> Demo Day a lead syndicate can review it. Thank you.

End card, 3 seconds: "stead.ai. Keeping factories running when shipping runs late."

## What changed on 2026-12-23, and why

| Change | Why |
|---|---|
| Forty containers became twenty, and the swap became a bridge of eight | The lead product changed: a small purchase from a reserve, sized to the gap |
| The loan, the collateral check and the long stop are gone | The loan is phase 2; it needs no time in a first video |
| "Swaps exist between producers" is gone | It introduced the swap, which is no longer the lead |
| $68,000 against about $1 million became $24,000 against at least $180,000 | The bridge's own worked case, and the low end of the stop, so nobody can call it cherry-picked |
| The lot is released three days after the due date, not on it | The reserved lot and the late boxes make the same trip from the port, so the plant can wait, and fewer releases are false alarms |
| New: a cover for every bridge "would not work" | Saying it first shows we did the underwriter's sum |
| "hold our first interviews" in the ask | Udi, 2026-12-23: none held yet; they are part of what we ask of the Lab |

## Facts said or shown, and their sources (opened 2026-12-23)

| Line | Source |
|---|---|
| Cargo policy excludes loss caused by delay (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://cn.leman.com/media/lq5kz2jr/institute-cargo-clauses-a-01-01-2009.pdf |
| Trade disruption cover is for catastrophic delay, "not the ordinary bumps in the road" | Insurance Journal, 29 Sep 2022, https://www.insurancejournal.com/news/international/2022/09/29/687305.htm |
| Parametric cover pays cash once a delay passes its trigger (6, 8 or 10 days) | Marsh, https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html |
| Fewer than half of ships on time in October 2026 (46.6%) | Sea-Intelligence via Tradlinx, https://www.tradlinx.com/blog/posts/october-reliability-46-6-or-24-depending-on-the-measure |
| $24,000 extra; a stop of at least $180,000 (6 days at an assumed $30,000 a day) | `poc/steadpoc/economics.py`, tested in `poc/tests/test_worked_case.py`; assumptions, not data. With its share of the yearly costs a bridge is about $39,000 (deck slide 6) |
| About five bridges a year | `poc/steadpoc/annualcover.py`; simulated on public global averages; lanes differ (deck slide 5) |
| Polypropylene is used for cars and car parts | ICIS, 30 Mar 2020, about 1.1m tonnes, about 11% of European use, https://www.icis.com/explore/resources/news/2020/03/30/10488057/europe-pp-consumption-for-automotive-set-to-be-gloomy-for-2020 |
| Demo output | `poc/steadpoc/bridge.py`, run 2026-12-23; mock data |
| Team lines | Slide 9, as Udi supplied them |

## Before recording

1. Run the demo the day you record (`--video --no-pause` prints all four screens) and check
   section 4 against it.
2. If a newer Sea-Intelligence month is out, update the October caption here, in
   `video_script.md` and on slide 2 together.
3. Read it aloud once with a timer.
