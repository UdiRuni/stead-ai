"""Mandate-checked swap requests, with a war-year switch per route.

SIMULATED, MOCK DATA. Asked by Udi in chat on 2026-12-14 (Product ask "mandate-checked
swap API, war-year switch"; `docs/application/product_framework.md` section 7d).

The idea: people set limits once, as a mandate per party. A request for a swap may then
come from a person or from a program (the plant's agent or ours); it is checked against
every mandate and gets one of three answers:

    accept          inside every mandate; the route, the lots and the cost are named
    decline         outside a hard rule (grade not approved, no stock, no need,
                    outside the underwriter's appetite); the reason is given
    needs a person  outside a limit a person could still lift (plant cost cap,
                    distributor credit, underwriter caps, a program asking where the
                    mandate says only people may ask, a war-year switch that leaves
                    the plant no route it allows)

Every decision carries audit lines, one per check, naming the mandate clause used.

War-year switch: a person (never a program) may switch a route (a lane, such as
"Shanghai-Rotterdam") into war-year mode. Then requests on that route are offered only
a purchase or a paid hold, never a loan with a long stop, and accepted loans on that
route that are not yet bound are withdrawn (their stock and limits are freed) so that
a person can re-request them. Loans already bound stay bound and are listed for a
person to review; the switch does not tear up a signed deal.

No agent standard (A2A, MCP) is chosen: `SwapDesk.request()` is a plain Python call.

What is public and what is not:

PUBLIC: the "rolled to next sailing" cause uses the latest month of
  poc/data/schedule_reliability_monthly.csv (Sea-Intelligence press releases), through
  `longstopcause.latest_rolled()`.
INVENTED, ALL OF IT LABELLED: every mandate value (grades, cost caps, credit limits,
  minimum fees, appetite by cause, per-swap and per-event caps), the disruption tail
  (`longstopcause.Disruption`), the purchase assumptions (`purchase.PurchaseCase`),
  the 0.25% hold fee (`holds.HoldTerms`), the plants, distributors, lots and requests.

Further assumptions, stated here because they drive answers:
- Routes are tried in the plant mandate's order of preference; the first route that
  passes every check is accepted. Cost is checked against the plant's cap, not
  minimised across routes (a plant that prefers to borrow keeps that preference).
- One swap has one distributor (as in `matching.py`); lots are taken whole, so a 50
  TEU lot serving a 40 TEU need is reserved in full. Splitting lots is not modelled.
- Distributors are tried in the order `matching.find_match` uses: fewest lots, then
  name. A distributor whose mandate blocks the swap is skipped and the next is tried.
- Credit limit counts open loans only (notional lent, not yet returned). A purchase
  is paid at release, so it uses no credit; a hold uses no credit.
- A paid hold sets stock aside for a fee. Under a war-year switch it converts only to
  a purchase, by a new request. Its cost to the plant is the hold fee alone.
- The per-event cap sums the notional of open loans on one event (one vessel voyage).
- Costs use the published formulas: loan = lender fee + long-stop premium + 2% fee
  (`economics.SwapCase`, $68,000 on the worked case); purchase = `PurchaseCase`.
  The worked case and $68,000 are not changed here.

Run `(cd poc && python3 -m steadpoc.mandate)` for a scripted mock run. Output is
simulated, never a result.
"""
import argparse
import math
from dataclasses import dataclass, field, replace

from . import longstopcause
from .economics import SwapCase
from .holds import HoldTerms
from .matching import Lot, Match, Need, why_not
from .purchase import PurchaseCase

BANNER = ("SIMULATED: invented mandates, plants, lots and requests. Plain Python calls; "
          "no agent standard chosen. Nothing committed; the long stop is proposed.")

ACCEPT = "accept"
DECLINE = "decline"
NEEDS_PERSON = "needs a person"
OUTCOMES = (ACCEPT, DECLINE, NEEDS_PERSON)

BORROW = "borrow"          # loan: lender's lot at T, late boxes repay it; long stop insured
BUY = "buy"                # purchase outright from bonded stock; no long stop
HOLD = "paid hold"         # stock set aside for a fee; converts to a purchase by new request
ROUTES = (BORROW, BUY, HOLD)
ANY = "any"

PERSON = "person"
PROGRAM = "program"
STEAD = "stead.ai"         # our own agent may act for any plant that signed a mandate

ROLLED = "rolled"
DISRUPTION = "disruption"
UNKNOWN = "unknown"
CAUSES = (ROLLED, DISRUPTION, UNKNOWN)

# status of an accepted decision
OPEN = "open"              # accepted, papers not signed
BOUND = "bound"            # signed; a war-year switch does not withdraw it
WITHDRAWN = "withdrawn"    # freed by a war-year switch before binding

PASS, FAIL, NOTE = "pass", "fail", "note"


# ---------------------------------------------------------------- helpers
def _whole(name, v, minimum=0):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(f"{name} must be a whole number")
    if v < minimum:
        raise ValueError(f"{name} must be {minimum} or more")


def _money(name, v, allow_none=False):
    if v is None and allow_none:
        return
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"{name} must be a finite number")
    if v < 0:
        raise ValueError(f"{name} cannot be negative")


def _text(name, v):
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{name} must be non-empty text")


def _usd(x: float) -> str:
    return f"${x:,.0f}"


# ---------------------------------------------------------------- parties
@dataclass(frozen=True)
class Requester:
    name: str
    kind: str                     # PERSON or PROGRAM
    acts_for: str                 # a plant id, or STEAD

    def __post_init__(self):
        _text("requester name", self.name)
        _text("acts_for", self.acts_for)
        if self.kind not in (PERSON, PROGRAM):
            raise ValueError(f"requester kind must be {PERSON!r} or {PROGRAM!r}")

    @property
    def label(self) -> str:
        return f"{self.kind} {self.name} for {self.acts_for}"


@dataclass(frozen=True)
class PlantMandate:
    """Set once by the plant. All values in the defaults are invented."""
    plant_id: str
    approved: frozenset                       # {(producer, plant, grade)} QA has approved
    safety_stock_days: int
    max_swap_cost_usd: float                  # above this, a person at the plant signs
    routes: tuple = (BORROW, BUY, HOLD)       # allowed, in order of preference
    downtime_cost_per_day_usd: float = SwapCase().downtime_cost_per_day_usd
    cash_limit_usd: float = 0.0               # cash or credit for a purchase; 0 = cannot buy
    programs_may_request: bool = True
    set_by: str = ""
    set_on: str = ""

    def __post_init__(self):
        _text("plant_id", self.plant_id)
        if not isinstance(self.approved, frozenset):
            raise ValueError("approved must be a frozenset of (producer, plant, grade)")
        for g in self.approved:
            if not (isinstance(g, tuple) and len(g) == 3 and all(isinstance(x, str) and x for x in g)):
                raise ValueError("each approved grade is (producer, plant, grade), all text")
        _whole("safety_stock_days", self.safety_stock_days)
        _money("max_swap_cost_usd", self.max_swap_cost_usd)
        _money("downtime_cost_per_day_usd", self.downtime_cost_per_day_usd)
        _money("cash_limit_usd", self.cash_limit_usd)
        if not isinstance(self.routes, tuple) or not self.routes:
            raise ValueError("routes must be a non-empty tuple")
        if len(set(self.routes)) != len(self.routes) or any(r not in ROUTES for r in self.routes):
            raise ValueError(f"routes must be distinct values from {ROUTES}")


@dataclass(frozen=True)
class DistributorMandate:
    """Set once by the distributor. All values in the defaults are invented."""
    distributor: str
    lends: bool = True
    sells: bool = True
    holds: bool = True
    lot_ids: frozenset | None = None          # None = every lot it lists; else only these
    min_fee_usd: float = 0.0                  # minimum lender fee for one loan
    credit_limit_usd: float = 0.0             # notional it will have out on open loans
    max_loan_days: int = 60

    def __post_init__(self):
        _text("distributor", self.distributor)
        if self.lot_ids is not None and not isinstance(self.lot_ids, frozenset):
            raise ValueError("lot_ids must be a frozenset or None")
        _money("min_fee_usd", self.min_fee_usd)
        _money("credit_limit_usd", self.credit_limit_usd)
        _whole("max_loan_days", self.max_loan_days, 1)

    def allows(self, route: str) -> bool:
        return getattr(self, _ALLOW_FIELD[route])


_ALLOW_FIELD = {BORROW: "lends", BUY: "sells", HOLD: "holds"}


DEFAULT_APPETITE = ((ROLLED, longstopcause.DEFAULT_MAX_CHANCE),
                    (DISRUPTION, longstopcause.DEFAULT_MAX_CHANCE),
                    (UNKNOWN, longstopcause.DEFAULT_MAX_CHANCE))


@dataclass(frozen=True)
class UnderwriterMandate:
    """Proposed long-stop cover limits. Invented; no underwriter has set any."""
    name: str = "proposed long-stop cover"
    appetite: tuple = DEFAULT_APPETITE        # ((cause, max chance of passing the long stop), ...)
    per_swap_cap_usd: float = 1_500_000       # notional on one loan
    per_event_cap_usd: float = 3_000_000      # notional on open loans of one voyage
    long_stop_day: int = longstopcause.DEFAULT_LONG_STOP

    def __post_init__(self):
        _text("underwriter name", self.name)
        seen = set()
        for item in self.appetite:
            if not (isinstance(item, tuple) and len(item) == 2):
                raise ValueError("appetite is a tuple of (cause, max chance)")
            cause, chance = item
            if cause not in CAUSES or cause in seen:
                raise ValueError(f"appetite causes must be distinct values from {CAUSES}")
            seen.add(cause)
            if isinstance(chance, bool) or not isinstance(chance, (int, float)) \
                    or not math.isfinite(chance) or not 0 <= chance <= 1:
                raise ValueError("max chance must be between 0 and 1")
        _money("per_swap_cap_usd", self.per_swap_cap_usd)
        _money("per_event_cap_usd", self.per_event_cap_usd)
        _whole("long_stop_day", self.long_stop_day, 1)

    def max_chance(self, cause: str):
        """None if the cause is not in the appetite at all (no cover for it)."""
        return dict(self.appetite).get(cause)


# ---------------------------------------------------------------- requests
@dataclass(frozen=True)
class SwapRequest:
    request_id: str
    requester: Requester
    plant_id: str
    need: Need
    lane: str                                 # route of the late shipment, e.g. "Shanghai-Rotterdam"
    event_id: str                             # the voyage the late boxes are on
    delay_days: int
    cause: str = UNKNOWN
    notional_usd: float = SwapCase().notional_usd
    route: str = ANY
    lender_fee_usd: float = SwapCase().lender_yield_usd
    premium_usd: float = SwapCase().premium_usd   # placeholder, as published

    def __post_init__(self):
        _text("request_id", self.request_id)
        _text("plant_id", self.plant_id)
        _text("lane", self.lane)
        _text("event_id", self.event_id)
        if not isinstance(self.requester, Requester):
            raise ValueError("requester must be a Requester")
        if not isinstance(self.need, Need):
            raise ValueError("need must be a matching.Need")
        if self.route != ANY and self.route not in ROUTES:
            raise ValueError(f"route must be {ANY!r} or one of {ROUTES}")
        if self.cause not in CAUSES:
            raise ValueError(f"cause must be one of {CAUSES}")
        _money("lender_fee_usd", self.lender_fee_usd)
        _money("premium_usd", self.premium_usd)
        # delay, TEU and notional are checked by the desk, so a bad value gets a
        # decline with an audit line instead of an exception from a program's call
        # (types still have to be right)
        if isinstance(self.delay_days, bool) or not isinstance(self.delay_days, int):
            raise ValueError("delay_days must be a whole number")
        if isinstance(self.notional_usd, bool) or not isinstance(self.notional_usd, (int, float)) \
                or not math.isfinite(self.notional_usd):
            raise ValueError("notional_usd must be a finite number")


@dataclass(frozen=True)
class AuditLine:
    request_id: str
    party: str
    clause: str
    result: str                               # PASS, FAIL or NOTE
    detail: str

    def __str__(self) -> str:
        return f"{self.request_id} | {self.party} | {self.clause} | {self.result} | {self.detail}"


@dataclass(frozen=True)
class Decision:
    request_id: str
    outcome: str
    reason: str
    route: str | None = None
    distributor: str | None = None
    lots: tuple = ()
    cost_usd: float | None = None
    audit: tuple = ()
    status: str | None = None                 # OPEN, BOUND or WITHDRAWN when accepted

    @property
    def teu(self) -> int:
        return sum(lot.teu for lot in self.lots)


@dataclass(frozen=True)
class _Try:
    """One route's outcome inside a request."""
    outcome: str
    reason: str
    match: Match | None = None
    cost: float | None = None
    lot_index: tuple = ()


@dataclass
class _Ledger:
    credit_used: dict = field(default_factory=dict)      # distributor -> open loan notional
    event_used: dict = field(default_factory=dict)       # event id -> open loan notional
    reserved: set = field(default_factory=set)           # lot indexes taken


def default_causes(months=None) -> dict:
    """Cause name -> tail model. Rolled uses the latest public month; the rest invented."""
    rolled = longstopcause.latest_rolled(months)
    return {ROLLED: rolled,
            DISRUPTION: longstopcause.Disruption(),
            UNKNOWN: longstopcause.Unknown(rolled.mean_lateness_days)}


# ---------------------------------------------------------------- the desk
class SwapDesk:
    """Holds the mandates, the listed stock and the open deals; answers requests."""

    def __init__(self, plants, distributors, lots, underwriter: UnderwriterMandate = UnderwriterMandate(),
                 causes: dict | None = None, hold_terms: HoldTerms = HoldTerms(),
                 purchase_terms: PurchaseCase | None = None):
        self.plants = {}
        for p in plants:
            if not isinstance(p, PlantMandate):
                raise ValueError("plants must be PlantMandate values")
            if p.plant_id in self.plants:
                raise ValueError(f"two mandates for plant {p.plant_id}")
            self.plants[p.plant_id] = p
        self.distributors = {}
        for d in distributors:
            if not isinstance(d, DistributorMandate):
                raise ValueError("distributors must be DistributorMandate values")
            if d.distributor in self.distributors:
                raise ValueError(f"two mandates for distributor {d.distributor}")
            self.distributors[d.distributor] = d
        self.lots = tuple(lots)
        for lot in self.lots:
            if not isinstance(lot, Lot):
                raise ValueError("lots must be matching.Lot values")
        if not isinstance(underwriter, UnderwriterMandate):
            raise ValueError("underwriter must be an UnderwriterMandate")
        self.underwriter = underwriter
        self.causes = default_causes() if causes is None else dict(causes)
        self.hold_terms = hold_terms
        self.purchase_terms = PurchaseCase() if purchase_terms is None else purchase_terms
        self.war_year = {}                    # lane -> (set_by, set_on)
        self.decisions = {}                   # request_id -> Decision
        self._requests = {}                   # request_id -> SwapRequest
        self._ledger = _Ledger()
        self._lot_index = {}                  # (decision id) -> tuple of lot indexes
        self.log = []                         # audit lines for switches and status changes

    # ------------------------------------------------------------ war-year switch
    def set_war_year(self, lane: str, on: bool, by: Requester, on_date: str):
        """Switch a lane into or out of war-year mode. A person only.

        Returns (withdrawn, bound_to_review): request ids of open loans on the lane
        that were withdrawn, and of bound loans a person should review. Both empty
        when switching off."""
        _text("lane", lane)
        _text("date", on_date)
        if not isinstance(by, Requester):
            raise ValueError("by must be a Requester")
        if by.kind != PERSON:
            line = AuditLine("-", by.label, "route.war_year", FAIL,
                             f"refused: only a person may switch {lane} (asked by a program)")
            self.log.append(line)
            raise PermissionError(line.detail)
        if not on:
            was = self.war_year.pop(lane, None)
            self.log.append(AuditLine("-", by.label, "route.war_year", NOTE,
                                      f"{lane} off on {on_date}" + ("" if was else " (was not on)")))
            return (), ()
        self.war_year[lane] = (by.name, on_date)
        self.log.append(AuditLine("-", by.label, "route.war_year", NOTE,
                                  f"{lane} on from {on_date}: purchase or paid hold only, no long stop"))
        withdrawn, review = [], []
        for rid in sorted(self.decisions):
            d = self.decisions[rid]
            if d.route != BORROW or self._requests[rid].lane != lane:
                continue
            if d.status == OPEN:
                self._release(rid)
                self.decisions[rid] = replace(d, status=WITHDRAWN)
                self.log.append(AuditLine(rid, by.label, "route.war_year", NOTE,
                                          "open loan withdrawn, stock and limits freed; re-request "
                                          "for purchase or paid hold"))
                withdrawn.append(rid)
            elif d.status == BOUND:
                self.log.append(AuditLine(rid, by.label, "route.war_year", NOTE,
                                          "loan already bound; stays; for a person to review"))
                review.append(rid)
        return tuple(withdrawn), tuple(review)

    # ------------------------------------------------------------ binding
    def bind(self, request_id: str) -> Decision:
        """Mark an accepted, open decision as bound (papers signed)."""
        d = self.decisions.get(request_id)
        if d is None or d.outcome != ACCEPT:
            raise ValueError(f"{request_id}: no accepted decision to bind")
        if d.status != OPEN:
            raise ValueError(f"{request_id}: cannot bind a decision that is {d.status}")
        d = replace(d, status=BOUND)
        self.decisions[request_id] = d
        self.log.append(AuditLine(request_id, "desk", "status", NOTE, "bound"))
        return d

    def close(self, request_id: str) -> Decision:
        """The late boxes came in and repaid the loan (or the hold ended): free limits."""
        d = self.decisions.get(request_id)
        if d is None or d.outcome != ACCEPT or d.status not in (OPEN, BOUND):
            raise ValueError(f"{request_id}: nothing open to close")
        self._release(request_id)
        d = replace(d, status="closed")
        self.decisions[request_id] = d
        self.log.append(AuditLine(request_id, "desk", "status", NOTE, "closed, limits freed"))
        return d

    def _release(self, rid):
        d = self.decisions[rid]
        req = self._requests[rid]
        if d.route == BORROW:
            led = self._ledger
            led.credit_used[d.distributor] = led.credit_used.get(d.distributor, 0) - req.notional_usd
            led.event_used[req.event_id] = led.event_used.get(req.event_id, 0) - req.notional_usd
        for i in self._lot_index.pop(rid, ()):
            self._ledger.reserved.discard(i)

    # ------------------------------------------------------------ the entry point
    def request(self, req: SwapRequest) -> Decision:
        """Check one request against every mandate. The only call an agent needs."""
        if not isinstance(req, SwapRequest):
            raise ValueError("request must be a SwapRequest")
        rid = req.request_id
        if rid in self.decisions:
            if self._requests[rid] == req:
                return self.decisions[rid]          # same request again: same answer, no double count
            line = AuditLine(rid, req.requester.label, "request.id", FAIL,
                             "request id already used for a different request")
            return Decision(rid, DECLINE, line.detail, audit=(line,))

        audit = []

        def note(party, clause, result, detail):
            audit.append(AuditLine(rid, party, clause, result, detail))

        def finish(outcome, reason, t: _Try | None = None, route=None):
            status = OPEN if outcome == ACCEPT else None
            d = Decision(rid, outcome, reason, route=route,
                         distributor=t.match.distributor if t and t.match else None,
                         lots=t.match.lots if t and t.match else (),
                         cost_usd=t.cost if t else None, audit=tuple(audit), status=status)
            self.decisions[rid] = d
            self._requests[rid] = req
            if outcome == ACCEPT:
                self._commit(rid, req, d, t.lot_index)
            return d

        who = req.requester.label
        plant = self.plants.get(req.plant_id)
        if plant is None:
            note(who, "plant.mandate", FAIL, f"no mandate on file for plant {req.plant_id}")
            return finish(DECLINE, f"no mandate on file for plant {req.plant_id}")
        p = f"plant {plant.plant_id}"

        # who may ask
        if req.requester.acts_for not in (plant.plant_id, STEAD):
            note(who, "request.authority", FAIL, f"requester does not act for {plant.plant_id}")
            return finish(DECLINE, f"requester does not act for {plant.plant_id}")
        note(who, "request.authority", PASS, f"acts for {req.requester.acts_for}")
        if req.requester.kind == PROGRAM and not plant.programs_may_request:
            note(p, "plant.programs_may_request", FAIL, "mandate says only a person may request")
            return finish(NEEDS_PERSON, "the plant's mandate says only a person may request a swap")
        note(p, "plant.programs_may_request", PASS if req.requester.kind == PROGRAM else NOTE,
             "programs may request" if req.requester.kind == PROGRAM else "asked by a person")

        # sane inputs
        bad = None
        if req.need.teu <= 0:
            bad = "need must be above 0 TEU"
        elif req.notional_usd <= 0:
            bad = "notional must be above 0"
        elif req.delay_days < 0:
            bad = "delay cannot be negative"
        if bad:
            note(who, "request.inputs", FAIL, bad)
            return finish(DECLINE, bad)

        # QA: same producer, plant and grade, approved for this plant
        g = (req.need.producer, req.need.plant, req.need.grade)
        if g not in plant.approved:
            note(p, "plant.approved", FAIL, f"{' / '.join(g)} is not an approved grade")
            return finish(DECLINE, f"grade {' / '.join(g)} is not approved by the plant")
        note(p, "plant.approved", PASS, " / ".join(g))

        # is there a need at all
        down_days = req.delay_days - plant.safety_stock_days
        if down_days <= 0:
            note(p, "plant.safety_stock_days", FAIL,
                 f"delay {req.delay_days}d is within {plant.safety_stock_days}d of stock")
            return finish(DECLINE, "no action needed: the delay is within the plant's safety stock")
        stoppage = down_days * plant.downtime_cost_per_day_usd
        note(p, "plant.safety_stock_days", PASS,
             f"delay {req.delay_days}d outruns {plant.safety_stock_days}d of stock: "
             f"{down_days}d stopped, {_usd(stoppage)} with no action")

        # which routes may be tried
        if req.route == ANY:
            routes = list(plant.routes)
        elif req.route in plant.routes:
            routes = [req.route]
        else:
            note(p, "plant.routes", FAIL, f"mandate allows {', '.join(plant.routes)}; asked {req.route}")
            return finish(DECLINE, f"the plant's mandate does not allow {req.route}")
        note(p, "plant.routes", PASS, ", ".join(routes))
        if req.lane in self.war_year and BORROW in routes:
            by, since = self.war_year[req.lane]
            routes.remove(BORROW)
            note(f"route {req.lane}", "route.war_year", NOTE,
                 f"war year set by {by} on {since}: no loan, no long stop")
            if not routes:
                if req.route == BORROW and (BUY in plant.routes or HOLD in plant.routes):
                    return finish(NEEDS_PERSON, f"war year on {req.lane}: no loan; a person may "
                                                "re-request a purchase or a paid hold")
                return finish(NEEDS_PERSON, f"war year on {req.lane}: no loan; the plant's "
                                            "mandate allows no purchase or hold")

        tries = []
        for route in routes:
            t = self._try_route(route, req, plant, stoppage, note)
            tries.append((route, t))
            if t.outcome == ACCEPT:
                note("desk", "decision", PASS,
                     f"{route} from {t.match.distributor}, {t.match.teu} TEU, {_usd(t.cost)} to the plant")
                return finish(ACCEPT, f"{route} from {t.match.distributor}", t, route)
        person = [(r, t) for r, t in tries if t.outcome == NEEDS_PERSON]
        if person:
            r, t = person[0]
            return finish(NEEDS_PERSON, f"{r}: {t.reason}")
        return finish(DECLINE, "; ".join(f"{r}: {t.reason}" for r, t in tries))

    # ------------------------------------------------------------ one route
    def _cost(self, route, req, plant) -> float:
        teu = req.need.teu
        if route == BORROW:
            case = SwapCase(notional_usd=req.notional_usd, teu=teu, delay_days=req.delay_days,
                            safety_stock_days=plant.safety_stock_days,
                            downtime_cost_per_day_usd=plant.downtime_cost_per_day_usd,
                            lender_yield_usd=req.lender_fee_usd, premium_usd=req.premium_usd)
            return case.swap_cost_usd
        if route == BUY:
            swap = replace(self.purchase_terms.swap, notional_usd=req.notional_usd, teu=teu,
                           delay_days=req.delay_days, safety_stock_days=plant.safety_stock_days)
            return replace(self.purchase_terms, swap=swap).purchase_cost_usd
        return req.notional_usd * self.hold_terms.hold_fee_rate

    def _candidates(self, route, req):
        """Matches per distributor, fewest lots first then by name, lots not reserved."""
        by_dist = {}
        for i, lot in enumerate(self.lots):
            if i in self._ledger.reserved or why_not(lot, req.need) is not None:
                continue
            by_dist.setdefault(lot.distributor, []).append((i, lot))
        out = []
        for dist, items in by_dist.items():
            chosen, covered = [], 0
            for i, lot in sorted(items, key=lambda x: (x[1].days_until_available, -x[1].teu, x[0])):
                if covered >= req.need.teu:
                    break
                chosen.append((i, lot))
                covered += lot.teu
            if covered >= req.need.teu:
                out.append((len(chosen), dist, tuple(i for i, _ in chosen),
                            Match(dist, tuple(l for _, l in chosen))))
        out.sort(key=lambda x: (x[0], x[1]))
        return [(idx, m) for _, _, idx, m in out]

    def _try_route(self, route, req, plant, stoppage, note) -> _Try:
        p = f"plant {plant.plant_id}"
        cost = self._cost(route, req, plant)

        # plant limits first: they do not depend on who holds the stock
        if route == BUY and req.notional_usd > plant.cash_limit_usd:
            if plant.cash_limit_usd == 0:
                note(p, "plant.cash_limit_usd", FAIL, f"{route}: no cash or credit set for a purchase")
                return _Try(DECLINE, "no cash or credit set for a purchase")
            note(p, "plant.cash_limit_usd", FAIL,
                 f"{route}: {_usd(req.notional_usd)} above the cash limit {_usd(plant.cash_limit_usd)}")
            return _Try(NEEDS_PERSON, f"{_usd(req.notional_usd)} above the plant's cash limit")
        if cost >= stoppage:
            note(p, "plant.downtime_cost_per_day_usd", FAIL,
                 f"{route}: {_usd(cost)} is not below the stoppage {_usd(stoppage)}")
            return _Try(DECLINE, f"costs {_usd(cost)}, not below the stoppage {_usd(stoppage)}")
        if cost > plant.max_swap_cost_usd:
            note(p, "plant.max_swap_cost_usd", FAIL,
                 f"{route}: {_usd(cost)} above the cap {_usd(plant.max_swap_cost_usd)}")
            return _Try(NEEDS_PERSON, f"{_usd(cost)} above the plant's cap {_usd(plant.max_swap_cost_usd)}")
        note(p, "plant.max_swap_cost_usd", PASS, f"{route}: {_usd(cost)} within {_usd(plant.max_swap_cost_usd)}")

        # underwriter, for a loan only: these do not depend on the distributor either
        uw = self.underwriter
        if route == BORROW:
            u = f"underwriter ({uw.name})"
            limit = uw.max_chance(req.cause)
            if limit is None:
                note(u, f"underwriter.appetite[{req.cause}]", FAIL, "cause not covered")
                return _Try(DECLINE, f"no cover for cause {req.cause}")
            if req.delay_days >= uw.long_stop_day:
                note(u, "underwriter.long_stop_day", FAIL,
                     f"delay {req.delay_days}d not before the long stop T+{uw.long_stop_day}")
                return _Try(DECLINE, f"delay reaches the long stop T+{uw.long_stop_day}")
            if req.cause not in self.causes:
                note(u, f"underwriter.appetite[{req.cause}]", FAIL, "no tail model for this cause")
                return _Try(DECLINE, f"no tail model for cause {req.cause}")
            chance = longstopcause.chance_of_passing(self.causes[req.cause], req.delay_days, uw.long_stop_day)
            if chance > limit:
                note(u, f"underwriter.appetite[{req.cause}]", FAIL,
                     f"chance of passing T+{uw.long_stop_day} {chance:.1%} above {limit:.0%}")
                return _Try(DECLINE, f"outside the cover's appetite for cause {req.cause} "
                                     f"({chance:.1%} above {limit:.0%})")
            note(u, f"underwriter.appetite[{req.cause}]", PASS,
                 f"chance of passing T+{uw.long_stop_day} {chance:.1%} within {limit:.0%}")
            if req.notional_usd > uw.per_swap_cap_usd:
                note(u, "underwriter.per_swap_cap_usd", FAIL,
                     f"{_usd(req.notional_usd)} above {_usd(uw.per_swap_cap_usd)}")
                return _Try(NEEDS_PERSON, f"{_usd(req.notional_usd)} above the per-swap cap")
            note(u, "underwriter.per_swap_cap_usd", PASS, f"{_usd(req.notional_usd)} within {_usd(uw.per_swap_cap_usd)}")
            event = self._ledger.event_used.get(req.event_id, 0) + req.notional_usd
            if event > uw.per_event_cap_usd:
                note(u, "underwriter.per_event_cap_usd", FAIL,
                     f"{req.event_id}: {_usd(event)} on open loans above {_usd(uw.per_event_cap_usd)}")
                return _Try(NEEDS_PERSON, f"voyage {req.event_id} would pass the per-event cap")
            note(u, "underwriter.per_event_cap_usd", PASS,
                 f"{req.event_id}: {_usd(event)} within {_usd(uw.per_event_cap_usd)}")

        # stock, distributor by distributor
        cands = self._candidates(route, req)
        if not cands:
            note("stock", "matching", FAIL, f"{route}: no single distributor has {req.need.teu} TEU "
                                            "of this grade at the port in time")
            return _Try(DECLINE, "no identical stock at the port in time")
        credit_blocked = False
        for idx, m in cands:
            dm = self.distributors.get(m.distributor)
            d = f"distributor {m.distributor}"
            if dm is None:
                note(d, "distributor.mandate", FAIL, "no mandate on file; skipped")
                continue
            if not dm.allows(route):
                note(d, f"distributor.{_ALLOW_FIELD[route]}", FAIL, f"does not offer {route}; skipped")
                continue
            if dm.lot_ids is not None:
                outside = [l.lot_id or "(no id)" for l in m.lots if l.lot_id not in dm.lot_ids]
                if outside:
                    note(d, "distributor.lot_ids", FAIL, f"lots {', '.join(outside)} not offered; skipped")
                    continue
            if route == BORROW:
                if req.lender_fee_usd < dm.min_fee_usd:
                    note(d, "distributor.min_fee_usd", FAIL,
                         f"fee {_usd(req.lender_fee_usd)} below {_usd(dm.min_fee_usd)}; skipped")
                    continue
                if req.delay_days > dm.max_loan_days:
                    note(d, "distributor.max_loan_days", FAIL,
                         f"{req.delay_days}d loan above {dm.max_loan_days}d; skipped")
                    continue
                used = self._ledger.credit_used.get(m.distributor, 0) + req.notional_usd
                if used > dm.credit_limit_usd:
                    note(d, "distributor.credit_limit_usd", FAIL,
                         f"{_usd(used)} on open loans above {_usd(dm.credit_limit_usd)}; skipped")
                    credit_blocked = True
                    continue
                note(d, "distributor.credit_limit_usd", PASS, f"{_usd(used)} within {_usd(dm.credit_limit_usd)}")
            note(d, "distributor.mandate", PASS,
                 f"{route}: lots {', '.join(l.lot_id or '(no id)' for l in m.lots)}, {m.teu} TEU")
            if route == HOLD and req.notional_usd > plant.cash_limit_usd:
                note(p, "plant.cash_limit_usd", NOTE, "a hold converts only to a purchase; the "
                                                     "plant's cash limit does not cover it, so a "
                                                     "person must arrange cash before it converts")
            return _Try(ACCEPT, "", m, cost, idx)
        if credit_blocked:
            return _Try(NEEDS_PERSON, "stock is there, but the lender's credit limit is used up")
        return _Try(DECLINE, "no distributor's mandate allows this swap")

    def _commit(self, rid, req, d, idx):
        self._lot_index[rid] = idx
        self._ledger.reserved.update(idx)
        if d.route == BORROW:
            led = self._ledger
            led.credit_used[d.distributor] = led.credit_used.get(d.distributor, 0) + req.notional_usd
            led.event_used[req.event_id] = led.event_used.get(req.event_id, 0) + req.notional_usd

    # ------------------------------------------------------------ views
    def credit_used(self, distributor: str) -> float:
        return self._ledger.credit_used.get(distributor, 0)

    def event_used(self, event_id: str) -> float:
        return self._ledger.event_used.get(event_id, 0)

    def reserved_lots(self) -> tuple:
        return tuple(self.lots[i] for i in sorted(self._ledger.reserved))


# ---------------------------------------------------------------- scripted mock run
GRADE = ("SABIC", "Geleen", "PP 575P")        # same names as the demo; stock invented
LANE = "Shanghai-Rotterdam"
OTHER_LANE = "Houston-Rotterdam"


def mock_desk(causes=None) -> SwapDesk:
    """The invented world used by the CLI and the tests."""
    plant = PlantMandate("Plant A", frozenset({GRADE}), safety_stock_days=5,
                         max_swap_cost_usd=80_000, routes=(BORROW, BUY, HOLD),
                         cash_limit_usd=1_500_000, set_by="plant buyer (invented)", set_on="2026-12-01")
    plant_c = PlantMandate("Plant C", frozenset({GRADE}), safety_stock_days=5,
                           max_swap_cost_usd=80_000, routes=(BORROW, HOLD), cash_limit_usd=0,
                           set_by="plant buyer (invented)", set_on="2026-12-01")
    plant_b = PlantMandate("Plant B", frozenset({GRADE}), safety_stock_days=5,
                           max_swap_cost_usd=50_000, routes=(BORROW,), cash_limit_usd=0,
                           programs_may_request=False, set_by="plant buyer (invented)", set_on="2026-12-01")
    dists = [DistributorMandate("Hub A", min_fee_usd=25_000, credit_limit_usd=1_500_000),
             DistributorMandate("Hub B", min_fee_usd=20_000, credit_limit_usd=2_500_000)]
    lots = [Lot("Hub A", *GRADE, "Rotterdam", 40, 0, "DEMO-A1"),
            Lot("Hub A", *GRADE, "Rotterdam", 40, 0, "DEMO-A2"),
            Lot("Hub B", *GRADE, "Rotterdam", 40, 2, "DEMO-B1"),
            Lot("Hub B", *GRADE, "Rotterdam", 40, 0, "DEMO-B2")]
    return SwapDesk([plant, plant_b, plant_c], dists, lots, causes=causes)


def scripted_run(desk: SwapDesk | None = None):
    """Returns [(step title, Decision or text)] for the CLI."""
    desk = mock_desk() if desk is None else desk
    agent = Requester("plant-agent", PROGRAM, "Plant A")
    ours = Requester("stead-agent", PROGRAM, STEAD)
    buyer = Requester("Plant A buyer", PERSON, "Plant A")
    ops = Requester("stead.ai duty officer", PERSON, STEAD)
    need = Need(*GRADE, "Rotterdam", teu=40, days_until_needed=8)

    def r(rid, who, **kw):
        base = dict(request_id=rid, requester=who, plant_id="Plant A", need=need, lane=LANE,
                    event_id="VOYAGE-1", delay_days=11, cause=ROLLED)
        base.update(kw)
        return desk.request(SwapRequest(**base))

    steps = []
    steps.append(("1 Worked case, rolled box, the plant's agent asks",
                  r("R1", agent)))
    steps.append(("2 Same voyage, second plant line, our agent asks",
                  r("R2", ours)))
    steps.append(("3 Disruption on another voyage (casualty), any route",
                  r("R3", agent, event_id="VOYAGE-2", lane=OTHER_LANE, cause=DISRUPTION)))
    steps.append(("4 Grade the plant has not approved",
                  r("R4", agent, need=replace(need, grade="PP 579S"), event_id="VOYAGE-3")))
    steps.append(("5 Plant B's agent asks (its mandate: people only)",
                  desk.request(SwapRequest("R5", Requester("plant-b-agent", PROGRAM, "Plant B"), "Plant B",
                                           need, LANE, "VOYAGE-4", 11, ROLLED))))
    desk.bind("R2")
    steps.append(("6 R2's papers are signed", "R2 bound"))
    try:
        desk.set_war_year(LANE, True, agent, "2026-12-15")
        text = "switched (should not happen)"
    except PermissionError as e:
        text = str(e)
    steps.append(("7 A program tries to switch the war year", text))
    withdrawn, review = desk.set_war_year(LANE, True, ops, "2026-12-15")
    steps.append(("8 A person switches " + LANE + " to war year",
                  f"withdrawn open loans: {', '.join(withdrawn) or 'none'}; "
                  f"bound loans to review: {', '.join(review) or 'none'}"))
    steps.append(("9 The buyer re-requests R1 under the war year",
                  r("R1b", buyer)))
    steps.append(("10 Plant B (borrow only) asks in person under the war year",
                  desk.request(SwapRequest("R9", Requester("Plant B buyer", PERSON, "Plant B"), "Plant B",
                                           need, LANE, "VOYAGE-4", 11, ROLLED))))
    steps.append(("11 Plant C (borrow or hold, no cash) under the war year",
                  desk.request(SwapRequest("R11", Requester("plant-c-agent", PROGRAM, "Plant C"), "Plant C",
                                           need, LANE, "VOYAGE-5", 11, ROLLED))))
    return desk, steps


def report(desk=None) -> str:
    desk, steps = scripted_run(desk)
    out = [BANNER, ""]
    for title, d in steps:
        out.append(title)
        if isinstance(d, Decision):
            cost = f", {_usd(d.cost_usd)} to the plant" if d.cost_usd is not None else ""
            out.append(f"  -> {d.outcome.upper()}: {d.reason}{cost}")
            for line in d.audit:
                out.append(f"     {line}")
        else:
            out.append(f"  -> {d}")
        out.append("")
    out.append("Switch and status log:")
    out += [f"     {line}" for line in desk.log]
    out.append("")
    out.append("Status at the end: " + "; ".join(
        f"{rid} {d.outcome}{' (' + d.status + ')' if d.status else ''}"
        for rid, d in sorted(desk.decisions.items())))
    out.append("Every mandate value is invented. Costs use the published formulas; the long-stop "
               "premium is the $16,000 placeholder. Simulated, not a result.")
    return "\n".join(out)


def main(argv=None) -> int:
    argparse.ArgumentParser(description="Mandate-checked swap requests (simulated).").parse_args(argv)
    print(report())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
