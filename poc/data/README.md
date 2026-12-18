# Data files

## schedule_reliability_monthly.csv

Global container liner schedule reliability, one row per data month, June 2024 to
September 2026 (28 months).

- Source: Sea-Intelligence press releases on its Global Liner Performance report. Each
  row carries the link to the release it was read from. Retrieved 2026-11-16.
- `on_time_pct`: share of vessel arrivals on time, as first published for that month.
- `avg_delay_late_days`: average delay of LATE vessel arrivals, in days. Empty for
  February to June 2025: the releases for those months do not state it, and we do not
  fill gaps by interpolation.
- These are vessel arrivals, not shipments or containers, and global, not a trade lane.
- Figures are as first published. Sea-Intelligence revises earlier months, so month on
  month changes quoted in later releases do not always chain.
- The pages were read through a text-extraction tool. Before any figure from this file
  goes into pitch material, open the linked release in a browser and check it.
- Licence: the press releases carry no licence or terms of use that we could find. We
  store only the two headline numbers per month, with attribution and a link. This is
  not the paid report or its data file (those may only be shared inside the
  subscribing company). If the repo is ever made public, review this file first.

## sample_stock_feed.csv

ILLUSTRATIVE stock feed in the proposed format (`poc/STOCK_FEED.md`). Every lot is
invented: the same seven lots as the demo's built-in stock, so the demo gives the same
match when it reads this file. It is not stock of any real distributor. Written by us,
free to share.

## sample_messy_feed.csv, sample_catalogue.csv, sample_aliases.csv

ILLUSTRATIVE inputs for `steadpoc.normalise` (the feed normaliser, 2026-12-11). The
messy list imitates the style of a spreadsheet export (semicolons, decimal commas,
tonnes, day-first dates, port codes, a title line, statuses, a total line); its lots,
the approved-materials catalogue and the approved aliases (approver "A. Reviewer") are
all invented. Not stock, approvals or staff of any real company. Written by us, free
to share.

## ports/los_angeles_long_beach.json

Port areas for `steadpoc.portcalls`: the six commercial anchorages of Los Angeles and
Long Beach (B, C, D, E, F, G) from 33 CFR 110.214, vertices copied as printed, with the
Federal Register 2025 amendment for F and G. Sources and read date are in the file.
US federal regulations are public domain. PARTIAL: no berth areas yet, so the file is
refused for a run (`python3 -m steadpoc.portcalls --check-port FILE` describes it).
Check every vertex against eCFR before a real run.

## ppi_thermoplastic_resins_monthly.csv

US Producer Price Index by Commodity: Chemicals and Allied Products: Thermoplastic
Resins and Plastics Materials, BLS series WPU06621201, index Dec 2003 = 100, monthly,
not seasonally adjusted, January 2019 to October 2026 (94 months).

- Source: U.S. Bureau of Labor Statistics, read on FRED,
  https://fred.stlouisfed.org/data/WPU06621201 (FRED last updated 2026-11-13).
  Retrieved 2026-11-28 through a text-extraction tool; values copied as printed, no
  gaps filled. Check against BLS before any figure goes into pitch material. BLS may
  revise recent months.
- Licence: BLS data are US government work, public domain. FRED asks that BLS be cited
  as the source.
- A PROXY for polypropylene: all thermoplastic resins, US producer prices, a monthly
  index. One European grade's spot price swings more, so shares of large falls read
  from this file are a floor. Used by `steadpoc.pricemoves`.

## sample_purchase_orders.csv, sample_approved_materials.csv

ILLUSTRATIVE inputs for `steadpoc.onboarding` (the stoppage-risk check, 2026-12-18).
The purchase-order export imitates an ERP export (its own column names, statuses,
lines on one vessel, a misspelt grade, a past arrival, an unreadable TEU). Orders,
vessels ("MV Example ..."), "Producer K" and its grades, the approvals and the safety
stock days are all invented. Not orders, approvals or stock policy of any real company.
Written by us, free to share.
