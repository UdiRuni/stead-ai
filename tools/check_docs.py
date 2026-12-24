#!/usr/bin/env python3
"""House-rule checks for the pitch materials. Run before every commit that touches docs/.

Usage: python3 tools/check_docs.py        (exit code 1 on any failure)
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRIEF_JSON = ROOT / "docs/brief/brief.json"
BRIEF_PDF = ROOT / "docs/brief/stead.ai_Stock_Swap_Brief_2pages.pdf"
DECK = ROOT / "docs/deck/stead.ai_Stock_Swap_Pitch_Deck_Short.pptx"
MAX_SLIDES = 10

BANNED = [
    (re.compile(chr(0x2014)), "em dash"),
    (re.compile(r"lodestar", re.I), "Lodestar (dropped from this venture)"),
    (re.compile(r"\bon Lloyd.s capacity\b", re.I), "claims cover on Lloyd's capacity"),
    (re.compile(r"risk[- ]free", re.I), "risk-free claim"),
    # retired claims, each corrected once already; a draft made from an old file brings them back
    (re.compile(r"\$68(?:,000|k)\b", re.I), "the stock loan's cost, no longer the worked case"),
    (re.compile(r"\b(?:used?|uses) (?:it |them )?(?:the )?next month", re.I), "late boxes go straight to the line"),
    (re.compile(r"PayPal[^.;]{0,40}\bOctober\b"), "Udi left PayPal in November 2026"),
    (re.compile(r"published (?:ML|AI|machine learning) research", re.I), "research with no citation"),
    (re.compile(r"\b(?:LMA|JCC|Joint Cargo Committee)\b"), "market body that has agreed to nothing"),
    (re.compile(r"\b14\s*(?:to|-|\u2013)\s*30[- ]days?\b", re.I), "trade disruption cover starts at around 30 days"),
    (re.compile(r"\b\d+(?:\s*(?:to|-|\u2013)\s*\d+)?\+? (?:structured |customer |discovery )?interviews\b", re.I),
     "a number of interviews: none held, no number promised"),
    # the bridge case of 2026-12-23, replaced the same day by foam plants that share one port stock
    (re.compile(r"\bbridges? \d+ to \d+\b|\$197,000|\$24,000 (?:bridge|extra)|\b8 TEU\b", re.I), "the retired bridge case"),
    (re.compile(r"polypropylene", re.I), "polypropylene, no longer the case, and once priced at twice the market"),
    (re.compile(r"trade disruption (?:insurance|cover) \(TDI\)|\bTDI (?:cover|insurance|polic(?:y|ies)|deductible|claim)", re.I),
     "TDI is the chemical: write trade disruption insurance in full"),
    (re.compile(r"\b(?:laws?|rules?|Seveso|directive)\b[^.]{0,40}(?<!not )\b(?:forbids?|bans?|prohibits?)\b", re.I),
     "EU rules add duties at 100 tonnes, they do not forbid more"),
    (re.compile(r"\bcar seats?\b", re.I), "this foam goes into mattresses and sofas; car seats are moulded foam"),
]
errors = []


def scan(label, text):
    for pattern, why in BANNED:
        for m in pattern.finditer(text):
            context = text[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
            errors.append(f"{label}: {why}: ...{context}...")


def alt_text(slide):
    """What a screen reader says: descriptions of pictures and charts. Easy to forget."""
    return "\n".join(el.get("descr") for el in slide.shapes._spTree.iter() if el.get("descr"))


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v)


# 2-pager: text rules, builds to exactly 2 pages, committed PDF matches the source
brief_text = "\n".join(strings(json.loads(BRIEF_JSON.read_text(encoding="utf-8"))))
scan("brief.json", brief_text)
for must in ("what we do not claim", "no lloyd\u2019s capacity is committed"):
    if must not in brief_text.lower():
        errors.append(f"brief.json: missing \"{must}\" (house rules 3 and 6)")
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "brief.pdf"
    build = subprocess.run([sys.executable, str(ROOT / "docs/brief/build_brief.py"), str(out)],
                           capture_output=True, text=True)
    if build.returncode != 0:
        errors.append("brief does not build to 2 pages: " + (build.stderr or build.stdout).strip())
    else:
        from pypdf import PdfReader

        def text_of(path):
            return "\n".join(page.extract_text() for page in PdfReader(str(path)).pages)

        if len(PdfReader(str(out)).pages) != 2:
            errors.append("brief is not exactly 2 pages")
        if not BRIEF_PDF.exists() or text_of(BRIEF_PDF) != text_of(out):
            errors.append("committed brief PDF is out of date: run python3 docs/brief/build_brief.py")

# short deck: text rules (slides and speaker notes) and slide count
from pptx import Presentation

deck = Presentation(str(DECK))
slides = list(deck.slides)
if len(slides) > MAX_SLIDES:
    errors.append(f"short deck has {len(slides)} slides, limit is {MAX_SLIDES}")
for number, slide in enumerate(slides, 1):
    parts = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            parts.append(shape.text_frame.text)
        if getattr(shape, "has_table", False) and shape.has_table:
            parts += [cell.text for row in shape.table.rows for cell in row.cells]
    if slide.has_notes_slide:
        parts.append(slide.notes_slide.notes_text_frame.text)
    parts.append(alt_text(slide))
    scan(f"deck slide {number}", "\n".join(parts))

# Lloyd's Lab overview slide (template page 10), appended to the submission PDF only
OVERVIEW = ROOT / "docs/deck/stead.ai_Lloyds_Lab_Overview_Slide.pptx"
SUBMISSION_PDF = ROOT / "docs/deck/stead.ai_Lloyds_Lab_Pitch_Deck.pdf"
if OVERVIEW.exists():
    for slide in Presentation(str(OVERVIEW)).slides:
        scan("overview slide", "\n".join(s.text_frame.text for s in slide.shapes if s.has_text_frame))
# Simple (KISS) deck: same text rules, at most 10 slides
SIMPLE = ROOT / "docs/deck/stead.ai_Pitch_Deck_Simple.pptx"
if SIMPLE.exists():
    simple = list(Presentation(str(SIMPLE)).slides)
    if len(simple) > MAX_SLIDES:
        errors.append(f"simple deck has {len(simple)} slides, limit is {MAX_SLIDES}")
    for number, slide in enumerate(simple, 1):
        parts = [s.text_frame.text for s in slide.shapes if s.has_text_frame]
        if slide.has_notes_slide:
            parts.append(slide.notes_slide.notes_text_frame.text)
        parts.append(alt_text(slide))
        scan(f"simple deck slide {number}", "\n".join(parts))
# what Udi pastes into the form and says on camera: same text rules, and the form's own word limits
APPLICATION = ROOT / "docs/application"
for name in ("answers.md", "video_script.md", "video_script_2min30.md"):
    scan(name, (APPLICATION / name).read_text(encoding="utf-8"))
FORM = re.compile(r"\*\*Q \(Cohort 18 form\)\. ([^*]*?(\d+) words\.)\*\*[^\n]*\n\n(.*?)\n\n\((\d+) words\.", re.S)
form = FORM.findall((APPLICATION / "answers.md").read_text(encoding="utf-8"))
if len(form) != 6:
    errors.append(f"answers.md: found {len(form)} of the 6 form questions with their word counts")
for question, limit, answer, stated in form:
    words = len(answer.split())
    if words != int(stated) or words > int(limit):
        errors.append(f"answers.md: {words} words, says {stated}, limit {limit}: {question[:60]}")
for pdf in (SUBMISSION_PDF, SIMPLE.with_suffix(".pdf"),
            ROOT / "docs/deck/stead.ai_Lloyds_Lab_Pitch_Deck_Simple.pdf"):
    if pdf.exists() and pdf.stat().st_size >= 10 * 1024 * 1024:
        errors.append(f"{pdf.name} is 10 MB or more; the Lab's upload limit is under 10 MB")

if errors:
    print("\n".join("FAIL " + e for e in errors))
    sys.exit(1)
print(f"docs OK: brief is 2 pages, deck has {len(slides)} slides, form answers within their limits, no banned terms")
