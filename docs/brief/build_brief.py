#!/usr/bin/env python3
"""Build the stead.ai 2-page brief (A4 PDF) from brief.json.

Usage:  python3 docs/brief/build_brief.py [output.pdf]

All text lives in brief.json. This script only holds layout, in the design Udi supplied on
2026-12-23 (dark title band, tinted cards, step flow, plan chart, team photos). It fails
(exit code 1) if the content does not fit on exactly 2 pages, so a text edit can never
silently spill onto a third page or get cut off.
"""
import json
import re
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, Paragraph, Table, TableStyle

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "deck" / "assets"
DEFAULT_OUT = HERE / "stead.ai_Stock_Swap_Brief_2pages.pdf"

NAVY, TEXT, GREY = HexColor("#0B2530"), HexColor("#3E525C"), HexColor("#64748B")
TEAL, DEEP_TEAL = HexColor("#0C9D98"), HexColor("#0B6E6A")
CORAL, AMBER, PURPLE, SLATE = HexColor("#F06457"), HexColor("#F2B63E"), HexColor("#6C5CE7"), HexColor("#5B6F78")
RULE, PANEL, LIGHT = HexColor("#E3EAEC"), HexColor("#F6F8F8"), HexColor("#B9C4C9")
LINK = "#0B6E6A"
# colour name -> (strong, tint)
TONES = {"coral": (CORAL, HexColor("#FDEBEA")), "teal": (TEAL, HexColor("#DFF2F1")),
         "amber": (AMBER, HexColor("#FDF1DC")), "purple": (PURPLE, HexColor("#ECEAFC"))}

PAGE_W, PAGE_H = A4
MARGIN_X = 34
TOP, BOTTOM = 26, 33
WIDTH = PAGE_W - 2 * MARGIN_X

for _name in ("Carlito-Regular", "Carlito-Bold", "Caladea-Bold"):
    pdfmetrics.registerFont(TTFont(_name, str(HERE / "fonts" / f"{_name}.ttf")))
R, SB, H = "Carlito-Regular", "Carlito-Bold", "Caladea-Bold"


def style(name, font=R, size=8.3, lead=None, color=TEXT, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead or size * 1.28,
                          textColor=color, **kw)


BODY = style("body")
CALL = style("call", size=8.8, color=TEXT)
HEADING = style("heading", H, 12.2, 14.4, NAVY)
SMALL = style("small", size=7.4, color=GREY)
CARD = style("card", size=8.1)
CARD_TITLE = style("cardtitle", SB, 8.7, 10.8, NAVY)
CELL = style("cell", size=8.0, lead=9.9)
CELL_BOLD = style("cellb", SB, 8.0, 9.9, NAVY)
CELL_HEAD = style("cellhead", SB, 8.0, 9.9, white)
STEP = style("step", size=7.9, lead=9.7)
PILL = style("pill", SB, 7.9, 9.4, white, alignment=TA_CENTER)
PILL_DARK = style("pilld", SB, 7.9, 9.4, NAVY, alignment=TA_CENTER)


def markup(text, bold_color="#0B2530", link=LINK):
    """**bold** and [text](url) to ReportLab paragraph markup."""
    if chr(0x2014) in text:
        raise ValueError(f"Em dash found, not allowed: {text[:60]!r}")
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                  lambda m: f'<a href="{m.group(2)}" color="{link}">{m.group(1)}</a>', text)
    return re.sub(r"\*\*(.+?)\*\*",
                  lambda m: f'<font name="{SB}" color="{bold_color}">{m.group(1)}</font>', text)


def para(text, st=BODY, **kw):
    return Paragraph(markup(text, **kw), st)


def height_of(flowable, width):
    return flowable.wrap(width, 10000)[1]


def spaced(c, x, y, text, size=7.2, color=DEEP_TEAL, spacing=0.9, font=SB):
    """One line of letter-spaced text (kickers). Saved state, so the spacing cannot leak."""
    c.saveState()
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(spacing)
    t.textLine(text)
    c.drawText(t)
    c.restoreState()


def card(c, x, y, w, h, tint, strong=None, radius=4, border=None):
    """A tinted rounded card with a coloured strip along its top edge."""
    c.saveState()
    p = c.beginPath()
    p.roundRect(x, y, w, h, radius)
    c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(tint)
    c.rect(x, y, w, h, stroke=0, fill=1)
    if strong is not None:
        c.setFillColor(strong)
        c.rect(x, y + h - 2.6, w, 2.6, stroke=0, fill=1)
    c.restoreState()
    if border is not None:
        c.setStrokeColor(border)
        c.setLineWidth(0.7)
        c.roundRect(x, y, w, h, radius, stroke=1, fill=0)


def stack(c, items, x, top, width, gap=1.5):
    """Draw flowables downwards from `top`; returns the y below the last one."""
    y = top
    for f in items:
        h = height_of(f, width)
        f.drawOn(c, x, y - h)
        y -= h + gap
    return y


def stack_height(items, width, gap=1.5):
    return sum(height_of(f, width) for f in items) + gap * max(0, len(items) - 1)


class Hero(Flowable):
    """Full-bleed dark title band. Only as the first block of a page."""

    def __init__(self, b):
        super().__init__()
        self.b = b
        self.sub = para(b["text"], style("herotext", size=9.2, lead=11.8, color=HexColor("#D5E0E4")))

    def wrap(self, aw, ah):
        self.w = aw
        self.h = 80 + height_of(self.sub, aw) - TOP + 9
        return aw, self.h

    def draw(self):
        c, b = self.canv, self.b
        full = self.h + TOP
        c.setFillColor(NAVY)
        c.rect(-MARGIN_X, 0, PAGE_W, full, stroke=0, fill=1)
        c.setFillColor(TEAL)
        c.rect(-MARGIN_X, 0, PAGE_W, 2.8, stroke=0, fill=1)
        spaced(c, 0, full - 18, b["kicker"], color=TEAL, spacing=0.8)
        c.setFillColor(white)
        c.setFont(H, 27)
        c.drawString(0, full - 45, b["title"])
        for i, line in enumerate(b["byline"]):
            p = para(line, style("by", size=8.6, color=HexColor("#D5E0E4"), alignment=TA_RIGHT), bold_color="#FFFFFF")
            _, h = p.wrap(self.w, 100)
            p.drawOn(c, 0, full - 26 - h + 6 - i * 11)
        c.setFillColor(TEAL)
        c.setFont(H, 12.6)
        c.drawString(0, full - 64, b["tagline"])
        self.sub.wrap(self.w, 1000)
        self.sub.drawOn(c, 0, full - 70 - height_of(self.sub, self.w))


class PageHeader(Flowable):
    def __init__(self, b):
        super().__init__()
        self.b = b

    def wrap(self, aw, ah):
        self.w = aw
        return aw, 18

    def draw(self):
        c = self.canv
        c.setFillColor(NAVY)
        c.setFont(H, 14)
        c.drawString(0, 5.5, self.b["title"])
        spaced(c, 62, 6.5, self.b["kicker"])
        c.setStrokeColor(NAVY)
        c.setLineWidth(1.4)
        c.line(0, 0, self.w, 0)


class Section(Flowable):
    def __init__(self, b):
        super().__init__()
        self.b, self.p = b, para(b["heading"], HEADING)

    def wrap(self, aw, ah):
        self.h = 9 + height_of(self.p, aw)
        return aw, self.h

    def draw(self):
        spaced(self.canv, 0, self.h - 7, self.b["kicker"])
        self.p.drawOn(self.canv, 0, 0)


class Callout(Flowable):
    """Grey (or dark) panel with a coloured left edge."""

    def __init__(self, text, dark=False, st=CALL):
        super().__init__()
        self.dark = dark
        self.p = (para(text, style("dark", size=8.4, color=HexColor("#E8EEF0")), bold_color="#5ED0CB", link="#9FE3DF")
                  if dark else para(text, st))

    def wrap(self, aw, ah):
        self.w, self.h = aw, height_of(self.p, aw - 20) + 11
        return aw, self.h

    def draw(self):
        c = self.canv
        card(c, 0, 0, self.w, self.h, NAVY if self.dark else PANEL, radius=3)
        if not self.dark:
            c.setFillColor(TEAL)
            c.rect(0, 0, 2.6, self.h, stroke=0, fill=1)
        self.p.wrap(self.w - 20, 1000)
        self.p.drawOn(c, 11, 5.8)


class Cards(Flowable):
    """Equal tinted cards in a row. Each item: tone, and any of kicker, big + rest, title, text, source."""
    PAD, GAP = 7, 8

    def __init__(self, items, big=18):
        super().__init__()
        self.items, self.big = items, big

    def _flow(self, it):
        out = []
        if it.get("kicker"):
            out.append(Paragraph(markup(it["kicker"]), style("ck", SB, 7.2, 9, TONES[it["tone"]][0] if it["tone"] == "coral" else DEEP_TEAL)))
        if it.get("big"):
            rest = f' <font name="{R}" size="8.8" color="#3E525C">{markup(it["rest"])}</font>' if it.get("rest") else ""
            out.append(Paragraph(markup(it["big"]) + rest, style("big", H, self.big, self.big * 1.16, NAVY)))
        if it.get("title"):
            out.append(para(it["title"], CARD_TITLE))
        if it.get("text"):
            out.append(para(it["text"], CARD))
        if it.get("source"):
            out.append(para(it["source"], style("src", size=7.3, color=GREY)))
        return out

    def wrap(self, aw, ah):
        n = len(self.items)
        self.w, self.cw = aw, (aw - self.GAP * (n - 1)) / n
        self.cols = [self._flow(i) for i in self.items]
        self.h = max(stack_height(col, self.cw - 2 * self.PAD) for col in self.cols) + 2 * self.PAD + 1
        return aw, self.h

    def draw(self):
        for i, (it, col) in enumerate(zip(self.items, self.cols)):
            x = i * (self.cw + self.GAP)
            strong, tint = TONES[it["tone"]]
            card(self.canv, x, 0, self.cw, self.h, tint, strong)
            stack(self.canv, col, x + self.PAD, self.h - self.PAD - 1, self.cw - 2 * self.PAD)


class Steps(Flowable):
    """Timeline of steps: a coloured date pill over a tinted card, joined by arrows."""
    PAD, GAP, PILL_H = 6, 9, 14

    def __init__(self, items):
        super().__init__()
        self.items = items

    def wrap(self, aw, ah):
        n = len(self.items)
        self.w, self.cw = aw, (aw - self.GAP * (n - 1)) / n
        self.cols = [[para(i["title"], CARD_TITLE), para(i["text"], STEP)] for i in self.items]
        self.card_h = max(stack_height(col, self.cw - 2 * self.PAD, 1) for col in self.cols) + 2 * self.PAD
        self.h = self.card_h + self.PILL_H + 4
        return aw, self.h

    def draw(self):
        c, n = self.canv, len(self.items)
        mid = self.h - self.PILL_H / 2
        c.setStrokeColor(RULE)
        c.setLineWidth(1.4)
        c.line(self.cw / 2, mid, self.w - self.cw / 2, mid)
        for i, (it, col) in enumerate(zip(self.items, self.cols)):
            x = i * (self.cw + self.GAP)
            strong, tint = TONES[it["tone"]]
            p = para(it["when"], PILL_DARK if it["tone"] == "amber" else PILL)
            pw = min(self.cw, pdfmetrics.stringWidth(it["when"], SB, 7.9) + 18)
            px = x + (self.cw - pw) / 2
            c.setFillColor(strong)
            c.roundRect(px, self.h - self.PILL_H, pw, self.PILL_H, 4, stroke=0, fill=1)
            _, ph = p.wrap(pw, 50)
            p.drawOn(c, px, self.h - self.PILL_H + (self.PILL_H - ph) / 2 + 0.6)
            if i < n - 1:                              # arrow head before the next pill
                nx = x + self.cw + self.GAP + self.cw / 2
                nw = min(self.cw, pdfmetrics.stringWidth(self.items[i + 1]["when"], SB, 7.9) + 18)
                tip = nx - nw / 2 - 2
                c.setFillColor(NAVY)
                a = c.beginPath()
                a.moveTo(tip, mid)
                a.lineTo(tip - 6, mid + 3)
                a.lineTo(tip - 6, mid - 3)
                a.close()
                c.drawPath(a, stroke=0, fill=1)
            card(c, x, 0, self.cw, self.card_h, tint, border=strong)
            stack(c, col, x + self.PAD, self.card_h - self.PAD + 1, self.cw - 2 * self.PAD, 1)


def table(b, width=WIDTH):
    rows = [[para(h, CELL_HEAD) for h in b["header"]]]
    for r, row in enumerate(b["rows"]):
        last = b.get("highlight_last") and r == len(b["rows"]) - 1
        rows.append([para(cell, CELL_BOLD if (i == 0 or last) else CELL) for i, cell in enumerate(row)])
    t = Table(rows, colWidths=[width * w for w in b["widths"]])
    cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE" if b.get("middle") else "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("LINEBELOW", (0, 1), (-1, -1), 0.5, RULE)]
    cmds += [("BACKGROUND", (0, r), (-1, r), PANEL) for r in range(2, len(rows), 2)]
    if b.get("highlight_last"):
        cmds.append(("BACKGROUND", (0, -1), (-1, -1), TONES["teal"][1]))
    t.setStyle(TableStyle(cmds))
    return t


class Economics(Flowable):
    """Left: what each way costs (a bar may carry a lighter `top`, the high end of its range, and its
    own `show` text), and where our bar goes. Right: who pays and earns."""
    LEFT, GAP = 0.40, 9

    def __init__(self, b):
        super().__init__()
        self.b = b

    def wrap(self, aw, ah):
        self.w, self.lw = aw, aw * self.LEFT
        self.rw = aw - self.lw - self.GAP
        self.t = table(self.b["table"], self.rw)
        self.note = para(self.b["note"], SMALL)
        self.th = height_of(self.t, self.rw)
        self.h = max(self.th + 4 + height_of(self.note, self.rw), 132)
        return aw, self.h

    def draw(self):
        c, b = self.canv, self.b
        card(c, 0, 0, self.lw, self.h, white, border=RULE)
        x0, inner = 9, self.lw - 18
        c.setFillColor(NAVY)
        c.setFont(SB, 8.6)
        c.drawString(x0, self.h - 13, b["chart_title"])
        base, top = 62, self.h - 31
        biggest = max(v.get("top", v["value"]) for v in b["bars"])
        slot = inner / len(b["bars"])
        c.setStrokeColor(RULE)
        c.setLineWidth(0.7)
        c.line(x0, base, x0 + inner, base)
        for i, v in enumerate(b["bars"]):
            hgt = max(1.6, (top - base) * v["value"] / biggest)
            bx = x0 + i * slot + slot * 0.2
            c.setFillColor(TEAL if v.get("ours") else NAVY)
            c.rect(bx, base, slot * 0.6, hgt, stroke=0, fill=1)
            if "top" in v:
                extra = (top - base) * (v["top"] - v["value"]) / biggest
                c.setFillColor(LIGHT)
                c.rect(bx, base + hgt, slot * 0.6, extra, stroke=0, fill=1)
                hgt += extra
            c.setFont(SB, 8.2)
            c.setFillColor(DEEP_TEAL if v.get("ours") else NAVY)
            c.drawCentredString(bx + slot * 0.3, base + hgt + 3, v.get("show", f"${v['value']:,.0f}"))
            c.setFont(R, 7.4)
            c.setFillColor(TEXT)
            c.drawCentredString(bx + slot * 0.3, base - 9, v["label"])
        c.setFillColor(NAVY)
        c.setFont(SB, 8.2)
        c.drawString(x0, 40, b["split_title"])
        total, x = sum(v["value"] for v in b["split"]), x0
        cols = (NAVY, SLATE) if len(b["split"]) < 3 else (NAVY, TEAL, SLATE, AMBER, CORAL)
        lx, ly = x0, 11
        for v, col in zip(b["split"], cols):
            w = inner * v["value"] / total
            c.setFillColor(col)
            c.rect(x, 21, w - 1, 15, stroke=0, fill=1)
            c.setFillColor(white)
            c.setFont(SB, 8 if w > 26 else 6.4)
            c.drawCentredString(x + (w - 1) / 2, 26, v.get("show", f"${v['value']:,.0f}"))
            x += w
            step = 7 + pdfmetrics.stringWidth(v["label"], R, 7.2) + 7       # the legend runs on, and wraps
            if lx + step - 7 > x0 + inner:
                lx, ly = x0, ly - 9
            c.setFillColor(col)
            c.rect(lx, ly, 4.6, 4.6, stroke=0, fill=1)
            c.setFillColor(TEXT)
            c.setFont(R, 7.2)
            c.drawString(lx + 7, ly, v["label"])
            lx += step
        rx = self.lw + self.GAP
        self.t.wrap(self.rw, 1000)
        self.t.drawOn(c, rx, self.h - self.th)
        self.note.wrap(self.rw, 1000)
        self.note.drawOn(c, rx, self.h - self.th - 4 - height_of(self.note, self.rw))


class Plan(Flowable):
    """Ten-week chart on the left, who we want to work with on the right."""
    LEFT, GAP, TEXT_SHARE, WEEKS = 0.68, 10, 0.575, 10

    def __init__(self, b):
        super().__init__()
        self.b = b

    def wrap(self, aw, ah):
        self.w, self.lw = aw, aw * self.LEFT
        self.rw = aw - self.lw - self.GAP
        self.tw = self.lw * self.TEXT_SHARE
        self.rows = [[para(f"**{r['when']}: {r['title']}**", CARD, bold_color=LINK), para(r["text"], CELL)] for r in self.b["rows"]]
        self.rh = [stack_height(r, self.tw - 8, 0) + 4.4 for r in self.rows]
        self.side = [para(self.b["side_title"], CARD_TITLE)]
        self.side += [Paragraph(markup(t), style("li", size=8.0, lead=9.8, leftIndent=8, bulletIndent=0,
                                                 bulletFontName=SB, bulletFontSize=8, bulletColor=TEAL), bulletText="•") for t in self.b["side_items"]]
        self.side.append(para(self.b["side_text"], style("sidet", SB, 8.0, 9.9, DEEP_TEAL), bold_color=LINK))
        self.h = max(13 + sum(self.rh), stack_height(self.side, self.rw - 16, 2.2) + 17)
        return aw, self.h

    def draw(self):
        c = self.canv
        gx, gw = self.tw, self.lw - self.tw
        wk = gw / self.WEEKS
        c.setFont(SB, 7.2)
        c.setFillColor(GREY)
        for i in range(self.WEEKS):
            c.drawCentredString(gx + (i + 0.5) * wk, self.h - 8, str(i + 1))
        extra = (self.h - 13 - sum(self.rh)) / len(self.rows)
        y = self.h - 12
        c.setStrokeColor(NAVY)
        c.setLineWidth(1)
        c.line(0, y, self.lw, y)
        for row, h0, r in zip(self.rows, self.rh, self.b["rows"]):
            h = h0 + extra
            stack(c, row, 0, y - 1.2, self.tw - 8, 0)
            strong, _ = TONES[r["tone"]]
            c.setFillColor(HexColor("#F3F6F6"))
            c.roundRect(gx, y - h / 2 - 7, gw, 14, 3, stroke=0, fill=1)
            a, b = r["weeks"]
            c.setFillColor(strong)
            c.roundRect(gx + (a - 1) * wk + 1, y - h / 2 - 7, (b - a + 1) * wk - 2, 14, 3, stroke=0, fill=1)
            c.setFillColor(NAVY if r["tone"] == "amber" else white)
            c.setFont(SB, 7.2)
            c.drawCentredString(gx + (a - 1 + b) / 2 * wk, y - h / 2 - 2.4, r["title"])
            y -= h
            c.setStrokeColor(RULE)
            c.setLineWidth(0.6)
            c.line(0, y, self.lw, y)
        sx = self.lw + self.GAP
        strong, tint = TONES["teal"]
        card(c, sx, 0, self.rw, self.h, tint, strong)
        stack(c, self.side, sx + 8, self.h - 9, self.rw - 16, 2.2)


class Team(Flowable):
    PAD, GAP, PHOTO = 7, 9, 38

    def __init__(self, people):
        super().__init__()
        self.people = people

    def wrap(self, aw, ah):
        self.cw = (aw - self.GAP) / 2
        self.inner = self.cw - 2 * self.PAD - self.PHOTO - 9
        self.cols = [[para(p["name"], style("nm", H, 11, 13, NAVY)),
                      para(p["role"], style("rl", SB, 7.4, 9.4, DEEP_TEAL)), para(p["text"], CARD)] for p in self.people]
        self.h = max(stack_height(col, self.inner, 0.6) for col in self.cols) + 2 * self.PAD
        return aw, self.h

    def draw(self):
        c = self.canv
        for i, (p, col) in enumerate(zip(self.people, self.cols)):
            x = i * (self.cw + self.GAP)
            strong, tint = TONES[p["tone"]]
            card(c, x, 0, self.cw, self.h, tint, strong)
            cx, cy, r = x + self.PAD + self.PHOTO / 2, self.h - self.PAD - self.PHOTO / 2 - 1, self.PHOTO / 2
            c.saveState()
            path = c.beginPath()
            path.circle(cx, cy, r)
            c.clipPath(path, stroke=0, fill=0)
            c.drawImage(ImageReader(str(ASSETS / p["photo"])), cx - r, cy - r, 2 * r, 2 * r)
            c.restoreState()
            c.setStrokeColor(white)
            c.setLineWidth(1.5)
            c.circle(cx, cy, r, stroke=1, fill=0)
            stack(c, col, x + self.PAD + self.PHOTO + 9, self.h - self.PAD, self.inner, 0.6)


def render(b):
    """Return a list of (flowable, space_before) for one content block."""
    kind, gap = b["type"], b.get("space", 5)
    if kind == "hero":
        return [(Hero(b), 0)]
    if kind == "page_header":
        return [(PageHeader(b), 0)]
    if kind == "section":
        return [(Section(b), b.get("space", 7))]
    if kind == "para":
        return [(para(b["text"], SMALL if b.get("small") else BODY), b.get("space", 3))]
    if kind == "callout":
        return [(Callout(b["text"], b.get("dark", False)), b.get("space", 6))]
    if kind == "cards":
        return [(Cards(b["items"], b.get("big_size", 18)), gap)]
    if kind == "steps":
        return [(Steps(b["items"]), gap)]
    if kind == "table":
        return [(table(b), gap)]
    if kind == "economics":
        return [(Economics(b), gap)]
    if kind == "plan":
        return [(Plan(b), gap)]
    if kind == "team":
        return [(Team(b["people"]), gap)]
    raise ValueError(f"Unknown block type: {kind}")


def build(out_path=DEFAULT_OUT, source=HERE / "brief.json"):
    from reportlab.pdfgen.canvas import Canvas

    data = json.loads(Path(source).read_text(encoding="utf-8"))
    pages = data["pages"]
    if len(pages) != 2:
        raise SystemExit(f"brief.json must define exactly 2 pages, found {len(pages)}")

    c = Canvas(str(out_path), pagesize=A4)
    c.setTitle(data["title"])
    c.setAuthor("stead.ai")
    report = []
    for number, blocks in enumerate(pages, 1):
        y = PAGE_H - TOP
        for block in blocks:
            for flowable, space in render(block):
                _, h = flowable.wrap(WIDTH, 10000)
                y -= space + h
                flowable.drawOn(c, MARGIN_X, y)
        report.append((number, y - BOTTOM))
        c.setFont(R, 7.2)
        c.setFillColor(GREY)
        c.drawString(MARGIN_X, 20, data["footer"])
        c.setFont(SB, 7.6)
        c.setFillColor(NAVY)
        c.drawRightString(PAGE_W - MARGIN_X, 20, f"{number} / {len(pages)}")
        c.showPage()

    overflow = [(n, s) for n, s in report if s < 0]
    if overflow:
        for n, s in overflow:
            print(f"ERROR: page {n} overflows by {-s:.0f} pt. Cut text in brief.json.", file=sys.stderr)
        raise SystemExit(1)
    c.save()
    for n, s in report:
        print(f"page {n}: {s:.0f} pt spare")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
