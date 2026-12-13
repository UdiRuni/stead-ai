#!/usr/bin/env python3
"""Build the simple (KISS) version of the stead.ai pitch deck: 10 slides, plain words.

Asked for by Udi on 2026-12-11: "another version of the deck in 10 slides, make it kiss,
use simpler and very clear explanations". Same colours and fonts as the short deck
(navy, teal, coral, amber; Cambria headings, Calibri body). Same facts, fewer words.
The worked case numbers come from poc/steadpoc/economics.py, so deck and code agree.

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
from steadpoc.economics import SwapCase  # noqa: E402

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

W = SwapCase()
STOP_DAYS = W.downtime_days
STOP_COST = W.stoppage_cost_usd
FEE = W.fee_usd
SWAP = W.swap_cost_usd
assert (STOP_DAYS, STOP_COST, SWAP) == (6, 1_080_000, 68_000), "worked case changed: update the deck"


SHORT_DECK = ROOT / "docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx"
COVER_SHAPES = ("cover art", "wrapper icon", "buffer label", "trailing label", "swap label",
                "schedule label", "port label")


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
            slide.shapes.add_picture(io.BytesIO(shp.image.blob), shp.left, shp.top,
                                     shp.width, shp.height)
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
text(s, 0.8, 4.3, 5.4, 0.8, "Insured stock swaps for manufacturers that import by sea.",
     size=18, color=WHITE)
text(s, 0.8, 5.6, 5.5, 0.4, "Lloyd's Lab Theme 1: predict and prevent", size=14, color=AMBER, bold=True)
text(s, 0.8, 6.6, 5.6, 0.4, "Udi Bahat, CEO  ·  Ronit Oren, PhD, CTO  ·  December 2026",
     size=13, color=WHITE)
s.notes_slide.notes_text_frame.text = (
    "stead.ai keeps factories running when shipping runs late. When a late container "
    "will leave a plant short of stock, we find the same stock already at the port and "
    "make the deal safe. We are applying under Cohort 18 Theme 1: predict and prevent.")

# 2. Problem ------------------------------------------------------------------------
s = page(2, "THE PROBLEM", "A late ship can stop a factory.\nInsurance rarely pays for the delay.",
         "Half of container ships arrive late. A standard cargo policy pays nothing for "
         "delay, by Clause 4.5 of the Institute Cargo Clauses. Trade disruption cover is "
         "a named-peril product, so an ordinary late ship usually falls outside it. A plant "
         "with only a few days of stock stops its line and often carries the loss itself.",
         sources="Sources: Sea-Intelligence via WorldCargo News, 30 Nov 2026; Institute Cargo "
                 "Clauses (A) 2009, Clause 4.5; Aon, Trade Disruption Insurance (2022).")
stats = [
    (CORAL, PINK, "46.6%", "of container ships arrived on time in October 2026. "
                           "The late ones were 6.34 days late on average."),
    (TEAL, MINT, "$0", "paid for delay by a standard cargo policy, even when an insured "
                       "event caused it (Clause 4.5)."),
    (AMBER, CREAM, "Narrow", "Trade disruption cover pays only for listed events, "
                             "such as war or a port closure."),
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
s = page(3, "OUR ANSWER", "Use the same stock that is already waiting at the port",
         "The idea is simple. The plant's containers are late at sea, but the same product, from "
         "the same producer and grade, often sits in a distributor's bonded warehouse at the "
         "port. We get that stock to the plant on time. Because it is identical, the plant "
         "needs no new approval of the grade. How much stock sits at each port is not yet "
         "measured; our first distributor's data will show it.",
         sources="How much stock sits at each port is not yet measured; our first distributor's data will show it.")
flow = [
    (PINK, CORAL, "1", "The ship is late", "The plant's containers will arrive after its "
                                            "stock runs out."),
    (MINT, TEAL, "2", "Stock at the port", "A distributor often holds the exact "
                                                        "same product in a warehouse at the port."),
    (CREAM, AMBER, "3", "No line stop", "The plant gets that stock on time and keeps running."),
]
for i, (fill, accent, n, head, body) in enumerate(flow):
    x = 0.6 + i * 4.15
    card(s, x, 2.0, 3.6, 3.0, fill)
    dot(s, x + 0.3, 2.3, 0.6, accent, n, size=20)
    text(s, x + 0.3, 3.1, 3.1, 0.8, head, size=22, font=HEAD, bold=True)
    text(s, x + 0.3, 3.95, 3.1, 1.0, body, size=16)
    if i < 2:
        arrow(s, x + 3.65, 3.3)
card(s, 0.6, 5.4, 12.1, 0.9, PALE)
text(s, 0.9, 5.4, 11.5, 0.9, [[("Same producer, same grade: ", True, NAVY),
                              ("no new approval of the grade for the plant.", False, NAVY)]],
     size=20, anchor=MSO_ANCHOR.MIDDLE)

# 4. How it works -------------------------------------------------------------------
s = page(4, "HOW IT WORKS", "Three steps, before the line stops",
         "Spot: we combine container tracking with the plant's own stock and usage, so we "
         "only alert on delays that would stop the line. About 12 days of warning is our "
         "design target, not yet measured. Find: we search several distributors at the port "
         "for the exact same product. Swap: the plant buys the stock, or borrows it, and the "
         "late containers repay the loan when they land. Nothing is rerouted at sea, and duty "
         "and VAT are paid once.",
         sources="Nothing is rerouted at sea; duty and VAT are paid once. About 12 days of warning is a design target, not yet measured.")
steps = [
    (CORAL, PINK, "Spot", "We see the delay early and check it against the plant's own "
                          "stock. We alert only if the line would stop."),
    (TEAL, MINT, "Find", "We search the stock of several distributors at the port for the "
                         "exact same product."),
    (AMBER, CREAM, "Swap", "The plant buys the stock, or borrows it. When the late "
                           "containers land, they pay the loan back."),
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
text(s, 0.9, 5.5, 11.5, 0.9, [[("Buy or borrow? ", True, NAVY),
                              ("Buy if the plant has the cash and the room. If not, the "
                               "distributor lends the stock and the late containers pay it "
                               "back.", False, NAVY)]], size=18, anchor=MSO_ANCHOR.MIDDLE)

# 5. Safe ---------------------------------------------------------------------------
s = page(5, "MAKING IT SAFE", "Most of the cover already exists.\nWe add one piece.",
         "On a loan, the distributor worries about one thing: what if the late containers do "
         "not come back in time? Loss of or damage to them is already covered by the plant's "
         "cargo policy; on a loan the distributor is added as loss payee. The one new risk is "
         "that the containers come back far later than agreed. A proposed long-stop cover "
         "pays the distributor an agreed value if that happens. It is a new, short delay line "
         "we want to design with Lloyd's underwriters. No capacity is committed today.")
card(s, 0.6, 2.15, 5.9, 3.2, MINT)
text(s, 0.95, 2.4, 5.3, 0.5, "ALREADY IN PLACE", size=13, color=TEAL, bold=True)
text(s, 0.95, 2.9, 5.3, 0.7, "The plant's cargo policy", size=24, font=HEAD, bold=True)
text(s, 0.95, 3.65, 5.3, 1.6, "If the late containers are lost or damaged, the plant's existing "
     "policy pays. On a loan, the distributor is added to receive that payment.", size=17)
card(s, 6.8, 2.15, 5.9, 3.2, PINK)
text(s, 7.15, 2.4, 5.3, 0.5, "NEW (PROPOSED)", size=13, color=CORAL, bold=True)
text(s, 7.15, 2.9, 5.3, 0.7, "Long-stop cover", size=24, font=HEAD, bold=True)
text(s, 7.15, 3.65, 5.3, 1.6, "If the late containers arrive far later than agreed, it pays "
     "the distributor an agreed value.", size=17)
card(s, 0.6, 5.6, 12.1, 0.85, NAVY)
text(s, 0.9, 5.6, 11.5, 0.85, "A new, short delay line for Lloyd's, to be designed with "
     "underwriters. No capacity is committed today.", size=19, color=WHITE, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# 6. Worked example -----------------------------------------------------------------
s = page(6, "ONE EXAMPLE (ILLUSTRATIVE)", f"{money(SWAP)} instead of a {STOP_DAYS}-day stop",
         f"An illustrative case built on assumptions, not data. A car-parts plant waits for 40 containers of plastic pellets (polypropylene) worth "
         f"{money(W.notional_usd)} arrive {W.delay_days} days late. The plant holds "
         f"{W.safety_stock_days} days of stock, so its line would stop for {STOP_DAYS} days. "
         f"At an assumed {money(W.downtime_cost_per_day_usd)} a day, that is up to "
         f"{money(STOP_COST)}. A swap costs {money(SWAP)}: {money(W.lender_yield_usd)} to "
         f"the distributor, {money(W.premium_usd)} placeholder long-stop premium and "
         f"{money(FEE)} to stead.ai. The plant keeps running.",
         sources=f"Assumptions, not data: a car-parts plant; 40 containers of plastic pellets worth {money(W.notional_usd)}, "
                 f"{W.delay_days} days late; the plant holds {W.safety_stock_days} days of "
                 f"stock; a stop costs {money(W.downtime_cost_per_day_usd)} a day. "
                 f"The {money(W.premium_usd)} premium is a placeholder, not a quote.")
card(s, 0.6, 2.05, 5.9, 4.3, PINK)
text(s, 0.95, 2.3, 5.3, 0.5, "WITHOUT STEAD.AI", size=13, color=CORAL, bold=True)
text(s, 0.95, 2.8, 5.3, 1.0, f"up to {money(STOP_COST)}", size=44, font=HEAD, bold=True,
     color=CORAL)
text(s, 0.95, 3.9, 5.3, 2.3, [f"The containers are {W.delay_days} days late.",
                              f"The plant has {W.safety_stock_days} days of stock.",
                              f"So the line stops for {STOP_DAYS} days."], size=19)
card(s, 6.8, 2.05, 5.9, 4.3, MINT)
text(s, 7.15, 2.3, 5.3, 0.5, "WITH STEAD.AI", size=13, color=TEAL, bold=True)
text(s, 7.15, 2.8, 5.3, 1.0, money(SWAP), size=44, font=HEAD, bold=True, color=TEAL)
text(s, 7.15, 3.9, 5.3, 0.5, "The line keeps running. The swap cost splits:", size=19)
split = [(W.lender_yield_usd, "to the distributor, for lending", NAVY),
         (W.premium_usd, "long-stop premium (placeholder)", GREY),
         (FEE, "stead.ai fee", TEAL)]
for i, (amt, label, c) in enumerate(split):
    y = 4.6 + i * 0.52
    dot(s, 7.2, y + 0.06, 0.28, c, "", size=8)
    text(s, 7.6, y, 4.9, 0.45, [[(money(amt) + "  ", True, NAVY), (label, False, NAVY)]], size=18)

# 7. Who gains ----------------------------------------------------------------------
s = page(7, "WHO GAINS", "What each party gains",
         "The plant keeps its line running. The distributor earns money on stock that would "
         "otherwise sit idle. Underwriters get a new short delay line, and when a delay runs "
         "long, a swap can make a large stoppage claim much smaller. Brokers get a prevention "
         "service to offer at renewal, so they compete on more than price. Global cargo "
         "premium was $24.2 billion in 2025, per IUMI. We start small: polypropylene, the plastic in car parts and packaging, "
         "into Rotterdam and Antwerp, for mid-sized plants on thin stock.",
         sources="Sources: IUMI via AJOT, 22 Sep 2026 (global cargo premium 2025); ICIS, 30 Mar 2020 (polypropylene in car parts and packaging).")
gains = [(CORAL, PINK, "Plant", "Keeps the line running."),
         (TEAL, MINT, "Distributor", "Earns money on stock that would sit idle."),
         (AMBER, CREAM, "Underwriter", "A new short delay line, and smaller claims when a "
                                       "delay runs past the deductible."),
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
text(s, 7.1, 5.4, 5.4, 1.0, "Polypropylene, the plastic in car parts and packaging, into Rotterdam and Antwerp, for "
     "mid-sized plants on thin stock.", size=17)

# 8. Others -------------------------------------------------------------------------
s = page(8, "WHO ELSE", "Others warn, or pay after.\nWe bring the stock.",
         "Tracking platforms such as FourKites and project44 warn early but do not supply "
         "stock. Marsh's parametric delay cover, built with Lloyd's Lab alumnus Otonomi, pays "
         "cash once a delay passes a trigger of 6, 8 or 10 days. Air freight is fast but "
         "costly and moves only part of an order. Swaps themselves exist between producers, "
         "in petroleum and chemicals; we bring them to plants, insured. A plant can buy spot from a distributor if "
         "it finds the stock in time and has the cash and room. We found no one else who finds identical "
         "stock before the line stops and makes the deal safe. Four things set us apart: stock before the stop, not cash after; no new quality approval, because only the exact producer, plant and grade code qualifies; safe for the lender, with a collateral check before bind and a proposed long-stop cover; and nothing moves at sea, because the swap happens in port. A plant could hold both: "
         "delay cover pays cash after, a swap brings stock before.",
         sources="Sources: Marsh, Parametric coverage for cargo delay (6, 8 or 10 day triggers, "
                 "developed by Otonomi); FTC working paper 147 (producer exchange agreements); "
                 "company websites.")
rows = [("Tracking", "FourKites, project44", "Warns early", "No stock, no cover"),
        ("Buy spot", "Distributors", "Sells stock, if found in time", "Cash and room for double stock"),
        ("Delay cover", "Marsh, built by Otonomi", "Pays cash after a 6 to 10 day delay",
         "The line has already stopped"),
        ("Air freight", "Forwarders", "Fast", "Costly; moves only part"),
        ("stead.ai", "Us", "Finds the same stock before the line stops", "Stock at the port not yet measured")]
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
text(s, 0.6, 6.06, 12.1, 0.45, [[("Swaps exist between producers; we bring them to plants, "
                                "insured. ", True, NAVY),
                               ("We found no one else who does that.", False, NAVY)]], size=17)

# 9. Team ---------------------------------------------------------------------------
s = page(9, "TEAM", "Two founders, both full time",
         "Udi led product for risk at PayPal until November 2026: fraud detection, and trust and safety on AI "
         "and machine learning, after more than 20 years in fintech, telecom, mobile security "
         "and retail. Ronit holds a PhD from Cornell, where she worked as an algorithm "
         "developer, and spent nearly six years leading product at Wix. So far we have built "
         "a working proof of concept on mock data and a backtest on 23 months of public "
         "schedule data. We will recruit advisors in cargo underwriting and polymer "
         "distribution.",
         sources="Advisors to recruit: cargo underwriting, polymer distribution.")
people = [("udi_bahat.jpg", "Udi Bahat", "CEO", PINK,
           ["Lead PM for risk products at PayPal until November 2026: fraud "
            "detection, and trust and safety on AI/ML.",
            "Over 20 years in fintech, telecom, mobile security and retail."]),
          ("ronit_oren.jpg", "Ronit Oren, PhD", "CTO", MINT,
           ["PhD from Cornell; algorithm developer there.",
            "Nearly six years leading product at Wix."])]
for i, (img, name, role, fill, lines) in enumerate(people):
    x = 0.6 + i * 4.15
    card(s, x, 2.05, 3.9, 3.95, fill)
    if (ASSETS / img).exists():
        s.shapes.add_picture(str(ASSETS / img), Inches(x + 0.3), Inches(2.3), Inches(1.1), Inches(1.1))
    text(s, x + 1.55, 2.4, 2.3, 0.5, name, size=20, font=HEAD, bold=True)
    text(s, x + 1.55, 2.9, 2.3, 0.4, role + ", FULL TIME", size=12, color=TEAL, bold=True)
    text(s, x + 0.3, 3.65, 3.35, 2.3, lines, size=16)
card(s, 8.9, 2.05, 3.8, 3.95, NAVY)
text(s, 9.2, 2.3, 3.3, 0.4, "BUILT SO FAR", size=13, color=TEAL, bold=True)
text(s, 9.2, 2.8, 3.3, 3.1, ["A working proof of concept that runs one swap, from alert "
                             "to term sheet, on mock data.",
                             "A backtest on 23 months of public schedule data.",
                             "A first pricing method for the long stop."],
     size=16, color=WHITE)

# 10. Plan --------------------------------------------------------------------------
s = page(10, "OUR 10 WEEKS AT THE LAB", "What we will build with the market",
         "Weeks 1 to 3: we test our idea on public data, measuring how much warning a plant "
         "gets and how often a delay outruns its stock. Mentor data would help but is not "
         "needed. Weeks 4 to 6: we draft the long-stop wording with underwriters and "
         "counsel. Weeks 7 to 8: we define the stock feed and the risk score an underwriter "
         "would see. Weeks 9 to 10: a paper pilot, walking one late Rotterdam shipment "
         "through every step, with no goods moved. Our ask is time with underwriters, claims "
         "teams and brokers to co-design the wording and pricing. Not sales. No capacity is "
         "committed. Goal for Demo Day: wording a lead syndicate can review.",
         sources="Welcome Week 19 Apr 2027 · Demo Day 23 Jun 2027 (Lloyd's Lab Cohort 18 page).")
plan = [(CORAL, PINK, "Weeks 1 to 3", "Test", "Extend our backtest on public data: how "
                                              "much warning, how often a delay outruns stock."),
        (TEAL, MINT, "Weeks 4 to 6", "Write", "Draft the long-stop wording with "
                                              "underwriters and counsel."),
        (AMBER, CREAM, "Weeks 7 to 8", "Connect", "Define the stock feed and the risk "
                                                  "score underwriters would see."),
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
