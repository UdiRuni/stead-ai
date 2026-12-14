"""Video mode of the demo: the same swap as a few short screens for a screen recording.

ILLUSTRATIVE, same as steadpoc.demo: the ETA updates, the distributor stock and the
documents are invented, and the money is the worked case of the deck and the brief
(assumptions, not data). Nothing here computes anything new; every screen is cut
from the `Demo` that steadpoc.demo builds, so the video and the full demo cannot
disagree.

Asked by the CEO agent on 2026-12-13 for the Lab video (backlog "video-ready demo",
docs/application/video_script_2min30.md): a reviewer who pauses the video must be able
to read each frame at a large terminal font in 1920 by 1080, so each screen is at most
SCREEN_LINES lines (plus one prompt line) and WIDTH columns.

The worked case gives four screens:
  1. early warning: the three ETA updates and the ALERT line
  2. match: every lot at the port, the chosen one and why each other lot is refused
  3. collateral check: the four pass lines (mock documents, a proposed check)
  4. short term sheet: parties, total and its split, "No action" against "Swap", what
     makes the return leg safe, and the closing "nothing committed" line
Other inputs give fewer screens: no alert stops after screen 1; a short warning ends
on a short purchase sheet; a refused swap ends on its reason. The last screen always
carries the "No Lloyd's capacity ... is committed today" line, and every screen
carries the ILLUSTRATIVE banner, so any paused frame is labelled.

Run:  (cd poc && python3 -m steadpoc.demo --video)             Enter to advance
      (cd poc && python3 -m steadpoc.demo --video --no-pause)  all screens at once, to check
"""
import textwrap
from collections.abc import Callable
from typing import TextIO

from .demo import (BANNER, BOOKING, NO_CAPACITY, PURCHASE_SHEET_TITLE, Demo, _days, day,
                   purchase_sheet_rows, term_sheet_rows, usd)

WIDTH = 80             # columns, at most
SCREEN_LINES = 24      # lines of content per screen; the prompt is line 25
LABEL = 16             # label column of the short sheets
FULL_DEMO = "python3 -m steadpoc.demo"
CLEAR = "\033[2J\033[H"


def _wrap(text: str, indent: int = 0, hang: int | None = None) -> list[str]:
    """Wrap to WIDTH; `hang` is the indent of continuation lines (default: `indent`)."""
    hang = indent if hang is None else hang
    return textwrap.wrap(text, WIDTH, initial_indent=" " * indent, subsequent_indent=" " * hang,
                         break_long_words=True, break_on_hyphens=False) or [""]


def _row(label: str, value: str, width: int = LABEL) -> list[str]:
    """A label and its value, value wrapped under itself. A label longer than the
    column gets its own line."""
    pad = 2 + width + 1
    if len(label) > width:
        return [f"  {label}"] + _wrap(value, pad)
    lines = _wrap(value, pad)
    lines[0] = f"  {label:<{width}} " + lines[0][pad:]
    return lines


def _head(k: int, n: int, title: str) -> list[str]:
    return [f"stead.ai demo, booking {BOOKING}, screen {k} of {n}", BANNER, "-" * (WIDTH - 2),
            *_wrap(title)]


def _fit(lines: list[str], budget: int) -> list[str]:
    """Keep the first lines that fit; say plainly what was left out, and where to see it."""
    if budget < 1:
        raise ValueError("no room left on the screen")
    if len(lines) <= budget:
        return lines
    keep = lines[:budget - 1]
    return keep + [f"   ... {len(lines) - len(keep)} more lines in the full demo ({FULL_DEMO})"]


# ---------------------------------------------------------------- the screens

def warning_body(d: Demo) -> list[str]:
    c = d.case
    out = _wrap(f"{c.teu} TEU of {d.need.producer} {d.need.grade} arriving at {d.need.port}. "
                f"The plant holds {_days(c.safety_stock_days)} of stock.")
    out += _wrap("Tracking is bought in; we only decide when a change matters.") + [""]
    for step in d.steps:
        u = step.feed.update
        when = day(-u.days_before_scheduled_arrival, d.arrival)
        out += _wrap(f"{when}: ETA now {_days(u.delay_days)} late ({step.feed.note})", 2, 4)
        if step.alert:
            out += _wrap(f"-> ALERT: line would stop {_days(step.alert.stockout_days)}", 4, 7)
        else:
            out += _wrap(f"-> no alert: {_days(c.safety_stock_days)} of stock cover it", 4, 7)
    return out


def _show_producer(d: Demo) -> bool:
    """The producer column shows only when some lot's producer differs from the need's;
    otherwise the "Needed" line names it once and the table has room for the verdicts."""
    return any(v.lot.producer != d.need.producer for v in d.verdicts)


def _lot_cells(v, producer: bool) -> tuple[str, ...]:
    lot = v.lot
    when = "now" if lot.days_until_available == 0 else f"in {lot.days_until_available}d"
    return ((lot.distributor,) + ((lot.producer,) if producer else ())
            + (lot.grade, lot.plant, lot.port, f"{lot.teu}, {when}"))


def match_rows(d: Demo) -> list[list[str]]:
    """One block of lines per lot, in the demo's order: an aligned table when it fits,
    with the verdict wrapped in its own column; two lines per lot when it does not.
    With a table, the first block is its header row."""
    producer = _show_producer(d)
    heads = ("Who",) + (("Producer",) if producer else ()) + ("Grade", "Plant", "Port", "TEU, free")
    cells = [_lot_cells(v, producer) for v in d.verdicts]
    widths = [max(len(h), *(len(c[i]) for c in cells)) for i, h in enumerate(heads)]
    left = 2 + sum(w + 1 for w in widths)
    blocks = []
    if WIDTH - left >= 20:
        blocks.append(["  " + " ".join(h.ljust(w) for h, w in zip(heads, widths)) + " Verdict"])
        for v, c in zip(d.verdicts, cells):
            start = "  " + " ".join(x.ljust(w) for x, w in zip(c, widths)) + " "
            verdict = ">> CHOSEN" if v.verdict == "chosen" else v.verdict
            lines = textwrap.wrap(verdict, WIDTH - left) or [""]
            blocks.append([start + lines[0]] + [" " * left + rest for rest in lines[1:]])
    else:
        for v, c in zip(d.verdicts, cells):
            verdict = ">> CHOSEN" if v.verdict == "chosen" else v.verdict
            lot = v.lot
            blocks.append(_wrap(f"{lot.distributor}: {lot.producer} {lot.grade} ({lot.plant}), "
                                f"{lot.port}, {c[-1].replace(',', ' TEU,', 1)}", 2, 4)
                          + _wrap(f"-> {verdict}", 4, 7))
    return blocks


def match_body(d: Demo, budget: int) -> list[str]:
    n = d.need
    out = _wrap(f"Needed: {n.teu} TEU of {n.producer} {n.grade} made at {n.plant} (same producer, "
                f"plant and grade code), in {n.port}, free within {_days(n.days_until_needed)}, "
                f"from one distributor.") + [""]
    blocks = match_rows(d)
    header = blocks[0] if blocks and blocks[0][0].startswith("  Who ") else None
    lots = blocks[1:] if header else blocks
    chosen = [i for i, v in enumerate(d.verdicts) if v.verdict == "chosen"]
    room = budget - len(out) - (1 if header else 0)
    if sum(map(len, lots)) <= room:
        keep = range(len(lots))
    else:
        # keep every chosen lot, then refused lots in order while they fit, then a count
        room -= 1
        keep, used = [], 0
        for i in chosen + [i for i in range(len(lots)) if i not in chosen]:
            if used + len(lots[i]) <= room:
                keep.append(i)
                used += len(lots[i])
        keep = sorted(keep)
    out += header or []
    for i in keep:
        out += lots[i]
    left_out = len(lots) - len(keep)
    if left_out:
        out.append(f"   ... {left_out} more {'lot' if left_out == 1 else 'lots'} not shown "
                   f"(full list: {FULL_DEMO})")
    return out


def collateral_body(d: Demo) -> list[str]:
    r = d.collateral
    out = _wrap(f"At {day(d.schedule.bind, d.arrival)}, before the loan binds. MOCK DOCUMENTS, "
                f"a proposed check: {'LOAN MAY BIND' if r.binds else 'LOAN DOES NOT BIND'}.") + [""]
    for f in r.findings:
        out += _wrap(f"[{'pass' if f.passed else 'FAIL'}] {f.check}", 2, 9)
        out += _wrap(f.detail, 9)
    out += [""] + _wrap("Invented documents; no register, bank or document system is connected.")
    return out


def _rows_of(sections) -> dict[str, str]:
    return {label: value for _, rows in sections for label, value in rows}


def term_sheet_body(d: Demo) -> list[str]:
    """The short term sheet: the labels and values of the full one, fewer rows."""
    sheet, c = d.term_sheet, d.case
    r = _rows_of(term_sheet_rows(sheet, d.arrival))
    out = ["PARTIES"]
    out += _row("Lender", r["Lender"])
    out += _row("Borrower", r["Borrower"])
    out += _row("Long-stop cover", r["Long-stop cover"])
    out += ["COST OF THE SWAP (assumptions)"]
    out += _row("Total", r["Total"])
    out += _row("Split", f"lender {usd(c.lender_yield_usd)}, long stop {usd(c.premium_usd)} "
                         f"(placeholder), fee {usd(c.fee_usd)}")
    out += _row("No action", r["No action"])
    out += _row("Swap", f"Line stops 0 days: {usd(c.swap_cost_usd)}")
    out += ["WHAT MAKES THE RETURN LEG SAFE"]
    out += _row("Boxes lost", "plant's cargo policy, lender named loss payee (existing)")
    out += _row("General Average", "plant's cargo insurer gives the guarantee (existing)")
    out += _row("Boxes far later", f"long stop at {day(sheet.cover.pricing.long_stop_day, d.arrival)} "
                                   f"pays an agreed value (new, proposed)")
    out += _row("Not covered", "plant default: credit risk, needs a pledge or trade credit")
    return out


def purchase_sheet_body(d: Demo) -> list[str]:
    """The short purchase sheet (too little warning for the loan)."""
    ps, c, p = d.purchase_sheet, d.case, d.purchase_sheet.purchase
    r = _rows_of(purchase_sheet_rows(ps, d.arrival))
    out = _row("Why not the loan", r["Why not the loan"])
    out += _row("Instead", r["Instead"])
    out += _row("Seller", r["Seller"])
    out += _row("Stock bought", r["Stock bought"])
    out += _row("Cost to plant", f"{usd(p.purchase_cost_usd)}, plus {usd(c.notional_usd)} of cash tied "
                                 f"up until the extra lot is used (assumptions)")
    out += _row("No action", r["No action"])
    out += _row("Purchase", r["Purchase"])
    return out


def _closing(d: Demo) -> list[str]:
    """What the last screen must end with. The outcome is left out when a sheet is on
    screen: the sheet is the outcome, and its "below" would point the wrong way."""
    tail = []
    if not d.term_sheet and not d.purchase_sheet:
        tail += [""] + _wrap(f"RESULT: {d.outcome}")
    return tail + [""] + _wrap(NO_CAPACITY)


def video_screens(d: Demo) -> list[list[str]]:
    """The demo as screens of at most SCREEN_LINES lines and WIDTH columns each.

    The closing lines (the outcome, then the nothing-committed line) go on the last
    screen when they fit; when they do not, they get a closing screen of their own, so
    no check result or refusal reason is ever cut to make room."""
    plan: list[tuple[str, Callable[[int], list[str]]]] = [
        ("1. EARLY WARNING", lambda b: warning_body(d))]
    if d.verdicts:
        plan.append(("2. MATCH: identical stock at the port", lambda b: match_body(d, b)))
    if d.collateral:
        plan.append(("3. COLLATERAL CHECK before the loan binds", lambda b: collateral_body(d)))
    if d.term_sheet:
        plan.append((f"{len(plan) + 1}. TERM SHEET, short (full sheet: {FULL_DEMO})",
                     lambda b: term_sheet_body(d)))
    elif d.purchase_sheet:
        plan.append((f"{len(plan) + 1}. {PURCHASE_SHEET_TITLE}, short", lambda b: purchase_sheet_body(d)))
    closing = _closing(d)
    head_len = len(_head(1, 1, plan[-1][0]))
    budget = SCREEN_LINES - head_len - 1
    natural = plan[-1][1](budget)          # the last body as it would be on its own screen
    separate = len(natural) > budget - len(closing)
    n = len(plan) + (1 if separate else 0)
    screens = []
    for k, (title, body) in enumerate(plan, 1):
        head = _head(k, n, title)
        b = SCREEN_LINES - len(head) - 1
        tail = closing if k == n else []
        screens.append(head + [""] + _fit(body(b - len(tail)), b - len(tail)) + tail)
    if separate:
        screens.append(_head(n, n, f"{n}. OUTCOME") + closing)
    for screen in screens:     # a guarantee, not a hope: the frame must read at a large font
        if len(screen) > SCREEN_LINES or any(len(line) > WIDTH for line in screen):
            raise ValueError("a video screen does not fit; shorten its text")
    return screens


def play(screens: list[list[str]], out: TextIO, pause: bool,
         ask: Callable[[str], str] = input, clear: bool = False) -> int:
    """Show the screens. With `pause`, wait for Enter between them (end of input or
    Ctrl-C stops quietly). Without, print them one after another with a rule between,
    for checking or for a pipe. Returns how many screens were shown."""
    shown = 0
    for i, screen in enumerate(screens):
        if clear:
            out.write(CLEAR)
        elif i and not pause:
            out.write("=" * (WIDTH - 2) + "\n")
        out.write("\n".join(screen) + "\n")
        out.flush()
        shown += 1
        if pause and i < len(screens) - 1:
            try:
                ask(f"[Enter: screen {i + 2} of {len(screens)}]")
            except (EOFError, KeyboardInterrupt):
                out.write("\n")
                break
    return shown
