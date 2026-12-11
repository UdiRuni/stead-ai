"""Feed normaliser: read a messy distributor stock list into strict stock-feed lots.

Product ask "AI across the swap and onboarding", slice (b) (Udi in chat, 2026-12-10;
docs/application/product_framework.md section 7b). A distributor will not send our
proposed feed format (poc/STOCK_FEED.md) on day one. It will send its usual export:
other column names, semicolons, tonnes or bags instead of TEU, dates as 19.02.2027,
port codes, a title line, a total line, a status column. This module reads such a
list and writes a strict feed that `steadpoc.stockfeed.parse_feed` accepts.

The one rule it never breaks: matching stays exact. QA approves an exact producer,
plant and grade code, and the matcher compares them exactly. So the normaliser never
changes a producer, plant, grade or port on its own. A value is passed through only

  1. exactly as written (after trimming spaces), or
  2. through an alias a named person approved (field, raw text, approved code,
     optionally only for one distributor), and only to a code in the catalogue.

Anything that looks like a near miss of an approved code ("pp575p", "PP 575 P",
"Sabic", "PP 757P") is held for a person with the candidate codes and why, and its
row is left out of the feed. A clean value that is close to nothing in the catalogue
passes through as written: the exact matcher can never match it to anything it should
not, so it cannot cause a wrong swap, only no swap.

Rows are only ever left out, never invented or merged, and quantities are rounded
DOWN to whole TEU. Every way this module can go wrong therefore undercounts stock;
none overcounts it. The feed it writes is checked again by the strict parser.

What it reads on its own (structure, not identity):
  * delimiter (comma, semicolon, tab or pipe), byte order mark, title lines above the
    header, comment lines, blank lines, total and subtotal lines;
  * column names from a list of common synonyms, with the unit in the name
    ("Qty (MT)", "Net weight kg", "Bags", "TEU"), or a separate unit column;
  * numbers with thousands separators and decimal commas;
  * dates as YYYY-MM-DD, DD.MM.YYYY, DD/MM/YYYY, MM/DD/YYYY, 19-Feb-2027, Feb 19 2027.
    Day-month order is taken from the caller, or from the feed itself when one date
    in it can only be read one way; otherwise an ambiguous date (03/04/2027) is held;
  * stock status words ("available", "reserved", "QC hold", "in transit").

ASSUMPTIONS (invented, not data, each recorded on the result when used):
  * 24 tonnes of resin per TEU: the same figure as the mock order in
    `steadpoc.collateral` (40 TEU, 960 t). Real loads vary with grade and packing.
  * 25 kg per bag. Big bags (octabins, FIBCs) are much larger and are not read.
  * "tons" and "containers" are never converted: short or metric tons, 20 or 40 foot
    boxes cannot be told apart, so such rows are held for a person.

ILLUSTRATIVE. No distributor sends us a list today. The messy sample in
poc/data/sample_messy_feed.csv, the catalogue in poc/data/sample_catalogue.csv and
the aliases in poc/data/sample_aliases.csv are invented, as are the names in them.

Run:  (cd poc && python3 -m steadpoc.normalise data/sample_messy_feed.csv \\
          --catalogue data/sample_catalogue.csv --aliases data/sample_aliases.csv \\
          --distributor "Hub E" --port Rotterdam --port Antwerp)
"""
from __future__ import annotations

import argparse
import csv
import difflib
import io
import math
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from .stockfeed import FeedReport, parse_feed

# ---- assumptions (invented; see the module docstring) ----
TONNES_PER_TEU = 24.0
KG_PER_BAG = 25.0
KG_PER_LB = 0.45359237           # exact by definition (international pound, 1959)

IDENTITY_FIELDS = ("producer", "plant", "grade", "port")
FIELDS = ("lot_id", "distributor", "producer", "plant", "grade", "port", "quantity",
          "unit", "available_on", "status", "snapshot_date")
OUTPUT_COLUMNS = ("snapshot_date", "lot_id", "distributor", "producer", "plant", "grade",
                  "port", "teu", "available_on")   # snapshot first: a lot_id starting
                                                    # with '#' must not read as a comment
HEADER_SEARCH_ROWS = 10
SIMILAR_CUTOFF = 0.8

SYNONYMS: dict[str, set[str]] = {
    "lot_id": {"lot id", "lot", "lot no", "lot nr", "lot number", "lot ref", "batch",
               "batch no", "batch nr", "batch number", "stock id", "reference", "ref", "id"},
    "distributor": {"distributor", "holder", "stock holder", "stockholder", "owner",
                    "seller", "company"},
    "producer": {"producer", "manufacturer", "mfr", "maker", "brand", "make"},
    "plant": {"plant", "producing plant", "production plant", "production site", "site",
              "origin plant", "works", "plant of origin"},
    "grade": {"grade", "grade code", "product", "product code", "material",
              "material code", "article", "item", "grade name"},
    "port": {"port", "port of storage", "storage port", "warehouse port", "location",
             "loc", "port code"},
    "quantity": {"qty", "quantity", "amount", "stock", "volume", "net weight", "weight",
                 "on hand", "qty on hand", "available qty", "free qty", "free stock",
                 "net qty", "no of", "number of"},
    "unit": {"unit", "uom", "unit of measure", "units"},
    "available_on": {"available on", "available from", "available", "free from",
                     "release date", "ready date", "ready", "availability date",
                     "free on", "release"},
    "status": {"status", "stock status", "availability status", "state"},
    "snapshot_date": {"snapshot date", "snapshot", "as of", "as at", "stock date",
                      "report date"},
}

# unit words: what they mean, None when they cannot be converted safely
UNIT_WORDS: dict[str, str | None] = {
    "teu": "teu", "teus": "teu",
    "t": "t", "mt": "t", "tonne": "t", "tonnes": "t", "metric ton": "t",
    "metric tons": "t", "metric tonne": "t", "metric tonnes": "t",
    "kg": "kg", "kgs": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg",
    "kilograms": "kg",
    "bag": "bag", "bags": "bag",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
    "ton": None, "tons": None, "container": None, "containers": None, "fcl": None,
    "box": None, "boxes": None, "cntr": None, "ctr": None,
}
UNKNOWN_UNIT_REASON = {
    "ton": "'ton' could be a metric or a short ton",
    "tons": "'tons' could be metric or short tons",
}
CONTAINER_REASON = "a container could be 20 or 40 foot (1 or 2 TEU)"
UNIT_PRIORITY = ("teu", "t", "kg", "bag", "lb")     # when several quantity columns exist

FREE_STATUS = {"", "available", "free", "in stock", "unrestricted", "released",
               "ok", "free stock", "available now", "ready", "yes", "y"}
EXCLUDED_STATUS = {
    "reserved": "reserved for another buyer", "allocated": "allocated to another buyer",
    "sold": "sold", "on hold": "on hold", "hold": "on hold", "blocked": "blocked",
    "quality hold": "on quality hold", "qc hold": "on quality hold",
    "qa hold": "on quality hold", "quarantine": "in quarantine", "damaged": "damaged",
    "in transit": "not at the port yet (in transit)", "transit": "not at the port yet (in transit)",
    "afloat": "not at the port yet (afloat)", "no": "marked not available",
    "n": "marked not available",
}
FREE_NOW_WORDS = {"now", "free", "immediate", "immediately", "asap", "prompt", "spot",
                  "in stock", "available", "yes", "y"}
# a dash or n/a in a date column may mean "free now" or "no date": hold it, do not guess
UNKNOWN_DATE_WORDS = {"tba", "tbc", "tbd", "unknown", "?", "pending", "-", "n/a", "na"}
NOT_AVAILABLE_WORDS = {"no", "n"}
MONTHS = {m: i for i, m in enumerate(
    ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
MONTHS.update({"sept": 9, "january": 1, "february": 2, "march": 3, "april": 4, "june": 6,
               "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
               "december": 12})
TOTAL_WORDS = ("total", "subtotal", "sub total", "sum", "grand total")


# ---------------------------------------------------------------- data types

@dataclass(frozen=True)
class Catalogue:
    """Approved materials (producer, plant, grade) and the destination ports we know."""
    triples: frozenset[tuple[str, str, str]]
    ports: frozenset[str] = frozenset()

    def __post_init__(self):
        for triple in self.triples:
            if len(triple) != 3 or any(not v or v != v.strip() for v in triple):
                raise ValueError(f"catalogue entry {triple!r} needs three trimmed, non-empty values")
        for port in self.ports:
            if not port or port != port.strip():
                raise ValueError(f"catalogue port {port!r} must be trimmed and non-empty")

    def values(self, field_name: str) -> frozenset[str]:
        if field_name == "port":
            return self.ports
        i = ("producer", "plant", "grade").index(field_name)
        return frozenset(t[i] for t in self.triples)


@dataclass(frozen=True)
class Alias:
    """A spelling a person approved as meaning one catalogue code."""
    field: str
    raw: str
    canonical: str
    approved_by: str
    approved_on: date
    distributor: str = ""       # blank: from any distributor

    def __post_init__(self):
        if self.field not in IDENTITY_FIELDS:
            raise ValueError(f"alias field must be one of {', '.join(IDENTITY_FIELDS)}")
        for name in ("raw", "canonical", "approved_by"):
            if not getattr(self, name).strip():
                raise ValueError(f"alias {name} is empty")


@dataclass(frozen=True)
class ReviewItem:
    """Something a person must decide before a row can be used."""
    line: int
    field: str
    raw: str
    reason: str
    suggestions: tuple[str, ...] = ()

    def __str__(self) -> str:
        hint = f"; did you mean {' or '.join(repr(s) for s in self.suggestions)}?" if self.suggestions else ""
        return f"line {self.line}, {self.field} {self.raw!r}: {self.reason}{hint}"


@dataclass(frozen=True)
class Excluded:
    """A row read correctly that holds no stock we can use."""
    line: int
    lot_id: str
    reason: str

    def __str__(self) -> str:
        return f"line {self.line}" + (f" ({self.lot_id})" if self.lot_id else "") + f": {self.reason}"


@dataclass(frozen=True)
class Note:
    """A choice or assumption the normaliser made that a reader should see."""
    line: int
    message: str

    def __str__(self) -> str:
        return f"line {self.line}: {self.message}" if self.line else self.message


@dataclass
class NormalisedFeed:
    rows: list[dict] = field(default_factory=list)       # strict-feed rows, ready
    row_lines: list[int] = field(default_factory=list)   # source line of each row
    review: list[ReviewItem] = field(default_factory=list)
    excluded: list[Excluded] = field(default_factory=list)
    notes: list[Note] = field(default_factory=list)
    errors: list[Note] = field(default_factory=list)     # feed-level: nothing usable
    columns: dict[str, str] = field(default_factory=dict)  # our field -> their header
    data_rows: int = 0
    teu_rounded_away: float = 0.0

    @property
    def ok(self) -> bool:
        return not self.errors

    @property
    def held_lines(self) -> list[int]:
        return sorted({r.line for r in self.review})

    @property
    def teu(self) -> int:
        return sum(r["teu"] for r in self.rows)

    def to_stockfeed_csv(self) -> str:
        """The ready rows as a strict feed (poc/STOCK_FEED.md)."""
        if not self.ok:
            raise ValueError("feed has errors; nothing to write")
        buf = io.StringIO()
        buf.write("# Written by steadpoc.normalise from a distributor's own stock list.\n")
        buf.write(f"# {len(self.rows)} lot(s) ready; {len(self.held_lines)} row(s) held "
                  f"for a person; {len(self.excluded)} row(s) left out.\n")
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(OUTPUT_COLUMNS)
        for r in self.rows:
            w.writerow([r[c] if c != "teu" else str(r[c]) for c in OUTPUT_COLUMNS])
        return buf.getvalue()

    def feed_report(self, match_date: date | None = None) -> FeedReport:
        """Run the strict parser on what we wrote: the last gate before matching."""
        return parse_feed(self.to_stockfeed_csv(), match_date)


# ---------------------------------------------------------------- small readers

def _key(text: str) -> str:
    """Comparison key for column names: lower case words, no punctuation."""
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def _loose(text: str) -> str:
    """Key that ignores case, spaces and punctuation. Used ONLY to suggest, never to accept."""
    return re.sub(r"[\W_]+", "", text.casefold())


def sniff_delimiter(line: str) -> str:
    counts = {d: line.count(d) for d in (",", ";", "\t", "|")}
    best = max(counts, key=lambda d: (counts[d], d == ","))
    return best if counts[best] else ","


def _header_field(header: str) -> tuple[str | None, str | None, bool]:
    """(field, unit, unit_known) for one column name.

    unit is the unit word found in the name ("t", "kg", "teu", ...); unit_known is
    False when the name carries a unit we refuse to convert ("tons", "containers").
    """
    key = _key(header)
    if not key:
        return None, None, True
    words = key.split()
    unit, unit_known, rest = None, True, []
    i = 0
    while i < len(words):
        two = " ".join(words[i:i + 2])
        if i + 1 < len(words) and two in UNIT_WORDS:
            unit, unit_known = two, UNIT_WORDS[two] is not None
            i += 2
            continue
        if words[i] in UNIT_WORDS and (words[i] != "t" or len(words) > 1):
            unit, unit_known = words[i], UNIT_WORDS[words[i]] is not None
            i += 1
            continue
        rest.append(words[i])
        i += 1
    base = " ".join(rest)
    for name, options in SYNONYMS.items():
        if key in options:
            return name, None, True
    if unit is not None:
        if base == "" or base in SYNONYMS["quantity"]:
            return "quantity", unit, unit_known
    for name, options in SYNONYMS.items():
        if base and base in options:
            return name, (unit if name == "quantity" else None), unit_known
    return None, unit, unit_known      # unit kept for a column the caller names as quantity


def parse_number(text: str, decimal: str, decimal_declared: bool = True) -> float:
    """A quantity as written in a stock list. Raises ValueError if not clearly a number.

    decimal is the decimal mark, '.' or ','. When it was inferred rather than declared,
    the one form that reads two ways ("1,200" or "1.200": a thousand and two hundred,
    or one point two) is refused rather than guessed.
    """
    if decimal not in (".", ","):
        raise ValueError("decimal must be '.' or ','")
    s = text.strip().replace(" ", " ").replace(" ", " ")
    group = "," if decimal == "." else "."
    d, g = re.escape(decimal), re.escape(group)
    if re.fullmatch(rf"\d{{1,3}}{g}\d{{3}}", s) and not decimal_declared:
        raise ValueError(f"{text!r} could be a thousands separator or a decimal mark")
    if re.fullmatch(rf"\d{{1,3}}({g}\d{{3}})+({d}\d+)?", s):
        s = s.replace(group, "")
    elif re.fullmatch(rf"\d{{1,3}}( \d{{3}})+({d}\d+)?", s):
        s = s.replace(" ", "")
    elif not re.fullmatch(rf"-?\d+({d}\d+)?|-?{d}\d+", s):
        raise ValueError(text)
    s = s.replace(decimal, ".")
    value = float(s)
    if not math.isfinite(value):
        raise ValueError(text)
    return value


_NUMERIC_DATE = re.compile(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2}|\d{4})")
_ISO_DATE = re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})")
_DAY_MON_YEAR = re.compile(r"(\d{1,2})[ \-./]([A-Za-z]{3,9})\.?[ \-./,]*(\d{4})")
_MON_DAY_YEAR = re.compile(r"([A-Za-z]{3,9})\.?[ \-./]*(\d{1,2})(?:st|nd|rd|th)?,?[ \-./]*(\d{4})")


class AmbiguousDate(ValueError):
    pass


def date_order_evidence(text: str) -> str | None:
    """'DMY' or 'MDY' if this numeric date can only be read one way, else None."""
    m = _NUMERIC_DATE.fullmatch(text.strip().split(" ")[0])
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    if a > 12 and 1 <= b <= 12:
        return "DMY"
    if b > 12 and 1 <= a <= 12:
        return "MDY"
    return None


def parse_date(text: str, order: str | None) -> date:
    """A date as written in a stock list.

    Raises AmbiguousDate when day and month could swap and no order is known, and
    ValueError when it is not a date we can read with confidence.
    """
    s = text.strip()
    s = re.sub(r"[ T]\d{1,2}:\d{2}(:\d{2})?$", "", s)        # a time from a spreadsheet
    m = _ISO_DATE.fullmatch(s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = _NUMERIC_DATE.fullmatch(s)
    if m:
        if len(m.group(3)) == 2:
            raise ValueError("two-digit year")
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if order is None:
            if a == b:
                return date(y, a, b)
            if a > 12:
                return date(y, b, a)
            if b > 12:
                return date(y, a, b)
            raise AmbiguousDate(text)
        return date(y, b, a) if order == "DMY" else date(y, a, b)
    m = _DAY_MON_YEAR.fullmatch(s)
    if m and m.group(2).casefold() in MONTHS:
        return date(int(m.group(3)), MONTHS[m.group(2).casefold()], int(m.group(1)))
    m = _MON_DAY_YEAR.fullmatch(s)
    if m and m.group(1).casefold() in MONTHS:
        return date(int(m.group(3)), MONTHS[m.group(1).casefold()], int(m.group(2)))
    raise ValueError(text)


# ---------------------------------------------------------------- loaders

def _read_csv_rows(text: str) -> list[list[str]]:
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return []
    delim = sniff_delimiter(lines[0])
    return list(csv.reader(io.StringIO("\n".join(lines)), delimiter=delim))


def load_catalogue(text: str, ports: tuple[str, ...] | list[str] = ()) -> Catalogue:
    """Approved materials from a CSV with columns producer, plant, grade."""
    rows = _read_csv_rows(text.lstrip("﻿"))
    if not rows:
        raise ValueError("catalogue is empty")
    header = [_key(h) for h in rows[0]]
    need = ("producer", "plant", "grade")
    missing = [c for c in need if c not in header]
    if missing:
        raise ValueError("catalogue is missing column(s): " + ", ".join(missing))
    idx = [header.index(c) for c in need]
    triples = set()
    for n, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            raise ValueError(f"catalogue row {n} has {len(row)} values, the header has {len(header)}")
        triple = tuple(row[i].strip() for i in idx)
        if not all(triple):
            raise ValueError(f"catalogue row {n} has an empty value")
        triples.add(triple)
    if not triples:
        raise ValueError("catalogue has a header but no materials")
    return Catalogue(frozenset(triples), frozenset(p.strip() for p in ports if p.strip()))


def load_aliases(text: str) -> list[Alias]:
    """Approved aliases from a CSV: field, raw, canonical, approved_by, approved_on[, distributor]."""
    rows = _read_csv_rows(text.lstrip("﻿"))
    if not rows:
        return []
    header = [_key(h).replace(" ", "_") for h in rows[0]]
    need = ("field", "raw", "canonical", "approved_by", "approved_on")
    missing = [c for c in need if c not in header]
    if missing:
        raise ValueError("aliases file is missing column(s): " + ", ".join(missing))
    out = []
    for n, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            raise ValueError(f"aliases row {n} has {len(row)} values, the header has {len(header)}")
        v = dict(zip(header, (c.strip() for c in row)))
        try:
            approved_on = date.fromisoformat(v["approved_on"])
        except ValueError:
            raise ValueError(f"aliases row {n}: approved_on {v['approved_on']!r} is not YYYY-MM-DD") from None
        out.append(Alias(v["field"], v["raw"], v["canonical"], v["approved_by"], approved_on,
                         v.get("distributor", "")))
    return out


def check_aliases(aliases: list[Alias], catalogue: Catalogue) -> list[str]:
    """Problems that make a set of aliases unsafe to use. Empty list = fine."""
    problems = []
    seen: dict[tuple[str, str, str], str] = {}
    for a in aliases:
        if a.canonical not in catalogue.values(a.field):
            problems.append(f"alias {a.field} {a.raw!r} points to {a.canonical!r}, "
                            f"which is not an approved {a.field} in the catalogue")
        k = (a.field, a.raw, a.distributor)
        if k in seen and seen[k] != a.canonical:
            problems.append(f"alias {a.field} {a.raw!r}" + (f" for {a.distributor}" if a.distributor else "")
                            + f" points to both {seen[k]!r} and {a.canonical!r}")
        seen.setdefault(k, a.canonical)
        if a.raw == a.canonical:
            problems.append(f"alias {a.field} {a.raw!r} points to itself")
        elif a.raw in catalogue.values(a.field):
            problems.append(f"alias {a.field} {a.raw!r} would rename an approved code "
                            f"to {a.canonical!r}")
    return problems


# ---------------------------------------------------------------- identity

def suggestions(raw: str, approved: frozenset[str]) -> tuple[str, tuple[str, ...]]:
    """(reason, candidates) for a value that is not an approved code, or ('', ()) if
    nothing approved is close. Candidates are only ever suggestions for a person."""
    loose = _loose(raw)
    same = sorted(v for v in approved if _loose(v) == loose)
    if same:
        return "differs from an approved code only in case, spacing or punctuation", tuple(same)
    by_key = {}
    for v in approved:
        by_key.setdefault(_loose(v), []).append(v)
    close = difflib.get_close_matches(loose, list(by_key), n=3, cutoff=SIMILAR_CUTOFF) if loose else []
    if close:
        found = tuple(sorted(v for k in close for v in by_key[k]))
        return "close to an approved code but not the same; check it is not a typo", found
    return "", ()


def resolve_identity(field_name: str, raw: str, distributor: str, catalogue: Catalogue,
                     aliases: list[Alias]) -> tuple[str | None, str, tuple[str, ...], str]:
    """(value or None if held, reason if held, suggestions, note).

    The value is the raw text exactly (trimmed) or an approved alias's code.
    """
    approved = catalogue.values(field_name)
    if raw in approved:
        return raw, "", (), ""
    scoped = [a for a in aliases if a.field == field_name and a.raw == raw
              and a.distributor in ("", distributor)]
    if scoped:
        a = sorted(scoped, key=lambda x: x.distributor == "")[0]   # distributor-specific wins
        return (a.canonical, "", (),
                f"{field_name} {raw!r} read as {a.canonical!r} by alias approved by "
                f"{a.approved_by} on {a.approved_on.isoformat()}")
    reason, cands = suggestions(raw, approved)
    if cands:
        return None, reason, cands, ""
    if "\n" in raw or "\r" in raw:
        return None, "value runs over more than one line", (), ""
    note = (f"{field_name} {raw!r} is not in the catalogue; passed through as written, "
            f"so it can only match an identical code") if approved else ""
    return raw, "", (), note


# ---------------------------------------------------------------- the normaliser

def _amount_text(unit: str, amount: float, tonnes: float) -> str:
    return f"{amount:g} t" if unit == "t" else f"{amount:g} {unit} = {tonnes:g} t"


def _find_header(rows: list[list[str]], overrides: dict[str, str]):
    """Index of the header row: the first of the top rows naming a grade and a quantity."""
    for i, row in enumerate(rows[:HEADER_SEARCH_ROWS]):
        keys = {_key(c) for c in row}
        named = {_header_field(c)[0] for c in row} - {None}
        named |= {f for f, name in overrides.items() if _key(name) in keys}
        if "grade" in named and "quantity" in named and len(named) >= 3:
            return i
    return None


def _is_total_word(text: str) -> bool:
    k = _key(text)
    return k in TOTAL_WORDS or any(k.startswith(w + " ") for w in TOTAL_WORDS if w != "sum")


def _is_total_row(cells: list[str]) -> bool:
    """First non-empty cell says total, subtotal or grand total."""
    for c in cells:
        if c.strip():
            return _is_total_word(c)
    return False


def normalise(text: str, catalogue: Catalogue, aliases: list[Alias] | None = None, *,
              distributor: str | None = None, snapshot_date: date | None = None,
              date_order: str | None = None, decimal: str | None = None,
              default_unit: str | None = None, tonnes_per_teu: float = TONNES_PER_TEU,
              kg_per_bag: float = KG_PER_BAG,
              columns: dict[str, str] | None = None) -> NormalisedFeed:
    """Read one distributor's stock list. Never raises on bad content: every problem
    is returned on the result, by line, so the list can be fixed in one pass."""
    aliases = list(aliases or [])
    overrides = dict(columns or {})
    if date_order not in (None, "DMY", "MDY"):
        raise ValueError("date_order must be 'DMY', 'MDY' or None")
    if decimal not in (None, ".", ","):
        raise ValueError("decimal must be '.', ',' or None")
    if not (tonnes_per_teu > 0 and math.isfinite(tonnes_per_teu)):
        raise ValueError("tonnes_per_teu must be above zero")
    if not (kg_per_bag > 0 and math.isfinite(kg_per_bag)):
        raise ValueError("kg_per_bag must be above zero")
    if default_unit is not None and UNIT_WORDS.get(_key(default_unit)) is None:
        raise ValueError(f"default_unit {default_unit!r} is not one we can convert "
                         f"(use TEU, t, kg, bag or lb)")
    for f in overrides:
        if f not in FIELDS:
            raise ValueError(f"column override for unknown field {f!r}")

    out = NormalisedFeed()
    err = lambda line, msg: out.errors.append(Note(line, msg))
    note = lambda line, msg: out.notes.append(Note(line, msg))

    problems = check_aliases(aliases, catalogue)
    for p in problems:
        err(0, p)
    if problems:
        return out

    text = text.lstrip("﻿")
    numbered = [(n, ln) for n, ln in enumerate(text.splitlines(), start=1)
                if ln.strip() and not ln.strip().startswith("#")]
    if not numbered:
        err(0, "stock list is empty")
        return out
    delim = sniff_delimiter(numbered[0][1])
    # the header may sit under title lines; use the delimiter of the header line
    rows_all = []
    for n, ln in numbered:
        rows_all.append((n, next(csv.reader([ln], delimiter=delim))))
    header_i = _find_header([r for _, r in rows_all], overrides)
    if header_i is None:
        # try each delimiter on the top rows before giving up
        for d in (",", ";", "\t", "|"):
            if d == delim:
                continue
            trial = [(n, next(csv.reader([ln], delimiter=d))) for n, ln in numbered]
            header_i = _find_header([r for _, r in trial], overrides)
            if header_i is not None:
                delim, rows_all = d, trial
                break
    if header_i is None:
        err(0, "no header row found in the top rows: need columns for at least a grade "
               "and a quantity (name them, or pass columns={'grade': 'Their name', ...})")
        return out
    if delim != ",":
        note(0, f"columns separated by {'tab' if delim == chr(9) else repr(delim)}")
    decimal_declared = decimal is not None
    if decimal is None:
        decimal = "," if delim == ";" else "."
        if decimal == ",":
            note(0, "decimal comma assumed (semicolon-separated list); pass decimal='.' if not")

    # re-read the body with the csv module so quoted delimiters and line breaks work
    header_line = rows_all[header_i][0]
    for n, _ in rows_all[:header_i]:
        note(n, "title line above the header, skipped")
    # comment lines become blank lines, so physical line numbers stay right; a line
    # that starts with a quoted "#..." value is data, not a comment
    body_text = "\n".join("" if ln.strip().startswith("#") else ln
                          for ln in text.splitlines()[header_line - 1:])
    reader = csv.reader(io.StringIO(body_text), delimiter=delim)
    try:
        header = next(reader)
    except (StopIteration, csv.Error) as exc:
        err(header_line, f"cannot read the header: {exc}")
        return out

    # ---- map columns
    mapping: dict[str, int] = {}
    units: dict[int, tuple[str, bool]] = {}
    quantity_cols: list[int] = []
    claimed: dict[str, list[str]] = {}
    header_keys = [_key(h) for h in header]
    for fname, name in overrides.items():
        if _key(name) not in header_keys:
            err(header_line, f"column {name!r} given for {fname} is not in the header")
    for i, h in enumerate(header):
        forced = [f for f, name in overrides.items() if _key(name) == _key(h)]
        if forced:
            fname = forced[0]
            _, unit, known = _header_field(h)
        else:
            fname, unit, known = _header_field(h)
            if fname in overrides:
                note(header_line, f"column {h.strip()!r} not used; {fname} read from "
                                  f"{overrides[fname]!r} as asked")
                continue
        if fname is None:
            if h.strip():
                note(header_line, f"column {h.strip()!r} not used")
            continue
        if fname == "quantity":
            quantity_cols.append(i)
            if unit:
                units[i] = (unit, known)
            continue
        claimed.setdefault(fname, []).append(h.strip())
        if fname in mapping and fname not in overrides:
            continue
        mapping[fname] = i
    for fname, names in claimed.items():
        if len(names) > 1 and fname not in overrides:
            err(header_line, f"several columns could be {fname}: {', '.join(names)}; "
                             f"name the one to use")
    if quantity_cols:
        def rank(i):
            u = units.get(i)
            if u is None:
                return len(UNIT_PRIORITY)
            canon = UNIT_WORDS.get(u[0])
            return UNIT_PRIORITY.index(canon) if canon in UNIT_PRIORITY else len(UNIT_PRIORITY) + 1
        forced_q = [i for i in quantity_cols if "quantity" in overrides
                    and _key(header[i]) == _key(overrides["quantity"])]
        q = forced_q[0] if forced_q else min(quantity_cols, key=lambda i: (rank(i), i))
        mapping["quantity"] = q
        for i in quantity_cols:
            if i != q:
                note(header_line, f"quantity column {header[i].strip()!r} not used; "
                                  f"read {header[q].strip()!r}")
    for need in ("grade", "producer", "plant", "port", "quantity"):
        if need not in mapping:
            err(header_line, f"no column for {need}")
    if "distributor" not in mapping and not distributor:
        err(header_line, "no distributor column and no distributor given")
    if "snapshot_date" not in mapping and snapshot_date is None:
        err(header_line, "no snapshot date column and no snapshot date given")
    if out.errors:
        return out
    out.columns = {f: header[i].strip() for f, i in mapping.items()}
    q_unit = units.get(mapping["quantity"])

    # ---- read rows (keep physical line numbers, even with quoted line breaks)
    raw_rows: list[tuple[int, list[str]]] = []
    try:
        while True:
            start = reader.line_num + header_line
            try:
                row = next(reader)
            except StopIteration:
                break
            if not any(c.strip() for c in row):
                continue
            raw_rows.append((start, row))
    except csv.Error as exc:
        err(0, f"cannot read the list: {exc}")
        return out

    # ---- day-month order for the whole list, from dates that read one way only
    order = date_order
    if order is None:
        evidence: dict[str, tuple[int, str]] = {}
        for line, row in raw_rows:
            for f in ("available_on", "snapshot_date"):
                if f in mapping and mapping[f] < len(row):
                    e = date_order_evidence(row[mapping[f]])
                    if e:
                        evidence.setdefault(e, (line, row[mapping[f]].strip()))
        if len(evidence) == 2:
            (l1, v1), (l2, v2) = evidence["DMY"], evidence["MDY"]
            err(0, f"dates are written both day-first (line {l1}: {v1!r}) and "
                   f"month-first (line {l2}: {v2!r}); fix the list or pass date_order")
            return out
        if evidence:
            order, (l, v) = next(iter(evidence.items()))
            note(0, f"dates read as {'day/month/year' if order == 'DMY' else 'month/day/year'}, "
                    f"because line {l} has {v!r}")

    def cell(row, f):
        i = mapping.get(f)
        return row[i].strip() if i is not None and i < len(row) else ""

    seen_ids: dict[str, int] = {}
    seen_content: dict[tuple, int] = {}
    snapshots: dict[date, int] = {}
    candidates: list[tuple[int, dict]] = []
    for line, row in raw_rows:
        if len(row) != len(header):
            if _is_total_row(row):
                out.excluded.append(Excluded(line, "", "total line, not a lot"))
                continue
            out.review.append(ReviewItem(line, "row", delim.join(row),
                                         f"has {len(row)} values, the header has {len(header)}"))
            continue
        out.data_rows += 1
        if (_is_total_row(row) and not cell(row, "grade")) or (
                not cell(row, "grade") and not cell(row, "lot_id") and not cell(row, "producer")
                and cell(row, "quantity")):
            out.excluded.append(Excluded(line, "", "total line, not a lot"))
            continue
        lot_id = cell(row, "lot_id")
        held_before = len(out.review)
        hold = lambda f, raw, reason, s=(): out.review.append(ReviewItem(line, f, raw, reason, tuple(s)))

        dist = cell(row, "distributor") or (distributor or "")
        if not dist:
            hold("distributor", "", "empty, and no distributor given for the list")
        if "lot_id" in mapping and not lot_id:
            hold("lot_id", "", "empty; a lot needs the distributor's own reference")
        for f, v in (("lot_id", lot_id), ("distributor", dist)):
            if "\n" in v or "\r" in v:
                hold(f, v, "value runs over more than one line")

        # status first: a reserved lot is left out whatever else is wrong with it
        status = cell(row, "status")
        skey = _key(status)
        if skey in EXCLUDED_STATUS:
            out.excluded.append(Excluded(line, lot_id, f"status {status!r}: {EXCLUDED_STATUS[skey]}"))
            del out.review[held_before:]
            continue
        if status and skey not in FREE_STATUS:
            hold("status", status, "status word not known; is the lot free to sell or lend?")

        values = {}
        for f in ("producer", "plant", "grade", "port"):
            raw = cell(row, f)
            if not raw:
                hold(f, "", "empty")
                continue
            value, reason, cands, msg = resolve_identity(f, raw, dist, catalogue, aliases)
            if value is None:
                hold(f, raw, reason, cands)
            else:
                values[f] = value
                if msg:
                    values.setdefault("_notes", []).append(msg)

        # quantity and unit: the unit may be in the cell ("960 MT"), in a unit column,
        # in the column name ("Qty (t)") or given for the whole list; all that are
        # present must agree
        qraw = cell(row, "quantity")
        teu = None
        if not qraw:
            hold("quantity", "", "empty")
        else:
            inline = re.fullmatch(r"(.*?[\d.,])\s*([A-Za-z][A-Za-z .]*)", qraw)
            number_text, inline_unit = (inline.group(1), _key(inline.group(2))) if inline else (qraw, "")
            try:
                amount = parse_number(number_text, decimal, decimal_declared)
            except ValueError as exc:
                why = str(exc) if "could be" in str(exc) else f"decimal mark {decimal!r}"
                hold("quantity", qraw, f"not a number we can read with confidence ({why})")
                amount = None
            if amount is not None:
                stated = [(src, w) for src, w in (("in the cell", inline_unit),
                                                  ("in the unit column", _key(cell(row, "unit"))),
                                                  ("in the column name", q_unit[0] if q_unit else ""))
                          if w]
                if not stated and default_unit:
                    stated = [("given for the list", _key(default_unit))]
                kinds = {UNIT_WORDS.get(w, "?" + w) for _, w in stated}
                uword = stated[0][1] if stated else None
                if len(kinds) > 1:
                    hold("unit", "; ".join(f"{w!r} {src}" for src, w in stated),
                         "units disagree")
                elif uword is None:
                    hold("unit", "", "no unit in the cell, the column name or a unit column, "
                                     "and no unit given for the list")
                elif UNIT_WORDS.get(uword) is None:
                    reason = UNKNOWN_UNIT_REASON.get(
                        uword, CONTAINER_REASON if uword in UNIT_WORDS else f"unit {uword!r} not known")
                    hold("unit", uword, reason + "; not converted")
                elif amount < 0:
                    hold("quantity", qraw, "negative")
                else:
                    canon = UNIT_WORDS[uword]
                    if canon == "teu":
                        if amount != int(amount):
                            hold("quantity", qraw, "a part of a TEU; is this really TEU?")
                        else:
                            teu = int(amount)
                    else:
                        tonnes = {"t": amount, "kg": amount / 1000,
                                  "bag": amount * kg_per_bag / 1000,
                                  "lb": amount * KG_PER_LB / 1000}[canon]
                        exact = tonnes / tonnes_per_teu
                        teu = math.floor(exact + 1e-9)
                        values["_conversion"] = (canon, amount, tonnes, exact, teu)

        # available_on
        araw = cell(row, "available_on")
        available = None
        if araw:
            akey = araw.strip().casefold()
            if akey in NOT_AVAILABLE_WORDS:
                out.excluded.append(Excluded(line, lot_id, f"available {araw!r}: marked not available"))
                del out.review[held_before:]
                continue
            if akey in UNKNOWN_DATE_WORDS:
                hold("available_on", araw, "no release date; the lot cannot be counted on")
            elif akey not in FREE_NOW_WORDS:
                try:
                    available = parse_date(araw, order)
                except AmbiguousDate:
                    hold("available_on", araw, "day and month could be either way round; "
                                               "pass date_order")
                except ValueError as exc:
                    hold("available_on", araw, f"not a date we can read with confidence"
                                               + (f" ({exc})" if str(exc) == "two-digit year" else ""))

        # snapshot date
        if "snapshot_date" in mapping:
            sraw = cell(row, "snapshot_date")
            snap = None
            if not sraw and snapshot_date is not None:
                snap = snapshot_date
            elif not sraw:
                hold("snapshot_date", "", "empty")
            else:
                try:
                    snap = parse_date(sraw, order)
                except AmbiguousDate:
                    hold("snapshot_date", sraw, "day and month could be either way round; "
                                                "pass date_order")
                except ValueError:
                    hold("snapshot_date", sraw, "not a date we can read with confidence")
            if snap is not None and snapshot_date is not None and snap != snapshot_date:
                hold("snapshot_date", sraw, f"differs from the snapshot date given "
                                            f"({snapshot_date.isoformat()})")
        else:
            snap = snapshot_date

        if len(out.review) > held_before:
            continue
        if teu == 0:
            conv = values.get("_conversion")
            why = ("holds 0 TEU" if conv is None else
                   f"{_amount_text(conv[0], conv[1], conv[2])}, less than one TEU at "
                   f"{tonnes_per_teu:g} t per TEU")
            out.excluded.append(Excluded(line, lot_id, why))
            continue
        candidates.append((line, {"lot_id": lot_id, "distributor": dist, **values,
                                  "teu": teu, "available_on": available, "snapshot": snap}))

    # ---- duplicates: never count one lot twice
    held_dupe: set[int] = set()
    for line, c in candidates:
        if c["lot_id"]:
            k = (c["distributor"], c["lot_id"])
            if k in seen_ids:
                for l in (seen_ids[k], line):
                    if l not in held_dupe:
                        out.review.append(ReviewItem(l, "lot_id", c["lot_id"],
                                                     "the same lot reference appears on lines "
                                                     f"{seen_ids[k]} and {line}; listed twice?"))
                        held_dupe.add(l)
            else:
                seen_ids[k] = line
        content = (c["distributor"], c["producer"], c["plant"], c["grade"], c["port"],
                   c["teu"], c["available_on"])
        if not c["lot_id"]:
            if content in seen_content:
                for l in (seen_content[content], line):
                    if l not in held_dupe:
                        out.review.append(ReviewItem(l, "row", "", "same stock as line "
                                                     f"{seen_content[content]} and no lot "
                                                     "reference; listed twice?"))
                        held_dupe.add(l)
            else:
                seen_content[content] = line

    for line, c in candidates:
        if line in held_dupe:
            continue
        snapshots.setdefault(c["snapshot"], line)
    if len(snapshots) > 1:
        dates = ", ".join(f"{d.isoformat()} (line {n})" for d, n in sorted(snapshots.items()))
        err(0, f"one list is one snapshot, but it has several snapshot dates: {dates}")
        return out

    for line, c in candidates:
        if line in held_dupe:
            continue
        for msg in c.get("_notes", []):
            note(line, msg)
        conv = c.get("_conversion")
        if conv is not None:
            unit, amount, tonnes, exact, teu = conv
            left = exact - teu
            out.teu_rounded_away += left
            note(line, f"{_amount_text(unit, amount, tonnes)} = {exact:.2f} TEU at {tonnes_per_teu:g} t "
                       f"per TEU (assumption); counted as {teu} whole TEU")
        lot_id = c["lot_id"] or f"ROW-{line}"
        if not c["lot_id"]:
            note(line, f"no lot reference; called {lot_id}")
        out.rows.append({"snapshot_date": c["snapshot"].isoformat(), "lot_id": lot_id,
                         "distributor": c["distributor"], "producer": c["producer"],
                         "plant": c["plant"], "grade": c["grade"], "port": c["port"],
                         "teu": c["teu"],
                         "available_on": c["available_on"].isoformat() if c["available_on"] else ""})
        out.row_lines.append(line)
    if any(c.get("_conversion") and c["_conversion"][0] == "bag" for l, c in candidates
           if l not in held_dupe):
        note(0, f"bags counted at {kg_per_bag:g} kg each (assumption)")
    out.review.sort(key=lambda r: (r.line, r.field))
    return out


# ---------------------------------------------------------------- report and CLI

def render(nf: NormalisedFeed, source: str) -> str:
    out = [f"Stock list {source}: " + ("READ" if nf.ok else f"NOT READ, {len(nf.errors)} error(s)"),
           "ILLUSTRATIVE: invented list, catalogue and aliases; not any company's stock."]
    out += [f"   error:   {e}" for e in nf.errors]
    if not nf.ok:
        return "\n".join(out)
    out.append("   columns: " + ", ".join(f"{f} <- {h!r}" for f, h in nf.columns.items()))
    out.append(f"   {nf.data_rows} row(s) read: {len(nf.rows)} lot(s) ready ({nf.teu} TEU), "
               f"{len(nf.held_lines)} held for a person, {len(nf.excluded)} left out")
    if nf.teu_rounded_away:
        out.append(f"   rounded down to whole TEU: {nf.teu_rounded_away:.2f} TEU not counted")
    for r, line in zip(nf.rows, nf.row_lines):
        free = "now" if not r["available_on"] else r["available_on"]
        out.append(f"   ready   line {line:<3} {r['lot_id']:<10} {r['producer']} {r['grade']} "
                   f"({r['plant']}), {r['port']}, {r['teu']} TEU, free {free}")
    out += [f"   HOLD    {r}" for r in nf.review]
    out += [f"   out     {e}" for e in nf.excluded]
    out += [f"   note    {n}" for n in nf.notes]
    return "\n".join(out)


def _read_text(path: Path) -> tuple[str, str | None]:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig"), None
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="strict"), "file is not UTF-8; read as Windows-1252"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m steadpoc.normalise",
                                description="Read a distributor's own stock list into a strict "
                                            "stock feed. ILLUSTRATIVE data only.")
    p.add_argument("stock_list", type=Path)
    p.add_argument("--catalogue", type=Path, required=True,
                   help="approved materials CSV: producer, plant, grade")
    p.add_argument("--aliases", type=Path, help="approved aliases CSV")
    p.add_argument("--port", action="append", default=[], help="a destination port we know (repeat)")
    p.add_argument("--distributor", help="who sent the list, if it has no distributor column")
    p.add_argument("--snapshot-date", type=date.fromisoformat)
    p.add_argument("--date-order", choices=("DMY", "MDY"))
    p.add_argument("--decimal", choices=(".", ","))
    p.add_argument("--unit", help="unit when the list names none (TEU, t, kg, bag, lb)")
    p.add_argument("--tonnes-per-teu", type=float, default=TONNES_PER_TEU)
    p.add_argument("--kg-per-bag", type=float, default=KG_PER_BAG)
    p.add_argument("--match-date", type=date.fromisoformat,
                   help="also run the strict feed check as of this day")
    p.add_argument("--out", type=Path, help="write the strict feed here")
    args = p.parse_args(argv)
    try:
        text, enc_note = _read_text(args.stock_list)
        catalogue = load_catalogue(args.catalogue.read_text(encoding="utf-8-sig"), args.port)
        aliases = load_aliases(args.aliases.read_text(encoding="utf-8-sig")) if args.aliases else []
        nf = normalise(text, catalogue, aliases, distributor=args.distributor,
                       snapshot_date=args.snapshot_date, date_order=args.date_order,
                       decimal=args.decimal, default_unit=args.unit,
                       tonnes_per_teu=args.tonnes_per_teu, kg_per_bag=args.kg_per_bag)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if enc_note:
        nf.notes.insert(0, Note(0, enc_note))
    print(render(nf, str(args.stock_list)))
    if not nf.ok:
        return 1
    report = nf.feed_report(args.match_date)
    print(f"   strict feed check: {'OK' if report.ok else 'REJECTED'}, {len(report.lots)} lot(s)"
          + "".join(f"\n      {p}" for p in report.errors + report.warnings))
    if args.out:
        args.out.write_text(nf.to_stockfeed_csv(), encoding="utf-8")
        print(f"   written to {args.out}")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
