# stead.ai video, 2 minute 30 second cut

Asked for by Udi on 2026-12-13. CEO pass the same day: one story told once, plain words
for a reviewer outside shipping, and the Cohort 18 Theme 1 line ("predict and prevent")
said out loud. `video_script.md` stays as the long version (about 4 min 35 s). Udi
records; the agents do not produce video.

**The one idea a viewer must leave with:** when a ship is late, the same stock is often
already at the port; we find it before the line stops and make the swap safe, and the
one new risk in it is a cover we want to build with Lloyd's.

Spoken text: about 350 words, about 2 min 21 s at a calm 150 words a minute, which
leaves about 10 seconds for the pauses on the demo screen. Time it aloud. If it runs
over 2:30, cut the sentence marked [cut first] (21 words, about 8 seconds).

Rules for recording (from `CLAUDE.md`): say only what is written here. Never say or
show that any insurer, syndicate, distributor or customer is committed. Call the
long-stop cover "proposed". The demo runs on mock data; keep its first line,
"ILLUSTRATIVE CASE: assumptions, not data", in view for two seconds.

"Slide N" means the short deck, `docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx`
(or the same slide in the simple deck, if Udi picks that one for the form).

## 1. Hook (0:00 to 0:22). Udi on camera

> A car-parts factory in Europe is waiting for forty containers of plastic pellets.
> Twelve days before they are due, they are moved to a later ship. They will arrive eleven days
> late, and the plant has five days of stock. Yet the same pellets, from the same
> producer, may already be sitting in a warehouse at the port. I'm Udi Bahat, CEO of
> stead.ai. We keep factories running when shipping runs late.

Caption: "Illustrative case: polypropylene pellets for car parts. Assumptions, not data."

## 2. The gap (0:22 to 0:40). Slide 2, voice-over

> A standard cargo policy excludes loss caused by delay. Parametric delay cover pays an agreed amount, but the line still
> stops. And delay is common: in October, fewer than half of container ships arrived
> on time.

Caption: "Sea-Intelligence, October 2026: 46.6% on time."

## 3. What we do (0:40 to 0:50). Slide 3, voice-over

> Swaps exist between producers; we bring them to plants, insured. We predict and
> prevent: we spot the delay that will stop the line, find the same stock at the port,
> and make the swap safe.

## 4. The demo (0:50 to 1:55). Screen recording

Command, from the `poc` folder: `python3 -m steadpoc.demo` (or the video mode the CTO is
asked for below, once it exists). Large terminal font.

> Here is our proof of concept, on mock data. Two days late, then four: no alert,
> the stock covers it. Eleven days late: an alert. The line would stop for six
> days.
>
> Next, it checks the distributors' stock at the port and rejects every lot that is
> not an exact match. One lot fits, so the plant needs no new quality approval.
>
> Before the loan binds, it checks that the late containers belong to the plant and are
> pledged to no one else. [cut first]
>
> Then a one-page term sheet. The plant borrows the stock and the late containers repay
> it, or the plant buys it. The swap costs sixty-eight thousand
> dollars, against about a million dollars of stopped production.

Pause on: the ALERT line; the "chosen" line among the refused lots; the four collateral
pass lines (skip if the sentence was cut); the term sheet rows "Total" and "No action".

Caption: "Mock data. Assumptions, not data. Proposed cover; no capacity is committed."

## 5. For Lloyd's (1:55 to 2:07). Slide 5, voice-over

> For underwriters there is one new risk to price: the late containers coming back far
> later than agreed. That long-stop cover is proposed, and we want to word and price it
> with you.

## 6. Team and ask (2:07 to 2:30). Udi on camera

> Ronit Oren, our CTO, holds a PhD from Cornell and led product at Wix. I led risk
> products at PayPal. We both work on this full time. In the Lab we will extend our
> backtest with real vessel data and co-design the wording with underwriters and
> counsel, so that by Demo Day a lead syndicate can review it. Thank you.

End card, 3 seconds: "stead.ai. Insured stock swaps that keep factories running when
shipping runs late."

## What changed in the CEO pass, and why

| Change | Why |
|---|---|
| 2026-12-13: "plastic resin" became "a car-parts factory ... plastic pellets" | Udi asked for a more familiar example. Same product (polypropylene, as in the demo, deck, brief and `economics.py`), told in words anyone knows; car parts are one of its main uses in Europe (ICIS) |
| 2026-12-13, after the USP rewrite: "Swaps exist between producers; we bring them to plants, insured." opens section 3; the match line ends "so the plant needs no new quality approval"; "Insurance today does not stop that line", "with the reason on screen" and "In this example" cut to pay for it | Says the same four USPs as the form answer and the deck: stock before the stop, no new approval, safe for the lender (the [cut first] sentence), nothing moves at sea |
| "Boxes rolled" and "boxes" became "moved to a later ship" and "containers" | Shipping slang; a Lab reviewer may not know it |
| "Often the same resin ... is already in a warehouse" became "may already be sitting" | How much stock sits at each port is not yet measured; "often" was a claim we cannot back |
| New 10-second section 3, "We predict and prevent", with the three steps | Says Cohort 18 Theme 1 in the Lab's own words and gives the viewer a frame before the demo |
| The demo ends on the cost: $68,000 against about $1 million of stopped production | The number a viewer remembers. Both are worked-case assumptions ($1,080,000 = 6 days at an assumed $180,000 a day), so the caption says so |
| The demo voice no longer lists every refusal reason; the screen shows them | Saves about 10 seconds; the table is on screen anyway |
| "Every figure you saw is an assumption" moved from the underwriter section into captions | Frees 4 seconds and keeps the caveat on screen, where it is read |
| The 46.6% figure moved from the voice to a caption with its source | Shorter to say, and the source is visible |
| "Everything happens in port" dropped | Slide 4 makes the point; the video needed the time |

## Notes for the CTO (also in `agents/LOG.md`, For CTO)

1. **The term sheet shows a third premium number.** The demo's "Method estimate
   $17,230" (15% severity, `longstop.py`) is on screen next to the $16,000
   placeholder, while slide 5 and the brief now quote the cause-priced method, $2.5k to
   $5.2k (`longstopcause.py`). A reviewer who pauses the video sees three numbers for
   one premium. Please show the cause-priced figure (roll or cause unknown) in the
   demo's term sheet and the deal pack, with the same "assumptions, not a quote"
   label, or leave the method line out of the video mode. The $16,000 placeholder
   stays (house rule 10).
2. **A video mode for the demo**, e.g. `python3 -m steadpoc.demo --video`: four
   screens, each at most about 25 lines and 80 columns so it reads at a large font in
   1920 by 1080, Enter to advance. (1) the illustrative line and the three warning
   lines; (2) the match table with "chosen"; (3) the four collateral pass lines;
   (4) a short term sheet: parties, total cost with its split, the "No action" and
   "Swap" rows, and "What makes the return leg safe". Same mock data and labels as the
   full demo; the closing line "No Lloyd's capacity, insurer, distributor or customer is
   committed today" on the last screen.
3. **Wording on screen** to match the script and the decks: "annualized" to
   "annualised" (the materials use UK spelling). "Boxes" on screen is fine; the voice
   says containers.
4. **Deal pack, for the long version only:** the default `python3 -m steadpoc.dealpack`
   shows "2 missing" (backlog c4: built-in stock has no lot references). If the long
   video shows the pack, please give a default run with 0 missing, or tell us which
   command to film.

## Facts said or shown, and their sources

| Line | Source (opened 2026-12-13 unless stated) |
|---|---|
| Cargo policy excludes loss caused by delay (Clause 4.5) | Institute Cargo Clauses (A) 1/1/09, https://www.acerislaw.com/wp-content/uploads/2020/06/Cargo-Clauses-A.pdf |
| Parametric delay cover pays an agreed amount on a defined event | Reinsurance News, 9 Oct 2026, https://www.reinsurancene.ws/otonomi-tag-n-trac-solent-freight-services-launch-parametric-cargo-coverage/ ; Marsh, triggers of 6, 8 or 10 days of delay (opened 2026-12-11), https://www.marsh.com/en/industries/cargo/expertise/parametric-coverage-for-cargo-delay.html |
| Fewer than half of ships on time in October 2026 (46.6%) | WorldCargo News, 30 Nov 2026, https://www.worldcargonews.com/news/2026/11/schedule-reliability-drops-in-october-2026/ ; no November figure found on 2026-12-13 |
| $68,000 swap; about $1 million stopped (6 days at an assumed $180,000 a day) | `poc/steadpoc/economics.py`, tested in `poc/tests/test_worked_case.py`; assumptions, not data |
| Polypropylene is used for cars and car parts, and in food packaging | ICIS, 30 Mar 2020: "about 1.1m tonnes of polypropylene (PP) used for manufacturing of cars and car parts", about 11% of European PP use, https://www.icis.com/explore/resources/news/2020/03/30/10488057/europe-pp-consumption-for-automotive-set-to-be-gloomy-for-2020 |
| Demo output | `poc/steadpoc/demo.py`, re-run 2026-12-13; mock data and mock documents |
| Team lines | Slide 9 (Udi: lead PM for risk products at PayPal until November 2026; Ronit: PhD from Cornell, nearly six years leading product at Wix) |

## Before recording

1. Re-run the demo the day you record and check section 4 against the screen.
2. If a newer Sea-Intelligence month is out, update the October caption here, in
   `video_script.md` and on slide 2 together.
3. Read it aloud once with a timer.
