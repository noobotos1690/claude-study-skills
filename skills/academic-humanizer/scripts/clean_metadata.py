#!/usr/bin/env python3
"""Set honest, clean file metadata on a finished assignment.

Usage:
    python clean_metadata.py <file> [<file> ...] --author "Name" [--title "Title"] [--generated]
    python clean_metadata.py <file> --show
    python clean_metadata.py --self-test

What it does, by type:
  .docx .pptx .xlsx   docProps/core.xml: creator, lastModifiedBy, title, created, modified;
                      removes script tool names from any other core field.
                      docProps/app.xml: removes script tool names; with --generated (or when a
                      tool name is found) also removes template leftovers such as Application,
                      AppVersion, Template, TotalTime and word counts.
                      docProps/custom.xml: keeps custom properties (fields may use them) and
                      removes only ones that name a script tool.
                      Comment and tracked-change authors keep their real names; only placeholder
                      or tool-name authors (python-docx, "Author", "Unknown") get the new author.
  .odt .odp .ods      meta.xml: dc:creator, meta:initial-creator, dc:title, dates;
                      removes script tool names from meta:generator.
  .pdf                Info dictionary and XMP: Author, Title, dates; removes script tool
                      names from Creator and Producer and keeps Info and XMP consistent (pikepdf).
  .html .htm          removes meta generator, sets meta author and <title>.
  .tex                sets \\title, \\author, and hyperref pdfauthor and pdftitle when hyperref is used.
  .md .txt            sets author and title in front matter, only if the file has front matter.
  .jpg .jpeg .png     strips GPS location and camera serial numbers (also images inside documents)
                      by editing the metadata segments only; the image data is not re-encoded.
It never sets Application or Producer to an app that did not make the file, never invents
editing time or revision counts, never backdates, and never touches images that carry C2PA
Content Credentials (it reports them). Source code files are refused.
Dates are set to the current local time. Final values are printed for every file.
Needs: pikepdf (for .pdf), Pillow (for images). Everything else is the standard library.
"""
import argparse
import html
import io
import json
import os
import re
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

# Names of libraries and converters that only a script would leave in a file's properties.
TOOLS = re.compile(
    r"python|docx4j|docx\.?js|\bdocx\b|pptxgenjs|officegen|openpyxl|xlsxwriter|odfpy|aspose|"
    r"reportlab|pdf-?lib|pdfkit|skia|wkhtmlto(?:pdf|image)|weasyprint|xhtml2pdf|fpdf|pypdf|"
    r"pikepdf|pdfminer|pymupdf|\bfitz\b|mupdf|headlesschrome|puppeteer|playwright|chromium|"
    r"jspdf|itext|tcpdf|mpdf|dompdf|princexml|\bqpdf\b|ghostscript|generated (?:by|using)",
    re.I,
)
CODE_SUFFIXES = {".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".h", ".cpp", ".hpp", ".cs",
                 ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".m", ".r", ".sql", ".sh", ".ps1",
                 ".json", ".yaml", ".yml", ".toml", ".ipynb", ".css", ".scss"}
NS = {
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcterms": "http://purl.org/dc/terms/",
    "dcmitype": "http://purl.org/dc/dcmitype/",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
    "ep": "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties",
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "meta": "urn:oasis:names:tc:opendocument:xmlns:meta:1.0",
}
APP_LEFTOVERS = {"Application", "AppVersion", "Template", "TotalTime", "Pages", "Words", "Characters",
                 "CharactersWithSpaces", "Lines", "Paragraphs", "Slides", "Notes", "HiddenSlides",
                 "MMClips", "PresentationFormat", "Company", "Manager", "DocSecurity"}
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".tif", ".tiff")
NOW = datetime.now().astimezone().replace(microsecond=0)
notes = []  # things the user must hear about (C2PA images, skipped parts)


def q(prefix, local):
    return f"{{{NS[prefix]}}}{local}"


def parse(xml_bytes):
    """Parse XML and register its own prefixes so they survive serialisation."""
    text = xml_bytes.decode("utf8")
    for prefix, uri in re.findall(r'xmlns:([\w.-]+)="([^"]+)"', text):
        ET.register_namespace(prefix, uri)
    for uri in re.findall(r'xmlns="([^"]+)"', text):
        ET.register_namespace("", uri)
    return ET.fromstring(xml_bytes)


def dump(root):
    return ET.tostring(root, encoding="UTF-8", xml_declaration=True)


def initials(name):
    return "".join(w[0] for w in name.split() if w).upper()[:3]


# ---------- images ----------

def _strip_exif(payload, removed):
    """Delete GPS and serial tags from raw Exif bytes. Returns new bytes, or None when nothing was found."""
    from PIL import Image
    exif = Image.Exif()
    exif.load(payload)
    found = []
    if 0x8825 in exif:
        del exif[0x8825]
        found.append("GPS")
    exif_ifd = exif.get_ifd(0x8769)
    for tag, name in ((0xA431, "body serial"), (0xA435, "lens serial"), (0x927C, "maker notes")):
        if tag in exif_ifd:
            del exif_ifd[tag]
            found.append(name)
    if 0xC62F in exif:
        del exif[0xC62F]
        found.append("camera serial")
    if not found:
        return None
    removed += found
    return exif.tobytes()  # starts with b"Exif\0\0"


XMP_LEAK = re.compile(rb"GPS|SerialNumber")


def clean_image_bytes(data, label):
    """Strip GPS and camera serials at the container level: the encoded image data is copied byte for byte.
    Returns new bytes, or None when unchanged."""
    if b"c2pa" in data or b"jumb" in data:
        notes.append(f"{label}: has C2PA Content Credentials or other provenance data; left untouched")
        return None
    removed = []
    if data[:2] == b"\xff\xd8":  # JPEG: walk the segments up to the scan data
        out, i = bytearray(data[:2]), 2
        while i + 4 <= len(data) and data[i] == 0xFF:
            marker = data[i + 1]
            if marker == 0xDA:  # start of scan: the rest is image data
                break
            length = int.from_bytes(data[i + 2:i + 4], "big")
            seg, payload = data[i:i + 2 + length], data[i + 4:i + 2 + length]
            i += 2 + length
            if marker == 0xE1 and payload.startswith(b"Exif\0\0"):
                new = _strip_exif(payload, removed)
                if new is not None:
                    seg = b"\xff\xe1" + (len(new) + 2).to_bytes(2, "big") + new
            elif marker == 0xE1 and payload.startswith(b"http://ns.adobe.com/xap/") and XMP_LEAK.search(payload):
                removed.append("XMP with location or serial")
                continue
            out += seg
        out += data[i:]
    elif data[:8] == b"\x89PNG\r\n\x1a\n":  # PNG: rewrite chunks, frames untouched
        import zlib
        out, i = bytearray(data[:8]), 8
        while i + 8 <= len(data):
            length = int.from_bytes(data[i:i + 4], "big")
            ctype, body = data[i + 4:i + 8], data[i + 8:i + 8 + length]
            chunk = data[i:i + 12 + length]
            i += 12 + length
            if ctype == b"eXIf":
                new = _strip_exif(body, removed)
                if new is not None:
                    new = new[6:]  # PNG stores the TIFF data without the Exif header
                    chunk = len(new).to_bytes(4, "big") + ctype + new + zlib.crc32(ctype + new).to_bytes(4, "big")
            elif ctype in (b"iTXt", b"zTXt", b"tEXt") and body.startswith(b"XML:com.adobe.xmp") \
                    and XMP_LEAK.search(png_text(ctype, body)):
                removed.append("XMP with location or serial")
                continue
            out += chunk
    else:
        if "present" in image_info(data):
            notes.append(f"{label}: has GPS or a camera serial, but this script only edits JPEG and PNG; "
                         "remove it in an image editor")
        return None
    if not removed:
        return None
    notes.append(f"{label}: removed {', '.join(removed)}")
    return bytes(out)


def png_text(ctype, body):
    """Decoded text of a PNG tEXt, zTXt or iTXt chunk (compressed or not)."""
    import zlib
    try:
        _, rest = body.split(b"\0", 1)
        if ctype == b"zTXt":
            return zlib.decompress(rest[1:])
        if ctype == b"iTXt":
            compressed, rest = rest[0], rest[2:]
            _, rest = rest.split(b"\0", 1)  # language tag
            _, rest = rest.split(b"\0", 1)  # translated keyword
            return zlib.decompress(rest) if compressed else rest
        return rest
    except (ValueError, IndexError, zlib.error):
        return body


def image_info(data):
    from PIL import Image
    if b"c2pa" in data or b"jumb" in data:
        return "C2PA provenance present (kept)"
    img = Image.open(io.BytesIO(data))
    exif = img.getexif()
    xmp = img.info.get("xmp") or img.info.get("XML:com.adobe.xmp") or b""  # Pillow decompresses PNG iTXt
    xmp = xmp.encode("utf8", "replace") if isinstance(xmp, str) else xmp
    gps = 0x8825 in exif or b"GPS" in xmp
    serial = any(t in exif.get_ifd(0x8769) for t in (0xA431, 0xA435)) or 0xC62F in exif or b"SerialNumber" in xmp
    return f"GPS: {'present' if gps else 'none'}, camera serial: {'present' if serial else 'none'}"


# ---------- zip based formats ----------

def rewrite_zip(path, transform):
    """Rewrite every entry through transform(name, data) -> data, keeping order and compression."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=path.suffix)
    os.close(fd)
    try:
        with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w") as zout:
            for info in zin.infolist():
                data = transform(info.filename, zin.read(info.filename))
                zout.writestr(info, data, compress_type=info.compress_type)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def ooxml_is_generated(z):
    for name in ("docProps/core.xml", "docProps/app.xml"):
        if name in z.namelist() and TOOLS.search(z.read(name).decode("utf8", "replace")):
            return True
    return False


def clean_core(data, author, title):
    root = parse(data)
    stamp = NOW.isoformat()
    wanted = {q("dc", "creator"): author, q("cp", "lastModifiedBy"): author,
              q("dcterms", "created"): stamp, q("dcterms", "modified"): stamp}
    if title:
        wanted[q("dc", "title")] = title
    for child in list(root):
        if child.tag not in wanted and child.text and TOOLS.search(child.text):
            root.remove(child)
    for tag, value in wanted.items():
        el = root.find(tag)
        if el is None:
            el = ET.SubElement(root, tag)
        el.text = value
        if tag.startswith(f"{{{NS['dcterms']}}}"):
            el.set(q("xsi", "type"), "dcterms:W3CDTF")
    return dump(root)


def clean_app(data, generated):
    root = parse(data)
    ns = root.tag[1:].split("}")[0] if root.tag.startswith("{") else ""
    tool_found = any(c.text and TOOLS.search(c.text) for c in root)
    for child in list(root):
        local = child.tag.split("}")[-1]
        stale = (generated or tool_found) and local in APP_LEFTOVERS
        if stale or (child.text and TOOLS.search(child.text)):
            root.remove(child)
    if ns:
        ET.register_namespace("", ns)
    return dump(root)


def clean_custom(data):
    """Keep custom properties (fields may read them); drop only ones that name a script tool."""
    root = parse(data)
    for child in list(root):
        if TOOLS.search(" ".join([child.get("name", "")] + list(child.itertext()))):
            root.remove(child)
    return dump(root)


PLACEHOLDER_AUTHORS = {"", "author", "unknown", "anonymous", "user"}


def is_placeholder_author(value):
    value = html.unescape(value)
    return value.strip().lower() in PLACEHOLDER_AUTHORS or bool(TOOLS.search(value))


def set_comment_authors(name, data, author):
    """Relabel only comment and revision authors that are placeholders or tool names.
    Real names (a lecturer, a group member) are kept: putting the student's name on them would be false."""
    text = data.decode("utf8")
    ini = initials(author)
    esc = html.escape(author, quote=True)

    def relabel(attr):
        def fix(m):
            tag = m.group(0)
            if not is_placeholder_author(re.search(rf'\b{attr}="([^"]*)"', tag).group(1)):
                return tag
            tag = re.sub(rf'\b{attr}="[^"]*"', f'{attr}="{esc}"', tag)
            tag = re.sub(r'\b((?:\w+:)?)initials="[^"]*"', rf'\1initials="{ini}"', tag)
            tag = re.sub(r'\b((?:\w+:)?)userId="[^"]*"', rf'\1userId="{esc}"', tag)
            return re.sub(r'\b((?:\w+:)?)providerId="[^"]*"', r'\1providerId="None"', tag)
        return lambda t: re.sub(rf'<[^<>]*\b{attr}="[^"]*"[^<>]*>', fix, t)

    if re.match(r"word/.+\.xml$", name):
        text = relabel("w15:author")(relabel("w:author")(text))
    elif name in ("ppt/commentAuthors.xml", "ppt/authors.xml"):
        text = relabel("name")(text)
    elif re.match(r"xl/comments\d*\.xml$", name):
        text = re.sub(r"<author>([^<]*)</author>",
                      lambda m: f"<author>{html.escape(author)}</author>" if is_placeholder_author(m.group(1)) else m.group(0), text)
    elif re.match(r"xl/persons/person\d*\.xml$", name):
        text = relabel("displayName")(text)
    return text.encode("utf8")


def clean_ooxml(path, author, title, generated):
    with zipfile.ZipFile(path) as z:
        generated = generated or ooxml_is_generated(z)
        has_core = "docProps/core.xml" in z.namelist()
    if not has_core:
        notes.append(f"{path.name}: has no docProps/core.xml; save it once from its own app to create one")

    def transform(name, data):
        if name == "docProps/core.xml":
            return clean_core(data, author, title)
        if name == "docProps/app.xml":
            return clean_app(data, generated)
        if name == "docProps/custom.xml":
            return clean_custom(data)
        if re.match(r"(word|ppt|xl)/(media|embeddings)/", name) and name.lower().endswith(IMAGE_SUFFIXES):
            return clean_image_bytes(data, f"{path.name}:{name}") or data
        if name.endswith(".xml") and re.match(r"(word/|ppt/(commentAuthors|authors)\.xml|xl/(comments|persons/))", name):
            return set_comment_authors(name, data, author)
        return data

    # shortcut: a stale docProps/thumbnail.jpeg from a script template is kept; it only affects previews.
    rewrite_zip(path, transform)


def show_ooxml(path):
    out = {}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for part in ("docProps/core.xml", "docProps/app.xml"):
            if part in names:
                for child in ET.fromstring(z.read(part)):
                    local = child.tag.split("}")[-1]
                    if child.text and child.text.strip() and local not in ("HeadingPairs", "TitlesOfParts"):
                        out[f"{part.split('/')[1][:-4]}.{local}"] = child.text.strip()
        if "docProps/custom.xml" in names:
            out["custom properties"] = str(len(ET.fromstring(z.read("docProps/custom.xml"))))
        authors = set()
        for n in names:
            if n.endswith(".xml") and re.match(r"(word/|ppt/(commentAuthors|authors)\.xml|xl/comments)", n):
                t = z.read(n).decode("utf8", "replace")
                if n.startswith("word/"):
                    authors |= set(re.findall(r'\bw(?:15)?:author="([^"]*)"', t))
                elif n.startswith("ppt/"):
                    authors |= set(re.findall(r'<p\d*:(?:cmAuthor|author)\b[^>]*\bname="([^"]*)"', t))
                else:
                    authors |= set(re.findall(r"<author>([^<]*)</author>", t))
        if authors:
            out["comment and revision authors"] = ", ".join(sorted(authors))
        for n in names:
            if re.match(r"(word|ppt|xl)/media/", n) and n.lower().endswith(IMAGE_SUFFIXES):
                out[n] = image_info(z.read(n))
    return out


# ---------- OpenDocument ----------

def clean_odf(path, author, title):
    def transform(name, data):
        if name == "meta.xml":
            root = parse(data)
            meta = root.find(q("office", "meta"))
            if meta is None:
                meta = ET.SubElement(root, q("office", "meta"))
            for child in list(meta):
                if child.tag == q("meta", "generator") and child.text and TOOLS.search(child.text):
                    meta.remove(child)
            stamp = NOW.isoformat()
            wanted = {q("dc", "creator"): author, q("meta", "initial-creator"): author,
                      q("meta", "creation-date"): stamp, q("dc", "date"): stamp}
            if title:
                wanted[q("dc", "title")] = title
            for tag, value in wanted.items():
                el = meta.find(tag)
                if el is None:
                    el = ET.SubElement(meta, tag)
                el.text = value
            return dump(root)
        if name.startswith("Pictures/") and name.lower().endswith(IMAGE_SUFFIXES):
            return clean_image_bytes(data, f"{path.name}:{name}") or data
        return data

    rewrite_zip(path, transform)


def show_odf(path):
    with zipfile.ZipFile(path) as z:
        if "meta.xml" not in z.namelist():
            return {"meta.xml": "missing"}
        meta = ET.fromstring(z.read("meta.xml")).find(q("office", "meta"))
    return {c.tag.split("}")[-1]: (c.text or "").strip() for c in (meta if meta is not None else [])
            if (c.text or "").strip()}


# ---------- PDF ----------

def pdf_date(dt):
    off = dt.strftime("%z")
    return dt.strftime("D:%Y%m%d%H%M%S") + (f"{off[:3]}'{off[3:]}'" if off else "")


def clean_pdf(path, author, title):
    import pikepdf
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        info = pdf.docinfo
        info["/Author"] = author
        if title:
            info["/Title"] = title
        for key in ("/Creator", "/Producer"):
            if key in info and TOOLS.search(str(info[key])):
                del info[key]
        info["/CreationDate"] = pdf_date(NOW)
        info["/ModDate"] = pdf_date(NOW)
        with pdf.open_metadata(set_pikepdf_as_editor=False, update_docinfo=False) as meta:
            meta["dc:creator"] = [author]
            if title:
                meta["dc:title"] = title
            for k in ("xmp:CreateDate", "xmp:ModifyDate", "xmp:MetadataDate"):
                meta[k] = NOW.isoformat()
            # Keep XMP in step with the Info dictionary.
            for info_key, xmp_key in (("/Producer", "pdf:Producer"), ("/Creator", "xmp:CreatorTool")):
                if info_key in info:
                    meta[xmp_key] = str(info[info_key])
                elif xmp_key in meta:
                    del meta[xmp_key]
        # shortcut: images embedded inside a PDF are not checked for EXIF; PDF pipelines usually
        # drop it. Upgrade if photo assignments arrive as PDF.
        pdf.save(path)


def show_pdf(path):
    import pikepdf
    out = {}
    with pikepdf.open(path) as pdf:
        for k, v in pdf.docinfo.items():
            out[f"Info{k}"] = str(v)
        meta = pdf.open_metadata()
        for k in ("dc:creator", "dc:title", "pdf:Producer", "xmp:CreatorTool", "xmp:CreateDate", "xmp:ModifyDate"):
            if k in meta:
                out[f"XMP {k}"] = str(meta[k])
    return out


# ---------- text formats ----------

def clean_html(path, author, title):
    text = path.read_text(encoding="utf8")
    text = re.sub(r"\s*<meta\b[^>]*name\s*=\s*[\"']generator[\"'][^>]*>", "", text, flags=re.I)
    tag = f'<meta name="author" content="{html.escape(author, quote=True)}">'
    if re.search(r"<meta\b[^>]*name\s*=\s*[\"']author[\"'][^>]*>", text, re.I):
        text = re.sub(r"<meta\b[^>]*name\s*=\s*[\"']author[\"'][^>]*>", tag, text, count=1, flags=re.I)
    else:
        text = re.sub(r"(<head\b[^>]*>)", r"\1\n" + tag.replace("\\", "\\\\"), text, count=1, flags=re.I)
    if title:
        new_title = f"<title>{html.escape(title)}</title>"
        if re.search(r"<title\b[^>]*>.*?</title>", text, re.I | re.S):
            text = re.sub(r"<title\b[^>]*>.*?</title>", lambda m: new_title, text, count=1, flags=re.I | re.S)
        else:
            text = re.sub(r"(<head\b[^>]*>)", lambda m: m.group(1) + "\n" + new_title, text, count=1, flags=re.I)
    path.write_text(text, encoding="utf8")


def show_html(path):
    text = path.read_text(encoding="utf8")
    out = {}
    m = re.search(r"<title\b[^>]*>(.*?)</title>", text, re.I | re.S)
    out["title"] = html.unescape(m.group(1).strip()) if m else "(none)"
    for name in ("author", "generator"):
        m = re.search(rf"<meta\b[^>]*name\s*=\s*[\"']{name}[\"'][^>]*content\s*=\s*[\"']([^\"']*)", text, re.I)
        out[f"meta {name}"] = html.unescape(m.group(1)) if m else "(none)"
    return out


def tex_escape(s):
    return re.sub(r"([&%$#_{}])", r"\\\1", s.replace("\\", r"\textbackslash{}"))


def replace_braced(text, command, value):
    """Replace the argument of the first \\command{...}; return (text, found)."""
    m = re.search(rf"\\{command}\s*(\[[^\]]*\])?\s*\{{", text)
    if not m:
        return text, False
    end = braced_end(text, m.end() - 1)
    if end is None:
        notes.append(f"\\{command} has an unclosed brace; left unchanged, set it by hand")
        return text, True  # found, so nothing is inserted twice
    return text[:m.start()] + f"\\{command}{{{value}}}" + text[end:], True


def braced_end(text, i):
    """Index just after the brace group that opens at text[i] == "{", or None if it never closes.
    Escaped braces and % comments (to the end of the line) are skipped, as TeX does."""
    depth = 0
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == "%":
            nl = text.find("\n", i)
            if nl == -1:
                return None
            i = nl + 1
            continue
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
        if depth == 0:
            return i
    return None


def replace_key(text, key, value):
    """Replace key={...} or key=word inside hyperref options, with balanced braces."""
    m = re.search(rf"\b{key}\s*=\s*", text)
    if not m:
        return text, False
    i = m.end()
    if i < len(text) and text[i] == "{":
        end = braced_end(text, i)
        if end is None:
            notes.append(f"{key} has an unclosed brace; left unchanged, set it by hand")
            return text, True
    else:
        end = re.compile(r"[,}\n]").search(text, i)
        end = end.start() if end else len(text)
    return text[:m.start()] + f"{key}={{{value}}}" + text[end:], True


def clean_tex(path, author, title):
    text = path.read_text(encoding="utf8")
    begin = text.find("\\begin{document}")
    pairs = [("author", tex_escape(author))] + ([("title", tex_escape(title))] if title else [])
    for cmd, value in pairs:
        text, found = replace_braced(text, cmd, value)
        if not found and begin != -1:
            begin = text.find("\\begin{document}")
            text = text[:begin] + f"\\{cmd}{{{value}}}\n" + text[begin:]
    if re.search(r"\\usepackage\s*(\[[^\]]*\])?\s*\{[^}]*\bhyperref\b", text):
        keys = {"pdfauthor": tex_escape(author)}
        if title:
            keys["pdftitle"] = tex_escape(title)
        missing = {}
        for key, value in keys.items():
            text, found = replace_key(text, key, value)
            if not found:
                missing[key] = value
        if missing:
            begin = text.find("\\begin{document}")
            setup = "\\hypersetup{" + ", ".join(f"{k}={{{v}}}" for k, v in missing.items()) + "}\n"
            text = text[:begin] + setup + text[begin:] if begin != -1 else text + "\n" + setup
    path.write_text(text, encoding="utf8")


def show_tex(path):
    text = path.read_text(encoding="utf8")
    out = {}
    for key in ("title", "author"):
        m = re.search(rf"\\{key}\s*(?:\[[^\]]*\])?\s*\{{(.*?)\}}\s*$", text, re.M)
        out[key] = m.group(1) if m else "(none)"
    for key in ("pdfauthor", "pdftitle"):
        m = re.search(rf"{key}\s*=\s*\{{([^}}]*)\}}", text)
        if m:
            out[key] = m.group(1)
    return out


FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)


def clean_front_matter(path, author, title):
    text = path.read_text(encoding="utf8")
    m = FRONT.match(text)
    if not m:
        notes.append(f"{path.name}: plain text has no embedded metadata; nothing to change")
        return
    body = m.group(1)
    for key, value in (("author", author), ("title", title)):
        if not value:
            continue
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"  # a JSON string is a valid YAML double-quoted scalar
        field = rf"^{key}\s*:.*(?:\n[ \t]+.*)*"  # the value plus any indented continuation lines
        if re.search(field, body, re.M):
            body = re.sub(field, lambda _: line, body, count=1, flags=re.M)
        else:
            body += "\n" + line
    path.write_text(f"---\n{body}\n---\n" + text[m.end():], encoding="utf8")


def show_front_matter(path):
    m = FRONT.match(path.read_text(encoding="utf8"))
    if not m:
        return {"front matter": "(none)"}
    return dict(re.findall(r"^(author|title)\s*:\s*(.*)$", m.group(1), re.M)) or {"front matter": "no author or title"}


# ---------- dispatch ----------

def handlers(suffix):
    if suffix in (".docx", ".docm", ".pptx", ".xlsx", ".xlsm"):
        return "ooxml"
    if suffix in (".odt", ".odp", ".ods"):
        return "odf"
    if suffix == ".pdf":
        return "pdf"
    if suffix in (".html", ".htm"):
        return "html"
    if suffix == ".tex":
        return "tex"
    if suffix in (".md", ".markdown", ".txt"):
        return "text"
    if suffix in IMAGE_SUFFIXES:
        return "image"
    return None


def clean(path, author, title, generated):
    kind = handlers(path.suffix.lower())
    if kind == "ooxml":
        clean_ooxml(path, author, title, generated)
    elif kind == "odf":
        clean_odf(path, author, title)
    elif kind == "pdf":
        clean_pdf(path, author, title)
    elif kind == "html":
        clean_html(path, author, title)
    elif kind == "tex":
        clean_tex(path, author, title)
    elif kind == "text":
        clean_front_matter(path, author, title)
    elif kind == "image":
        new = clean_image_bytes(path.read_bytes(), path.name)
        if new:
            path.write_bytes(new)


def show(path):
    kind = handlers(path.suffix.lower())
    return {"ooxml": show_ooxml, "odf": show_odf, "pdf": show_pdf, "html": show_html, "tex": show_tex,
            "text": show_front_matter, "image": lambda p: {"image": image_info(p.read_bytes())}}[kind](path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--author", help="author name to write")
    ap.add_argument("--title", help="the document's real title")
    ap.add_argument("--generated", action="store_true",
                    help="a script created this file from scratch; remove template leftovers")
    ap.add_argument("--show", action="store_true", help="only print the current metadata")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
    if args.self_test:
        return self_test()
    if not args.files:
        ap.error("give at least one file, or --self-test")
    if not args.show and not args.author:
        ap.error("--author is required (or use --show)")
    notes.clear()
    status = 0
    for f in args.files:
        path = Path(f)
        suffix = path.suffix.lower()
        if suffix in CODE_SUFFIXES:
            print(f"== {f}\n  skipped: source code is not edited by this skill")
            continue
        if not path.is_file() or handlers(suffix) is None:
            print(f"== {f}\n  error: missing file or unsupported type")
            status = 1
            continue
        if not args.show:
            clean(path, args.author, args.title, args.generated)
        print(f"== {f}")
        for k, v in show(path).items():
            print(f"  {k}: {v}")
    for n in notes:
        print(f"  note: {n}")
    return status


# ---------- self-test ----------

def self_test():
    from PIL import Image
    import pikepdf
    tmp = Path(tempfile.mkdtemp())
    # A docx as python-docx leaves it, with a comment and a custom property.
    docx = tmp / "a.docx"
    gps_jpg = io.BytesIO()
    img = Image.new("RGB", (8, 8), "white")
    exif = Image.Exif()
    exif[0x8825] = {1: "N", 2: (23.0, 48.0, 0.0)}
    exif.get_ifd(0x8769)[0xA431] = "SN123"
    img.save(gps_jpg, "JPEG", exif=exif.tobytes())
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("docProps/core.xml",
                   '<?xml version="1.0"?><cp:coreProperties xmlns:cp="%s" xmlns:dc="%s" xmlns:dcterms="%s" '
                   'xmlns:xsi="%s"><dc:title/><dc:creator>python-docx</dc:creator>'
                   '<dc:description>generated by python-docx</dc:description><cp:revision>1</cp:revision>'
                   '<dcterms:created xsi:type="dcterms:W3CDTF">2013-12-23T23:15:00Z</dcterms:created>'
                   '</cp:coreProperties>' % (NS["cp"], NS["dc"], NS["dcterms"], NS["xsi"]))
        z.writestr("docProps/app.xml", '<Properties xmlns="%s"><Template>Normal.dotm</Template>'
                   '<TotalTime>0</TotalTime><Application>Microsoft Macintosh Word</Application>'
                   '<HeadingPairs/></Properties>' % NS["ep"])
        z.writestr("docProps/custom.xml", '<Properties xmlns="http://schemas.openxmlformats.org/'
                   'officeDocument/2006/custom-properties"><property name="ProjectName"><v>Snacks</v></property>'
                   '<property name="Generator"><v>python-docx 1.1</v></property></Properties>')
        z.writestr("word/comments.xml", '<w:comments xmlns:w="w"><w:comment w:author="Dr Rahman" w:initials="DR"/>'
                   '<w:comment w:author="Author" w:initials="A"/></w:comments>')
        z.writestr("word/fontTable.xml", '<w:fonts xmlns:w="w"><w:font w:name="ＭＳ ゴシック"/></w:fonts>')
        z.writestr("word/media/image1.jpeg", gps_jpg.getvalue())
    assert main([str(docx), "--author", "Test Student", "--title", "Snack Plan"]) == 0
    info = show_ooxml(docx)
    assert info["core.creator"] == "Test Student" and info["core.lastModifiedBy"] == "Test Student", info
    assert info["core.title"] == "Snack Plan" and info["core.revision"] == "1", info
    assert "core.description" not in info and not any(k.startswith("app.") for k in info), info
    assert info["custom properties"] == "1", info  # ProjectName kept, the tool-name property removed
    assert info["comment and revision authors"] == "Dr Rahman, Test Student", info  # a real reviewer keeps their name
    assert info["word/media/image1.jpeg"] == "GPS: none, camera serial: none", info
    with zipfile.ZipFile(docx) as z:
        cleaned = z.read("word/media/image1.jpeg")
    sos = lambda b: b[b.index(b"\xff\xda"):]
    assert sos(cleaned) == sos(gps_jpg.getvalue()), "JPEG image data must be copied, not re-encoded"

    # A PNG with GPS in eXIf: chunk edit only, pixels unchanged.
    png = tmp / "h.png"
    Image.new("RGB", (4, 4), "red").save(png, "PNG", exif=exif.tobytes())
    px = Image.open(png).tobytes()
    main([str(png), "--author", "Test Student"])
    assert image_info(png.read_bytes()).startswith("GPS: none") and Image.open(png).tobytes() == px
    # GPS in compressed XMP (iTXt with zlib) is found and removed too.
    from PIL import PngImagePlugin
    meta = PngImagePlugin.PngInfo()
    meta.add_itxt("XML:com.adobe.xmp", "<x:xmpmeta><exif:GPSLatitude>23,48N</exif:GPSLatitude></x:xmpmeta>", zip=True)
    Image.new("RGB", (4, 4), "red").save(png, "PNG", pnginfo=meta)
    assert image_info(png.read_bytes()).startswith("GPS: present"), image_info(png.read_bytes())
    main([str(png), "--author", "Test Student"])
    assert image_info(png.read_bytes()).startswith("GPS: none") and Image.open(png).tobytes() == px
    assert info["core.created"].startswith(str(NOW.year)), info

    # A PDF with a script producer.
    pdf_path = tmp / "b.pdf"
    pdf = pikepdf.new()
    pdf.add_blank_page()
    pdf.docinfo["/Producer"] = "ReportLab PDF Library - www.reportlab.com"
    pdf.docinfo["/Creator"] = "(unspecified)"
    pdf.save(pdf_path)
    assert main([str(pdf_path), "--author", "Test Student", "--title", "Lab Report"]) == 0
    info = show_pdf(pdf_path)
    assert "Info/Producer" not in info and info["Info/Author"] == "Test Student", info
    assert info["Info/Creator"] == "(unspecified)" and info["XMP xmp:CreatorTool"] == "(unspecified)", info
    assert "XMP pdf:Producer" not in info and "Test Student" in info["XMP dc:creator"], info

    # HTML, TeX and Markdown.
    h = tmp / "c.html"
    h.write_text('<html><head><meta name="generator" content="pandoc"><title>x</title></head></html>', encoding="utf8")
    main([str(h), "--author", "Test Student", "--title", "Essay"])
    assert show_html(h) == {"title": "Essay", "meta author": "Test Student", "meta generator": "(none)"}, show_html(h)
    t = tmp / "d.tex"
    t.write_text("\\documentclass{article}\n\\usepackage{hyperref}\n\\hypersetup{pdftitle={An {Old} Title}, pdfsubject={x, y}}\n"
                 "\\title{Old {Title}}\n\\begin{document}\nHi\n\\end{document}\n", encoding="utf8")
    main([str(t), "--author", "Test Student", "--title", "Essay & Notes"])
    tx = show_tex(t)
    assert tx["title"] == "Essay \\& Notes" and tx["author"] == "Test Student" and tx["pdfauthor"] == "Test Student", tx
    assert "\\hypersetup{pdftitle={Essay \\& Notes}, pdfsubject={x, y}}" in t.read_text(encoding="utf8"), t.read_text(encoding="utf8")
    # A brace inside a % comment is not syntax; an unclosed group leaves the file unchanged.
    t.write_text("\\usepackage[pdftitle={Lab report% {old subtitle\n},colorlinks=true]{hyperref}\n"
                 "\\begin{document}\nBody\n\\end{document}\n", encoding="utf8")
    main([str(t), "--author", "Test Student", "--title", "Essay"])
    tex = t.read_text(encoding="utf8")
    assert "pdftitle={Essay},colorlinks=true]{hyperref}" in tex and "Body\n\\end{document}" in tex, tex
    broken = "\\usepackage{hyperref}\n\\hypersetup{pdftitle={Lab {draft, colorlinks}\n\\begin{document}\nBody\n\\end{document}\n"
    t.write_text(broken, encoding="utf8")
    main([str(t), "--author", "Test Student", "--title", "Essay"])
    assert "Body\n\\end{document}" in t.read_text(encoding="utf8") and "pdftitle={Lab" in t.read_text(encoding="utf8")
    m = tmp / "e.md"
    m.write_text("---\ntitle: old\n  continued\nauthor: x\n---\nBody\n", encoding="utf8")
    main([str(m), "--author", "Test Student", "--title", 'The Meaning of "Home"'])
    fm = show_front_matter(m)
    assert json.loads(fm["title"]) == 'The Meaning of "Home"' and json.loads(fm["author"]) == "Test Student", fm
    assert "continued" not in m.read_text(encoding="utf8")

    # A C2PA-marked image is left alone.
    c = tmp / "f.jpg"
    c.write_bytes(gps_jpg.getvalue() + b"jumbc2pa")
    before = c.read_bytes()
    main([str(c), "--author", "Test Student"])
    assert c.read_bytes() == before
    assert main([str(tmp / "g.py"), "--author", "x"]) == 0  # source code is skipped, not edited
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("self-test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
