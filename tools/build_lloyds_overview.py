#!/usr/bin/env python3
"""Build the Lloyd's Lab overview slide and the submission PDF.

The Lab's pitch deck template asks every applicant to complete one "Overview slide"
(Company Overview, Strength of Team, Product Overview, Programme Plan) for the market
shortlisting panel. Udi decided on 2026-12-11 to append it to the short deck as an 11th
page of the submission PDF. The short deck itself stays at 10 slides.

Usage:
  python3 tools/build_lloyds_overview.py TEMPLATE.pptx   # writes the overview slide pptx
  python3 tools/build_lloyds_overview.py --refresh       # new text in the existing overview slide
  python3 tools/build_lloyds_overview.py --pdf           # both submission PDFs (< 10 MB each):
                                                          #   short deck + overview, simple deck + overview
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.util import Pt

ROOT = Path(__file__).resolve().parent.parent
DECK = ROOT / "docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx"
OVERVIEW = ROOT / "docs/deck/stead.ai_Lloyds_Lab_Overview_Slide.pptx"
PDF = ROOT / "docs/deck/stead.ai_Lloyds_Lab_Pitch_Deck.pdf"
SIMPLE_DECK = ROOT / "docs/deck/stead.ai_Pitch_Deck_Simple.pptx"
SIMPLE_PDF = ROOT / "docs/deck/stead.ai_Lloyds_Lab_Pitch_Deck_Simple.pdf"
MAX_BYTES = 10 * 1024 * 1024
OVERVIEW_TEMPLATE_INDEX = 9  # 10th slide of the Lab template: "shortlisting - white"

TITLE = "stead.ai"

# (bold lead-in, rest) per paragraph. Wording follows the merged deck and answers.md.
COMPANY = [
    ("", "stead.ai keeps factories running when shipping runs late. We start with foam plants, which run on TDI, a "
         "hazardous liquid that EU safety rules make hard to stockpile. About ten plants would share one stock at "
         "the port. When a ship is too late, a plant draws what it lacks, and sells it back when its own tanks land. "
         "A proposed cover pays in a bad year, when that stock runs out. Pre-seed. Theme 1: predict and prevent. "
         "Attendance: London for the key weeks, remote between."),
]
TEAM = [
    ("Udi Bahat, CEO, full time. ", "Lead PM for risk products at PayPal until November "
     "2026: real-time fraud detection, trust and safety, ML risk systems. Over 20 years in "
     "fintech, telecom, mobile security and enterprise platforms. M.Sc. Computer Science, "
     "Reichman University."),
    ("Ronit Oren, PhD, CTO, full time. ", "PhD from Cornell, where she also worked as an "
     "algorithm developer. Nearly six years leading product at Wix."),
    ("Built so far: ", "a proof of concept that runs one late ship on mock data, from alert to "
     "draw, refill and the two records, and a day-by-day model of ten plants on public delay figures."),
    ("What we lack: ", "cargo insurance and chemical distribution experience. An advisor in "
     "each is still to be recruited."),
]
COMMENTS = [
    ("Our limits, stated plainly: ", "no Lloyd's capacity, plant, distributor or terminal is committed; no "
     "interviews held yet, planned from week 1; figures are assumptions, simulated on four rough months of 2026; a plant "
     "with room for it all on site, or a ship every week, does better alone; 109 plants at most."),
]
PRODUCT = [
    ("The need: ", "one permit allows 92 tonnes of TDI, about 12 days of use (our estimate). Ships from the Far East "
     "were 4% on time in November 2026 (Xeneta)."),
    ("Share: ", "ten plants would pay a distributor to keep 20 tanks at a licensed port terminal."),
    ("Draw and refill: ", "the plant buys only what it is short of, and sells it back when its own tanks land."),
    ("Cover (proposed): ", "$30,000 to $60,000 for each day a line stops because the port stock is empty; 10 days a "
     "plant and $2M a group a year."),
    ("A plant's year (simulated): ", "$200k to $210k sharing, 1 stop in 19 years. Seven weeks of stock alone: $220k to "
     "$240k, 1 stop in 7."),
]
PLAN = [
    ("Weeks 1 to 2: ", "ask plants if the limit binds and why ships come monthly; add real "
     "vessel arrivals to our backtest."),
    ("Weeks 3 to 5: ", "draft the wording with underwriters and counsel."),
    ("Weeks 6 to 8: ", "ask terminals and distributors what a shared stock needs; build on our mock register."),
    ("Weeks 9 to 10: ", "paper pilot of one late ship and one bad year, no goods moved."),
    ("Throughout: ", "first interviews, through mentors, with underwriters, brokers, plants "
     "and terminals."),
    ("Demo Day: ", "a wording and a price method a lead syndicate can review. No capacity is "
     "committed."),
]


def fill(shape, paragraphs, size):
    tf = shape.text_frame
    tf.word_wrap = True
    for old in list(tf.paragraphs)[1:]:      # text left by an earlier run
        old._p.getparent().remove(old._p)
    for i, (lead, rest) in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if i == 0:  # template's first paragraph carries its own indent; use the default
            ppr = p._p.find("{http://schemas.openxmlformats.org/drawingml/2006/main}pPr")
            if ppr is not None:
                p._p.remove(ppr)
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.space_after = Pt(4)
        for text, bold in ((lead, True), (rest, False)):
            if text:
                run = p.add_run()
                run.text = text
                run.font.size = Pt(size)
                run.font.bold = bold


def build_overview(template=None):
    """From the Lab's template, or (no template) new text in the slide we already have."""
    prs = Presentation(str(template or OVERVIEW))
    if template:
        ids = prs.slides._sldIdLst
        keep = list(ids)[OVERVIEW_TEMPLATE_INDEX]
        for sld in list(ids):
            if sld is not keep:
                prs.part.drop_rel(sld.rId)
                ids.remove(sld)
    slide = prs.slides[0]
    by_name = {s.name: s for s in slide.shapes}
    by_name["Title 5"].text_frame.text = TITLE
    fill(by_name["Text Placeholder 1"], COMPANY, 14)
    fill(by_name["TextBox 8"], COMMENTS, 11)
    fill(by_name["Text Placeholder 2"], TEAM, 12)
    fill(by_name["Text Placeholder 3"], PRODUCT, 12)
    fill(by_name["Text Placeholder 4"], PLAN, 12)
    prs.save(str(OVERVIEW))
    print(f"wrote {OVERVIEW.relative_to(ROOT)}")


def to_pdf(pptx, outdir):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir),
                    str(pptx)], check=True, capture_output=True, timeout=300)
    return Path(outdir) / (pptx.stem + ".pdf")


def build_pdf(deck=DECK, out=PDF):
    from pypdf import PdfReader, PdfWriter
    with tempfile.TemporaryDirectory() as tmp:
        writer = PdfWriter()
        for src in (deck, OVERVIEW):
            for page in PdfReader(str(to_pdf(src, tmp))).pages:
                writer.add_page(page)
        writer.add_metadata({"/Title": "stead.ai, Lloyd's Lab Cohort 18 pitch deck",
                             "/Author": "Udi Bahat, Ronit Oren"})
        writer.compress_identical_objects()
        with open(out, "wb") as f:
            writer.write(f)
    size = out.stat().st_size
    pages = len(PdfReader(str(out)).pages)
    print(f"wrote {out.relative_to(ROOT)}: {pages} pages, {size / 1e6:.2f} MB")
    if size >= MAX_BYTES:
        sys.exit(f"PDF is {size} bytes; the Lab's upload limit is under 10 MB")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--pdf":
        build_pdf(DECK, PDF)
        build_pdf(SIMPLE_DECK, SIMPLE_PDF)
    elif len(sys.argv) == 2 and sys.argv[1] == "--refresh":
        build_overview()
    elif len(sys.argv) == 2:
        build_overview(Path(sys.argv[1]))
    else:
        sys.exit(__doc__)
