#!/usr/bin/env python3
"""Build the simple (KISS) version of the stead.ai pitch deck: 10 slides, plain words.

Asked for by Udi on 2026-12-11: "another version of the deck in 10 slides, make it kiss,
use simpler and very clear explanations". Same colours and fonts as the short deck
(navy, teal, coral, amber; Cambria headings, Calibri body). Same facts, fewer words.
The worked case comes from poc/steadpoc/economics.py and sharedstock.py, so deck and code
agree. Since 2026-12-23 the lead case is foam plants that share one port stock (decided by Udi).

Usage: python3 tools/build_simple_deck.py   (writes the .pptx and a PDF next to it)
"""
import subprocess
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "poc"))
from steadpoc import sharedstock as ss  # noqa: E402
from steadpoc.economics import DrawCase  # noqa: E402

OUT = ROOT / "docs/deck/stead.ai_Pitch_Deck_Simple.pptx"
PDF = OUT.with_suffix(".pdf")
ASSETS = ROOT / "docs/deck/assets"

NAVY = RGBColor(0x0B, 0x25, 0x30)
TEAL = RGBColor(0x0C, 0x9D, 0x98)
CORAL = RGBColor(0xF0, 0x64, 0x57)
AMBER = RGBColor(0xF2, 0xB6, 0x3E)
PURPLE = RGBColor(0x6C, 0x5C, 0xE7)
GREY = RGBColor(0x64, 0x74, 0x8B)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PINK = RGBColor(0xFD, 0xEB, 0xEA)
MINT = RGBColor(0xDF, 0xF2, 0xF1)
CREAM = RGBColor(0xFD, 0xF1, 0xDC)
LILAC = RGBColor(0xEC, 0xEA, 0xFC)
PALE = RGBColor(0xEE, 0xF3, 0xF3)
HEAD = "Cambria"
BODY = "Calibri"

W, YEAR = DrawCase(), ss.three_ways()
STAY, ALONE, SHARE = (YEAR[k] for k in (ss.STAY, ss.ALONE, ss.SHARE))
COVER, TANKS = ss.COVER, ss.PLANTS * ss.TANKS_EACH
assert (W.gap_days, W.tanks_needed, W.stoppage_low_usd, W.stoppage_high_usd, round(W.draw_cost_usd)) == \
       (6, 2, 180_000, 360_000, 11_000), "worked case changed: update the deck"
assert [round(y.bill(d).total, -4) for y in (ALONE, SHARE) for d in (30_000, 60_000)] == \
       [220_000, 240_000, 200_000, 210_000], "yearly costs changed: update the deck"
assert (round(STAY.outcome.stops), round(ALONE.one_stop_in_years), round(SHARE.one_stop_in_years)) == (1, 7, 19), \
       "stops changed: update the deck"
assert (TANKS, ss.PLANTS, COVER.plant_days, COVER.group_limit_usd) == (20, 10, 10, 2_000_000), "cover changed: update the deck"


SHORT_DECK = ROOT / "docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx"
COVER_SHAPES = ("cover art", "wrapper icon", "buffer label", "trailing label", "swap label",
                "schedule label", "port label", "plant label", "draw label")


def alt(picture, words):
    """What a screen reader says about a picture."""
    picture._element.xpath(".//p:cNvPr")[0].set("descr", words)


def copy_cover_art(slide):
    """Copy the ship graphic and its labels from the short deck's title slide, so both
    decks open on the same picture. Theme colours are fixed to the short deck's values."""
    import copy
    import io
    cover = Presentation(str(SHORT_DECK)).slides[0]
    theme = {"bg1": "FFFFFF", "accent4": "E3EAEC", "accent5": "DFF2F1"}
    for shp in cover.shapes:
        if shp.name not in COVER_SHAPES:
            continue
        if shp.shape_type == 13:  # picture
            pic = slide.shapes.add_picture(io.BytesIO(shp.image.blob), shp.left, shp.top,
                                           shp.width, shp.height)
            alt(pic, shp._element.xpath(".//p:cNvPr")[0].get("descr", ""))
            continue
        el = copy.deepcopy(shp._element)
        for clr in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}schemeClr"):
            val = theme.get(clr.get("val"))
            if val:
                clr.tag = "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr"
                clr.set("val", val)
        slide.shapes._spTree.append(el)


def money(x):
    return f"${x:,.0f}"


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, runs, size=16, color=NAVY, font=BODY, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.05):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, bold, color)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    paras = [runs] if isinstance(runs, str) else runs
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if i:
            p.space_before = Pt(size * 0.45)
        parts = [(para, bold, color)] if isinstance(para, str) else para
        for t, b, c in parts:
            r = p.add_run()
            r.text = t
            r.font.size, r.font.name, r.font.bold = Pt(size), font, b
            r.font.color.rgb = c
    return box


def card(slide, x, y, w, h, fill, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = 0.06
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def dot(slide, x, y, d, fill, label, size=16):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size, r.font.bold, r.font.name = Pt(size), True, BODY
    r.font.color.rgb = WHITE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


def arrow(slide, x, y, w=0.45, color=TEAL):
    shp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(0.36))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False


def page(number, kicker, title, notes, sources=None):
    s = prs.slides.add_slide(BLANK)
    text(s, 0.6, 0.38, 12, 0.3, kicker, size=11, color=TEAL, bold=True)
    text(s, 0.6, 0.68, 12.1, 1.2, title, size=30, font=HEAD, bold=True, spacing=0.95)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(7.0), Inches(12.13), Pt(1))
    rule.fill.solid()
    rule.fill.fore_color.rgb = LINE
    rule.line.fill.background()
    rule.shadow.inherit = False
    text(s, 0.6, 7.05, 6, 0.3, "stead.ai · Lloyd's Lab Cohort 18", size=10, color=GREY)
    text(s, 11.73, 7.05, 1, 0.3, str(number), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    if sources:
        text(s, 0.6, 6.52, 12.1, 0.45, sources, size=11, color=GREY)
    s.notes_slide.notes_text_frame.text = notes
    return s


# 1. Title -------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg = s.background.fill
bg.solid()
bg.fore_color.rgb = NAVY
copy_cover_art(s)
text(s, 0.8, 0.9, 5.6, 0.3, "LLOYD'S LAB · COHORT 18 APPLICATION", size=12, color=TEAL, bold=True)
text(s, 0.8, 1.42, 5.6, 1.2, "stead.ai", size=66, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 2.78, 5.5, 1.3, "When the ship is late, the factory keeps running.", size=28,
     font=HEAD, color=TEAL)
text(s, 0.8, 4.3, 5.4, 0.8, "One stock at the port, shared by factories that cannot simply stockpile.",
     size=18, color=WHITE)
text(s, 0.8, 5.6, 5.5, 0.4, "Lloyd's Lab Theme 1: predict and prevent", size=14, color=AMBER, bold=True)
text(s, 0.8, 6.6, 5.6, 0.4, "Udi Bahat, CEO  ·  Ronit Oren, PhD, CTO  ·  December 2026",
     size=13, color=WHITE)
s.notes_slide.notes_text_frame.text = (
    "stead.ai keeps factories running when shipping runs late. We start with foam factories. They run "
    "on a hazardous liquid that they cannot simply pile up. Ten of them would share one stock at the "
    "port. When a ship is too late, the plant takes what it needs from there. We are applying under "
    "Cohort 18 Theme 1: predict and prevent.")

# 2. Problem ------------------------------------------------------------------------
s = page(2, "THE PROBLEM", "A very late ship can stop a foam factory.\nIts permit limits how much it can store.",
         "Foam for mattresses and sofas is often made with a liquid called TDI. It is hazardous. In the EU, "
         "a site that holds 100 tonnes of it moves to a stricter class of safety rules. The public permit of "
         "one Belgian foam plant allows 92 tonnes. By our estimate that is about 12 days of use. Over 30% of "
         "Europe's polyurethane raw materials now come from Asia-Pacific. In November 2026 only 4% of ships from "
         "the Far East to Europe were on time, and the average delay was 7.5 days, says Xeneta. Another scorekeeper, "
         "Sea-Intelligence, counts differently and gets 45% for Asia to North Europe. A paper on the site of the foam "
         "makers' association says these plants used to plan for 4 to 6 weeks, and now need at least 6 to 8 weeks of "
         "stock. The average ship does not stop a line. A very late one does. A standard cargo policy pays nothing "
         "for delay, by Clause 4.5 of the Institute Cargo Clauses.",
         sources="Sources: Directive 2012/18/EU, Annex I; Flemish permit file 2023_DEP_02136; Xeneta via FreightWaves, 15 Dec 2026; "
                 "Belvedere and Partner on europur.org, May 2026; Institute Cargo Clauses (A) 2009. Days of use: our estimate.")
stats = [
    (CORAL, PINK, "92 tonnes", "of TDI, the liquid that becomes foam, on one plant's permit. That is about 12 "
                               "days of use. At 100 tonnes, EU rules get stricter."),
    (TEAL, MINT, "4%", "of ships from the Far East to Europe were on time in November 2026. The average "
                       "delay was 7.5 days."),
    (AMBER, CREAM, "6 to 8 weeks", "of stock is the least these plants need now, \u201cwhere this is possible\u201d. "
                                   "They used to run on 4 to 6."),
]
for i, (accent, fill, big, small) in enumerate(stats):
    x = 0.6 + i * 4.1
    card(s, x, 2.15, 3.85, 2.9, fill)
    text(s, x + 0.3, 2.4, 3.4, 0.9, big, size=34, font=HEAD, bold=True, color=accent)
    text(s, x + 0.3, 3.3, 3.3, 1.6, small, size=16)
card(s, 0.6, 5.35, 12.1, 0.95, NAVY)
text(s, 0.9, 5.35, 11.5, 0.95, "A standard cargo policy pays nothing for delay. "
     "The plant carries the loss itself.", size=20, color=WHITE, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# 3. Our answer ---------------------------------------------------------------------
s = page(3, "OUR ANSWER", "Ten factories would share one stock at the port",
         "The idea is simple. About ten foam plants that use the same TDI would pay a distributor to keep 20 tank "
         "containers for them at a licensed terminal in Rotterdam or Antwerp. When one ship runs late, we work out "
         "how much that plant is short of, and it buys that much from the shared stock. Its line keeps "
         "running. Only plants that have already approved this TDI can join, so nobody has to test a new one. Whether "
         "ten plants would accept the same maker is one of the first things we have to find out. No plant, distributor or "
         "terminal has joined yet.",
         sources="Whether ten plants would accept the same maker's TDI is not known yet. No plant, distributor or terminal has joined.")
flow = [
    (PINK, CORAL, "1", "One stock", f"A distributor keeps {TANKS} tanks at a licensed port terminal, for ten "
                                    "plants."),
    (MINT, TEAL, "2", "A ship is late", "We see the delay early and size only the gap the "
                                        "plant cannot cover."),
    (CREAM, AMBER, "3", "No line stop", "The plant buys what it is short of, and keeps running."),
]
for i, (fill, accent, n, head, body) in enumerate(flow):
    x = 0.6 + i * 4.15
    card(s, x, 2.0, 3.6, 3.0, fill)
    dot(s, x + 0.3, 2.3, 0.6, accent, n, size=20)
    text(s, x + 0.3, 3.1, 3.1, 0.8, head, size=22, font=HEAD, bold=True)
    text(s, x + 0.3, 3.75, 3.1, 1.2, body, size=16)
    if i < 2:
        arrow(s, x + 3.65, 3.3)
card(s, 0.6, 5.4, 12.1, 0.9, PALE)
text(s, 0.9, 5.4, 11.5, 0.9, [[("Shared, so it is affordable: ", True, NAVY),
                              ("each plant pays for two tanks and can draw on twenty.", False, NAVY)]],
     size=20, anchor=MSO_ANCHOR.MIDDLE)

# 4. How it works -------------------------------------------------------------------
s = page(4, "HOW IT WORKS", "Spot the delay, draw what is missing, refill",
         "Spot: we combine container tracking with the plant's own stock, so we only alert on delays that would "
         "stop the line. Draw: the port stock and the late tanks make the same trip to the plant, so the plant can "
         "wait almost until its own stock ends. If its ship is still missing, it buys what it needs, and no more. "
         "Refill: when its own tanks land, the plant sells the same number back at the same price. So the "
         "stock is full again for the next late ship. That refill is what makes sharing pay. Nothing is rerouted at "
         "sea.",
         sources="How early tracking warns is not measured yet. How the sale back sits with a plant's bank is for counsel to confirm.")
steps = [
    (CORAL, PINK, "Spot", "We see the delay early and check it against the plant's own "
                          "stock. We alert only if the line would stop."),
    (TEAL, MINT, "Draw", "If the ship is still missing when stock runs low, the plant buys what it needs "
                         "from the port stock."),
    (AMBER, CREAM, "Refill", "When its own tanks land, it sells the same number back, at the same price. The "
                             "stock is full again."),
]
for i, (accent, fill, head, body) in enumerate(steps):
    x = 0.6 + i * 4.15
    card(s, x, 2.0, 3.6, 3.3, fill)
    dot(s, x + 0.3, 2.3, 0.6, accent, str(i + 1), size=20)
    text(s, x + 1.05, 2.33, 2.4, 0.6, head, size=26, font=HEAD, bold=True, color=accent)
    text(s, x + 0.3, 3.15, 3.1, 2.0, body, size=18)
    if i < 2:
        arrow(s, x + 3.65, 3.45)
card(s, 0.6, 5.5, 12.1, 0.9, PALE)
text(s, 0.9, 5.5, 11.5, 0.9, [[("Why at the port? ", True, NAVY),
                              ("A licensed terminal may hold more than one plant\u2019s permit allows. TDI keeps there for at "
                               "least 12 months if it stays warm.",
                               False, NAVY)]], size=18, anchor=MSO_ANCHOR.MIDDLE)

# 5. The cover ----------------------------------------------------------------------
s = page(5, "THE PROPOSED COVER", "The plants pay for a normal year.\nA proposed cover pays in a bad one.",
         "Late ships are normal now, so nobody can insure every one of them. The plants pay for the normal "
         "year themselves, by sharing the stock. The proposed cover is for the bad year, when too many ships are "
         f"late at once and the shared stock runs out. Then it pays {money(W.downtime_low_usd)} to "
         f"{money(W.downtime_high_usd)} for each day a line stops, a sum each plant agrees at the start of the year. "
         f"It pays for up to {COVER.plant_days} days a plant and $2 million a group in one year. Two records decide, and "
         "the insurer reads them itself: the port's record of when the plant's tanks landed, and the register of the port "
         "stock. On our model a group of ten would claim in about one year in nine. The premium would be about "
         "12,000 to 20,000 dollars a plant. That is simulated, not a quote. We assume a hard case, where all "
         "plants that load in the same week share one ship. If whole weeks of ships run late together, claims about double. "
         "Weeks 1 and 2 of the Lab measure that. No capacity is committed today.",
         sources="Simulated on Far East to Europe arrivals in four rough months of 2026 (Xeneta), not a quote. War, strikes and "
                 "closures of a whole port are excluded or limited.")
card(s, 0.6, 2.15, 5.9, 3.2, PINK)
text(s, 0.95, 2.4, 5.3, 0.5, "THE PLANTS PAY", size=13, color=CORAL, bold=True)
text(s, 0.95, 2.9, 5.3, 0.7, "A normal year", size=28, font=HEAD, bold=True)
text(s, 0.95, 3.7, 5.3, 1.6, "Their share of the port stock, what they draw from it, and our flat fee. That "
     "carries their lines through most late ships.", size=17)
card(s, 6.8, 2.15, 5.9, 3.2, MINT)
text(s, 7.15, 2.4, 5.3, 0.5, "NEW (PROPOSED): THE COVER PAYS", size=13, color=TEAL, bold=True)
text(s, 7.15, 2.9, 5.3, 0.7, "A bad year", size=28, font=HEAD, bold=True)
text(s, 7.15, 3.7, 5.3, 1.6, "An agreed sum for each day a line stops because the port stock is empty. About one "
     "year in nine for a group of ten (simulated).", size=17)
card(s, 0.6, 5.6, 12.1, 0.85, NAVY)
text(s, 0.9, 5.6, 11.5, 0.85, "A proposed cover with a hard yearly limit, to design with "
     "underwriters. No capacity is committed today.", size=19, color=WHITE, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# 6. Worked example -----------------------------------------------------------------
s = page(6, "ONE EXAMPLE (ILLUSTRATIVE)", f"{money(W.draw_cost_usd)} instead of a {W.gap_days}-day stop",
         f"An illustrative case built on assumptions, not data. A foam plant waits for {W.late_tanks} tanks of TDI "
         f"worth {money(W.late_value_usd)}. The ship runs {W.delay_days} days late, and the plant has {W.stock_days} days of "
         f"stock, so its line would stop for {W.gap_days} days. At {money(W.downtime_low_usd)} to {money(W.downtime_high_usd)} a "
         f"day, that is {money(W.stoppage_low_usd)} to {money(W.stoppage_high_usd)}. Two tanks fill the gap. The extra cost is "
         f"{money(W.draw_cost_usd)}: {money(W.margin_on(2))} for the distributor and {money(W.handling_of(2))} for release, transport "
         "and storage. The TDI itself is not a cost, because the plant uses it and sells two tanks back later. Over a "
         "whole year, sharing costs this plant about 200,000 to 210,000 dollars with our fee and the premium included, and its line "
         "stops about once in 19 years. Holding seven weeks of stock alone costs 220,000 to 240,000 dollars, and the line "
         "still stops about once in 7 years. That part is simulated, on four rough months of 2026. A plant that can keep it "
         "all on its own site, or get a ship every week, does better alone.",
         sources=f"Assumptions, not data: {W.late_tanks} tanks of 22 tonnes worth {money(W.late_value_usd)}, {W.delay_days} days late; "
                 f"{W.stock_days} days of stock; a stop costs {money(W.downtime_low_usd)} to {money(W.downtime_high_usd)} a day. "
                 "Yearly figures simulated.")
card(s, 0.6, 2.05, 5.9, 3.3, PINK)
text(s, 0.95, 2.25, 5.3, 0.5, "WITHOUT STEAD.AI", size=13, color=CORAL, bold=True)
text(s, 0.95, 2.65, 5.4, 0.9, "$180,000 to $360,000", size=34, font=HEAD, bold=True, color=CORAL)
text(s, 0.95, 3.6, 5.3, 1.7, [f"The ship is {W.delay_days} days late.",
                              f"The plant has {W.stock_days} days of stock.",
                              f"So the line stops for {W.gap_days} days."], size=18)
card(s, 6.8, 2.05, 5.9, 3.3, MINT)
text(s, 7.15, 2.25, 5.3, 0.5, "WITH STEAD.AI", size=13, color=TEAL, bold=True)
text(s, 7.15, 2.65, 5.3, 0.9, f"{money(W.draw_cost_usd)} extra", size=34, font=HEAD, bold=True, color=TEAL)
text(s, 7.15, 3.6, 5.3, 0.5, "Two tanks from the port fill the gap. It costs:", size=18)
split = [(money(W.margin_on(2)), "distributor's margin", NAVY),
         (money(W.handling_of(2)), "release, transport and storage", GREY)]
for i, (amt, label, c) in enumerate(split):
    y = 4.2 + i * 0.5
    dot(s, 7.2, y + 0.06, 0.28, c, "", size=8)
    text(s, 7.6, y, 4.9, 0.45, [[(amt + "  ", True, NAVY), (label, False, NAVY)]], size=18)
card(s, 0.6, 5.5, 12.1, 0.95, PALE)
text(s, 0.9, 5.5, 11.6, 0.95, [[("Over a year: ", True, NAVY), ("sharing costs $200,000 to $210,000, with 1 stop in 19 years. Holding 7 "
     "weeks alone: $220,000 to $240,000, with 1 stop in 7 years.", False, NAVY)]], size=17, anchor=MSO_ANCHOR.MIDDLE)

# 7. Who gains ----------------------------------------------------------------------
s = page(7, "WHO GAINS", "What each party would gain",
         "The plant keeps its line running without storing more than its permit allows. The distributor would earn a "
         "yearly fee for keeping the stock and a margin on each draw; none has joined yet. Underwriters "
         "would get a new cover, still proposed, that pays rarely and has a hard limit. Brokers would "
         "get a prevention service to offer at renewal, so they compete on more than price. Global cargo premium was "
         "$24.2 billion in 2025, per IUMI. We start small: 109 plants make this kind of foam in the European Economic "
         "Area, Switzerland and the UK. After foam come other hazardous materials. The EU's Seveso safety "
         "rules cover over 11,000 sites. How many of them depend on late ships is not known yet.",
         sources="Sources: IUMI via AJOT, 22 Sep 2026 (cargo premium 2025); EUROPUR industry data (foam plants); European Commission "
                 "(Seveso sites).")
gains = [(CORAL, PINK, "Plant", "Keeps running, and stays within its permit."),
         (TEAL, MINT, "Distributor", "A yearly fee for the stock, and a margin on each draw."),
         (AMBER, CREAM, "Underwriter", "A proposed cover that pays rarely, with a hard limit."),
         (PURPLE, LILAC, "Broker", "Something to offer beyond price.")]
for i, (accent, fill, head, body) in enumerate(gains):
    x = 0.6 + i * 3.06
    card(s, x, 2.05, 2.86, 2.55, fill)
    text(s, x + 0.25, 2.3, 2.4, 0.6, head, size=22, font=HEAD, bold=True, color=accent)
    text(s, x + 0.25, 2.95, 2.4, 1.6, body, size=17)
card(s, 0.6, 4.85, 5.9, 1.6, PALE)
text(s, 0.9, 4.95, 5.4, 0.5, "WHERE WE START", size=13, color=TEAL, bold=True)
text(s, 0.9, 5.4, 5.4, 1.0, "Foam plants whose site is full and whose TDI comes by sea once a month. 109 plants are the "
     "ceiling.", size=17)
card(s, 6.8, 4.85, 5.9, 1.6, PALE)
text(s, 7.1, 4.95, 5.4, 0.5, "WHERE IT CAN GO", size=13, color=TEAL, bold=True)
text(s, 7.1, 5.4, 5.4, 1.0, "Other hazardous materials: EU Seveso rules cover over 11,000 sites. Not sized "
     "yet.", size=17)

# 8. Others -------------------------------------------------------------------------
s = page(8, "WHO ELSE", "Others warn, or pay after.\nWe put the stock at the port first.",
         "Tracking platforms such as FourKites and project44 warn early but do not supply stock. "
         "Marsh's parametric delay cover, developed by Lloyd's Lab alumnus Otonomi, pays cash once "
         "a delay passes a trigger of 6, 8 or 10 days. A plant could hold both. Rush buying works if someone has "
         "approved TDI to sell: in the summer of 2025 the price rose from 1,600 to 2,750 euros a tonne in six weeks. "
         "The strongest alternative is to hold more stock alone, in tanks that wait at the port. On our model that "
         "costs a bit more than sharing and protects less. A plant with room for it all on its own site, or with a ship every week, does better "
         "alone, and we say so. We found no one else who ties one shared port stock to a delay alert and a proposed cover for "
         "the day it runs out.",
         sources="Sources: Marsh, Parametric coverage for cargo delay (6, 8 or 10 day triggers, developed by Otonomi); Chemical "
                 "Week, 5 Sep 2025 (price); company websites. Yearly comparison simulated.")
rows = [("Tracking", "FourKites, project44", "Warns early", "No stock, no cover"),
        ("Delay cover", "Marsh, built by Otonomi", "Pays cash after a 6 to 10 day delay",
         "No stock for the line"),
        ("Rush buying", "Traders, other makers", "Works if approved TDI is for sale", "A price agreed before"),
        ("More stock", "The plant, alone", "Best, with room on site or weekly ships", "Otherwise: more tanks at the port"),
        ("stead.ai", "Us, ten plants together", "One stock at the port, refilled each time", "A first group of plants")]
cols = [(0.6, 2.3), (2.9, 3.3), (6.2, 3.6), (9.8, 2.9)]
heads = ["Option", "Who", "What it does", "What is missing"]
y0 = 2.05
for (x, w), h in zip(cols, heads):
    text(s, x + 0.15, y0, w - 0.2, 0.4, h.upper(), size=12, color=GREY, bold=True)
for r, row in enumerate(rows):
    y = y0 + 0.42 + r * 0.69
    last = r == len(rows) - 1
    card(s, 0.6, y, 12.1, 0.62, MINT if last else PALE)
    for c, ((x, w), val) in enumerate(zip(cols, row)):
        text(s, x + 0.15, y, w - 0.25, 0.62, val, size=16 if c else 18,
             bold=(c == 0 or last), color=TEAL if last and c == 0 else NAVY,
             anchor=MSO_ANCHOR.MIDDLE, font=HEAD if c == 0 else BODY)
text(s, 0.6, 6.03, 12.1, 0.45, [[("We found no one else ", True, NAVY),
                               ("who ties one shared port stock to a delay alert and a proposed cover for the day it runs out.",
                                False, NAVY)]], size=16)

# 9. Team ---------------------------------------------------------------------------
s = page(9, "TEAM", "Two founders, both full time",
         "Udi led product for risk at PayPal until November 2026: real-time fraud detection, trust "
         "and safety, and machine learning risk systems. He has more than 20 years in fintech, "
         "telecom, mobile security and enterprise platforms. Ronit holds a PhD from Cornell, where "
         "she worked as an algorithm developer, and spent nearly six years leading product at Wix. "
         "So far we have built a proof of concept that runs one late ship on mock data, and a day-by-day "
         "model of ten plants on public delay figures. What we lack is "
         "experience in cargo insurance and chemical distribution. We will recruit an advisor in "
         "each.",
         )
people = [("udi_bahat.jpg", "Udi Bahat", "CEO", PINK,
           ["Lead PM for risk products at PayPal until November 2026: real-time fraud "
            "detection, trust and safety, ML risk systems.",
            "Over 20 years in fintech, telecom, mobile security and enterprise platforms."]),
          ("ronit_oren.jpg", "Ronit Oren, PhD", "CTO", MINT,
           ["PhD from Cornell; algorithm developer there.",
            "Nearly six years leading product at Wix."])]
for i, (img, name, role, fill, lines) in enumerate(people):
    x = 0.6 + i * 4.15
    card(s, x, 2.05, 3.9, 3.95, fill)
    if (ASSETS / img).exists():
        alt(s.shapes.add_picture(str(ASSETS / img), Inches(x + 0.3), Inches(2.3), Inches(1.1), Inches(1.1)),
            f"Portrait of {name}")
    text(s, x + 1.55, 2.4, 2.3, 0.5, name, size=20, font=HEAD, bold=True)
    text(s, x + 1.55, 2.9, 2.3, 0.4, role + ", FULL TIME", size=12, color=TEAL, bold=True)
    text(s, x + 0.3, 3.65, 3.35, 2.3, lines, size=16)
card(s, 8.9, 2.05, 3.8, 3.95, NAVY)
text(s, 9.2, 2.3, 3.3, 0.4, "BUILT SO FAR", size=13, color=TEAL, bold=True)
text(s, 9.2, 2.8, 3.3, 3.1, ["A proof of concept that runs one late ship on mock data, from alert "
                             "to draw, refill and the two records.",
                             "A day-by-day model of ten plants, on public delay figures."],
     size=14, color=WHITE)
text(s, 9.2, 4.45, 3.3, 0.4, "WHAT WE LACK", size=13, color=AMBER, bold=True)
text(s, 9.2, 4.9, 3.3, 1.0, ["Experience in cargo insurance and chemical distribution. An advisor in each is "
                             "still to be recruited."], size=14, color=WHITE)

# 10. Plan --------------------------------------------------------------------------
s = page(10, "OUR 10 WEEKS AT THE LAB", "What we will build with the market",
         "Weeks 1 to 2: we test the case itself. We ask plants three things: does the storage limit really bind, why does "
         "the TDI come on one ship a month, and how often can they find approved TDI in time? We also add real vessel "
         "arrivals from Asia to our backtest, and start logging live forecasts. No mentor data is needed. Weeks 3 to 5: we "
         "draft the wording with underwriters and counsel. Weeks 6 to 8: we ask terminals and "
         "distributors what a shared stock needs, and turn our mock register into one an underwriter could read. "
         "Weeks 9 to 10: a paper pilot, walking one late ship and one bad year through every step, "
         "with no goods moved. We have not held interviews yet. We plan them from week 1 of the Lab, "
         "through mentors. Our ask is time with underwriters, claims teams and brokers to "
         "co-design the wording and pricing. Not sales. No capacity is committed. Goal for Demo "
         "Day: wording a lead syndicate can review.",
         sources="Interviews: none held yet, planned from week 1 of the Lab. Welcome Week 19 Apr 2027 · Demo Day 23 Jun 2027 (Lloyd's Lab Cohort 18 page).")
plan = [(CORAL, PINK, "Weeks 1 to 2", "Test", "Ask plants if they need it. Add real vessel "
                                              "arrivals to our backtest."),
        (TEAL, MINT, "Weeks 3 to 5", "Write", "Draft the wording with underwriters and "
                                              "counsel."),
        (AMBER, CREAM, "Weeks 6 to 8", "Supply", "Ask terminals and distributors what a shared stock "
                                                 "needs."),
        (PURPLE, LILAC, "Weeks 9 to 10", "Rehearse", "Paper pilot: one late ship and one bad "
                                                     "year, no goods moved.")]
for i, (accent, fill, weeks, head, body) in enumerate(plan):
    x = 0.6 + i * 3.06
    card(s, x, 2.05, 2.86, 2.75, fill)
    text(s, x + 0.25, 2.25, 2.4, 0.4, weeks.upper(), size=12, color=accent, bold=True)
    text(s, x + 0.25, 2.65, 2.4, 0.6, head, size=24, font=HEAD, bold=True)
    text(s, x + 0.25, 3.35, 2.4, 1.4, body, size=16)
card(s, 0.6, 5.05, 12.1, 1.4, NAVY)
text(s, 0.9, 5.12, 11.5, 1.3,
     [[("Our ask: ", True, AMBER), ("time with underwriters, claims teams and brokers to "
                                    "co-design the wording and pricing. Not sales; no "
                                    "capacity is committed.", False, WHITE)],
      [("Demo Day goal: ", True, AMBER), ("wording a lead syndicate can review.", False, WHITE)]],
     size=18, anchor=MSO_ANCHOR.MIDDLE)

assert len(prs.slides) == 10
prs.save(str(OUT))
print(f"wrote {OUT.relative_to(ROOT)}")
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT.parent),
                str(OUT)], check=True, capture_output=True, timeout=300)
size = PDF.stat().st_size
print(f"wrote {PDF.relative_to(ROOT)}: {size / 1e6:.2f} MB")
if size >= 10 * 1024 * 1024:
    sys.exit("PDF is 10 MB or more; the Lab's upload limit is under 10 MB")
