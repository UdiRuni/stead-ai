# stead.ai video, 2 minute 30 second cut

Asked for by Udi on 2026-12-13. A short version of `video_script.md`, which stays as
the long version (about 4 min 35 s). Same rules, same sources, fewer words. Udi
records it; the agents do not produce video.

Spoken text: about 345 words. At a calm 150 words a minute that is about 2 min 20 s,
which leaves about 10 seconds for the pauses on the demo screen. Time it aloud before
recording; if it runs over 2:30, cut the sentence marked [cut first] (21 words, about
8 seconds).

Rules for recording (from `CLAUDE.md`): say only what is written here. Never say or
show that any insurer, syndicate, distributor or customer is committed. Call the
long-stop cover "proposed". The demo runs on mock data; keep its first line,
"ILLUSTRATIVE CASE: assumptions, not data", in view for two seconds.

"Slide N" means the short deck, `docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx`.

## 1. Hook (0:00 to 0:25). Udi on camera

> A factory in Europe is waiting for forty containers of plastic resin. Twelve days
> before they are due, the boxes are rolled to a later ship. They will arrive eleven
> days late, and the plant holds five days of stock. Often the same resin, same
> producer, same grade, is already in a warehouse at the destination port. I'm Udi
> Bahat, CEO of stead.ai. We keep factories running when shipping runs late.

Caption: "Illustrative case. Assumptions, not data."

## 2. The gap (0:25 to 0:45). Slide 2, voice-over

> A standard cargo policy excludes loss caused by delay, even when an insured peril
> caused the delay. Parametric delay cover pays a pre-agreed amount, but the line
> still stops. And delay is common: in October 2026, fewer than half of
> container vessels arrived on time, according to Sea-Intelligence.

## 3. The demo (0:45 to 1:50). Screen recording

Command, from the `poc` folder: `python3 -m steadpoc.demo`. Large terminal font.

> Here is our proof of concept, on mock data. Two days late, four days late: no
> alert, because five days of stock cover it. Then eleven days late, and the engine
> alerts: the line would stop for six days.
>
> Next it reads distributor stock at the port and refuses every lot that is not a
> true substitute, with a reason: wrong grade, wrong port, wrong producing plant, too
> small, too late. One lot fits.
>
> Before the loan binds, it checks that the late boxes belong to the plant and are
> not pledged to anyone else. [cut first]
>
> Then a one-page term sheet. The plant borrows the stock, and when the late boxes
> land they repay the distributor. Or the plant simply buys it. Everything happens in
> port.

Pause on: the ALERT line; the "chosen" line among the refused lots; the four
collateral pass lines (skip if the sentence was cut); the term sheet section
"WHAT MAKES THE RETURN LEG SAFE".

Caption: "Mock data. Proposed cover; no capacity is committed."

## 4. For underwriters (1:50 to 2:05). Slide 5

> For underwriters there is one new risk to price: the late boxes arriving far later
> than agreed. That long-stop cover is proposed, and we want to word and price it
> with you. Every figure you saw is an assumption.

## 5. Team and ask (2:05 to 2:30). Udi on camera

> Ronit Oren, our CTO, has a PhD from Cornell and led product at Wix. I led risk
> products at PayPal. We both work on this full time. In the Lab we want to extend
> our backtest with real vessel arrivals and co-design the wording with underwriters
> and counsel, so that by Demo Day a lead syndicate can review it. Thank you.

End card, 3 seconds: "stead.ai. Insured stock swaps that keep factories running
through shipping delays."

## What was cut from the long version, and why

Left out to fit 2:30: Otonomi by name and the "complement" line, the three-step
"detect, match, make it safe" section (the demo shows it), digital container release
in Rotterdam, the TDI mitigation point for syndicates (it needs the deductible caveat,
which takes time to say honestly), the optional `--warning 3` segment, and the longer
team bios. All remain in `video_script.md` and the deck.

## Facts said out loud, and their sources (opened 2026-12-13)

| Line | Source |
|---|---|
| Cargo policy excludes loss caused by delay, "even though the delay be caused by a risk insured against" (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://www.acerislaw.com/wp-content/uploads/2020/06/Cargo-Clauses-A.pdf |
| Parametric delay cover "pays a pre-agreed amount on defined, measurable events" | Reinsurance News, 9 Oct 2026, https://www.reinsurancene.ws/otonomi-tag-n-trac-solent-freight-services-launch-parametric-cargo-coverage/ |
| Fewer than half of vessels on time in October 2026 (46.6%, Sea-Intelligence GLP issue 183) | WorldCargo News, 30 Nov 2026, https://www.worldcargonews.com/news/2026/11/schedule-reliability-drops-in-october-2026/ ; no November figure found on 2026-12-13 |
| Demo output | `poc/steadpoc/demo.py`, run 2026-12-13; mock data and mock documents |
| Team lines | Slide 9 (Udi: lead PM for risk products at PayPal until November 2026; Ronit: PhD from Cornell, nearly six years leading product at Wix) |

## Before recording

1. Re-run the demo the day you record and check section 3 against the screen.
2. If a newer Sea-Intelligence month is out, update the October line here, in
   `video_script.md` and on slide 2 together.
3. Read it aloud once with a timer.
