"""A loan backed by late boxes on several vessels, repaid part by part.

MOCK DATA, PROPOSED CHECK, ASSUMED TERMS. Every order, document, vessel and date
below is invented. Long-stop figures use the method of `longstop.py`, which is an
assumption, not a quote. Nothing here is a result.

Backlog item: collateral check (d). `collateral.check_split` refuses an order whose
bills of lading name more than one vessel, because boxes on different vessels
arrive, and so repay the loan, on different days. This module handles that case.

How the loan works here (assumptions, for the lender, broker and counsel to set):

1. The lender lends the whole late order at T, as in a one-vessel swap.
2. Each vessel's boxes repay their own share of the loan, in kind, the day they
   arrive. The lender accepts partial returns. The swap is closed when the last
   vessel has repaid.
3. The lot register frees each vessel's documents when that vessel repays, so
   the lender's security shrinks with what it is owed, never faster.
4. The long stop applies to each vessel's part on its own: a vessel that misses
   the long-stop date makes a claim on its part's agreed value only.
5. Agreed value is shared by TEU (the order's value / its TEU, per box).

Checks before the loan binds. The four checks of `collateral.py` run over all
documents together (each names the order; together they carry its TEU and
tonnes; the plant holds every original; no live security; no document backs
another swap), without the one-vessel rule. A fifth check covers timing:

5. Every vessel repays inside the cover. Each document names its vessel; each
   vessel has an expected arrival day; that day is after T (a part that arrives
   by T is not late and should not be borrowed) and before the long-stop date.

Refusals list every reason at once, as in `collateral.py`.

Run:  (cd poc && python3 -m steadpoc.multivessel)
"""
from dataclasses import dataclass

from .collateral import (BIND_DAY, CHECK_FREE, CHECK_HOLDER, CHECK_MATCH, CHECK_ONE, CHECKS,
                         PLURALS, CollateralResult, Finding, LotRegister, Order,
                         SecurityInterest, TransportDoc, _need_text, _same, _split_match,
                         mock_doc)
from .longstop import LongStop

BANNER = ("MOCK DATA: invented order, documents, vessels and dates. A proposed check and "
          "assumed loan terms, not a live system. Long-stop figures are a method, not a quote.")
LONG_STOP_DAY = LongStop().long_stop_day          # T+30, assumption, as in longstop.py
CHECK_TIMING = "every vessel repays inside the cover"
MULTI_CHECKS = CHECKS + (CHECK_TIMING,)


def _key(vessel: str) -> str:
    return vessel.strip().casefold()


def _need_day(name: str, value) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be a whole number of days")


@dataclass(frozen=True)
class VesselPart:
    """The documents for the boxes on one vessel, and the day they are expected."""
    vessel: str
    eta_day: int                         # days after T the boxes are expected
    docs: tuple                          # TransportDoc, in the order given

    @property
    def teu(self) -> int:
        return sum(d.teu for d in self.docs)

    @property
    def tonnes(self) -> float:
        return sum(d.tonnes for d in self.docs)

    @property
    def doc_refs(self) -> tuple:
        return tuple(d.doc_ref for d in self.docs)


@dataclass(frozen=True)
class MultiResult:
    collateral: CollateralResult        # five findings; binds only if all pass
    parts: tuple                        # VesselPart, by arrival day then vessel name

    @property
    def binds(self) -> bool:
        return self.collateral.binds

    @property
    def reasons(self) -> list:
        return self.collateral.reasons


def group_parts(docs, etas: dict) -> tuple:
    """Group documents by the vessel they name, with each vessel's expected day.

    Documents with no vessel, or a vessel with no expected day, are left out here;
    the timing check names them. Sorted by expected day, then vessel name."""
    by_vessel = {}
    names = {}
    for doc in docs:
        if not doc.vessel.strip():
            continue
        k = _key(doc.vessel)
        names.setdefault(k, doc.vessel.strip())
        by_vessel.setdefault(k, []).append(doc)
    eta_by_key = {_key(v): d for v, d in etas.items()}
    parts = [VesselPart(names[k], eta_by_key[k], tuple(ds))
             for k, ds in by_vessel.items() if k in eta_by_key]
    return tuple(sorted(parts, key=lambda p: (p.eta_day, _key(p.vessel))))


def _check_etas(etas: dict) -> None:
    if not isinstance(etas, dict):
        raise ValueError("etas must map each vessel to its expected day after T")
    seen = set()
    for vessel, day in etas.items():
        if not isinstance(vessel, str) or not vessel.strip():
            raise ValueError("every vessel in etas must be named")
        if _key(vessel) in seen:
            raise ValueError(f"vessel {vessel.strip()} is given two expected days")
        seen.add(_key(vessel))
        _need_day(f"expected day of {vessel.strip()}", day)


def _timing_gaps(docs, etas: dict, long_stop_day: int) -> list:
    gaps = []
    eta_by_key = {_key(v): (v.strip(), d) for v, d in etas.items()}
    named = {}
    for doc in docs:
        if not doc.vessel.strip():
            gaps.append(f"{doc.doc_ref} names no vessel, so no one can tell when it repays")
        else:
            named.setdefault(_key(doc.vessel), doc.vessel.strip())
    for k, vessel in named.items():
        if k not in eta_by_key:
            gaps.append(f"{vessel} has no expected arrival day")
    for k, (vessel, day) in eta_by_key.items():
        if k not in named:
            gaps.append(f"an expected day is given for {vessel}, but no document names it")
            continue
        if day <= 0:
            gaps.append(f"{vessel} is due on day {day:+d}, by T: not late, leave its boxes "
                        "out of the loan")
        elif day >= long_stop_day:
            gaps.append(f"{vessel} is due on day {day:+d}, on or after the long-stop date "
                        f"T+{long_stop_day}; its part cannot be covered")
    return gaps


def check_multi(swap_id: str, order: Order, docs, etas: dict, register: LotRegister,
                interests=(), bind_day: int = BIND_DAY, long_stop_day: int = LONG_STOP_DAY,
                tonnes_tolerance: float = 0.0) -> MultiResult:
    """Five checks over documents on one or more vessels. Does not change the register."""
    docs = tuple(docs)
    if not docs:
        raise ValueError("at least one document must be given")
    for doc in docs:
        if not isinstance(doc, TransportDoc):
            raise ValueError("every document must be a TransportDoc")
    _need_text(swap_id=swap_id)
    _need_day("bind_day", bind_day)
    _need_day("long_stop_day", long_stop_day)
    if long_stop_day <= 0:
        raise ValueError("the long-stop date must fall after T")
    if bind_day >= 0:
        raise ValueError("the loan must bind before T")
    if not 0 <= tonnes_tolerance < 1:
        raise ValueError("tonnes_tolerance must be at least 0 and below 1")
    _check_etas(etas)

    refs = tuple(dict.fromkeys(d.doc_ref for d in docs))
    label = ", ".join(refs)
    kinds = {d.kind for d in docs}
    what = (f"{len(docs)} {PLURALS[docs[0].kind]}" if len(kinds) == 1 else f"{len(docs)} documents")
    findings = []

    gaps = _split_match(order, docs, tonnes_tolerance, one_vessel=False)
    together = (f"{docs[0].kind} {label} matches" if len(docs) == 1 else
                f"{what} ({label}) together match")
    findings.append(Finding(CHECK_MATCH, not gaps, "; ".join(gaps) if gaps else
                            f"{together} booking {order.booking}: "
                            f"{order.teu} TEU, {order.tonnes:g} t"))

    others = [d for d in docs if not _same(d.holder, order.consignee)]
    findings.append(Finding(CHECK_HOLDER, not others,
                            "; ".join(f"{d.holder} holds the original {d.kind} {d.doc_ref}, "
                                      f"not {order.consignee}" for d in others) if others else
                            f"{order.consignee} holds every original ({label})"))

    live = [i for i in interests if i.doc_ref in refs and i.in_force_on(bind_day)]
    findings.append(Finding(CHECK_FREE, not live,
                            "; ".join(f"{i.holder} holds a {i.kind} over {i.doc_ref}" for i in live)
                            if live else f"no security interest over {label} on day {bind_day:+d}"))

    why = register.problems(refs, swap_id)
    findings.append(Finding(CHECK_ONE, not why, "; ".join(why) if why else
                            f"none of {label} is tied to another swap"))

    parts = group_parts(docs, etas)
    tgaps = _timing_gaps(docs, etas, long_stop_day)
    findings.append(Finding(CHECK_TIMING, not tgaps, "; ".join(tgaps) if tgaps else
                            "; ".join(f"{p.vessel} due day {p.eta_day:+d} with {p.teu} TEU"
                                      for p in parts) + f"; long stop T+{long_stop_day}"))
    return MultiResult(CollateralResult(swap_id, label, tuple(findings), refs), parts)


def bind_multi(swap_id: str, order: Order, docs, etas: dict, register: LotRegister,
               interests=(), bind_day: int = BIND_DAY, long_stop_day: int = LONG_STOP_DAY,
               tonnes_tolerance: float = 0.0) -> MultiResult:
    """Check, and tie every document to the swap only if all five checks pass."""
    result = check_multi(swap_id, order, docs, etas, register, interests, bind_day,
                         long_stop_day, tonnes_tolerance)
    if result.binds:
        register.tie_all(result.collateral.doc_refs, swap_id)
    return result


# ---------- the repayment plan ----------

@dataclass(frozen=True)
class Step:
    day: int                     # days after T
    vessel: str
    teu: int
    tonnes: float
    value_usd: float             # agreed value of this part (shared by TEU)
    doc_refs: tuple              # documents freed when this part repays
    owed_teu_after: int          # TEU the lender is still owed after this step
    owed_value_after_usd: float


@dataclass(frozen=True)
class Plan:
    swap_id: str
    order_teu: int
    agreed_value_usd: float
    long_stop_day: int
    steps: tuple

    @property
    def last_day(self) -> int:
        return self.steps[-1].day

    @property
    def teu_days(self) -> int:
        """TEU the lender has out, summed over each day until it is repaid."""
        return sum(s.teu * s.day for s in self.steps)

    @property
    def teu_days_one_vessel(self) -> int:
        """The same, had every box come on the last vessel."""
        return self.order_teu * self.last_day

    @property
    def full_exposure_days(self) -> int:
        """Days the lender is owed the whole order: until the first vessel repays."""
        return self.steps[0].day

    def owed_on(self, day: int) -> tuple:
        """(TEU, value) the lender is owed at the end of a day after T, on plan."""
        _need_day("day", day)
        if day < 0:
            return 0, 0.0
        teu, value = self.order_teu, self.agreed_value_usd
        for s in self.steps:
            if s.day <= day:
                teu, value = s.owed_teu_after, s.owed_value_after_usd
        return teu, value

    def long_stop_parts(self, **assumptions) -> tuple:
        """Each part priced on its own with the long-stop method (assumptions, not a quote)."""
        return tuple((s, LongStop(agreed_value_usd=s.value_usd, expected_delay_days=s.day,
                                  long_stop_day=self.long_stop_day, **assumptions))
                     for s in self.steps)

    def long_stop_one_vessel(self, day=None, **assumptions) -> LongStop:
        """The whole order priced as if it all came on one vessel, due `day` (default: the last)."""
        day = self.last_day if day is None else day
        return LongStop(agreed_value_usd=self.agreed_value_usd, expected_delay_days=day,
                        long_stop_day=self.long_stop_day, **assumptions)


def plan_repayment(result: MultiResult, agreed_value_usd: float,
                   long_stop_day: int = LONG_STOP_DAY) -> Plan:
    """The day each vessel repays its share, and what the lender is still owed after it.

    Only for a loan whose checks all passed. Values are rounded to cents; the last
    step takes the rounding, so the parts add up to the agreed value exactly."""
    if not result.binds:
        raise ValueError("the loan did not bind: " + "; ".join(result.reasons))
    if isinstance(agreed_value_usd, bool) or not agreed_value_usd > 0:
        raise ValueError("agreed value must be above zero")
    _need_day("long_stop_day", long_stop_day)
    parts = result.parts
    late = [p for p in parts if p.eta_day >= long_stop_day]
    if late:
        raise ValueError(f"{late[0].vessel} is due on or after the long stop T+{long_stop_day}")
    order_teu = sum(p.teu for p in parts)
    per_teu = agreed_value_usd / order_teu
    steps, owed_teu, owed_value = [], order_teu, round(agreed_value_usd, 2)
    for i, p in enumerate(parts):
        value = owed_value if i == len(parts) - 1 else round(per_teu * p.teu, 2)
        owed_teu -= p.teu
        owed_value = round(owed_value - value, 2)
        steps.append(Step(p.eta_day, p.vessel, p.teu, p.tonnes, value, p.doc_refs,
                          owed_teu, owed_value))
    return Plan(result.collateral.swap_id, order_teu, round(agreed_value_usd, 2),
                long_stop_day, tuple(steps))


# ---------- what actually happens on the return leg ----------

def repay_part(register: LotRegister, swap_id: str, step: Step) -> tuple:
    """Free one vessel's documents once its boxes have repaid their share.

    The swap's other documents stay tied. Raises if any of these documents is
    not tied to this swap (already freed, never tied, or another swap's)."""
    _need_text(swap_id=swap_id)
    wrong = [r for r in step.doc_refs if register.swap_for(r) != swap_id]
    if wrong:
        raise ValueError(f"{', '.join(wrong)} not tied to swap {swap_id}")
    return register.release_some(swap_id, step.doc_refs)


@dataclass(frozen=True)
class Outcome:
    vessel: str
    value_usd: float
    arrived_day: object          # int, or None if not arrived by the long stop
    repaid: bool                 # arrived before the long-stop date
    claim_usd: float             # agreed value claimed under the long stop (0 if repaid)


def settle(plan: Plan, arrivals: dict) -> tuple:
    """Each part against the day its vessel actually arrived.

    `arrivals` maps vessel to the day after T it arrived; a vessel left out has not
    arrived. A part that arrives before the long-stop date repays; one that does
    not makes a claim on its own agreed value only, never on parts already repaid.
    The claim is the agreed value; the insurer's net loss is smaller (see longstop.py)."""
    if not isinstance(arrivals, dict):
        raise ValueError("arrivals must map vessel to the day it arrived")
    arrived = {}
    for vessel, day in arrivals.items():
        if not isinstance(vessel, str) or not vessel.strip():
            raise ValueError("every vessel in arrivals must be named")
        _need_day(f"arrival day of {vessel.strip()}", day)
        if _key(vessel) in arrived:
            raise ValueError(f"vessel {vessel.strip()} is given two arrival days")
        arrived[_key(vessel)] = day
    known = {_key(s.vessel) for s in plan.steps}
    extra = [v for v in arrivals if _key(v) not in known]
    if extra:
        raise ValueError(f"{extra[0].strip()} carries no part of swap {plan.swap_id}")
    out = []
    for s in plan.steps:
        day = arrived.get(_key(s.vessel))
        repaid = day is not None and day < plan.long_stop_day
        out.append(Outcome(s.vessel, s.value_usd, day, repaid, 0.0 if repaid else s.value_usd))
    return tuple(out)


# ---------- mock run ----------

PLANT = "Demo Plant BV"
ORDER = Order("BK-DEMO-001", PLANT, "SABIC", "Geleen", "PP 575P", 40, 960)
AGREED_VALUE_USD = 1_200_000          # the worked case's cargo value (economics.py)
TONNES_PER_TEU = 24                   # mock, as collateral.py (960 t on 40 TEU)


def mock_part(ref: str, teu: int, vessel: str, **changes) -> TransportDoc:
    return mock_doc(doc_ref=ref, teu=teu, tonnes=teu * TONNES_PER_TEU, vessel=vessel, **changes)


def scenarios() -> list:
    """Mock multi-vessel cases on one shared register, in order."""
    reg = LotRegister()
    a = mock_part("BL-MV-A", 25, "MV DEMO")
    b = mock_part("BL-MV-B", 15, "MV OTHER")
    etas = {"MV DEMO": 11, "MV OTHER": 16}
    out = [("Two vessels: 25 TEU due T+11, 15 TEU due T+16", bind_multi("MV-1", ORDER, (a, b), etas, reg))]
    out.append(("Second vessel due after the long stop",
                bind_multi("MV-2", ORDER, (mock_part("BL-MV-C", 25, "MV DEMO"),
                                           mock_part("BL-MV-D", 15, "MV LATE")),
                           {"MV DEMO": 11, "MV LATE": 34}, reg)))
    out.append(("One vessel already arrives by T",
                bind_multi("MV-3", ORDER, (mock_part("BL-MV-E", 25, "MV DEMO"),
                                           mock_part("BL-MV-F", 15, "MV ONTIME")),
                           {"MV DEMO": 11, "MV ONTIME": 0}, reg)))
    out.append(("No expected day for one vessel, and a pledge on its bill",
                bind_multi("MV-4", ORDER, (mock_part("BL-MV-G", 25, "MV DEMO"),
                                           mock_part("BL-MV-H", 15, "MV UNKNOWN")),
                           {"MV DEMO": 11}, reg,
                           [SecurityInterest("BL-MV-H", "Demo Bank", "bank pledge")])))
    return out, reg


def format_multi(title: str, result: MultiResult) -> list:
    lines = [title, f"Swap {result.collateral.swap_id}, lot {result.collateral.doc_ref}: "
             + ("LOAN MAY BIND" if result.binds else "LOAN DOES NOT BIND")]
    for f in result.collateral.findings:
        lines.append(f"  [{'pass' if f.passed else 'FAIL'}] {f.check}: {f.detail}")
    return lines


def format_plan(plan: Plan) -> list:
    lines = [f"Repayment plan for swap {plan.swap_id} (agreed value ${plan.agreed_value_usd:,.0f}, "
             f"assumed shared by TEU; long stop T+{plan.long_stop_day})",
             f"  {'day':<6}{'vessel':<14}{'repays':<22}{'frees':<12}still owed"]
    lines.append(f"  {'T':<6}{'(loan made)':<14}{'-':<22}{'-':<12}"
                 f"{plan.order_teu} TEU, ${plan.agreed_value_usd:,.0f}")
    for s in plan.steps:
        repays = f"{s.teu} TEU, ${s.value_usd:,.0f}"
        lines.append(f"  {'T+' + str(s.day):<6}{s.vessel:<14}{repays:<22}{', '.join(s.doc_refs):<12}"
                     f"{s.owed_teu_after} TEU, ${s.owed_value_after_usd:,.0f}")
    saved = plan.teu_days_one_vessel - plan.teu_days
    lines += [f"  Lender's stock out: {plan.teu_days:,} TEU-days, against "
              f"{plan.teu_days_one_vessel:,} if all {plan.order_teu} TEU came on the last vessel "
              f"({saved:,} fewer). Owed the whole order for {plan.full_exposure_days} days."]
    parts = plan.long_stop_parts()
    whole = plan.long_stop_one_vessel()
    first = plan.long_stop_one_vessel(plan.steps[0].day)
    total = sum(ls.premium_usd for _, ls in parts)
    lines.append("  Long stop priced per vessel (method of longstop.py; assumptions, not a quote):")
    for s, ls in parts:
        lines.append(f"    {s.vessel:<13} ${s.value_usd:,.0f} due T+{s.day}: chance of passing "
                     f"{ls.chance_of_passing:.1%}, method estimate ${ls.premium_usd:,.0f}")
    lines.append(f"    together ${total:,.0f}. The whole order on one vessel: ${first.premium_usd:,.0f} "
                 f"if due T+{plan.steps[0].day}, ${whole.premium_usd:,.0f} if due T+{plan.last_day}.")
    lines.append("    Vessels assumed to slip independently; one event holding both would not "
                 "(see accumulation.py).")
    return lines


def report() -> str:
    cases, reg = scenarios()
    lines = [BANNER, ""]
    for title, result in cases:
        lines += format_multi(title, result) + [""]
    first = cases[0][1]
    plan = plan_repayment(first, AGREED_VALUE_USD)
    lines += format_plan(plan) + [""]
    lines.append("Return leg, mock: MV DEMO arrives T+12, MV OTHER is held and has not arrived "
                 f"by T+{plan.long_stop_day}.")
    repay_part(reg, plan.swap_id, plan.steps[0])
    lines.append(f"  after MV DEMO repays, documents still tied: "
                 f"{', '.join(reg.docs_for(plan.swap_id)) or 'none'}")
    for o in settle(plan, {"MV DEMO": 12}):
        lines.append(f"  {o.vessel:<13} " + (f"repaid on day +{o.arrived_day}" if o.repaid else
                                              f"long-stop claim on its part only: ${o.claim_usd:,.0f} agreed value "
                                              "(net loss smaller, see longstop.py)"))
    lines += ["", "The loan binds only when all five checks pass. Partial repayment, sharing value "
              "by TEU and the long stop per vessel are assumptions for the lender and counsel to set."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
