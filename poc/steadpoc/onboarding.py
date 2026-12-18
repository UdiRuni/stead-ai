"""Onboarding: a free stoppage-risk check from a plant's own purchase orders.

SIMULATED. Backlog "AI across the swap and onboarding", slice (d); written up as the
"way in" of onboarding in docs/application/product_framework.md section 7b. A plant
(or its broker) shares an export of open purchase orders and its approved-materials
list; we return, per grade and lane, how often a delay would outrun the plant's
safety stock (simulated from public schedule data) and which distributors in a stock
feed hold that exact grade at the destination port.

What is public, what is invented, what is assumed:

PUBLIC (poc/data/schedule_reliability_monthly.csv, Sea-Intelligence press releases):
  monthly share of vessel arrivals on time and average delay of late arrivals,
  GLOBAL, not per lane. The lane only groups the orders and names the port.

INVENTED (ILLUSTRATIVE sample files, not any real plant, order or distributor):
  poc/data/sample_purchase_orders.csv, poc/data/sample_approved_materials.csv and
  the stock feed (default poc/data/sample_stock_feed.csv).

ASSUMED (the same model as `stockdays.py`, which this module reuses, not retypes):
  - a late arrival's delay is exponential around the month's published mean,
    whole days, at least 1; a delay equal to the stock does not stop the line;
  - one arrival is one shipment: order lines with the same grade, destination,
    vessel and arrival date are one arrival and share one delay; lines without a
    vessel name are separate arrivals (we cannot tell they share a ship);
  - the plant's safety stock per grade is the figure on its approved-materials
    list; when the list gives none, the `default_stock_days` passed in is used and
    the report says "assumed" on that row;
  - each arrival is judged on its own: two late arrivals of one grade at once
    (which drain one stock) are not combined (backlog item a3).

Rules the check follows, so it can only ever UNDERSTATE what a plant can swap:
  - identity is exact: producer, producing plant and grade code must match the
    approved list character for character (after trimming spaces). A near miss
    ("PP575P" against "PP 575P") is flagged for a person, never accepted;
  - a distributor counts only if it holds that exact identity at the destination
    port, and a whole arrival can be covered by ONE distributor (one swap has one
    counterparty, as in `matching.py`); lots are never added across distributors;
  - every order line ends in exactly one state: counted, skipped (closed,
    cancelled, already due, beyond the horizon) or left out (unreadable), each
    with a reason and its line number. Unreadable lines are left out, never guessed.

The stock feed is one snapshot. Stock on the day of a real delay will differ, so
"holds the grade" says where to ask, not that stock will be there.

Rule-based reading, not a trained model; no time saving is measured or claimed.

Run: (cd poc && python3 -m steadpoc.onboarding)
     (cd poc && python3 -m steadpoc.onboarding --on 2027-02-19 --recent 6 --csv out.csv)
Output is simulated, never a result.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from .backtest import DATA_FILE, Month, load_months
from .matching import Lot
from .stockdays import mean_stop_days, stop_share
from .stockfeed import parse_feed

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SAMPLE_ORDERS = DATA_DIR / "sample_purchase_orders.csv"
SAMPLE_APPROVED = DATA_DIR / "sample_approved_materials.csv"
SAMPLE_STOCK = DATA_DIR / "sample_stock_feed.csv"

DEFAULT_STOCK_DAYS = 5          # the worked case's thin stock; used only when the list has none

# Column names a plant's ERP export might use, mapped to ours. Compared after
# lower-casing and turning any run of spaces, dots, dashes or underscores into "_".
ORDER_COLUMNS = {
    "po_number": ("po_number", "po", "po_no", "purchase_order", "order", "order_number"),
    "po_line": ("po_line", "line", "line_no", "item", "po_item"),
    "producer": ("producer", "supplier", "manufacturer", "vendor"),
    "plant": ("plant", "producing_plant", "production_site", "site", "origin_plant"),
    "grade": ("grade", "grade_code", "material", "product", "material_code"),
    "origin_port": ("origin_port", "pol", "port_of_loading", "load_port", "origin"),
    "destination_port": ("destination_port", "pod", "port_of_discharge", "discharge_port",
                         "destination"),
    "teu": ("teu", "teus"),
    "eta": ("eta", "expected_arrival", "arrival_date", "eta_date"),
    "vessel": ("vessel", "vessel_name", "ship"),
    "status": ("status", "po_status", "line_status"),
}
ORDER_REQUIRED = ("po_number", "producer", "plant", "grade", "origin_port",
                  "destination_port", "teu", "eta")
APPROVED_REQUIRED = ("producer", "plant", "grade")

# Status words. A line is counted only when its status says the goods are still to come.
OPEN_STATUSES = frozenset({"open", "confirmed", "booked", "shipped", "in transit", "released"})
CLOSED_STATUSES = frozenset({"closed", "cancelled", "canceled", "received", "delivered",
                             "complete", "completed"})


# ---------------------------------------------------------------- data types

@dataclass(frozen=True)
class Identity:
    producer: str
    plant: str
    grade: str

    def __str__(self) -> str:
        return f"{self.producer} {self.plant} {self.grade}"


@dataclass(frozen=True)
class Approval:
    identity: Identity
    stock_days: int | None          # None: the list gives no figure for this grade


@dataclass(frozen=True)
class OrderLine:
    line: int                       # line number in the export file
    po: str                         # "PO-1/10"
    identity: Identity
    origin_port: str
    destination_port: str
    teu: int
    eta: date
    vessel: str                     # "" when the export does not say


@dataclass(frozen=True)
class LineNote:
    line: int
    po: str
    state: str                      # "skipped" or "left out"
    reason: str

    def __str__(self) -> str:
        who = f" ({self.po})" if self.po else ""
        return f"line {self.line}{who}: {self.state}, {self.reason}"


@dataclass(frozen=True)
class Arrival:
    """One vessel arrival of one grade at one port: the unit a delay hits."""
    identity: Identity
    origin_port: str
    destination_port: str
    eta: date
    vessel: str
    teu: int
    lines: tuple                    # OrderLine numbers merged into this arrival


@dataclass(frozen=True)
class Holder:
    distributor: str
    teu_free_now: int
    teu_free_later: int             # lots not yet free on the feed's snapshot date

    @property
    def teu(self) -> int:
        return self.teu_free_now + self.teu_free_later


@dataclass(frozen=True)
class Risk:
    """Simulated stop chance for one arrival with S days of stock, over the months used."""
    stop_share: float               # mean of the monthly shares
    lowest: float                   # lowest monthly share
    highest: float                  # highest monthly share
    stop_days: float                # expected stop days per arrival (share x days per stop)


@dataclass(frozen=True)
class GroupReport:
    identity: Identity
    origin_port: str
    destination_port: str
    arrivals: tuple
    stock_days: int
    stock_assumed: bool             # True: not on the plant's list, default used
    approved: bool
    near_misses: tuple              # approved identities that differ only in case/spaces
    risk: Risk
    holders: tuple                  # Holder, largest first

    @property
    def teu(self) -> int:
        return sum(a.teu for a in self.arrivals)

    @property
    def largest_arrival_teu(self) -> int:
        return max(a.teu for a in self.arrivals)

    @property
    def expected_stops(self) -> float:
        return self.risk.stop_share * len(self.arrivals)

    @property
    def expected_stop_days(self) -> float:
        return self.risk.stop_days * len(self.arrivals)

    def covered(self, now_only: bool = False) -> int:
        """Arrivals that some ONE distributor could cover in full (lots never added across)."""
        best = max(((h.teu_free_now if now_only else h.teu) for h in self.holders), default=0)
        return sum(1 for a in self.arrivals if a.teu <= best)

    @property
    def one_holder_covers(self) -> bool:
        """Some single distributor holds at least the largest arrival (all its lots)."""
        return self.covered() == len(self.arrivals)

    @property
    def verdict(self) -> str:
        n = len(self.arrivals)
        if not self.approved:
            return "not swappable until QA approves this exact grade"
        if not self.holders:
            return "no distributor in the feed holds this grade at the port"
        now, any_ = self.covered(now_only=True), self.covered()
        if now == n:
            return "one distributor holds enough for every arrival today"
        if any_ == 0:
            return "held, but no single distributor holds a whole arrival"
        text = f"one distributor holds enough for {now} of {n} arrival(s) today"
        if any_ > now:
            text += f", {any_} of {n} counting stock not yet free"
        return text


@dataclass
class Check:
    on: date
    months_used: tuple
    groups: list = field(default_factory=list)          # GroupReport, highest risk first
    notes: list = field(default_factory=list)           # LineNote
    counted_lines: int = 0
    unordered_approvals: tuple = ()                     # approved, no open order
    stock_snapshot: date | None = None
    stock_warnings: tuple = ()
    warnings: list = field(default_factory=list)        # file-level warnings (str)

    @property
    def arrivals(self) -> int:
        return sum(len(g.arrivals) for g in self.groups)

    @property
    def expected_stops(self) -> float:
        return sum(g.expected_stops for g in self.groups)

    @property
    def expected_stop_days(self) -> float:
        return sum(g.expected_stop_days for g in self.groups)

    def notes_in(self, state: str) -> list:
        return [n for n in self.notes if n.state == state]


class OnboardingError(ValueError):
    """A file cannot be read at all (missing columns, empty, unusable)."""


# ---------------------------------------------------------------- reading

def _col_key(text: str) -> str:
    return re.sub(r"[\s.\-_/]+", "_", text.strip().casefold()).strip("_")


def _loose(text: str) -> str:
    """Ignores case, spaces and punctuation. Used ONLY to flag near misses, never to accept."""
    return re.sub(r"[\W_]+", "", text.casefold())


def _rows(text: str) -> list:
    """(line number, cells) for each non-blank, non-comment line."""
    text = text.lstrip("\ufeff")
    kept = [(n, line) for n, line in enumerate(text.splitlines(), start=1)
            if line.strip() and not line.strip().startswith("#")]
    if not kept:
        return []
    cells = list(csv.reader(io.StringIO("\n".join(line for _, line in kept))))
    if len(cells) != len(kept):
        raise OnboardingError("a quoted value runs over more than one line; put each row on one line")
    return [(n, [c.strip() for c in row]) for (n, _), row in zip(kept, cells)]


def _map_header(cells: list, synonyms: dict, required: tuple, what: str, line: int) -> dict:
    keys = [_col_key(c) for c in cells]
    index: dict = {}
    for ours, names in synonyms.items():
        found = [i for i, k in enumerate(keys) if k in names]
        if len(found) > 1:
            raise OnboardingError(f"{what} line {line}: several columns mean '{ours}': "
                                  + ", ".join(cells[i] for i in found))
        if found:
            index[ours] = found[0]
    missing = [c for c in required if c not in index]
    if missing:
        raise OnboardingError(f"{what} line {line}: missing column(s) " + ", ".join(missing))
    return index


def _whole(text: str) -> int:
    if not text.isdigit():
        raise ValueError
    return int(text)


def read_approved(text: str) -> tuple:
    """Read an approved-materials list: producer, plant, grade, optional safety_stock_days.

    Raises OnboardingError for an unreadable file, a bad stock figure, or one
    identity listed twice with different stock (a person must say which is right).
    """
    rows = _rows(text)
    if not rows:
        raise OnboardingError("approved-materials list is empty")
    header_line, header = rows[0]
    synonyms = {"producer": ("producer", "supplier", "manufacturer"),
                "plant": ("plant", "producing_plant", "production_site"),
                "grade": ("grade", "grade_code", "material"),
                "stock": ("safety_stock_days", "stock_days", "safety_stock", "days_of_stock")}
    index = _map_header(header, synonyms, APPROVED_REQUIRED, "approved list", header_line)
    out: dict = {}
    for line, cells in rows[1:]:
        if len(cells) != len(header):
            raise OnboardingError(f"approved list line {line}: has {len(cells)} values, "
                                  f"the header has {len(header)}")
        ident = Identity(*(cells[index[c]] for c in APPROVED_REQUIRED))
        if not all((ident.producer, ident.plant, ident.grade)):
            raise OnboardingError(f"approved list line {line}: producer, plant and grade are all needed")
        stock = None
        if "stock" in index and cells[index["stock"]]:
            try:
                stock = _whole(cells[index["stock"]])
            except ValueError:
                raise OnboardingError(f"approved list line {line}: safety stock "
                                      f"'{cells[index['stock']]}' is not a whole number of days, "
                                      "0 or more") from None
        if ident in out and out[ident].stock_days != stock:
            raise OnboardingError(f"approved list line {line}: {ident} is listed twice with "
                                  "different safety stock")
        out[ident] = Approval(ident, stock)
    if not out:
        raise OnboardingError("approved-materials list has a header but no grades")
    return tuple(out.values())


def read_orders(text: str, on: date, horizon_days: int | None = None) -> tuple:
    """Read a purchase-order export. Returns (counted OrderLines, LineNotes, warnings).

    Never stops at a bad line: each line is counted, skipped or left out with a reason.
    Raises OnboardingError only when the file as a whole cannot be read.
    """
    if horizon_days is not None and horizon_days < 0:
        raise ValueError("horizon_days cannot be negative")
    rows = _rows(text)
    if not rows:
        raise OnboardingError("purchase-order export is empty")
    header_line, header = rows[0]
    index = _map_header(header, ORDER_COLUMNS, ORDER_REQUIRED, "orders", header_line)
    warnings = []
    if "status" not in index:
        warnings.append("the export has no status column: every line is read as open")
    if "vessel" not in index:
        warnings.append("the export has no vessel column: each line is its own arrival")
    used = set(index.values())
    ignored = [c or "(blank)" for i, c in enumerate(header) if i not in used]
    if ignored:
        warnings.append("ignored column(s): " + ", ".join(ignored))

    counted, notes, seen = [], [], {}
    for line, cells in rows[1:]:
        if len(cells) != len(header):
            notes.append(LineNote(line, "", "left out",
                                  f"has {len(cells)} values, the header has {len(header)}"))
            continue
        get = lambda c: cells[index[c]] if c in index else ""
        po_line = get("po_line")
        po = get("po_number") + (f"/{po_line}" if po_line else "")
        empty = [c for c in ORDER_REQUIRED if not get(c)]
        if empty:
            notes.append(LineNote(line, po, "left out", "empty " + ", ".join(empty)))
            continue
        # With a line column, an order line id must be unique. Without one, a PO may
        # have several lines, so only a row repeated in full counts as a duplicate.
        key = po if "po_line" in index else tuple(cells)
        if key in seen:
            notes.append(LineNote(line, po, "left out",
                                  f"same order line as line {seen[key]}; not counted twice"))
            continue
        seen[key] = line
        status = re.sub(r"\s+", " ", get("status").casefold())
        if status and status in CLOSED_STATUSES:
            notes.append(LineNote(line, po, "skipped", f"status '{get('status')}'"))
            continue
        if status and status not in OPEN_STATUSES:
            notes.append(LineNote(line, po, "left out",
                                  f"status '{get('status')}' is not one we know; a person checks it"))
            continue
        try:
            teu = _whole(get("teu"))
        except ValueError:
            notes.append(LineNote(line, po, "left out",
                                  f"teu '{get('teu')}' is not a whole number"))
            continue
        if teu == 0:
            notes.append(LineNote(line, po, "left out", "0 TEU"))
            continue
        try:
            eta_text = get("eta")
            if len(eta_text) != 10:
                raise ValueError
            eta = date.fromisoformat(eta_text)
        except ValueError:
            notes.append(LineNote(line, po, "left out",
                                  f"eta '{get('eta')}' is not a date (YYYY-MM-DD)"))
            continue
        if eta < on:
            notes.append(LineNote(line, po, "skipped",
                                  f"arrival {eta.isoformat()} is before {on.isoformat()}"))
            continue
        if horizon_days is not None and (eta - on).days > horizon_days:
            notes.append(LineNote(line, po, "skipped",
                                  f"arrival {eta.isoformat()} is beyond the {horizon_days}-day horizon"))
            continue
        counted.append(OrderLine(line, po, Identity(get("producer"), get("plant"), get("grade")),
                                 get("origin_port"), get("destination_port"), teu, eta,
                                 get("vessel")))
    return tuple(counted), tuple(notes), tuple(warnings)


def arrivals_of(lines) -> tuple:
    """Merge lines that share grade, destination, vessel and arrival date into one arrival.

    Lines without a vessel are never merged. The origin must agree as well: two loads
    from different ports on one named ship and date are kept apart, as we cannot tell.
    """
    merged: dict = {}
    single = []
    for ol in lines:
        if not ol.vessel:
            single.append(Arrival(ol.identity, ol.origin_port, ol.destination_port, ol.eta,
                                  "", ol.teu, (ol.line,)))
            continue
        key = (ol.identity, ol.origin_port, ol.destination_port, ol.vessel, ol.eta)
        merged.setdefault(key, []).append(ol)
    for (ident, origin, dest, vessel, eta), group in merged.items():
        merged_teu = sum(ol.teu for ol in group)
        single.append(Arrival(ident, origin, dest, eta, vessel, merged_teu,
                              tuple(ol.line for ol in group)))
    return tuple(sorted(single, key=lambda a: (a.eta, a.lines)))


# ---------------------------------------------------------------- the check

def usable_months(months, recent: int | None = None) -> tuple:
    usable = [m for m in months if isinstance(m, Month) and m.usable]
    if recent is not None:
        if recent < 1:
            raise ValueError("recent must be 1 or more months")
        usable = usable[-recent:]
    if not usable:
        raise OnboardingError("no month in the schedule file states an average delay")
    return tuple(usable)


def risk_for(stock_days: int, months) -> Risk:
    """Mean, lowest and highest monthly stop share, and expected stop days per arrival."""
    if not months:
        raise ValueError("need at least one month")
    shares = [stop_share(stock_days, m.on_time_share, m.mean_lateness_days) for m in months]
    days = [s * mean_stop_days(stock_days, m.mean_lateness_days) for s, m in zip(shares, months)]
    return Risk(sum(shares) / len(shares), min(shares), max(shares), sum(days) / len(days))


def holders_for(identity: Identity, port: str, lots) -> tuple:
    """Distributors holding this exact identity at this port, most TEU first, ties by name."""
    by: dict = {}
    for lot in lots:
        if (lot.producer, lot.plant, lot.grade) != (identity.producer, identity.plant,
                                                    identity.grade):
            continue
        if lot.port != port or lot.teu <= 0:
            continue
        now, later = by.get(lot.distributor, (0, 0))
        if lot.days_until_available == 0:
            now += lot.teu
        else:
            later += lot.teu
        by[lot.distributor] = (now, later)
    out = [Holder(d, now, later) for d, (now, later) in by.items()]
    return tuple(sorted(out, key=lambda h: (-h.teu, -h.teu_free_now, h.distributor)))


def check(orders: tuple, approvals: tuple, lots, months, on: date,
          default_stock_days: int = DEFAULT_STOCK_DAYS, notes: tuple = (),
          warnings: tuple = ()) -> Check:
    """Build the stoppage-risk check from read inputs. Deterministic; no random draws."""
    if (not isinstance(default_stock_days, int) or isinstance(default_stock_days, bool)
            or default_stock_days < 0):
        raise ValueError("default stock days must be a whole number, 0 or more")
    months = tuple(months)
    if not months:
        raise ValueError("need at least one month")
    approved = {a.identity: a for a in approvals}
    loose_index: dict = {}
    for ident in approved:
        loose_index.setdefault((_loose(ident.producer), _loose(ident.plant),
                                _loose(ident.grade)), []).append(ident)

    groups: dict = {}
    for arr in arrivals_of(orders):
        groups.setdefault((arr.identity, arr.origin_port, arr.destination_port), []).append(arr)

    reports = []
    risk_cache: dict = {}
    for (ident, origin, dest), arrs in groups.items():
        approval = approved.get(ident)
        if approval is not None and approval.stock_days is not None:
            stock, assumed = approval.stock_days, False
        else:
            stock, assumed = default_stock_days, True
        near = ()
        if approval is None:
            key = (_loose(ident.producer), _loose(ident.plant), _loose(ident.grade))
            near = tuple(sorted(loose_index.get(key, ()), key=str))
        if stock not in risk_cache:
            risk_cache[stock] = risk_for(stock, months)
        reports.append(GroupReport(ident, origin, dest, tuple(arrs), stock, assumed,
                                   approval is not None, near, risk_cache[stock],
                                   holders_for(ident, dest, lots)))
    reports.sort(key=lambda g: (-g.expected_stop_days, -g.teu, str(g.identity),
                                g.origin_port, g.destination_port))
    ordered = {o.identity for o in orders}
    unordered = tuple(sorted((a.identity for a in approvals if a.identity not in ordered), key=str))
    return Check(on, months, reports, list(notes), len(orders), unordered,
                 warnings=list(warnings))


def run_files(orders_path, approved_path, stock_path, on: date, months_path=DATA_FILE,
              recent: int | None = None, horizon_days: int | None = None,
              default_stock_days: int = DEFAULT_STOCK_DAYS) -> Check:
    """Read the three files and the schedule file, and build the check."""
    approvals = read_approved(Path(approved_path).read_text(encoding="utf-8"))
    orders, notes, warnings = read_orders(Path(orders_path).read_text(encoding="utf-8"), on,
                                          horizon_days)
    feed = parse_feed(Path(stock_path).read_text(encoding="utf-8"))
    if not feed.ok:
        raise OnboardingError("stock feed rejected: " + "; ".join(str(p) for p in feed.errors))
    months = usable_months(load_months(Path(months_path)), recent)
    result = check(orders, approvals, feed.lots, months, on, default_stock_days, notes, warnings)
    result.stock_snapshot = feed.snapshot_date
    result.stock_warnings = tuple(str(w) for w in feed.warnings)
    return result


# ---------------------------------------------------------------- output

def _pct(x: float) -> str:
    if x == 0:
        return "0%"
    if x < 0.001:
        return "<0.1%"
    return f"{x:.1%}" if x < 0.1 else f"{x:.0%}"


def _one_in(x: float) -> str:
    if x <= 0:
        return "never, on this model"
    n = 1 / x
    if n < 1.5:
        return "nearly every arrival"
    return f"about 1 in {round(n):,}"


def _holders_text(g: GroupReport) -> str:
    if not g.holders:
        return "none in the feed"
    parts = []
    for h in g.holders:
        later = f" (+{h.teu_free_later} later)" if h.teu_free_later else ""
        parts.append(f"{h.distributor} {h.teu_free_now} TEU{later}")
    return ", ".join(parts)


def render(c: Check) -> str:
    first, last = c.months_used[0].month, c.months_used[-1].month
    out = [
        "STOPPAGE-RISK CHECK (onboarding)",
        "SIMULATED from public, global schedule data; orders, approvals and stock are",
        "ILLUSTRATIVE (invented). Not a forecast, not a quote, nothing committed.",
        "",
        f"Orders read as of {c.on.isoformat()}. Delay model: {len(c.months_used)} month(s), "
        f"{first} to {last}",
        "(Sea-Intelligence, global vessel arrivals; not per lane).",
    ]
    if c.stock_snapshot:
        out.append(f"Stock feed snapshot {c.stock_snapshot.isoformat()}: where to ask, "
                   "not stock promised on the day.")
    out.append("")
    out.append(f"Open order lines counted: {c.counted_lines}, in {c.arrivals} arrival(s); "
               f"skipped {len(c.notes_in('skipped'))}, left out {len(c.notes_in('left out'))}.")
    if c.groups:
        out.append(f"Expected line stops on these orders (simulated): {c.expected_stops:.2f}, "
                   f"about {c.expected_stop_days:.1f} stop days in all.")
    out.append("")
    if not c.groups:
        out.append("No open order line could be counted, so there is nothing to rank.")
    for rank, g in enumerate(c.groups, start=1):
        stock = f"{g.stock_days} day(s)" + (" (assumed, not on the list)" if g.stock_assumed
                                            else " (plant's list)")
        out += [
            f"{rank}. {g.identity}, {g.origin_port} to {g.destination_port}",
            f"   Arrivals {len(g.arrivals)}, {g.teu} TEU (largest {g.largest_arrival_teu} TEU); "
            f"safety stock {stock}",
            f"   Chance one arrival stops the line: {_pct(g.risk.stop_share)} "
            f"({_one_in(g.risk.stop_share)}); months {_pct(g.risk.lowest)} to "
            f"{_pct(g.risk.highest)}",
            f"   Expected on these orders: {g.expected_stops:.2f} stops, "
            f"{g.expected_stop_days:.1f} stop days",
            f"   Holders at {g.destination_port}: {_holders_text(g)}",
            f"   Verdict: {g.verdict}",
        ]
        if g.near_misses:
            out.append("   Close to approved " + "; ".join(str(n) for n in g.near_misses)
                       + ": a person checks the spelling; never changed by us")
    if c.unordered_approvals:
        out += ["", "Approved, no open order counted: "
                + "; ".join(str(i) for i in c.unordered_approvals)]
    if c.notes:
        out += ["", "Lines not counted:"] + [f"  {n}" for n in c.notes]
    if c.warnings or c.stock_warnings:
        out += ["", "Warnings:"] + [f"  {w}" for w in (*c.warnings, *c.stock_warnings)]
    out += [
        "",
        "Assumptions: exponential delay around each month's published mean; one arrival",
        "judged on its own (two late arrivals of one grade are not combined); identity",
        "exact; one distributor per arrival. Every value here is simulated or invented.",
    ]
    return "\n".join(out)


CSV_COLUMNS = ("rank", "producer", "plant", "grade", "origin_port", "destination_port",
               "arrivals", "teu", "largest_arrival_teu", "stock_days", "stock_assumed",
               "approved", "stop_share", "stop_share_lowest", "stop_share_highest",
               "expected_stops", "expected_stop_days", "holders", "holders_teu",
               "arrivals_covered_now", "arrivals_covered", "one_holder_covers", "verdict")


def write_csv(c: Check, path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("# SIMULATED stoppage-risk check; invented orders and stock; not a result",))
        w.writerow(CSV_COLUMNS)
        for rank, g in enumerate(c.groups, start=1):
            w.writerow((rank, g.identity.producer, g.identity.plant, g.identity.grade,
                        g.origin_port, g.destination_port, len(g.arrivals), g.teu,
                        g.largest_arrival_teu, g.stock_days, g.stock_assumed, g.approved,
                        f"{g.risk.stop_share:.6f}", f"{g.risk.lowest:.6f}",
                        f"{g.risk.highest:.6f}", f"{g.expected_stops:.6f}",
                        f"{g.expected_stop_days:.6f}", len(g.holders),
                        sum(h.teu for h in g.holders), g.covered(now_only=True), g.covered(),
                        g.one_holder_covers, g.verdict))


def _date_arg(text: str) -> date:
    try:
        if len(text) != 10:
            raise ValueError
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a date (YYYY-MM-DD): {text!r}") from None


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Stoppage-risk check from a plant's open orders "
                                            "(SIMULATED, invented sample data).")
    p.add_argument("--orders", default=str(SAMPLE_ORDERS))
    p.add_argument("--approved", default=str(SAMPLE_APPROVED))
    p.add_argument("--stock-feed", default=str(SAMPLE_STOCK))
    p.add_argument("--months", default=str(DATA_FILE), help="schedule reliability file")
    p.add_argument("--on", type=_date_arg, default=date(2027, 2, 19),
                   help="read orders as of this date (default 2027-02-19, the sample "
                        "stock snapshot)")
    p.add_argument("--recent", type=int, help="use only the last N usable months")
    p.add_argument("--horizon", type=int, help="count only arrivals within N days")
    p.add_argument("--stock", type=int, default=DEFAULT_STOCK_DAYS,
                   help="safety stock days for grades the list gives none (assumed)")
    p.add_argument("--csv", help="also write the ranked table to this CSV file")
    a = p.parse_args(argv)
    try:
        c = run_files(a.orders, a.approved, a.stock_feed, a.on, a.months, a.recent,
                      a.horizon, a.stock)
    except (OnboardingError, ValueError, OSError) as e:
        print(f"cannot run the check: {e}", file=sys.stderr)
        return 2
    print(render(c))
    if a.csv:
        write_csv(c, a.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
