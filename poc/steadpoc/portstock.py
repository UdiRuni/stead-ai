"""One late ship and the shared port stock, end to end, on mock data: the demo.

ILLUSTRATIVE. Every plant, distributor, booking and tank here is invented, and every cost is an
assumption (`economics.DrawCase`). Nothing here is an offer of insurance.

What it walks through, on four screens:

1. what the group agreed at the start of the year, and the tracking updates that raise the alarm;
2. the gap in days, tonnes and whole tanks, the register of the port stock, and why other stock at
   the port will not do;
3. the draw, as late as is safe, and the refill when the plant's own late tanks land;
4. the proposed cover: two records decide whether it pays, the port's record of the plant's tanks and the
   register of the port stock.

Warn early, draw late. T is the arrival date confirmed when the tanks are loaded. The stock days
are what the plant still has when that ship would normally serve it. The port stock and the late
tanks make the same trip from the same port, so with 20 stock days a tank can leave as late as
T+20 and still arrive in time. We keep `IN_HAND_DAYS` for papers and trucks (an assumption).

Rules the cover would rest on (proposed, for underwriters to set):
- each plant's stock days and its agreed sum a day are fixed in writing at the start of the year;
- it pays only when the port's record shows the tanks later than those days AND the register shows
  the port stock could not fill the gap. A plant that never asks for the stock is not paid;
- it pays by the day, up to a yearly number of days a plant and a yearly limit for the group;
- the group keeps its port stock filled: a plant that draws gives the same number of tanks back
  from its own late shipment, before any of it goes to its line;
- the insurer reads the two records, not stead.ai, which is paid a flat yearly fee and gains
  nothing from a draw or a claim.

Run: (cd poc && python3 -m steadpoc.portstock)
     (cd poc && python3 -m steadpoc.portstock --free 0)           a bad year: the port stock is empty
     (cd poc && python3 -m steadpoc.portstock --free 1)           one tank left: part drawn, part covered
     (cd poc && python3 -m steadpoc.portstock --estimate 15)      the tanks catch up: nothing drawn
     (cd poc && python3 -m steadpoc.portstock --port-delay 19)    drawn, then the ship comes sooner
     (cd poc && python3 -m steadpoc.portstock --video)            four screens, Enter to advance
"""
import argparse
import sys
import textwrap
from dataclasses import dataclass, field, replace

from .demo_video import SCREEN_LINES, WIDTH, play
from .economics import DrawCase
from .matching import Lot, Need, why_not
from .sharedstock import COVER, FEE_USD, PLANTS, TANKS_EACH
from .warning import EtaUpdate, evaluate

BANNER = "ILLUSTRATIVE, MOCK DATA: assumptions, not data. Not an offer of insurance."
NO_CAPACITY = ("The cover is proposed. No Lloyd's capacity, insurer, terminal, distributor or plant is "
               "committed today.")
BOOKING = "BK-DEMO-003"
GOODS = ("Producer A", "Site 1", "TDI-80", "Rotterdam")     # invented: no real maker, site or grade
IN_HAND_DAYS = 2                    # days kept for papers and trucks before the last safe day; assumption


def _whole(n, what: str) -> int:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"{what} must be a whole number, 0 or more")
    return n


@dataclass(frozen=True)
class PortStock:
    """The shared stock and its register on the day of the draw. Invented."""
    distributor: str = "Hub B"
    producer: str = GOODS[0]
    plant: str = GOODS[1]
    grade: str = GOODS[2]
    port: str = GOODS[3]
    plants: int = PLANTS
    tanks: int = PLANTS * TANKS_EACH
    out: int = 4                    # drawn by other plants and not yet given back

    def __post_init__(self):
        if _whole(self.plants, "plants") < 1 or _whole(self.tanks, "tanks") < 1:
            raise ValueError("a port stock serves at least one plant and holds at least one tank")
        if _whole(self.out, "tanks out") > self.tanks:
            raise ValueError("more tanks out than the port stock holds")

    @property
    def free(self) -> int:
        return self.tanks - self.out

    def lot(self) -> Lot:
        """Tanks out come back, so the check is on the whole stock, not on what is free today."""
        return Lot(self.distributor, self.producer, self.plant, self.grade, self.port, self.tanks, 0, "PORT STOCK")


@dataclass(frozen=True)
class Update:
    days_before: int
    delay_days: int
    note: str


FEED = (Update(24, 6, "congestion at the transhipment port"),
        Update(13, 14, "the ship leaves the transhipment port late"),
        Update(4, 26, "tanks moved to a later ship"))

# other stock at the port, to show that only the approved product qualifies. All invented.
OTHERS = (Lot("Hub A", "Producer A", "Site 1", "TDI-65", "Rotterdam", 6),
          Lot("Hub A", "Producer A", "Site 1", "TDI-80", "Antwerp", 9),
          Lot("Hub C", "Producer B", "Site 4", "TDI-80", "Rotterdam", 12))


def latest_day(case: DrawCase) -> int:
    """Last day after T on which a tank can leave the port and still reach the plant before its
    own stock ends. The trip is the same as for the late tanks, so it cancels out."""
    return case.stock_days


def draw_day(case: DrawCase) -> int:
    """As late as is safe, with IN_HAND_DAYS to spare, and never before the tanks miss T."""
    return max(0, latest_day(case) - IN_HAND_DAYS)


@dataclass(frozen=True)
class Plan:
    """A draw that is planned: sized and checked, with nothing bought yet."""
    case: DrawCase                         # sized on the last update before T
    stock: PortStock
    lead_days: int                         # days before T the first alert came
    refused: tuple = field(default_factory=tuple)        # (lot, reason)


def plan(case: DrawCase = DrawCase(), stock: PortStock = PortStock(), feed=FEED, others=OTHERS) -> Plan | None:
    """Read the whole feed. An alert at the first update that outruns the plant's stock; the size
    from the last one. None when no update outruns it, or when the last one no longer does.
    ValueError when the port stock is not what this plant has approved."""
    first = alert = None
    sized = case
    for u in feed:
        alert = evaluate(EtaUpdate(BOOKING, u.days_before, u.delay_days), case.stock_days)
        first = first or alert
        sized = replace(case, delay_days=u.delay_days)
    if alert is None:
        return None
    need = Need(*GOODS, teu=sized.tanks_needed, days_until_needed=first.lead_days + latest_day(case))
    problem = why_not(stock.lot(), need)
    if problem:
        raise ValueError(f"the port stock cannot serve this plant: {problem}")
    refused = tuple((lot, why_not(lot, need) or "approved, but not in the shared stock") for lot in others)
    return Plan(sized, stock, first.lead_days, refused)


@dataclass(frozen=True)
class Draw:
    """What leaves the port stock, sized on the draw day's estimate."""
    case: DrawCase                         # with the delay as estimated on that day
    tanks: int                             # 0 when the plant's own stock covers it, or nothing is free

    @property
    def cost_usd(self) -> float:
        return self.case.cost_of(self.tanks)

    @property
    def short_tanks(self) -> int:
        return self.case.tanks_needed - self.tanks

    @property
    def covers_delay_of(self) -> int:
        """The longest delay, in days, that own stock plus this draw carry the line through."""
        return self.case.stock_days + self.case.days_covered(self.tanks)

    def days_stopped(self, delay_days: int) -> int:
        """Days the line would still stop with this delay, if nothing else lands first."""
        return max(0, _whole(delay_days, "delay") - self.covers_delay_of)


def draw(p: Plan, estimate: int) -> Draw:
    """On the draw day: size the gap again on the latest estimate, and take no more than it needs
    and no more than is free."""
    now = replace(p.case, delay_days=_whole(estimate, "estimate"))
    return Draw(now, min(now.tanks_needed, p.stock.free))


@dataclass(frozen=True)
class Settlement:
    late_enough: bool                 # the port's record is beyond the agreed stock days
    days_stopped: int
    days_paid: int
    paid_usd: float


def settle(d: Draw, port_delay_days: int, agreed_usd: float, days_used: int = 0,
           plant_days: int = COVER.plant_days) -> Settlement:
    """What the proposed cover would pay this plant once both records are in. `days_used` are the
    days already paid to it this year; the group's yearly limit comes on top (`sharedstock.py`)."""
    _whole(port_delay_days, "port delay")
    _whole(days_used, "days already paid")
    if agreed_usd < 0:
        raise ValueError("the agreed sum cannot be negative")
    late = port_delay_days > d.case.stock_days
    stopped = d.days_stopped(port_delay_days) if late else 0
    # a stop that free tanks could have bridged is not a shortage: those days are the plant's own
    paid = min(stopped, max(0, plant_days - days_used)) if d.short_tanks else 0
    return Settlement(late, stopped, paid, paid * agreed_usd)


def _usd(x: float) -> str:
    return f"${x:,.0f}"


def _day(n: int) -> str:
    return "T" if n == 0 else f"T{n:+d}"


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def _tanks(n: int) -> str:
    return f"{n} tank" if n == 1 else f"{n} tanks"


def _wrap(text: str, first: str = "   ", rest: str | None = None) -> list[str]:
    return textwrap.wrap(text, WIDTH, initial_indent=first, subsequent_indent=first if rest is None else rest,
                         break_on_hyphens=False)


def _row(label: str, value: str) -> list[str]:
    """A label and its value, wrapped under itself."""
    return _wrap(value, f"   {label:<13} ", " " * 17)


def _agreed(case: DrawCase, stock: PortStock, agreed_usd: float, feed) -> list[str]:
    site = min(int(case.site_days), case.stock_days)
    where = (f"{site} in its own tanks, which may hold {case.site_tonnes:g} tonnes, and {case.stock_days - site} "
             "waiting at the port" if case.stock_days > site else "all in its own tanks")
    lines = ["0. AGREED AT THE START OF THE YEAR, before any ship is late",
             *_row("Port stock", f"{_tanks(stock.tanks)} of {case.tank_tonnes:g} tonnes of {stock.producer} {stock.grade} "
                                 f"at {stock.port}, kept by {stock.distributor}, shared by {stock.plants} plants"),
             *_row("Own stock", f"{_days(case.stock_days)} when a ship is due: {where}"),
             *_row("Cover", f"proposed: {_usd(agreed_usd)} for each day the line stops because the port stock is "
                            f"empty, up to {_days(COVER.plant_days)} a year"), "",
             "1. EARLY WARNING (we buy the tracking; we decide when a change matters)"]
    alerted = False
    for u in feed:
        alert = evaluate(EtaUpdate(BOOKING, u.days_before, u.delay_days), case.stock_days)
        lines.append(f"   T-{u.days_before:<3} now {_days(u.delay_days)} late ({u.note})")
        if alert and not alerted:
            alerted = True
            lines.append(f"         -> ALERT: the line would stop {_days(alert.stockout_days)}")
        elif alert:
            lines.append(f"         -> the gap is now {_days(alert.stockout_days)}")
        else:
            lines.append(f"         -> {'cleared' if alerted else 'no alert'}: {_days(case.stock_days)} of stock cover it")
            alerted = False
    return lines


def walk(case: DrawCase = DrawCase(), estimate: int | None = None, port_delay_days: int | None = None,
         agreed_usd: float | None = None, days_used: int = 0, stock: PortStock = PortStock(),
         feed=FEED) -> list[list[str]]:
    """The whole story as up to four blocks of lines, at most WIDTH columns, one a screen. It stops
    early when no draw is needed or when the tanks catch up."""
    agreed_usd = case.downtime_low_usd if agreed_usd is None else agreed_usd
    nothing_committed = ["", *_wrap(NO_CAPACITY, "")]
    warned = _agreed(case, stock, agreed_usd, feed)
    p = plan(case, stock, feed)
    if p is None:
        return [warned, [*_wrap("RESULT: no draw needed. The plant's own stock covers the delay, and nothing is "
                                "spent beyond its yearly share.", ""), *nothing_committed]]

    c = p.case
    sized = ["2. SIZE THE GAP. Nothing is bought yet",
             f"   {_days(c.gap_days)} x {c.tonnes_a_day:.1f} tonnes of TDI a day = {c.gap_days * c.tonnes_a_day:.0f} tonnes: "
             f"{_tanks(c.tanks_needed)}",
             f"   The late shipment is {_tanks(c.late_tanks)}. Only the gap needs filling", "",
             f"3. THE REGISTER of the port stock, read on {_day(draw_day(c))}",
             f"   Kept {stock.tanks}, out with other plants {stock.out}, free {stock.free}",
             f"   {stock.distributor}  {stock.producer} {stock.grade} ({stock.plant}), {stock.port:<11} >> APPROVED BY THE GROUP"]
    sized += [f"   {lot.distributor}  {lot.producer} {lot.grade} ({lot.plant}), {lot.port:<11} {reason}" for lot, reason in p.refused]

    latest, today = latest_day(c), draw_day(c)
    d = draw(p, c.delay_days if estimate is None else estimate)
    now = d.case
    if now.gap_days == 0:
        lands = (f"the tanks landed on {_day(now.delay_days)}" if now.delay_days <= today
                 else f"the tanks are still missing, but expected on {_day(now.delay_days)}")
        again = "" if now.delay_days <= today else f" If they slip again, a draw can still leave until {_day(latest)}"
        return [warned, sized, [
            f"4. AFTER T, on {_day(today)}: {lands}",
            *_wrap(f"-> NOTHING DRAWN: the plant's own stock covers it. Nothing is spent beyond its yearly share.{again}",
                   rest="      "), *nothing_committed]]
    drawn = [f"4. THE DRAW, on {_day(today)}: the tanks are still not at the port, now {_days(now.delay_days)} late",
             *_wrap(f"A tank can leave as late as {_day(latest)} and still arrive before the plant's own stock ends")]
    if now.tanks_needed != c.tanks_needed:
        drawn += _wrap(f"Sized again: the gap is now {_days(now.gap_days)}, which needs {_tanks(now.tanks_needed)}")
    if d.tanks:
        drawn += [f"   -> DRAWN: {_tanks(d.tanks)}, with {_days(latest - today)} in hand",
                  *_row("Sale", f"{stock.distributor} sells, the plant buys {_usd(now.value_of(d.tanks))} of {stock.grade} at the "
                                "agreed price"),
                  *_row("Extra cost", f"{_usd(d.cost_usd)}: distributor's margin {_usd(now.margin_on(d.tanks))}, release, "
                                      f"transport and storage {_usd(now.handling_of(d.tanks))}"),
                  *_row("stead.ai", f"{_usd(0)} on this draw: a flat {_usd(FEE_USD)} a year instead"),
                  *_row("With no draw", f"the line stops {_days(now.gap_days)}: {_usd(now.stoppage_low_usd)} to "
                                        f"{_usd(now.stoppage_high_usd)}")]
    if d.short_tanks:
        drawn += _wrap(f"-> THE PORT STOCK IS {'EMPTY' if not d.tanks else 'SHORT'}: {_tanks(d.short_tanks)} missing, because "
                       "too many ships of the group are late together", rest="      ")
    port_delay = now.delay_days if port_delay_days is None else _whole(port_delay_days, "port delay")
    if port_delay < today:
        raise ValueError(f"the tanks were still missing on {_day(today)}, so the port's record cannot show {_days(port_delay)}")
    if d.tanks:
        back = min(d.tanks, c.late_tanks)
        drawn += ["", f"5. THE REFILL, on {_day(port_delay)}: the plant's own {_tanks(c.late_tanks)} land",
                  *_wrap(f"-> {_tanks(back)} back into the port stock, sold at the same price; {c.late_tanks - back} to the "
                         "plant. The port stock is ready for the next late ship", rest="      ")]

    s = settle(d, port_delay, agreed_usd, days_used)
    beyond = "beyond" if s.late_enough else "within"
    settled = ["6. THE COVER: two records decide, not our forecast",
               *_row("Port record", f"the tanks landed {_days(port_delay)} late, {beyond} the {_days(c.stock_days)} agreed"),
               *_row("Register", f"{stock.free} free, {d.tanks} drawn, {d.short_tanks} missing on {_day(today)}")]
    if not s.late_enough:
        settled += ["   -> NOTHING TO PAY: the tanks came within the plant's own stock"]
        settled += _wrap("The plant bought tanks it turned out not to need. It uses them, and carries the cost of the false "
                         "alarm", "      ")
    elif not s.days_stopped:
        settled += ["   -> NOTHING TO PAY: the line did not stop"]
    else:
        settled += [f"   -> THE LINE STOPS {_days(s.days_stopped)}. THE PROPOSED COVER WOULD PAY {_usd(s.paid_usd)}",
                    f"      {_days(s.days_paid)} x {_usd(agreed_usd)}, the sum agreed for this plant"]
        if s.days_paid < s.days_stopped:
            settled += _wrap(f"The yearly limit of {_days(COVER.plant_days)} a plant leaves "
                             f"{_days(s.days_stopped - s.days_paid)} with the plant" if d.short_tanks else
                             "The port stock held more tanks, and the plant could have drawn again until "
                             f"{_day(d.covers_delay_of)}, so these days stay with it", "      ")
    if s.late_enough and not s.days_stopped:
        empty = settle(replace(d, tanks=0), port_delay, agreed_usd, days_used)
        settled += ["", "   And in a bad year, with the port stock empty?",
                    *_wrap(f"The line would stop {_days(empty.days_stopped)}, and the proposed cover would pay "
                           f"{_days(empty.days_paid)} x {_usd(agreed_usd)} = {_usd(empty.paid_usd)}")]
    return [warned, sized, drawn, settled + nothing_committed]


def report(case: DrawCase = DrawCase(), **kwargs) -> str:
    """The walk as one page of text."""
    intro = [BANNER, "", f"stead.ai demo: one late ship, booking {BOOKING}",
             *_wrap(f"A foam plant waits for {_tanks(case.late_tanks)} of {GOODS[0]} {GOODS[2]}, due at {GOODS[3]} on day T, "
                    "the date confirmed when they were loaded.", "")]
    return "\n\n".join("\n".join(block) for block in [intro, *walk(case, **kwargs)])


def video_screens(case: DrawCase = DrawCase(), **kwargs) -> list[list[str]]:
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
    ap = argparse.ArgumentParser(prog="steadpoc.portstock", description="One late ship and the shared port stock (mock data).")
    ap.add_argument("--stock-days", type=int, default=DrawCase().stock_days, help="days of own stock when a ship is due")
    ap.add_argument("--free", type=int, help="tanks free in the port stock on the draw day")
    ap.add_argument("--estimate", type=int, help="days late expected on the draw day (default: the last tracking update)")
    ap.add_argument("--port-delay", type=int, help="days late in the port's record (default: as expected on the draw day)")
    ap.add_argument("--agreed", type=float, help="the plant's agreed sum a stopped day, in dollars")
    ap.add_argument("--days-paid", type=int, default=0, help="days the cover has already paid this plant this year")
    ap.add_argument("--video", action="store_true", help="short screens for a screen recording, Enter to advance")
    ap.add_argument("--no-pause", action="store_true", help="with --video: print every screen at once")
    a = ap.parse_args(argv)
    if a.no_pause and not a.video:
        ap.error("--no-pause needs --video")
    try:
        stock = PortStock() if a.free is None else PortStock(out=PortStock().tanks - _whole(a.free, "tanks free"))
        given = dict(estimate=a.estimate, port_delay_days=a.port_delay, agreed_usd=a.agreed, days_used=a.days_paid, stock=stock)
        case = DrawCase(stock_days=a.stock_days)
        if a.video:
            pause = not a.no_pause
            play(video_screens(case, **given), sys.stdout, pause, clear=pause and sys.stdout.isatty())
        else:
            print(report(case, **given))
    except ValueError as e:
        ap.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
