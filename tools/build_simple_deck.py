#!/usr/bin/env python3
"""Build the simple (KISS) version of the stead.ai pitch deck: 10 slides, plain words.

Asked for by Udi on 2026-12-11: "another version of the deck in 10 slides, make it kiss,
use simpler and very clear explanations". Same colours and fonts as the short deck
(navy, teal, coral, amber; Cambria headings, Calibri body). Same facts, fewer words.
The worked case comes from poc/steadpoc/economics.py and annualcover.py, so deck and code
agree. Since 2026-12-23 the lead product is the bridge purchase (decided by Udi).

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
from steadpoc.annualcover import study  # noqa: E402
from steadpoc.economics import BridgeCase  # noqa: E402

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

W, YEAR = BridgeCase(), study()
COVER = YEAR.layer
FIRST, LAST = COVER.plant_pays_first + 1, COVER.plant_pays_first + COVER.cover_pays_next
assert (W.gap_days, W.stoppage_low_usd, W.stoppage_high_usd, round(W.extra_cost_usd)) == \
       (6, 180_000, 1_080_000, 24_000), "worked case changed: update the deck"
A_BRIDGE = YEAR.year_cost_per_bridge_usd(38_000)
assert round(A_BRIDGE, -3) == 39_000, "yearly costs changed: update the deck"
assert YEAR.reserve_days == 6 and 0.64 < YEAR.reserve_enough_share < 0.70, "reserve changed: update the deck"
assert (FIRST, LAST, COVER.yearly_limit_usd) == (6, 10, 120_000), "yearly cover changed: update the deck"


SHORT_DECK = ROOT / "docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx"
COVER_SHAPES = ("cover art", "wrapper icon", "buffer label", "trailing label", "swap label",
                "schedule label", "port label", "plant label", "bridge label")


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
text(s, 0.8, 4.3, 5.4, 0.8, "Stock reserved at the port, for manufacturers that import by sea.",
     size=18, color=WHITE)
text(s, 0.8, 5.6, 5.5, 0.4, "Lloyd's Lab Theme 1: predict and prevent", size=14, color=AMBER, bold=True)
text(s, 0.8, 6.6, 5.6, 0.4, "Udi Bahat, CEO  ·  Ronit Oren, PhD, CTO  ·  December 2026",
     size=13, color=WHITE)
s.notes_slide.notes_text_frame.text = (
    "stead.ai keeps factories running when shipping runs late. The plant reserves a small lot "
    "of its exact grade at the port before any ship is late. When a delay would stop the line, "
    "that lot is released to fill the gap. We are applying under Cohort 18 Theme 1: predict "
    "and prevent.")

# 2. Problem ------------------------------------------------------------------------
s = page(2, "THE PROBLEM", "A late ship can stop a factory.\nInsurance rarely pays for the delay.",
         "Fewer than half of container ships arrived on time in October 2026. A standard cargo "
         "policy pays nothing for delay, by Clause 4.5 of the Institute Cargo Clauses. Trade "
         "disruption cover is a named-peril product, so an ordinary late ship usually falls "
         "outside it. A plant with only a few days of stock stops its line and often carries "
         "the loss itself.",
         sources="Sources: Sea-Intelligence, October 2026, via Tradlinx; Institute Cargo "
                 "Clauses (A) 2009, Clause 4.5; Aon, Trade Disruption Insurance (2022).")
stats = [
    (CORAL, PINK, "46.6%", "of container ships arrived on time in October 2026. "
                           "The late ones were 6.34 days late on average."),
    (TEAL, MINT, "$0", "paid for delay by a standard cargo policy, even when an insured "
                       "event caused it (Clause 4.5)."),
    (AMBER, CREAM, "Narrow", "Trade disruption cover pays only for listed events, such as "
                             "natural disasters and political risks."),
]
for i, (accent, fill, big, small) in enumerate(stats):
    x = 0.6 + i * 4.1
    card(s, x, 2.15, 3.85, 2.9, fill)
    text(s, x + 0.3, 2.4, 3.3, 0.9, big, size=40, font=HEAD, bold=True, color=accent)
    text(s, x + 0.3, 3.4, 3.3, 1.5, small, size=16)
card(s, 0.6, 5.35, 12.1, 0.95, NAVY)
text(s, 0.9, 5.35, 11.5, 0.95, "A plant with a few days of stock stops its line, "
     "and often carries the loss itself.", size=20, color=WHITE, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# 3. Our answer ---------------------------------------------------------------------
s = page(3, "OUR ANSWER", "Reserve the same stock at the port, before the ship is late",
         "The idea is simple. Each year the plant pays a distributor to keep a small lot of its "
         "exact grade on call at the port. When a ship runs late, we work out how much is needed "
         "to fill the gap, and that lot is released. Because it is the same producer, site and "
         "grade, the plant needs no new approval. How much stock sits at each port is not "
         "yet measured, and no distributor has joined yet.",
         sources="How much stock sits at each port is not yet measured. No distributor has joined yet.")
flow = [
    (PINK, CORAL, "1", "Reserved", "A distributor keeps a small lot of the plant's exact "
                                   "grade on call at the port."),
    (MINT, TEAL, "2", "The ship is late", "We see the delay early and size only the gap the "
                                          "plant cannot cover."),
    (CREAM, AMBER, "3", "No line stop", "The lot is released, and the plant keeps running."),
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
text(s, 0.9, 5.4, 11.5, 0.9, [[("Same producer, site and grade: ", True, NAVY),
                              ("no new approval of the grade for the plant.", False, NAVY)]],
     size=20, anchor=MSO_ANCHOR.MIDDLE)

# 4. How it works -------------------------------------------------------------------
s = page(4, "HOW IT WORKS", "Three steps, and we wait as long as is safe before we spend",
         "Spot: we combine container tracking with the plant's own stock and usage, so we only "
         "alert on delays that would stop the line. Size: we work out how much stock fills the "
         "gap, and no more. Release: the reserved lot and the late containers make the same trip from "
         "the port, so a plant with five days of stock can wait up to five days after the due date. If "
         "the containers are still missing, the distributor releases the lot before the line stops. "
         "Nothing is rerouted at sea. The reserve fills a gap of up to six days. On our model that is "
         "enough about two times in three; a longer delay needs a second purchase.",
         sources="How early tracking warns is not measured yet. The reserve fills "
                 f"a gap of up to {YEAR.reserve_days} days, enough about two times in three (simulated); longer "
                 "delays need a second purchase.")
steps = [
    (CORAL, PINK, "Spot", "We see the delay early and check it against the plant's own "
                          "stock. We alert only if the line would stop."),
    (TEAL, MINT, "Size", "We work out how much stock fills the gap, and no more. Nothing is "
                         "spent yet."),
    (AMBER, CREAM, "Release", "Once the containers miss their date, the distributor releases "
                              "the lot, before the plant runs out."),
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
text(s, 0.9, 5.5, 11.5, 0.9, [[("And the late shipment? ", True, NAVY),
                              ("It goes straight to the line, and the next order is smaller. "
                               "Nothing is rerouted at sea.",
                               False, NAVY)]], size=18, anchor=MSO_ANCHOR.MIDDLE)

# 5. The cover ----------------------------------------------------------------------
s = page(5, "THE PROPOSED COVER", "The plant pays for a normal year.\nA proposed cover pays in a bad one.",
         f"We call each late shipment we cover a bridge. Cover for every bridge would not work: on public "
         f"schedule data, a plant with {YEAR.plant.stock_days} days of stock would need about "
         f"{YEAR.bridges_a_year:.0f} in an average year, so the premium would cost more than the bridges. "
         f"So the plant pays for the first {COVER.plant_pays_first} itself. The proposed cover pays the "
         f"extra cost of the next {COVER.cover_pays_next}, up to {money(COVER.yearly_limit_usd)} a year, and "
         "only when the port's arrival record confirms the delay. On our model that means about "
         "$20,000 of expected claims a plant a year and a premium near $38,000. Simulated, not a "
         "quote. The data are global averages, and some lanes run far later: Xeneta found only 4% of "
         "ships from the Far East to Europe on time in September 2026. On those figures this plant "
         "would need about 19 days of stock, not 5, so terms must be set lane by lane. No capacity is "
         "committed today.",
         sources="Simulated on public global averages, June 2024 to September 2026 (Sea-Intelligence), not a "
                 "quote. Some lanes run far later (Xeneta), so terms must be set lane by lane.")
card(s, 0.6, 2.15, 5.9, 3.2, PINK)
text(s, 0.95, 2.4, 5.3, 0.5, "THE PLANT PAYS", size=13, color=CORAL, bold=True)
text(s, 0.95, 2.9, 5.3, 0.7, f"Bridges 1 to {COVER.plant_pays_first}", size=28, font=HEAD, bold=True)
text(s, 0.95, 3.7, 5.3, 1.6, "A bridge is one late shipment covered with port stock. About five "
     "is a normal year for a plant on thin stock.", size=17)
card(s, 6.8, 2.15, 5.9, 3.2, MINT)
text(s, 7.15, 2.4, 5.3, 0.5, "NEW (PROPOSED): THE COVER PAYS", size=13, color=TEAL, bold=True)
text(s, 7.15, 2.9, 5.3, 0.7, f"Bridges {FIRST} to {LAST}", size=28, font=HEAD, bold=True)
text(s, 7.15, 3.7, 5.3, 1.6, f"The extra cost only, up to {money(COVER.yearly_limit_usd)} a plant a year, "
     "and only when the port's arrival record confirms the delay.", size=17)
card(s, 0.6, 5.6, 12.1, 0.85, NAVY)
text(s, 0.9, 5.6, 11.5, 0.85, "A proposed yearly cover with a hard limit, to design with "
     "underwriters. No capacity is committed today.", size=19, color=WHITE, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# 6. Worked example -----------------------------------------------------------------
s = page(6, "ONE EXAMPLE (ILLUSTRATIVE)", f"{money(W.extra_cost_usd)} instead of a {W.gap_days}-day stop",
         f"An illustrative case built on assumptions, not data. A car-parts plant waits for "
         f"{W.late_teu} containers of plastic pellets (polypropylene) worth {money(W.late_value_usd)}. "
         f"They run {W.delay_days} days late, and the plant holds {W.safety_stock_days} days of stock, so "
         f"its line would stop for {W.gap_days} days. At {money(W.downtime_low_usd)} to "
         f"{money(W.downtime_high_usd)} a day, that is {money(W.stoppage_low_usd)} to "
         f"{money(W.stoppage_high_usd)}. {W.bridge_teu} containers fill the gap. The extra cost is "
         f"{money(W.extra_cost_usd)}: {money(W.margin_usd)} is the distributor's margin and "
         f"{money(W.logistics_usd)} is transport and storage. The pellets themselves are not a cost, "
         "because the plant uses them and makes its next order smaller. We charge a flat yearly fee and "
         f"nothing per bridge. With its share of the yearly costs, a bridge comes to about "
         f"{money(round(A_BRIDGE, -3))}.",
         sources=f"Assumptions, not data: {W.late_teu} containers (TEU) of plastic pellets worth "
                 f"{money(W.late_value_usd)}, {W.delay_days} days late; {W.safety_stock_days} days of stock; "
                 f"a stop costs {money(W.downtime_low_usd)} to {money(W.downtime_high_usd)} a day.")
card(s, 0.6, 2.05, 5.9, 4.3, PINK)
text(s, 0.95, 2.3, 5.3, 0.5, "WITHOUT STEAD.AI", size=13, color=CORAL, bold=True)
text(s, 0.95, 2.8, 5.4, 1.0, "$180,000 to $1.08M", size=36, font=HEAD, bold=True, color=CORAL)
text(s, 0.95, 3.9, 5.3, 2.3, [f"The containers are {W.delay_days} days late.",
                              f"The plant has {W.safety_stock_days} days of stock.",
                              f"So the line stops for {W.gap_days} days."], size=19)
card(s, 6.8, 2.05, 5.9, 4.3, MINT)
text(s, 7.15, 2.3, 5.3, 0.5, "WITH STEAD.AI", size=13, color=TEAL, bold=True)
text(s, 7.15, 2.8, 5.3, 1.0, f"{money(W.extra_cost_usd)} extra", size=36, font=HEAD, bold=True, color=TEAL)
text(s, 7.15, 3.9, 5.3, 0.5, f"{W.bridge_teu} reserved containers fill the gap. It costs:", size=19)
split = [(money(W.margin_usd), "distributor's margin", NAVY),
         (money(W.logistics_usd), "transport and extra storage", GREY),
         (f"About {money(round(A_BRIDGE, -3))}", "with yearly costs included", TEAL)]
for i, (amt, label, c) in enumerate(split):
    y = 4.6 + i * 0.52
    dot(s, 7.2, y + 0.06, 0.28, c, "", size=8)
    text(s, 7.6, y, 4.9, 0.45, [[(amt + "  ", True, NAVY), (label, False, NAVY)]], size=18)

# 7. Who gains ----------------------------------------------------------------------
s = page(7, "WHO GAINS", "What each party would gain",
         "The plant keeps its line running at a cost it knows in advance. The distributor would earn a "
         "yearly fee for the reserve and a margin on each sale; none has joined yet. Underwriters "
         "would get a new yearly cover, still proposed, with a hard limit per plant. Brokers would "
         "get a prevention service to offer at renewal, so they compete on more than price. Global cargo premium was $24.2 billion in "
         "2025, per IUMI. We start small: polypropylene, a plastic used in car parts, into "
         "Rotterdam and Antwerp, for plants that cannot hold more stock.",
         sources="Sources: IUMI via AJOT, 22 Sep 2026 (global cargo premium 2025); ICIS, 30 Mar 2020 (polypropylene in car parts).")
gains = [(CORAL, PINK, "Plant", "Keeps the line running, at a cost known in advance."),
         (TEAL, MINT, "Distributor", "A yearly fee for the reserve, and a margin on each sale."),
         (AMBER, CREAM, "Underwriter", "A proposed yearly cover, with a hard limit per plant."),
         (PURPLE, LILAC, "Broker", "Something to offer beyond price.")]
for i, (accent, fill, head, body) in enumerate(gains):
    x = 0.6 + i * 3.06
    card(s, x, 2.05, 2.86, 2.55, fill)
    text(s, x + 0.25, 2.3, 2.4, 0.6, head, size=22, font=HEAD, bold=True, color=accent)
    text(s, x + 0.25, 2.95, 2.4, 1.6, body, size=17)
card(s, 0.6, 4.85, 5.9, 1.6, PALE)
text(s, 0.9, 4.95, 5.4, 0.6, "$24.2B", size=34, font=HEAD, bold=True, color=TEAL)
text(s, 0.9, 5.65, 5.4, 0.7, "global cargo insurance premium in 2025", size=16)
card(s, 6.8, 4.85, 5.9, 1.6, PALE)
text(s, 7.1, 4.95, 5.4, 0.5, "WHERE WE START", size=13, color=TEAL, bold=True)
text(s, 7.1, 5.4, 5.4, 1.0, "Polypropylene into Rotterdam and Antwerp, for plants that cannot "
     "hold more stock all year.", size=17)

# 8. Others -------------------------------------------------------------------------
s = page(8, "WHO ELSE", "Others warn, or pay after.\nWe reserve the stock first.",
         "Tracking platforms such as FourKites and project44 warn early but do not supply stock. "
         "Marsh's parametric delay cover, developed by Lloyd's Lab alumnus Otonomi, pays cash once "
         "a delay passes a trigger of 6, 8 or 10 days. A plant could hold both: that cash could "
         "pay for a bridge. Rush buying works if someone finds the exact grade in time. The "
         "strongest alternative is holding more stock, and a plant with the room and cash should "
         "do that: it is far cheaper than we are. We start with plants that cannot. We found no one "
         "else who ties reserved port stock to a delay alert and a proposed cover for the bad year.",
         sources="Sources: Marsh, Parametric coverage for cargo delay (6, 8 or 10 day triggers, "
                 "developed by Otonomi); company websites.")
rows = [("Tracking", "FourKites, project44", "Warns early", "No stock, no cover"),
        ("Delay cover", "Marsh, built by Otonomi", "Pays cash after a 6 to 10 day delay",
         "No stock for the line"),
        ("Rush buying", "Distributors, air freight", "Finds stock, if there is time", "The exact grade, in time"),
        ("More stock", "The plant itself", "Works well, and costs less", "Needs room and cash all year"),
        ("stead.ai", "Us", "The same grade, reserved before the delay", "Port stock not yet measured")]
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
text(s, 0.6, 6.06, 12.1, 0.45, [[("We found no one else ", True, NAVY),
                               ("who ties reserved port stock to a delay alert and a proposed cover for the bad year.",
                                False, NAVY)]], size=17)

# 9. Team ---------------------------------------------------------------------------
s = page(9, "TEAM", "Two founders, both full time",
         "Udi led product for risk at PayPal until November 2026: real-time fraud detection, trust "
         "and safety, and machine learning risk systems. He has more than 20 years in fintech, "
         "telecom, mobile security and enterprise platforms. Ronit holds a PhD from Cornell, where "
         "she worked as an algorithm developer, and spent nearly six years leading product at Wix. "
         "So far we have built a proof of concept that runs one bridge on mock data, and a first "
         "model of the yearly cover on 23 months of public schedule data. What we lack is "
         "experience in cargo insurance and polymer distribution. We will recruit an advisor in "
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
text(s, 9.2, 2.8, 3.3, 3.1, ["A proof of concept that runs one bridge on mock data, from alert "
                             "to release and port record check.",
                             "A first model of the yearly cover, on 23 months of public schedule data."],
     size=14, color=WHITE)
text(s, 9.2, 4.45, 3.3, 0.4, "WHAT WE LACK", size=13, color=AMBER, bold=True)
text(s, 9.2, 4.9, 3.3, 1.0, ["Experience in cargo insurance and polymer distribution. An advisor in each is "
                             "still to be recruited."], size=14, color=WHITE)

# 10. Plan --------------------------------------------------------------------------
s = page(10, "OUR 10 WEEKS AT THE LAB", "What we will build with the market",
         "Weeks 1 to 2: we add real vessel arrivals to our backtest, lane by lane, and start logging "
         "live forecasts, so we can count false alarms. No mentor data is needed. Weeks 3 to 5: we "
         "draft the wording with underwriters and counsel. Weeks 6 to 8: we ask distributors what "
         "a reserve needs, and build the stock feed and the risk score an underwriter would see. "
         "Weeks 9 to 10: a paper pilot, walking one late Rotterdam shipment through every step, "
         "with no goods moved. We have not held interviews yet. We plan them from week 1 of the Lab, "
         "through mentors. Our ask is time with underwriters, claims teams and brokers to "
         "co-design the wording and pricing. Not sales. No capacity is committed. Goal for Demo "
         "Day: wording a lead syndicate can review.",
         sources="Interviews: none held yet, planned from week 1 of the Lab. Welcome Week 19 Apr 2027 · Demo Day 23 Jun 2027 (Lloyd's Lab Cohort 18 page).")
plan = [(CORAL, PINK, "Weeks 1 to 2", "Test", "Add real vessel arrivals to our public-data "
                                              "backtest. Log live forecasts."),
        (TEAL, MINT, "Weeks 3 to 5", "Write", "Draft the wording with underwriters and "
                                              "counsel."),
        (AMBER, CREAM, "Weeks 6 to 8", "Supply", "Ask distributors what a reserve needs. Build "
                                                 "the stock feed and risk score."),
        (PURPLE, LILAC, "Weeks 9 to 10", "Rehearse", "Paper pilot: one late Rotterdam "
                                                     "shipment, no goods moved.")]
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
