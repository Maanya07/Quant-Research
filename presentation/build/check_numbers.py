#!/usr/bin/env python3
"""Check that every number in the deck traces to the number registry.

For each slide, every numeric token in the slide text (text boxes and tables) must appear in
the displays of the registry values and tables recorded for that slide (build/slide_keys.json),
or in the short list of definitions and labels below, each with its source. Numbers in the
speaker notes may match any registry value. Prints every token that does not trace and exits
non-zero if there are any.

Needs python-pptx:  <venv>/bin/python presentation/build/check_numbers.py
"""
import json
import re
import sys
from pathlib import Path

from pptx import Presentation

HERE = Path(__file__).resolve().parent
PRES = HERE.parent
NUM = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
KEYS = json.loads((HERE / "slide_keys.json").read_text(encoding="utf-8"))
V, T = NUM["values"], NUM["tables"]

DATE = re.compile(r"(?<![0-9])\d{4}-\d{2}(?:-\d{2})?(?![0-9])")
TOKEN = re.compile(r"(?<![A-Za-z0-9.])[−+\-]?\$?\d[\d,]*(?:\.\d+)?%?(?![A-Za-z0-9])")

from definitions import DEFINITIONS  # noqa: E402  (definitions and labels, with sources)

# Slide-number references ("slide 6", "slides 25 to 27", "slides 10 to 21") are navigation, not data:
# they are removed before tokenizing, so no other integer passes as a slide number.
SLIDE_REF = re.compile(r"\b(?:backup )?slides? \d+(?: (?:to|and) \d+)?", re.I)
# Document section references ("sections 7 to 10", "section 11C") are citations, not data.
SECTION_REF = re.compile(r"\bsections? \d+[A-Z]?(?:(?:, | and | to )\d+[A-Z]?)*", re.I)
SLIDE_REFS = set()


def tokens(text):
    text = text.replace("SHA-256", "SHA")  # checksum algorithm name (data/raw/nav/SOURCES.md), not a number
    text = SLIDE_REF.sub(" ", text)
    text = SECTION_REF.sub(" ", text)
    out = DATE.findall(text)
    text = DATE.sub(" ", text)
    text = re.sub(r"(?<=[A-Za-z0-9])-(?=[A-Za-z0-9$])", " ", text)  # word-internal hyphens (pre-2021, SHA-256)
    for t in TOKEN.findall(text):
        out.append(t.replace("−", "-"))
    return out


def norm(t):
    return t.lstrip("+").replace(",", "")


def allowed_for(slide):
    allowed = set()
    for k in slide["keys"]:
        allowed.update(norm(x) for x in tokens(str(V[k]["display"])))
    for name in slide["tables"]:
        for row in T[name]["rows"]:
            for cell in row:
                allowed.update(norm(x) for x in tokens(str(cell)))
        for h in T[name].get("head", []):
            allowed.update(norm(x) for x in tokens(str(h)))
    return allowed


GLOBAL = set()
for k, v in V.items():
    GLOBAL.update(norm(x) for x in tokens(str(v["display"])))
DEF = {norm(k) for k in DEFINITIONS}


def slide_text(slide):
    parts = []
    for shp in slide.shapes:
        if 'type="slidenum"' in shp._element.xml:  # the slide's own page number
            continue
        if shp.has_text_frame:
            parts.append(shp.text_frame.text)
        if shp.has_table:
            for r in shp.table.rows:
                for c in r.cells:
                    parts.append(c.text)
    return "\n".join(parts)


def main():
    prs = Presentation(PRES / "How_Bond_ETF_Discounts_Close.pptx")
    bad = 0
    for i, (s, meta) in enumerate(zip(prs.slides, KEYS), start=1):
        txt = slide_text(s)
        ok = allowed_for(meta) | DEF | SLIDE_REFS
        miss = sorted({t for t in tokens(txt) if norm(t) not in ok})
        notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        # drop the presenter/timing header and the file-reference line
        notes = "\n".join(l for l in notes.splitlines()[1:] if not l.startswith("Sources:"))
        ok_notes = ok | {x.lstrip("-") for x in ok}  # notes say "minus 0.51" in words
        nmiss = sorted({t for t in tokens(notes) if norm(t) not in ok_notes})
        if miss or nmiss:
            print(f"slide {i}: {meta['title'][:60]}")
            if miss:
                print("   slide text, not traced:", miss)
            if nmiss:
                print("   notes, not traced:", nmiss)
        bad += len(miss) + len(nmiss)
    print(f"{len(KEYS)} slides checked; {bad} untraced tokens")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
