#!/usr/bin/env python3
"""Check rewritten assignment text against the academic-humanizer rules.

Usage:
    python check_text.py <file> [<file> ...] [--allow "Coca-Cola"] [--check-references]
    python check_text.py --self-test

Reads .docx .pptx .xlsx .odt .odp .ods .pdf .html .htm .tex .md .txt, or "-" for stdin.
Fails (exit 1) on:
  - dashes U+2010 to U+2015 and "-" (URLs, DOIs, emails, --allow terms and the
    references section are skipped, so citations stay exactly as given)
  - banned words and phrases
  - contractions
  - invisible characters U+200B to U+200F, U+00AD, U+2060, U+FEFF
  - Greek or Cyrillic letters inside a word that also has Latin letters
Reports, without failing, the number of [__] placeholders. For .docx it also
fails if a [__] placeholder is not highlighted yellow.
Standard library only, plus pypdf for .pdf files.
"""
import argparse
import html
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

DASHES = "‐‑‒–—―-"
INVISIBLE = "​‌‍‎‏­⁠﻿"
BANNED = [
    r"furthermore", r"moreover", r"additionally", r"in conclusion",
    r"delv(?:e|es|ed|ing)", r"crucial(?:ly)?", r"pivotal",
    r"leverag(?:e|es|ed|ing)", r"showcas(?:e|es|ed|ing)",
    r"it is worth noting", r"it's worth noting",
    r"(?:plays|play|played|playing) a key role",
]
CONTRACTION = re.compile(
    r"\b[A-Za-z]+(?:n['’]t|['’](?:re|ve|ll|m|d))\b"
    r"|\b(?:it|that|there|here|what|who|where|he|she|let|how|when|why)['’]s\b",
    re.I,
)
SKIP_SPANS = re.compile(
    r"https?://\S+|www\.\S+|\b10\.\d{4,9}/\S+|\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
)
REFERENCES_HEADING = re.compile(
    r"^\s*(?:\d+(?:\.\d+)*\.?\s*)?(references|reference list|bibliography|works cited|sources)"
    r"(?:\s*\(?\s*(?:continued|cont\.?)\s*\)?)?\s*:?\s*$",  # "References (continued)" on a second slide
    re.I | re.M,
)
# A section that ends the skipped references part when it follows it.
# Only standalone headings count: "Appendix A", "Appendix 2: Survey", "Glossary". A citation that starts
# with such a word ("Glossary of Local Plant Names. Regional Press.") has a full stop and does not match.
AFTER_REFERENCES = re.compile(
    r"^\s*(?:(?:appendix|annex|annexure)(?:\s+(?:[A-Z]|\d+|[IVX]+))?(?:\s*:\s*[^.]{0,60}|\s+[A-Z][^.]{0,60})?"
    r"|appendices|glossary)\s*$",
    re.I,
)
SECTION_BREAK = "\f"  # put between slides, so a references slide does not hide the slides after it
GREEK_CYRILLIC = re.compile(r"[Ͱ-ϿЀ-ӿ]")
LATIN = re.compile(r"[A-Za-z]")
PLACEHOLDER = "[__]"


# ---------- text extraction ----------

def _xml_text(xml, tag):
    """Text of every <tag>...</tag>, one paragraph per line of `para` breaks."""
    return [html.unescape(m) for m in re.findall(rf"<{tag}(?:\s[^>]*)?>([^<]*)</{tag}>", xml)]


def _paragraphs(xml, para_tag, text_tag):
    out = []
    for block in re.findall(rf"<{para_tag}[ >].*?</{para_tag}>", xml, re.S):
        out.append("".join(_xml_text(block, text_tag)))
    return out


def extract(path):
    suffix = path.suffix.lower()
    if str(path) == "-":
        return sys.stdin.read()
    if suffix in (".docx", ".docm", ".dotx"):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if re.match(
                r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$", n)]
            names.sort(key=lambda n: n != "word/document.xml")
            return "\n".join(p for n in names for p in _paragraphs(z.read(n).decode("utf8"), "w:p", "w:t"))
    if suffix in (".pptx", ".potx"):
        with zipfile.ZipFile(path) as z:
            def num(n):
                return int(re.search(r"(\d+)\.xml$", n).group(1))
            names = z.namelist()
            slides = sorted((n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)), key=num)
            blocks = []
            for n in slides:  # each slide followed by its own notes, then a section break
                parts = [n]
                rels = f"ppt/slides/_rels/{n.rsplit('/', 1)[1]}.rels"
                if rels in names:
                    for rel in ET.fromstring(z.read(rels)):  # XML parsing: either quote style works
                        if rel.get("Type", "").endswith("/notesSlide") and rel.get("TargetMode") != "External":
                            target = posixpath.normpath(posixpath.join("ppt/slides", rel.get("Target", "")))
                            if target in names:
                                parts.append(target)
                blocks.append("\n".join(p for part in parts for p in _paragraphs(z.read(part).decode("utf8"), "a:p", "a:t")))
            return f"\n{SECTION_BREAK}\n".join(blocks)
    if suffix in (".xlsx", ".xlsm"):
        with zipfile.ZipFile(path) as z:
            parts = []
            if "xl/sharedStrings.xml" in z.namelist():
                parts += _paragraphs(z.read("xl/sharedStrings.xml").decode("utf8"), "si", "t")
            for n in z.namelist():
                if re.match(r"xl/worksheets/sheet\d+\.xml$", n):
                    parts += _paragraphs(z.read(n).decode("utf8"), "is", "t")  # inline strings
                if re.match(r"xl/comments\d*\.xml$", n):
                    parts += _paragraphs(z.read(n).decode("utf8"), "comment", "t")
            return "\n".join(parts)
    if suffix in (".odt", ".odp", ".ods"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("content.xml").decode("utf8")
        xml = re.sub(r"<text:(?:s|tab|line-break)\b[^>]*/>", " ", xml)
        blocks = re.findall(r"<text:(?:p|h)\b[^>]*>(.*?)</text:(?:p|h)>", xml, re.S)
        return "\n".join(html.unescape(re.sub(r"<[^>]+>", "", b)) for b in blocks)
    if suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    text = path.read_text(encoding="utf8", errors="replace")
    if suffix in (".html", ".htm"):
        text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
        text = re.sub(r"(?s)<!--.*?-->", " ", text)
        text = html.unescape(re.sub(r"<[^>]+>", "\n", text))
    return text


def docx_unhighlighted_placeholders(path):
    """Count [__] placeholders in runs that are not highlighted yellow."""
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf8")
    bad = 0
    for run in re.findall(r"<w:r[ >].*?</w:r>", xml, re.S):
        if PLACEHOLDER in "".join(_xml_text(run, "w:t")):
            if not re.search(r'<w:highlight w:val="yellow"\s*/>', run):
                bad += 1
    return bad


# ---------- checks ----------

def check(text, allow=(), check_references=False):
    """Return (problems, placeholder_count). Each problem is (line_no, kind, snippet)."""
    if not check_references:
        # Blank out only the references section: it ends at an appendix-like heading or a slide break.
        lines, skipping = text.split("\n"), False
        for i, line in enumerate(lines):
            if REFERENCES_HEADING.match(line):
                skipping = True
            elif skipping and (line == SECTION_BREAK or AFTER_REFERENCES.match(line)):
                skipping = False
            if skipping:
                lines[i] = ""
        text = "\n".join(lines)
    problems = []
    banned = re.compile(r"\b(?:" + "|".join(BANNED) + r")\b", re.I)
    for no, line in enumerate(text.splitlines(), 1):
        scrubbed = SKIP_SPANS.sub(" ", line)
        for term in allow:
            scrubbed = scrubbed.replace(term, " ")
        for ch in DASHES:
            for m in re.finditer(re.escape(ch), scrubbed):
                problems.append((no, f"dash U+{ord(ch):04X}", scrubbed[max(0, m.start() - 25):m.end() + 25]))
        for ch in INVISIBLE:
            if ch in line:
                problems.append((no, f"invisible U+{ord(ch):04X}", line.replace(ch, "<?>")[:80]))
        for m in banned.finditer(line):
            problems.append((no, "banned", m.group(0)))
        for m in CONTRACTION.finditer(line):
            problems.append((no, "contraction", m.group(0)))
        for word in re.findall(r"\w+", line):
            if GREEK_CYRILLIC.search(word) and LATIN.search(word):
                problems.append((no, "mixed script", word))
    return problems, text.count(PLACEHOLDER)


def run(paths, allow, check_references):
    failed = False
    for p in paths:
        path = Path(p)
        text = extract(path)
        problems, placeholders = check(text, allow, check_references)
        if path.suffix.lower() == ".docx":
            bad = docx_unhighlighted_placeholders(path)
            if bad:
                problems.append((0, "placeholder not yellow", f"{bad} run(s)"))
        print(f"== {p}")
        for no, kind, snippet in problems:
            print(f"  line {no}: {kind}: {snippet.strip()!r}")
        print(f"  placeholders [__]: {placeholders}")
        print("  RESULT: " + ("FAIL" if problems else "PASS"))
        failed = failed or bool(problems)
    return 1 if failed else 0


def self_test():
    bad = ("We—the team—launched a ready-to-eat snack. Furthermore, it's crucial. "
           "It plays a key role. We don't know.​ Pаris")  # Cyrillic a in Paris
    problems, _ = check(bad)
    kinds = {k for _, k, _ in problems}
    assert "dash U+2014" in kinds and "dash U+002D" in kinds, kinds
    assert {"banned", "contraction", "invisible U+200B", "mixed script"} <= kinds, kinds
    good = ("We launched a snack that is ready to eat for 2019 to 2023. The company's sales rose. "
            "See https://example.org/a-b and doi 10.1016/j.patter.2023.100779 or mail a-b@uni.edu. "
            "Price: Tk [__].\nReferences\nLiang, W. (2023). GPT-detectors, 4-58.")
    problems, placeholders = check(good)
    assert problems == [], problems
    assert placeholders == 1
    problems, _ = check("Coca-Cola sells drinks.", allow=["Coca-Cola"])
    assert problems == [], problems
    problems, _ = check(good, check_references=True)
    assert any(k.startswith("dash") for _, k, _ in problems)
    # Only the references section is skipped: an appendix or a later slide after it is still checked.
    problems, _ = check("Intro.\nReferences\nSmith, J. 4-58.\nAppendix A\nFurthermore, more data.")
    assert [k for _, k, _ in problems] == ["banned"], problems
    problems, _ = check(f"Sources\nSmith, J. 4-58.\n{SECTION_BREAK}\nSlide notes: it is crucial.")
    assert [k for _, k, _ in problems] == ["banned"], problems
    problems, _ = check(f"References\nA, B. 1-2.\n{SECTION_BREAK}\nReferences (continued)\nC, D. pp. 10-19.\n"
                        f"{SECTION_BREAK}\nThank you, it is crucial.")
    assert [k for _, k, _ in problems] == ["banned"], problems
    problems, _ = check("References\nGlossary of Local Plant Names. Regional Press, pp. 10-19.\n"
                        "Appendix A: Survey questions\nMoreover, more.")
    assert [k for _, k, _ in problems] == ["banned"], problems
    # Notes are found through the slide's relationships, with either XML quote style.
    import tempfile
    for q in ('"', "'"):
        deck = Path(tempfile.mkdtemp()) / "d.pptx"
        with zipfile.ZipFile(deck, "w") as z:
            z.writestr("ppt/slides/slide1.xml", "<p:sld><a:p><a:t>Title</a:t></a:p></p:sld>")
            z.writestr("ppt/slides/_rels/slide1.xml.rels",
                       f"<Relationships xmlns={q}http://schemas.openxmlformats.org/package/2006/relationships{q}>"
                       f"<Relationship Id={q}rId2{q} Type={q}http://schemas.openxmlformats.org/officeDocument/2006/"
                       f"relationships/notesSlide{q} Target={q}../notesSlides/notesSlide7.xml{q}/></Relationships>")
            z.writestr("ppt/notesSlides/notesSlide7.xml", "<p:notes><a:p><a:t>Furthermore, notes.</a:t></a:p></p:notes>")
        assert "Furthermore" in extract(deck), q
        deck.unlink()
    print("self-test passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--allow", action="append", default=[], help="proper name that keeps its hyphen")
    ap.add_argument("--check-references", action="store_true", help="also check the references section")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
    if args.self_test:
        return self_test()
    if not args.files:
        ap.error("give at least one file, or --self-test")
    return run(args.files, args.allow, args.check_references)


if __name__ == "__main__":
    sys.exit(main())
