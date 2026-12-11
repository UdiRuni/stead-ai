#!/usr/bin/env python3
"""Build the Lloyd's Lab overview slide and the submission PDF.

The Lab's pitch deck template asks every applicant to complete one "Overview slide"
(Company Overview, Strength of Team, Product Overview, Programme Plan) for the market
shortlisting panel. Udi decided on 2026-12-11 to append it to the short deck as an 11th
page of the submission PDF. The short deck itself stays at 10 slides.

Usage:
  python3 tools/build_lloyds_overview.py TEMPLATE.pptx   # writes the overview slide pptx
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
    ("", "stead.ai keeps factories running when shipping runs late. When a late container "
         "will leave a plant short of stock, we spot the delay early, find identical stock "
         "(same producer and grade) in a distributor's bonded warehouse at the destination "
         "port, and make the deal safe: the plant buys it outright, or borrows it and the "
         "late boxes repay the loan, with a proposed long-stop cover on the return leg. "
         "Pre-seed. Cohort 18 Theme 1: predict and prevent."),
]
TEAM = [
    ("Udi Bahat, CEO, full time. ", "Lead PM for risk products at PayPal until November "
     "2026: fraud detection, and trust and safety on AI/ML. Over 20 years in fintech, "
     "telecom, mobile security and retail. M.Sc. Computer Science, Reichman University."),
    ("Ronit Oren, PhD, CTO, full time. ", "PhD from Cornell, where she also worked as an "
     "algorithm developer. Nearly six years leading product at Wix."),
    ("Built so far: ", "a working proof of concept, on mock data, that runs one swap from "
     "alert to stock match to term sheet, and a backtest on 23 months of public schedule "
     "data."),
    ("Attendance: ", "London for the key weeks, remote between."),
]
COMMENTS = [
    ("Our limits, stated plainly: ", "no Lloyd's capacity, partner or customer is committed; "
     "figures are assumptions; the proof of concept runs on mock data; stock depth at the "
     "port is not yet measured."),
]
PRODUCT = [
    ("Detect: ", "alert when a delay will outrun the plant's own stock (target: about "
     "12 days before arrival)."),
    ("Match: ", "the exact producer, plant and grade, across several distributors' "
     "bonded stock at the same port."),
    ("Clear: ", "buy outright, or borrow; the late boxes repay the loan under customs "
     "suspension. Nothing rerouted at sea."),
    ("Protect: ", "a proposed long-stop cover, a new short-duration line for "
     "underwriters."),
    ("Worked case (assumptions, not data): ", "a stoppage of up to $1.08M becomes a "
     "$68,000 swap."),
]
PLAN = [
    ("Weeks 1 to 3: ", "extend our public-data backtest with real vessel arrivals. "
     "Mentor data is a bonus, not a need."),
    ("Weeks 4 to 6: ", "draft the long-stop wording with underwriters and counsel."),
    ("Weeks 7 to 8: ", "stock feed and the risk score an underwriter would see."),
    ("Weeks 9 to 10: ", "paper pilot of a late Rotterdam shipment, no goods moved."),
    ("Demo Day: ", "wording and a pricing method a lead syndicate can review. "
     "Co-design, not sales; no capacity is committed."),
]


def fill(shape, paragraphs, size):
    tf = shape.text_frame
    tf.word_wrap = True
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


def build_overview(template):
    prs = Presentation(str(template))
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
    elif len(sys.argv) == 2:
        build_overview(Path(sys.argv[1]))
    else:
        sys.exit(__doc__)
