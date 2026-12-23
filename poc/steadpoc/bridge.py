"""One bridge, end to end, on mock data: the lead product since 2026-12-23.

ILLUSTRATIVE. Every plant, distributor, booking and lot here is invented, and every cost is
an assumption (`economics.BridgeCase`). Nothing here is an offer of insurance.

What it walks through:

0. what was agreed at the start of the year: a reserve at the port, the stock days and the
   yearly layers;
1. early warning: every tracking update, and the one that outruns the plant's stock;
2. sizing: only the containers that cover the gap, not the whole late lot. When the gap is
   bigger than the reserve, the warning is the time to line up a second purchase;
3. the stock check: the reserved lot, and why every other lot at the port was turned down;
4. the release: after the boxes have missed their date, as late as is safe, sized again on
   that day's estimate;
5. after arrival: the port's record alone decides whether the bridge counts toward the
   yearly cover, and how much of it.

Alert early, release late. T is the arrival date confirmed when the boxes are loaded. The
stock days are what the plant still holds when that shipment would normally reach it. The
reserved lot and the late boxes make the same trip from the same port, so with 5 stock days
the lot can leave as late as T+5 and still arrive before the line stops. On T+5 a delay longer
than the plant's stock is no longer a forecast. We keep `IN_HAND_DAYS` for papers and trucks
(an assumption), so the worked case releases on T+3.

Rules the cover would rest on (proposed, for underwriters to set):
- the stock days are agreed in writing at the start of the year, lane by lane, so the trigger
  does not rest on what the plant says later;
- a bridge counts only if the port's record of the boxes' arrival shows a delay longer than
  those days (the boxes, not the ship: a ship can arrive on time without boxes moved off it);
- the cover pays only for the containers that the recorded delay needed. If the boxes come
  sooner than expected, the plant pays for the rest and keeps the stock;
- one late shipment is one bridge, however many purchases it takes, so the cap per bridge holds;
- the insurer reads the port's record, not stead.ai, which is paid a flat yearly fee and gains
  nothing from calling a bridge.

Run: (cd poc && python3 -m steadpoc.bridge)
     (cd poc && python3 -m steadpoc.bridge --bridges-so-far 5)   this one falls to the cover
     (cd poc && python3 -m steadpoc.bridge --estimate 4)         the boxes catch up: not released
     (cd poc && python3 -m steadpoc.bridge --estimate 14)        the delay outlasts the reserve
     (cd poc && python3 -m steadpoc.bridge --port-delay 4)       released, then the boxes come sooner
     (cd poc && python3 -m steadpoc.bridge --video)              four screens, Enter to advance
"""
import argparse
import sys
import textwrap
from dataclasses import dataclass, field, replace

from .annualcover import Layer, Plant
from .demo_video import SCREEN_LINES, WIDTH, play
from .economics import BridgeCase
from .matching import Lot, Need, why_not
from .warning import EtaUpdate, evaluate

BANNER = "ILLUSTRATIVE, MOCK DATA: assumptions, not data. Not an offer of insurance."
NO_CAPACITY = ("The yearly cover is proposed. No Lloyd's capacity, insurer, distributor or "
               "customer is committed today.")
BOOKING = "BK-DEMO-002"
GOODS = ("Producer A", "Site 1", "PP-100", "Rotterdam")     # invented: no real maker, site or grade
IN_HAND_DAYS = 2                    # days kept for papers and trucks before the last safe day; assumption

PLANT_PAYS = "the plant pays"
COVER_PAYS = "the proposed cover would pay"
NOT_COUNTED = "the plant pays, and it does not count toward the year"


@dataclass(frozen=True)
class Reserve:
    """Stock a distributor keeps on call for one plant, for a yearly fee. Invented."""
    distributor: str = "Hub B"
    producer: str = GOODS[0]
    plant: str = GOODS[1]
    grade: str = GOODS[2]
    port: str = GOODS[3]
    teu: int = 8

    def __post_init__(self):
        if self.teu < 1:
            raise ValueError("a reserve holds at least one container")

    def lot(self) -> Lot:
        return Lot(self.distributor, self.producer, self.plant, self.grade, self.port, self.teu, 0,
                   "RESERVED")


@dataclass(frozen=True)
class Update:
    days_before: int
    delay_days: int
    note: str


FEED = (Update(18, 2, "congestion at the transhipment port"),
        Update(13, 4, "vessel leaves the transhipment port late"),
        Update(9, 11, "boxes moved to a later ship"))

# other lots at the port, to show that only identical stock qualifies. All invented.
OTHER_LOTS = (Lot("Hub A", "Producer A", "Site 1", "PP-90", "Rotterdam", 20),
              Lot("Hub A", "Producer A", "Site 1", "PP-100", "Antwerp", 20),
              Lot("Hub C", "Producer A", "Site 2", "PP-100", "Rotterdam", 40),
              Lot("Hub D", "Producer A", "Site 1", "PP-100", "Rotterdam", 8, 20))


def _whole(n, what: str) -> int:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"{what} must be a whole number, 0 or more")
    return n


def latest_release_day(case: BridgeCase) -> int:
    """Last day after T on which the reserved lot can leave the port and still reach the plant
    before its own stock ends. The trip from the port is the same for both, so it cancels out."""
    return case.safety_stock_days


def release_day(case: BridgeCase) -> int:
    """As late as is safe, with IN_HAND_DAYS to spare, and never before the boxes miss T."""
    return max(0, latest_release_day(case) - IN_HAND_DAYS)


@dataclass(frozen=True)
class Settlement:
    confirmed: bool
    number_this_year: int | None      # None when the bridge does not count
    who_pays: str
    cover_pays_usd: float
    counted_teu: int                  # containers the recorded delay needed, of those released
    reason: str


def settle(case: BridgeCase, port_delay_days: int, bridges_so_far: int = 0,
           layer: Layer = Layer(), released_teu: int | None = None) -> Settlement:
    """Who pays for a released bridge, once the port's arrival record is in. The record sets
    both the trigger and the size: containers beyond what the recorded delay needed stay with
    the plant. `released_teu` defaults to the bridge as sized in `case`."""
    _whole(port_delay_days, "port delay")
    _whole(bridges_so_far, "bridges so far")
    released = case.bridge_teu if released_teu is None else _whole(released_teu, "containers released")
    if port_delay_days <= case.safety_stock_days:
        return Settlement(False, None, NOT_COUNTED, 0.0, 0,
                          f"the port's record shows {port_delay_days} days late, within the "
                          f"{case.safety_stock_days} days of stock agreed for the year")
    number = bridges_so_far + 1
    counted = min(released, replace(case, delay_days=port_delay_days).bridge_teu)
    reason = (f"the port's record shows {port_delay_days} days late, beyond the "
              f"{case.safety_stock_days} days agreed, so this is confirmed bridge {number} of the year")
    if layer.bridges_paid(number) > layer.bridges_paid(bridges_so_far):
        return Settlement(True, number, COVER_PAYS, min(case.cost_of(counted), layer.max_per_bridge_usd),
                          counted, reason)
    return Settlement(True, number, PLANT_PAYS, 0.0, counted, reason)


@dataclass(frozen=True)
class Bridge:
    """A bridge that is planned: sized and matched, with nothing spent yet."""
    case: BridgeCase                       # sized on the last update before T
    reserve: Reserve
    lead_days: int                         # days before T the first alert came
    refused: tuple = field(default_factory=tuple)        # (lot, reason)

    @property
    def teu(self) -> int:
        """Containers planned: what the gap needs, up to what the reserve holds."""
        return min(self.case.bridge_teu, self.reserve.teu)


def plan(case: BridgeCase = BridgeCase(), reserve: Reserve = Reserve(), feed=FEED,
         others=OTHER_LOTS) -> Bridge | None:
    """Read the whole feed. An alert at the first update that outruns the stock; the size from
    the last one. None when no update outruns it, or when the last one no longer does.
    ValueError when the reserve is not this plant's stock; a reserve that is only too small
    still buys days (see `release`)."""
    first = alert = None
    sized = case
    for u in feed:
        alert = evaluate(EtaUpdate(BOOKING, u.days_before, u.delay_days), case.safety_stock_days)
        first = first or alert
        sized = replace(case, delay_days=u.delay_days)
    if alert is None:
        return None
    need = Need(*GOODS, teu=sized.bridge_teu, days_until_needed=first.lead_days + latest_release_day(case))
    problem = why_not(reserve.lot(), need)
    if problem:
        raise ValueError(f"the reserve cannot serve this shipment: {problem}")
    refused = tuple((lot, why_not(lot, need) or "identical, not reserved") for lot in others)
    return Bridge(sized, reserve, first.lead_days, refused)


@dataclass(frozen=True)
class Release:
    """What the distributor is asked to send, sized on the release day's estimate."""
    case: BridgeCase                       # with the delay as estimated on that day
    teu: int                               # 0 when the plant's own stock covers the delay

    @property
    def cost_usd(self) -> float:
        return self.case.cost_of(self.teu)

    @property
    def short_teu(self) -> int:
        """Containers the gap needs beyond the reserve: the size of a second purchase."""
        return self.case.bridge_teu - self.teu

    @property
    def covers_delay_of(self) -> int:
        """The longest delay, in days, that own stock plus this release carry the line through.
        It is also the last day after T on which a second purchase can leave the port."""
        return self.case.safety_stock_days + self.case.days_covered(self.teu)

    def days_stopped(self, delay_days: int) -> int:
        """Days the line would still stop if the boxes take this long and nothing more comes."""
        return max(0, _whole(delay_days, "delay") - self.covers_delay_of)


def release(bridge: Bridge, estimate: int) -> Release:
    """On the release day: size the gap again on the latest estimate, and send no more than
    it needs and no more than the reserve holds. Nothing goes if the plant's stock covers it."""
    now = replace(bridge.case, delay_days=_whole(estimate, "estimate"))
    return Release(now, min(now.bridge_teu, bridge.reserve.teu))


def _usd(x: float) -> str:
    return f"${x:,.0f}"


def _day(n: int) -> str:
    return "T" if n == 0 else f"T{n:+d}"


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def _wrap(text: str, first: str = "   ", rest: str | None = None) -> list[str]:
    return textwrap.wrap(text, WIDTH, initial_indent=first, subsequent_indent=first if rest is None else rest,
                         break_on_hyphens=False)


def _row(label: str, value: str) -> list[str]:
    """A label and its value, wrapped under itself."""
    return _wrap(value, f"   {label:<14} ", " " * 18)


def _stock_line(lot, teu: int, note: str) -> str:
    where = f"  {lot.distributor}  {lot.producer} {lot.grade} ({lot.plant}), {lot.port}"
    return f"{where:<46}{teu:>3} TEU  {note}"


def _needs(c: BridgeCase) -> str:
    """What a gap needs, in words that stay true when it is longer than the late lot."""
    over = ", more than the whole late lot" if c.teu_needed > c.late_teu else ""
    return f"{_days(c.gap_days)}, which needs {c.teu_needed} TEU{over}"


def _warned(case: BridgeCase, plant: Plant, layer: Layer, reserve: Reserve, feed) -> list[str]:
    first, last = layer.plant_pays_first + 1, layer.plant_pays_first + layer.cover_pays_next
    lines = ["0. AGREED AT THE START OF THE YEAR, before any ship is late",
             *_row("Reserve", f"{reserve.distributor} keeps {reserve.teu} TEU of {reserve.producer} "
                              f"{reserve.grade} ({reserve.plant}) on call at {reserve.port}, for "
                              f"{_usd(plant.reserve_fee_usd)} a year"),
             *_row("Stock days", f"{case.safety_stock_days}, in writing: what the plant still holds when a "
                                 "shipment normally reaches it"),
             *_row("Who pays", f"bridges 1 to {layer.plant_pays_first} the plant; bridges {first} to {last} "
                               f"the proposed cover, up to {_usd(layer.yearly_limit_usd)} a year"), "",
             "1. EARLY WARNING (we buy the tracking; we decide when a change matters)"]
    alerted = False
    for u in feed:
        alert = evaluate(EtaUpdate(BOOKING, u.days_before, u.delay_days), case.safety_stock_days)
        lines.append(f"   T-{u.days_before:<4} now {_days(u.delay_days)} late ({u.note})")
        if alert and not alerted:
            alerted = True
            lines.append(f"          -> ALERT: the line would stop {_days(alert.stockout_days)}")
        elif alert:
            lines.append(f"          -> the gap is now {_days(alert.stockout_days)}")
        else:
            lines.append(f"          -> {'cleared' if alerted else 'no alert'}: "
                         f"{_days(case.safety_stock_days)} of stock cover it")
            alerted = False
    return lines


def walk(case: BridgeCase = BridgeCase(), estimate: int | None = None,
         port_delay_days: int | None = None, bridges_so_far: int = 0, plant: Plant = Plant(),
         layer: Layer = Layer(), reserve: Reserve = Reserve(), feed=FEED) -> list[list[str]]:
    """The whole story as up to four blocks of lines, at most WIDTH columns, one a screen:
    agreed and warned; sized and matched; released; settled. It stops early when no bridge
    is needed or when the boxes catch up."""
    nothing_committed = ["", *_wrap(NO_CAPACITY, "")]
    warned = _warned(case, plant, layer, reserve, feed)
    b = plan(case, reserve, feed)
    if b is None:
        return [warned, [*_wrap("RESULT: no bridge needed. The plant's own stock covers the delay, and nothing "
                                "is spent beyond the yearly reserve.", ""), *nothing_committed]]

    c = b.case
    sized = ["2. SIZE THE GAP. Nothing is spent yet",
             f"   {_days(c.gap_days)} x {c.late_teu} TEU every {c.lot_lasts_days:g} days = {c.teu_needed} TEU "
             f"({_usd(c.teu_needed * c.usd_per_teu)} of resin)"]
    if c.teu_needed < c.late_teu:
        sized.append(f"   The other {c.late_teu - c.teu_needed} TEU of the late shipment need no replacing")
    if b.teu < c.bridge_teu:
        covers = c.safety_stock_days + c.days_covered(b.teu)
        sized += _wrap(f"The reserve holds {reserve.teu}: enough for a delay of up to {_days(covers)}. The warning "
                       f"leaves {b.lead_days + covers} days to line up {c.bridge_teu - b.teu} TEU more")
    else:
        sized.append(f"   The reserve of {reserve.teu} TEU covers it: no second purchase to line up")
    sized += ["", "3. STOCK CHECK: same producer, site and grade code, at the port, in time",
              _stock_line(reserve, b.teu, ">> RESERVED FOR THE PLANT")]
    sized += [_stock_line(lot, lot.teu, reason) for lot, reason in b.refused]

    latest, today = latest_release_day(c), release_day(c)
    r = release(b, c.delay_days if estimate is None else estimate)
    now = r.case                                       # the same case on the release day's estimate
    if r.teu == 0:
        lands = (f"the boxes landed on {_day(now.delay_days)}" if now.delay_days <= today
                 else f"the boxes are still missing, but expected on {_day(now.delay_days)}")
        again = "" if now.delay_days <= today else f" If they slip again, it can still go until {_day(latest)}"
        return [warned, sized, [
            f"4. AFTER T, on {_day(today)}: {lands}",
            *_wrap("-> NOT RELEASED: the plant's own stock covers it. Nothing is spent beyond the yearly "
                   f"reserve.{again}", rest="      "), *nothing_committed]]
    released = [f"4. AFTER T: the boxes are still not at the port, now expected {_days(now.delay_days)} late",
                *_wrap(f"The lot can leave as late as {_day(latest)} and still reach the plant before its own stock "
                       "ends: it makes the same trip from the port as the late boxes")]
    if now.teu_needed != c.teu_needed:
        released += _wrap(f"Sized again: the gap is now {_needs(now)}")
    if r.short_teu:
        until = (f", to last until the next lot, due on {_day(int(now.lot_lasts_days))}"
                 if now.teu_needed > now.late_teu else "")
        released += _wrap(f"The reserve covers a delay of up to {_days(r.covers_delay_of)}. A second purchase of "
                          f"{r.short_teu} TEU must leave the port by {_day(r.covers_delay_of)}{until}")
    released += [f"   -> RELEASED on {_day(today)}, with {_days(latest - today)} in hand", "=" * (WIDTH - 2),
                 *_row("Seller", f"{reserve.distributor}, a distributor with stock in {reserve.port}"),
                 *_row("Buyer", "The insured plant. It stays the receiver of its late boxes"),
                 *_row("Bridge", f"{r.teu} TEU, planned {_days(b.lead_days)} before T"),
                 *_row("Released on", "A delivery order, plus a customs declaration if in bond"),
                 *_row("Late boxes", f"Land on {_day(now.delay_days)} and go straight to the line"),
                 *_row("Next order", f"{r.teu} TEU smaller, so the resin itself is no extra cost"),
                 *_row("Extra cost", f"{_usd(r.cost_usd)}: distributor's margin "
                                     f"{_usd(r.teu * c.margin_usd_per_teu)}, transport and storage "
                                     f"{_usd(r.teu * c.logistics_usd_per_teu)}"),
                 *_row("stead.ai", f"{_usd(0)} on this bridge: a flat {_usd(plant.subscription_usd)} a year instead"),
                 *_row("With no action", f"Line stops {_days(now.gap_days)}: {_usd(now.stoppage_low_usd)} to "
                                         f"{_usd(now.stoppage_high_usd)}")]

    port_delay = now.delay_days if port_delay_days is None else _whole(port_delay_days, "port delay")
    if port_delay < today:
        raise ValueError(f"the boxes were still missing on {_day(today)}, so the port's record cannot show "
                         f"{_days(port_delay)}")
    s = settle(c, port_delay, bridges_so_far, layer, r.teu)
    owed = s.cover_pays_usd or r.cost_usd
    settled = ["5. AFTER ARRIVAL: the insurer reads the port's record, not our forecast",
               *_wrap(s.reason[0].upper() + s.reason[1:]),
               f"   -> {s.who_pays.upper()}: {_usd(owed)}"]
    if s.confirmed and s.cover_pays_usd == 0 and s.number_this_year > layer.plant_pays_first:
        settled.append(f"      Above the yearly limit of {_usd(layer.yearly_limit_usd)}")
    if 0 < s.cover_pays_usd < r.cost_usd:
        why = (f"the recorded delay needed {s.counted_teu} of the {r.teu} TEU" if s.counted_teu < r.teu
               else "the cap per bridge")
        settled += _wrap(f"The plant pays the other {_usd(r.cost_usd - s.cover_pays_usd)}: {why}", "      ")
    if not s.confirmed:
        settled.append("      The stock is not wasted: the plant keeps and uses it")
    if r.days_stopped(port_delay):
        settled += _wrap(f"The bridge covered a delay of up to {_days(r.covers_delay_of)}. Without a second purchase "
                         f"the line stops {_days(r.days_stopped(port_delay))}, unless another lot lands first, and the "
                         "cover does not pay for that", "      ")
    return [warned, sized, released, settled + nothing_committed]


def report(case: BridgeCase = BridgeCase(), **kwargs) -> str:
    """The walk as one page of text."""
    intro = [BANNER, "", f"stead.ai demo: one bridge, booking {BOOKING}",
             *_wrap(f"{case.late_teu} TEU of {GOODS[0]} {GOODS[2]} due at {GOODS[3]} on day T, the date confirmed "
                    f"when they were loaded. The plant holds {_days(case.safety_stock_days)} of stock.", "")]
    return "\n\n".join("\n".join(block) for block in [intro, *walk(case, **kwargs)])


def video_screens(case: BridgeCase = BridgeCase(), **kwargs) -> list[list[str]]:
    """The same walk for a screen recording: at most SCREEN_LINES lines and WIDTH columns a
    screen, each carrying the banner, so any paused frame is labelled."""
    blocks = walk(case, **kwargs)
    screens = [[f"stead.ai demo, booking {BOOKING}, screen {k} of {len(blocks)}", BANNER, "-" * (WIDTH - 2), "",
                *block] for k, block in enumerate(blocks, 1)]
    for screen in screens:
        if len(screen) > SCREEN_LINES or any(len(line) > WIDTH for line in screen):
            raise ValueError("a video screen does not fit; shorten its text")
    return screens


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="steadpoc.bridge", description="Walk one bridge on screen (mock data).")
    ap.add_argument("--stock-days", type=int, default=5, help="days of stock agreed for the year")
    ap.add_argument("--estimate", type=int, default=None,
                    help="days late expected on the release day (default: as in the last tracking update)")
    ap.add_argument("--port-delay", type=int, default=None,
                    help="days late in the port's arrival record (default: as expected on the release day)")
    ap.add_argument("--bridges-so-far", type=int, default=0, help="confirmed bridges already used this year")
    ap.add_argument("--video", action="store_true", help="short screens for a screen recording, Enter to advance")
    ap.add_argument("--no-pause", action="store_true", help="with --video: print every screen at once")
    a = ap.parse_args(argv)
    if a.no_pause and not a.video:
        ap.error("--no-pause needs --video")
    given = dict(estimate=a.estimate, port_delay_days=a.port_delay, bridges_so_far=a.bridges_so_far)
    try:
        if a.video:
            pause = not a.no_pause
            play(video_screens(BridgeCase(safety_stock_days=a.stock_days), **given), sys.stdout, pause,
                 clear=pause and sys.stdout.isatty())
        else:
            print(report(BridgeCase(safety_stock_days=a.stock_days), **given))
    except ValueError as e:
        ap.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
