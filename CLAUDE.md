# stead.ai: shared rules for every agent working in this repo

stead.ai is a pre-seed venture: shared port stock that keeps factories running when their
inbound ships are late. We start with plants that make foam from TDI, a hazardous liquid they
cannot simply stockpile. About ten plants would share one stock at the destination port. We buy
delay early warning and size only the gap. A plant whose ship is too late draws what it is short
of, and sells the same number back when its own tanks land. The plants pay for a normal year; a
proposed cover pays an agreed sum for each day a line stops because that stock is empty. Lending
stock, with a long-stop cover on the return leg, is phase 2 (decided by Udi, 2026-12-23).
Team: Udi Bahat (CEO), Ronit Oren, PhD (CTO). First target: Lloyd's Lab Cohort 18
(applications open 9 Dec 2026, close 17 Jan 2027). Udi is also looking at other pre-seed
accelerators.

## The goal

Until 17 January 2027 there is one goal: stead.ai is accepted into Lloyd's Lab
Cohort 18. Reviewers score team, product and programme, and reward clear writing, a
short video and a deck of about 10 slides. `agents/LLOYDS_LAB_SCORECARD.md` holds the
criteria, our honest score on each, and every gap with its owner. Read it every run
and choose the work that closes the biggest gap you can close. Work that does not move
a score waits. Winning never justifies an untrue or unsourced claim: reviewers are
market experts, and one overclaim costs more than any gap.

Two agents run here every day, each in a fresh session with no memory:

- CEO/Product agent: charter in `agents/CEO_PRODUCT.md`
- CTO/DEV agent: charter in `agents/CTO_DEV.md`

The repo is the only memory. Read `agents/LOG.md` first, write to it last.

## What lives where

| Path | What | Who changes it |
|---|---|---|
| `docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx` | The short pitch deck, the main one. The simple deck and the overview slide are built by `tools/` | CEO agent, by pull request |
| `docs/brief/brief.json` | All text of the 2-page brief | CEO agent, by pull request |
| `docs/brief/build_brief.py` | Layout of the brief; builds the PDF | Either agent, by pull request |
| `docs/brief/stead.ai_Stock_Swap_Brief_2pages.pdf` | Built output, always rebuilt from brief.json | Never edited by hand |
| `docs/archive/` | Frozen originals, including the full deck | Nobody |
| `poc/` | Proof-of-concept code, tests and backlog | CTO agent, directly on main |
| `tools/check_docs.py` | House-rule checks for deck and brief | Either agent |
| `agents/LOG.md` | Shared run log, newest entry on top | Both, directly on main |
| `agents/LLOYDS_LAB_SCORECARD.md` | Lloyd's Lab criteria, our scores and gaps | CEO agent owns it, directly on main |
| `docs/application/` | Video script and draft application answers | CEO agent, by pull request |

## Approval rule

Udi approves every change to the pitch materials. Anything under `docs/` goes on a
branch and into a pull request; never push it to `main`. Keep at most one open pull
request per agent: if yours is still open, add to it instead of opening another.
POC code, the backlog and the log go straight to `main`, and only when all tests pass.

## House rules for the pitch materials

1. No em dashes, anywhere.
2. Never mention Lodestar. The early-warning layer is bought in or built here.
3. No Lloyd's capacity, approval, partner or customer is committed today. Never write
   or imply otherwise. The cover is always "proposed".
4. Illustrative figures are assumptions, not data, and are labelled as such. Output of
   `simulate.py`, `ownstock.py` and `sharedstock.py` in `poc/steadpoc` is simulated and must never
   be presented as a result.
5. Every factual claim has a source you opened and read today. If you cannot verify a
   claim, soften it or remove it; do not keep it on trust. No invented numbers.
6. Keep the limits honest: the "What we do not claim" section stays.
7. Do not claim that nobody else does this. Otonomi (with Marsh), FourKites and
   project44 are named competitors. The supported wording is "we found no one else who...".
8. The brief is exactly 2 pages. The short deck is at most 10 slides.
9. Keep the existing design. Change words and numbers, not layout, fonts or colours,
   unless Udi asked for a design change.
10. The worked case (10 tanks, $550,000, 26 days late, 20 days of stock, a draw of 2 tanks that
    costs $11,000 extra), the worked year (five weeks alone: $350,000 to $580,000, a stop about once
    a year; seven weeks alone: $220,000 to $240,000, once in 7 years; sharing: $200,000 to $210,000,
    once in 19) and the proposed cover (10 days a plant, $2M a group a year) are encoded in
    `poc/steadpoc/economics.py` (`DrawCase`) and `poc/steadpoc/sharedstock.py`, and tested in
    `poc/tests/test_worked_case.py`. Deck, brief and code must always agree. Change all three
    together or none.
11. TDI means the chemical, never the insurance: write "trade disruption insurance" in full. "Cover"
    is insurance; for material say "weeks of stock". EU rules do not forbid more than 100 tonnes of
    TDI on site, they add duties; a permit caps what one site holds. Never write that the law forbids it.
12. Always keep the comparison with a plant that acts alone, and say who does not need us: a plant with
    room for it all on its own site, one that can get a ship every week, and one that can nearly always
    find approved TDI by road in time. Nobody has joined, so write "would share", not "share".

## Git and pull requests in agent sessions

- Start of a run: attach the repo with push access (the add_repo tool), then
  `git clone https://github.com/UdiRuni/stead-ai` and work in the clone.
- Push with `git -c push.negotiate=true push origin BRANCH`. A "push negotiation
  failed" warning is harmless.
- `gh pr create`, `gh pr list` and `gh pr view` do not work here (no GraphQL). Use REST:
  - list open pull requests: `gh api "repos/UdiRuni/stead-ai/pulls?state=open"`
  - open one: `gh api repos/UdiRuni/stead-ai/pulls -f title="..." -f head=BRANCH -f base=main -f body="..."`
  - read review comments: `gh api repos/UdiRuni/stead-ai/pulls/N/comments` and
    `gh api repos/UdiRuni/stead-ai/issues/N/comments`
- Never merge a pull request and never force-push `main`.
- If a push or pull request is refused, do not work around it. Say so in your final
  report, with the exact error, and stop.

## Things no agent does

No applications, forms, emails, messages or posts. No contact with any company or
person. No spending. No change to repository visibility or settings. Research, write,
build, test and report only.

## Commands

```
pip install -r requirements.txt        # add --break-system-packages if pip asks
python3 -m pytest poc -q               # POC tests
(cd poc && python3 -m steadpoc.portstock)     # the demo: one late ship and one draw, mock data
(cd poc && python3 -m steadpoc.sharedstock)   # the worked year and the cover, simulated
(cd poc && python3 -m steadpoc)        # phase 2: simulated end-to-end stock loan
python3 docs/brief/build_brief.py      # rebuild the 2-pager from brief.json
python3 tools/check_docs.py            # house-rule checks on deck and brief
```

## Log format (`agents/LOG.md`, newest on top)

```
## YYYY-MM-DD  CEO/Product | CTO/DEV
- Did: what changed, with commit or pull request link
- Found: facts worth keeping, each with a source link
- For CEO / For CTO: anything the other agent must act on
- Needs Udi: decisions only he can make (or "nothing")
```
Keep entries short. When the log passes about 60 entries, fold the oldest into one
summary paragraph at the bottom.
