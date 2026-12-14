"""Deal pack: the papers one bound swap needs, filled from its term sheet, and each step's status.

MOCK TEMPLATES. Backlog item "AI across the swap", slice (c). Product framework 7b
says AI could fill a deal pack from one bound term sheet and chase what is late.
This module is the first, rule-based cut of that: it takes the demo's term sheet
(or, on short warning, its purchase sheet) and fills one record per paper, then
tracks each step against its due day.

What it is not:
- Not legal documents. Every template here is a PLACEHOLDER until counsel writes
  it; field lists are our guess at what each paper needs.
- Not a filing. Customs data go through a licensed declarant or forwarder, and cover
  is arranged under a broker or coverholder. Nothing is sent; no customs system,
  insurer, broker, bank or warehouse is connected.
- Not a time saving. Nothing here measures how long paperwork takes today or with
  this; do not quote one. What it does show: how many fields of each paper come
  straight from the term sheet, which ones a named person must supply, and which are
  missing data that stop a paper going out.
- Not a trained model: plain rules.

Each field is one of three kinds:
  FILLED   copied from the term sheet, the collateral check or the stock feed
  PERSON   supplied by a named party by design (signature, policy number, commodity
           code, guarantee); it never blocks the pack from being prepared
  MISSING  data that should come from our own records but is absent (for example a
           lot with no distributor reference); the paper cannot go out until it is in

Loan route steps, days relative to T (the late shipment's scheduled arrival):
  collateral     record of the collateral check (mock documents)          bind day
  agreement      swap agreement: loan and netted sale (placeholder)        bind day
  loss_payee     lender named loss payee on the plant's cargo policy       bind day
  bind           bind request for the proposed long-stop cover             bind day
  delivery_order lender's warehouse keeper releases the lots to the plant  T-1 (assumption)
  release        plant's declarant clears the lent stock, duty and VAT     T
  return         late boxes move under T1 to the lender's customs warehouse T+delay
  close          lender confirms the boxes; collateral and cover released   T+delay

Purchase route (short warning): sale, delivery_order, release. No loan, no
collateral check, no long stop, so no loss payee, bind, return or close.

Assumptions (not sourced, labelled where they print): the delivery order request
goes out 1 day before release (DO_LEAD_DAYS); 24 t per TEU (mock, as
`steadpoc.collateral`); every party name, reference and lot is invented.

Run:  (cd poc && python3 -m steadpoc.dealpack)
      (cd poc && python3 -m steadpoc.dealpack --today -8 --done collateral,agreement)
      (cd poc && python3 -m steadpoc.dealpack --stock-feed data/sample_stock_feed.csv --arrival 2027-03-01)
      (cd poc && python3 -m steadpoc.dealpack --warning 3)       purchase route pack
      (cd poc && python3 -m steadpoc.dealpack --html out/dealpack.html)
"""
import argparse
import sys
from dataclasses import dataclass, replace
from datetime import date, timedelta
from html import escape
from pathlib import Path
from typing import Iterable

from .demo import (_CSS, BANNER, COLLATERAL_CASES, NO_CAPACITY, PLANT, TEMPORARY_STORAGE_LIMIT_DAYS,
                   TONNES_PER_TEU, Demo, PurchaseSheet, TermSheet, _days, build_demo,
                   decision_day, day, method_estimate, usd)
from .economics import SwapCase
from .matching import Lot
from .purchase import PurchaseCase
from .stockfeed import FeedError, load_feed

FILLED, PERSON, MISSING = "filled", "person", "missing"
KINDS = (FILLED, PERSON, MISSING)

LOAN, PURCHASE_ROUTE = "loan", "purchase"
DO_LEAD_DAYS = 1                 # ASSUMPTION: delivery order request a day before release
PLACEHOLDER = "PLACEHOLDER template, until counsel writes it"
PACK_BANNER = ("MOCK DEAL PACK: placeholder templates filled from an illustrative {source}. "
               "Nothing is sent or filed; no customs, insurer, broker, bank or warehouse system "
               "is connected. No time saving is measured or claimed.")
SOURCES = {"loan": "term sheet", "purchase": "purchase sheet"}

# who acts; invented or generic, never a real firm
STEAD = "stead.ai"
LENDER_KEEPER = "the lender's customs warehouse keeper"
SELLER_KEEPER = "the seller's customs warehouse keeper"
DECLARANT = "the plant's licensed declarant or forwarder"
CARGO_INSURER = "the plant's cargo insurer"
BROKER = "a broker or coverholder"

# states of a step, in the order the screen explains them
DONE, FAILED, BLOCKED, WAITING, NEEDS_INPUT, READY = (
    "done", "failed", "blocked", "waiting", "needs input", "ready")


@dataclass(frozen=True)
class Field:
    label: str
    value: str | None = None
    kind: str = FILLED
    who: str = ""              # who supplies a PERSON or MISSING field

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"unknown field kind {self.kind!r}")
        if self.kind == FILLED and (self.value is None or not str(self.value).strip()):
            raise ValueError(f"field {self.label!r} is marked filled but has no value")
        if self.kind != FILLED and not self.who:
            raise ValueError(f"field {self.label!r} needs to say who supplies it")

    def shown(self) -> str:
        if self.kind == FILLED:
            return self.value
        if self.kind == PERSON:
            return f"[to be supplied by {self.who}]" + (f" {self.value}" if self.value else "")
        return f"MISSING: {self.who} to supply" + (f" ({self.value})" if self.value else "")


def filled(label: str, value) -> Field:
    return Field(label, str(value), FILLED)


def person(label: str, who: str, note: str | None = None) -> Field:
    return Field(label, note, PERSON, who)


def missing(label: str, who: str, note: str | None = None) -> Field:
    return Field(label, note, MISSING, who)


@dataclass(frozen=True)
class Step:
    key: str
    title: str
    by: str                     # who acts
    to: str                     # who receives
    due: int                    # day relative to T
    fields: tuple[Field, ...]
    after: tuple[str, ...] = ()  # steps that must be done first
    stop: str | None = None     # set when the step cannot succeed (a failed check)
    if_late: str = ""           # what happens if it is not done by its due day
    template: str = PLACEHOLDER

    @property
    def missing(self) -> tuple[Field, ...]:
        return tuple(f for f in self.fields if f.kind == MISSING)

    def count(self, kind: str) -> int:
        return sum(1 for f in self.fields if f.kind == kind)


@dataclass(frozen=True)
class DealPack:
    route: str
    booking: str
    steps: tuple[Step, ...]
    arrival: date | None = None

    def __post_init__(self):
        if self.route not in SOURCES:
            raise ValueError(f"unknown route {self.route!r}")
        keys = [s.key for s in self.steps]
        if len(set(keys)) != len(keys):
            raise ValueError("step keys must be unique")
        seen: set[str] = set()
        for s in self.steps:           # prerequisites must come earlier: no cycles
            unknown = [k for k in s.after if k not in seen]
            if unknown:
                raise ValueError(f"step {s.key!r} depends on {unknown}, which do not come before it")
            seen.add(s.key)

    @property
    def source(self) -> str:
        return SOURCES[self.route]

    @property
    def banner(self) -> str:
        return PACK_BANNER.format(source=self.source)

    def step(self, key: str) -> Step:
        for s in self.steps:
            if s.key == key:
                return s
        raise KeyError(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(s.key for s in self.steps)

    def count(self, kind: str) -> int:
        return sum(s.count(kind) for s in self.steps)

    @property
    def field_total(self) -> int:
        return sum(len(s.fields) for s in self.steps)


# ---------- building the pack ----------

def _tonnes(teu: int) -> str:
    return f"{teu * TONNES_PER_TEU:,} t (mock, {TONNES_PER_TEU} t per TEU)"


def _lot_free_day(lot: Lot, match_day: int) -> int:
    return match_day + lot.days_until_available


def _lot_refs(lots: Iterable[Lot], who: str) -> Field:
    lots = tuple(lots)
    if not lots:
        return missing("Lot references", who, "no lots on the sheet")
    absent = [i + 1 for i, lot in enumerate(lots) if not lot.lot_id.strip()]
    if absent:
        which = ", ".join(f"lot {i}" for i in absent)
        return missing("Lot references", who, f"no distributor reference for {which} of {len(lots)}")
    ids = [lot.lot_id.strip() for lot in lots]
    if len(set(ids)) != len(ids):
        return missing("Lot references", who, "the same reference appears twice")
    return filled("Lot references", "; ".join(f"{lot.lot_id.strip()} ({lot.teu} TEU)" for lot in lots))


def _do_due(lots: Iterable[Lot], match_day: int) -> int:
    """Delivery order request: DO_LEAD_DAYS before T, but not before the last lot is
    free, and never after T."""
    latest_free = max((_lot_free_day(lot, match_day) for lot in lots), default=match_day)
    return min(0, max(-DO_LEAD_DAYS, latest_free))


def _lots_free(lots: Iterable[Lot], match_day: int, arrival: date | None) -> str:
    parts = []
    for lot in lots:
        free = _lot_free_day(lot, match_day)
        parts.append(f"{lot.teu} TEU " + ("in bond now" if lot.days_until_available == 0
                                          else f"free from {day(free, arrival)}"))
    return "; ".join(parts)


def loan_pack(sheet: TermSheet, arrival: date | None = None) -> DealPack:
    """Every paper of a bound loan, filled from its term sheet."""
    if not isinstance(sheet, TermSheet):
        raise TypeError("loan_pack needs a TermSheet")
    if not sheet.lots:
        raise ValueError("the term sheet has no lots")
    c, s, cv, r = sheet.case, sheet.schedule, sheet.cover, sheet.collateral
    ls = cv.pricing
    ret = sheet.return_day
    lender, goods = sheet.lender, sheet.goods
    stock_out = c.safety_stock_days
    late_bind = (f"After {day(s.bind, arrival)} the loan does not bind on the brief's timeline; "
                 f"buying the lots outright may still work (steadpoc.leadtime)")

    # 1. collateral check record
    if r is None:
        col_fields = (missing("Documents checked", STEAD, "no collateral check on the term sheet"),)
        col_stop = None
    else:
        col_fields = (filled("Documents checked", ", ".join(r.doc_refs or (r.doc_ref,))),) + tuple(
            filled(f.check, f"{'pass' if f.passed else 'FAIL'}: {f.detail}") for f in r.findings) + (
            filled("Checked at", f"{day(s.bind, arrival)}, mock documents, no register connected"),)
        col_stop = None if r.binds else "collateral check failed: " + "; ".join(r.reasons)
    steps = [Step("collateral", "Collateral check record", STEAD, "lender and underwriter", s.bind,
                  col_fields, stop=col_stop, if_late=late_bind,
                  template="Record of the proposed check (steadpoc.collateral), not a legal opinion")]

    # 2. swap agreement
    steps.append(Step("agreement", "Swap agreement: loan of stock, repaid in kind (netted sale)",
                      f"the plant and {lender}", "both parties", s.bind, (
        filled("Lender", f"{lender}, distributor holding bonded stock in {sheet.port}"),
        filled("Borrower", f"{PLANT} (invented), consignee on booking {sheet.booking}"),
        filled("Goods", f"{sheet.teu} TEU of {goods}"),
        filled("Agreed value", f"{usd(c.notional_usd)} (assumption)"),
        filled("Stock released", day(0, arrival)),
        filled("Repaid with", f"booking {sheet.booking}, same producer, plant and grade code, "
                              f"expected {day(ret, arrival)}"),
        filled("Long-stop date", f"{day(ls.long_stop_day, arrival)} (assumption)"),
        filled("Lender's yield", usd(c.lender_yield_usd)),
        filled("stead.ai fee", f"{usd(c.fee_usd)} ({c.fee_rate:.1%} of value)"),
        person("Governing law and netted-sale wording", "counsel", "(open legal point)"),
        person("Signatures", f"the plant and {lender}"),
    ), after=("collateral",), if_late=late_bind))

    # 3. loss payee endorsement
    doc_refs = ", ".join(r.doc_refs or (r.doc_ref,)) if r is not None else None
    steps.append(Step("loss_payee", "Loss payee endorsement request", "the plant, through its broker",
                      CARGO_INSURER, s.bind, (
        filled("Insured", f"{PLANT} (invented)"),
        person("Cargo policy number", "the plant's broker", "(held at onboarding)"),
        filled("Loss payee", lender),
        filled("Shipment", f"booking {sheet.booking} on {cv.vessel}"),
        filled("Transport documents", doc_refs) if doc_refs
        else missing("Transport documents", "the plant", "no documents on the term sheet"),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        filled("Interest", f"{usd(c.notional_usd)} agreed value (assumption)"),
        filled("Period", f"from {day(s.bind, arrival)} until the boxes reach the lender, expected "
                         f"{day(ret, arrival)}"),
    ), after=(), if_late=late_bind))

    # 4. bind request for the long stop
    bind_stop = None if cv.decision.accepted else "accumulation limit: " + "; ".join(cv.decision.reasons)
    steps.append(Step("bind", "Bind request: long-stop cover (proposed)", STEAD, BROKER, s.bind, (
        person("Broker or coverholder", "stead.ai", "(none named; no insurer is committed)"),
        filled("Beneficiary", f"{lender}, the lender"),
        filled("Agreed value", f"{usd(ls.agreed_value_usd)} (assumption)"),
        filled("Shipment", f"booking {sheet.booking} on {cv.vessel}"),
        filled("Expected return", day(ret, arrival)),
        filled("Long-stop date", f"{day(ls.long_stop_day, arrival)}, "
                                 f"{_days(ls.long_stop_day - ret)} after the expected return"),
        filled("Premium", f"{usd(c.premium_usd)} PLACEHOLDER; "
                          f"{method_estimate(c, ls.long_stop_day, -s.bind, sheet.delay_cause).short()}, "
                          f"not a quote"),
        filled("Vessel exposure", f"{usd(cv.on_vessel_usd)} on {cv.vessel} against a "
                                  f"{usd(cv.limits.per_vessel_usd)} per-vessel limit (assumption)"),
        filled("Collateral", "passed on mock documents" if r is not None and r.binds
               else "not passed"),
    ), after=("collateral", "agreement", "loss_payee"), stop=bind_stop, if_late=late_bind))

    # 5. delivery order request
    do_due = _do_due(sheet.lots, s.match)
    steps.append(Step("delivery_order", "Delivery order request", lender, LENDER_KEEPER, do_due, (
        _lot_refs(sheet.lots, lender),
        filled("Lots free", _lots_free(sheet.lots, s.match, arrival)),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        filled("Release to", f"{PLANT} (invented), for clearance in its own name"),
        filled("Release on", day(0, arrival)),
        person("Collecting haulier", "the plant"),
    ), after=("bind",), if_late=(f"Release slips past T; the plant's stock runs out at "
                                 f"{day(stock_out, arrival)} and the line stops after that")))

    # 6. customs release of the lent stock
    steps.append(Step("release", "Customs release of the lent stock", DECLARANT, "customs", 0, (
        filled("Declarant for", f"{PLANT} (invented), importer of record"),
        filled("Procedure", "release for free circulation in the plant's name; duty and VAT paid once"),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        _lot_refs(sheet.lots, lender),
        person("Commodity code", "the declarant", "(classified by the declarant)"),
        person("Declaration and payment", "the declarant"),
    ), after=("delivery_order",), if_late=(f"The plant's stock runs out at {day(stock_out, arrival)}; "
                                           f"each day after that the line stops")))

    # 7. return leg: T1 and customs-warehouse entry
    storage_end = ret + TEMPORARY_STORAGE_LIMIT_DAYS
    steps.append(Step("return", "Return leg: customs transit (T1) to the lender's customs warehouse",
                      DECLARANT, f"customs and {LENDER_KEEPER}", ret, (
        filled("Shipment", f"booking {sheet.booking} on {cv.vessel}"),
        filled("Transport documents", doc_refs) if doc_refs
        else missing("Transport documents", "the plant", "no documents on the term sheet"),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        filled("From", f"temporary storage at {sheet.port}, boxes expected {day(ret, arrival)}"),
        filled("To", f"customs warehouse of {lender}, {sheet.port}; not cleared by the plant, "
                     f"duty and VAT stay suspended"),
        filled("Temporary storage ends", f"{day(storage_end, arrival)} at the latest "
                                         f"({TEMPORARY_STORAGE_LIMIT_DAYS} days, the brief's limit)"),
        person("Transit guarantee, if required", "the declarant"),
        person("Warehouse authorisation reference", lender),
    ), after=("release",), if_late=(f"Boxes may wait in temporary storage until "
                                    f"{day(storage_end, arrival)}; past the long stop at "
                                    f"{day(ls.long_stop_day, arrival)} the cover pays the lender")))

    # 8. close
    steps.append(Step("close", "Loan closed: boxes received, collateral and cover released", lender,
                      f"{STEAD}, the plant and the underwriter", ret, (
        filled("Received", f"{sheet.teu} TEU, booking {sheet.booking}, same producer, plant and grade"),
        filled("Collateral released", doc_refs or "documents on the term sheet"),
        filled("Cover ends", f"long-stop cover for booking {sheet.booking} ends, no claim"),
        person("Receipt", lender),
    ), after=("return",), if_late=(f"The long stop at {day(ls.long_stop_day, arrival)} is the backstop")))
    return DealPack(LOAN, sheet.booking, tuple(steps), arrival)


def purchase_pack(sheet: PurchaseSheet, arrival: date | None = None) -> DealPack:
    """The papers when the plant buys the lots outright (too little warning for the loan)."""
    if not isinstance(sheet, PurchaseSheet):
        raise TypeError("purchase_pack needs a PurchaseSheet")
    if not sheet.lots:
        raise ValueError("the purchase sheet has no lots")
    c, p = sheet.case, sheet.purchase
    order_day = -sheet.warning_days
    stock_out = c.safety_stock_days
    goods = sheet.goods
    steps = [
        Step("sale", "Sale contract: plant buys the lots", f"the plant and {sheet.seller}",
             "both parties", order_day, (
                 filled("Seller", f"{sheet.seller}, distributor holding bonded stock in {sheet.port}"),
                 filled("Buyer", f"{PLANT} (invented)"),
                 filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
                 filled("Price", f"{usd(c.notional_usd)} (assumption; spot premium "
                                 f"{usd(p.spot_premium_usd)})"),
                 filled("stead.ai fee", usd(p.purchase_fee_usd)),
                 filled("Delivery", f"in bond at {sheet.port}, released by {day(0, arrival)}"),
                 person("Payment terms", "the plant and the seller"),
                 person("Signatures", f"the plant and {sheet.seller}"),
             ), if_late=(f"A purchase is assumed to need {_days(sheet.purchase_days)} from order to "
                         f"release (not sourced); a later order may miss T")),
    ]
    steps.append(Step("delivery_order", "Delivery order request", sheet.seller, SELLER_KEEPER,
                      max(order_day, _do_due(sheet.lots, order_day)), (
        _lot_refs(sheet.lots, sheet.seller),
        filled("Lots free", _lots_free(sheet.lots, order_day, arrival)),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        filled("Release to", f"{PLANT} (invented), for clearance in its own name"),
        filled("Release on", day(0, arrival)),
        person("Collecting haulier", "the plant"),
    ), after=("sale",), if_late=(f"Release slips past T; the plant's stock runs out at "
                                 f"{day(stock_out, arrival)}")))
    steps.append(Step("release", "Customs release of the bought stock", DECLARANT, "customs", 0, (
        filled("Declarant for", f"{PLANT} (invented), importer of record"),
        filled("Procedure", "release for free circulation in the plant's name"),
        filled("Goods", f"{sheet.teu} TEU of {goods}, {_tonnes(sheet.teu)}"),
        _lot_refs(sheet.lots, sheet.seller),
        person("Commodity code", "the declarant", "(classified by the declarant)"),
        person("Declaration and payment", "the declarant"),
    ), after=("delivery_order",), if_late=(f"The plant's stock runs out at {day(stock_out, arrival)}; "
                                           f"each day after that the line stops")))
    return DealPack(PURCHASE_ROUTE, sheet.booking, tuple(steps), arrival)


def pack_for(d: Demo) -> DealPack | None:
    """The deal pack of a demo run, or None when nothing was bound or bought."""
    if d.term_sheet is not None:
        return loan_pack(d.term_sheet, d.arrival)
    if d.purchase_sheet is not None:
        return purchase_pack(d.purchase_sheet, d.arrival)
    return None


# ---------- tracking ----------

@dataclass(frozen=True)
class Status:
    step: Step
    state: str
    late_days: int          # days past due and not done; 0 if on time or done
    detail: str

    @property
    def late(self) -> bool:
        return self.late_days > 0


def _check_day(today) -> int:
    if isinstance(today, bool) or not isinstance(today, int):
        raise ValueError("today must be a whole number of days relative to T")
    return today


def track(pack: DealPack, today: int, done: Iterable[str] = ()) -> tuple[Status, ...]:
    """Each step's state on `today` (days relative to T), given the steps already done.

    Raises ValueError for an unknown step, a step marked done before its prerequisites,
    or a failed step marked done."""
    today = _check_day(today)
    done = set(done)
    unknown = done - set(pack.keys)
    if unknown:
        raise ValueError(f"unknown steps marked done: {sorted(unknown)}")
    state_of: dict[str, str] = {}
    out = []
    for s in pack.steps:
        if s.key in done:
            if s.stop:
                raise ValueError(f"step {s.key!r} cannot be done: {s.stop}")
            open_before = [k for k in s.after if k not in done]
            if open_before:
                raise ValueError(f"step {s.key!r} marked done before {open_before}")
            state, detail = DONE, ""
        elif s.stop:
            state, detail = FAILED, s.stop
        elif any(state_of[k] in (FAILED, BLOCKED) for k in s.after):
            bad = [k for k in s.after if state_of[k] in (FAILED, BLOCKED)]
            state, detail = BLOCKED, "cannot go ahead: " + ", ".join(bad) + " did not succeed"
        elif any(state_of[k] != DONE for k in s.after):
            state, detail = WAITING, "waiting for " + ", ".join(k for k in s.after if state_of[k] != DONE)
        elif s.missing:
            state, detail = NEEDS_INPUT, "; ".join(f.shown() for f in s.missing)
        else:
            state, detail = READY, f"ready for {s.by}"
        if state == WAITING and s.missing:
            detail += "; also " + "; ".join(f.shown() for f in s.missing)
        state_of[s.key] = state
        late = max(0, today - s.due) if state != DONE else 0
        out.append(Status(s, state, late, detail))
    return tuple(out)


def chase(statuses: Iterable[Status], today: int) -> list[str]:
    """Plain lines: who to chase today, for steps late or due today and not done.
    A step that is waiting points at the first open step it waits on."""
    today = _check_day(today)
    statuses = tuple(statuses)
    by_key = {st.step.key: st for st in statuses}
    lines = []
    for st in statuses:
        s = st.step
        if st.state in (DONE,) or today < s.due:
            continue
        when = f"{_days(st.late_days)} late" if st.late else "due today"
        if st.state in (FAILED, BLOCKED):
            lines.append(f"{s.title}: {when}, cannot go ahead ({st.detail}). {s.if_late}")
            continue
        if st.state == WAITING:
            first = next(k for k in s.after if by_key[k].state != DONE)
            blocker = by_key[first]
            while blocker.state == WAITING:
                nxt = next(k for k in blocker.step.after if by_key[k].state != DONE)
                blocker = by_key[nxt]
            lines.append(f"{s.title}: {when}, waiting on {blocker.step.title.lower()}; "
                         f"chase {blocker.step.by}. {s.if_late}")
            continue
        if st.state == NEEDS_INPUT:
            lines.append(f"{s.title}: {when}, needs input ({st.detail}). {s.if_late}")
            continue
        lines.append(f"{s.title}: {when}, ready; chase {s.by}. {s.if_late}")
    return [line.strip().rstrip(".") + "." for line in lines]


# ---------- rendering ----------

def summary_line(pack: DealPack) -> str:
    n = pack.field_total
    return (f"{len(pack.steps)} papers, {n} fields: {pack.count(FILLED)} filled from the {pack.source}, "
            f"{pack.count(PERSON)} for a named person, {pack.count(MISSING)} missing")


def render_text(pack: DealPack, today: int | None = None, done: Iterable[str] = ()) -> str:
    done = tuple(done)
    route = "loan" if pack.route == LOAN else "purchase (too little warning for the loan)"
    out = [pack.banner, "", f"DEAL PACK, booking {pack.booking}, {route} route",
           summary_line(pack), ""]
    statuses = track(pack, today, done) if today is not None else None
    for i, s in enumerate(pack.steps, 1):
        head = f"{i}. {s.title.upper()}  (due {day(s.due, pack.arrival)}; {s.by} to {s.to})"
        out.append(head)
        out.append(f"   {s.template}")
        if statuses:
            st = statuses[i - 1]
            out.append(f"   STATUS: {st.state}" + (f", {_days(st.late_days)} late" if st.late else "")
                       + (f" ({st.detail})" if st.detail else ""))
        elif s.stop:
            out.append(f"   STATUS: failed ({s.stop})")
        width = max(len(f.label) for f in s.fields) if s.fields else 0
        out += [f"   {f.label:<{width}}  {f.shown()}" for f in s.fields]
        out.append("")
    if statuses is not None:
        lines = chase(statuses, today)
        out.append(f"CHASE ON {day(today, pack.arrival)}" + ("" if lines else ": nothing late or due"))
        out += [f"   - {line}" for line in lines]
        out.append("")
    out.append(NO_CAPACITY)
    return "\n".join(out)


def render_html(pack: DealPack, today: int | None = None, done: Iterable[str] = ()) -> str:
    """One self-contained page: no scripts, no external files."""
    e = escape
    done = tuple(done)
    statuses = track(pack, today, done) if today is not None else None
    h = ["<!doctype html>", '<html lang="en"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>stead.ai deal pack (mock)</title>", f"<style>{_CSS}</style></head><body><main>",
         f'<p class="banner">{e(BANNER)}</p>', f'<p class="banner">{e(pack.banner)}</p>',
         f"<h1>Deal pack, booking {e(pack.booking)}</h1>",
         f"<p>{e(pack.route.capitalize())} route. {e(summary_line(pack))}.</p>"]
    for i, s in enumerate(pack.steps, 1):
        h.append(f'<h2>{i}. {e(s.title)}</h2><div class="sheet">'
                 f"<p>Due {e(day(s.due, pack.arrival))}; {e(s.by)} to {e(s.to)}. <em>{e(s.template)}</em></p>")
        if statuses:
            st = statuses[i - 1]
            late = f", {_days(st.late_days)} late" if st.late else ""
            more = f" ({e(st.detail)})" if st.detail else ""
            h.append(f"<p><strong>Status: {e(st.state)}{e(late)}</strong>{more}</p>")
        h.append("<table><tr><th>Field</th><th>Value</th></tr>")
        for f in s.fields:
            cls = ' class="alert"' if f.kind == MISSING else ""
            h.append(f"<tr{cls}><td>{e(f.label)}</td><td>{e(f.shown())}</td></tr>")
        h.append("</table></div>")
    if statuses is not None:
        lines = chase(statuses, today)
        h.append(f"<h2>Chase on {e(day(today, pack.arrival))}</h2>")
        h.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in lines) + "</ul>" if lines
                 else "<p>Nothing late or due.</p>")
    h.append(f'<p class="foot">{e(NO_CAPACITY)}</p></main></body></html>')
    return "\n".join(h)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m steadpoc.dealpack",
                                 description="Fill the mock deal pack of the demo swap and track it.")
    ap.add_argument("--delay", type=int, help="days late (default: the worked case, 11)")
    ap.add_argument("--stock-days", type=int, help="plant safety stock in days (default: 5)")
    ap.add_argument("--arrival", type=date.fromisoformat, help="scheduled arrival, YYYY-MM-DD")
    ap.add_argument("--warning", type=int, help="days of warning before T (default: 12)")
    ap.add_argument("--collateral", choices=list(COLLATERAL_CASES), default="clean")
    ap.add_argument("--stock-feed", type=Path, help="distributor stock CSV (gives lot references)")
    ap.add_argument("--today", type=int, help="track the pack as on this day relative to T, e.g. -8")
    ap.add_argument("--done", default="", help="comma-separated steps already done")
    ap.add_argument("--html", type=Path, help="also write a self-contained HTML page here")
    args = ap.parse_args(argv)
    done = tuple(k.strip() for k in args.done.split(",") if k.strip())
    if done and args.today is None:
        ap.error("--done needs --today")
    case = SwapCase()
    if args.delay is not None:
        case = replace(case, delay_days=args.delay)
    if args.stock_days is not None:
        case = replace(case, safety_stock_days=args.stock_days)
    stock = None
    if args.stock_feed:
        match_date = (args.arrival + timedelta(days=decision_day(args.warning))
                      if args.arrival else None)
        try:
            stock = load_feed(args.stock_feed, match_date).lots
        except FeedError as err:
            print(f"error: {args.stock_feed}:", file=sys.stderr)
            for problem in err.report.errors:
                print(f"   {problem}", file=sys.stderr)
            return 2
        except (OSError, UnicodeDecodeError) as err:
            print(f"error: cannot read {args.stock_feed}: {err}", file=sys.stderr)
            return 2
    try:
        d = build_demo(case, stock=stock, arrival=args.arrival, warning_days=args.warning,
                       collateral=COLLATERAL_CASES[args.collateral],
                       purchase=PurchaseCase(swap=case))
        pack = pack_for(d)
        if pack is None:
            print(f"No deal pack: nothing was bound or bought.\nRESULT: {d.outcome}")
            return 0
        text = render_text(pack, args.today, done)
        page = render_html(pack, args.today, done) if args.html else None
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    print(text)
    if page is not None:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(page, encoding="utf-8")
        print(f"\nHTML page written to {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
