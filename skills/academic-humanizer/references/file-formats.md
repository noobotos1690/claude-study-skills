# Reading, editing and checking each file type

Use the installed docx, pptx, xlsx or pdf skill for its file type when it is there: follow its `SKILL.md` and use its scripts (for example its text extraction, `merge_runs.py`, `validate.py`, `recalc.py`, `soffice.py`). Use this file when they are not installed. Write any helper code in a scratch folder, never inside the skill folder or next to the user's files.

Python libraries used below: `python-docx`, `python-pptx`, `openpyxl`, `pdfplumber` or `pypdf`, `pikepdf`, `Pillow`. Install a missing one with `python -m pip install <name>`.

## Contents

- Word (.docx, .doc)
- PowerPoint (.pptx, .ppt)
- Excel (.xlsx, .xlsm, .csv)
- PDF
- OpenDocument (.odt, .odp, .ods)
- HTML, LaTeX, Markdown and plain text
- Render and look at the result
- Image files

## Word (.docx, .doc)

**Read.** List every paragraph with its index, style and text, plus tables, so you can see headings, numbering and lists:

```python
from docx import Document
doc = Document(path)
for i, p in enumerate(doc.paragraphs):
    print(i, p.style.name, repr(p.text))
for t, table in enumerate(doc.tables):
    for row in table.rows:
        print("table", t, [c.text for c in row.cells])
```

A `.doc` must be converted first: open it in Word and save as .docx, or run `soffice --headless --convert-to docx file.doc`.

**Edit.** Change paragraph text in place so the paragraph keeps its style. Put the new text in the first plain text run and empty the other plain text runs. Runs that hold an inline picture, chart, field (page number, cross reference) or object are left alone, because `run.text = ...` would delete them. Inline bold or italic inside the paragraph is lost, so check for it first and rebuild those runs if it matters:

```python
KEEP = ("drawing", "pict", "object", "fldChar", "instrText", "footnoteReference", "endnoteReference")

def is_plain(run):
    return not any(child.tag.split("}")[-1] in KEEP for child in run._r)

def set_text(p, text):
    plain = [r for r in p.runs if is_plain(r)]
    if not plain:
        p.add_run(text)
        return
    plain[0].text = text
    for r in plain[1:]:
        r.text = ""
```

- Yellow placeholder: `from docx.enum.text import WD_COLOR_INDEX`, then `run = p.add_run("[__]"); run.font.highlight_color = WD_COLOR_INDEX.YELLOW`.
- Body text styled as a heading: `p.style = doc.styles["Normal"]`.
- Bullet list to prose: write the paragraph with `first_bullet.insert_paragraph_before(text, style="Normal")`, then delete each bullet with `b._element.getparent().remove(b._element)`.
- Table cells: edit `cell.paragraphs` the same way. Leave numbers alone.

**Default format** (only where the user or course gave none):

```python
from docx.shared import Pt, Inches, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"; normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")  # font.name above creates rPr and rFonts
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing = 1.15
for level, size in ((1, 16), (2, 14), (3, 12)):
    h = doc.styles[f"Heading {level}"]
    h.font.name = "Times New Roman"; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = None
for s in doc.sections:
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Inches(0.5)
```

Paragraphs with direct formatting (font set on the run) ignore the style; clear `run.font.name` and `run.font.size` on body runs so the style applies.

**Save** as `<name>_humanized.docx`. Then render (below) and run `scripts/check_text.py` and `scripts/clean_metadata.py`.

## PowerPoint (.pptx, .ppt)

**Read.**

```python
from pptx import Presentation
prs = Presentation(path)
for n, slide in enumerate(prs.slides, 1):
    for shape in slide.shapes:
        if shape.has_text_frame:
            for k, para in enumerate(shape.text_frame.paragraphs):
                print(n, shape.shape_id, k, para.level, repr("".join(r.text for r in para.runs)))
    if slide.has_notes_slide:
        print(n, "notes", repr(slide.notes_slide.notes_text_frame.text))
```

**Edit.** Same idea as Word: put the new text in the first run of each paragraph and empty the rest, so fonts and bullets stay. Never assign `text_frame.text`, which wipes the formatting. Keep bullets short (one line where possible); rewrite speaker notes as prose. A legacy `.ppt` must be saved as .pptx first.

**Check** that no text overflows its box: render every slide and look.

## Excel (.xlsx, .xlsm, .csv)

**Read** twice: once with formulas, once with values.

```python
from openpyxl import load_workbook
wb = load_workbook(path)                    # formulas
wb_values = load_workbook(path, data_only=True)  # cached values, read only
```

**Edit** only string cells that are sentences (notes, explanations, comments, a text box column). Skip any cell whose value starts with `=`, any number or date, and header labels that formulas or charts refer to. For `.xlsm` pass `keep_vba=True`. Never save `wb_values`; it has no formulas.

Saving with openpyxl drops text boxes, shapes, slicers and some images. Before saving, look for `xl/drawings/` parts containing `<xdr:sp `; if there are any, tell the user, or edit the sheet XML directly instead.

A `.csv` is plain text: edit text fields only and keep the delimiter and quoting.

## PDF

**Read** with layout:

```python
import pdfplumber
with pdfplumber.open(path) as pdf:
    for n, page in enumerate(pdf.pages, 1):
        print("--- page", n); print(page.extract_text())
        for table in page.extract_tables():
            print("table", table)
```

`pypdf` works too (`PdfReader(path).pages[i].extract_text()`). If a page has no text, it is a scan: say so, and ask for the source file, or read the page images and transcribe them, marking anything unreadable `[__]`.

**Edit.** A PDF cannot be rewritten in place reliably. In order of preference:

1. Ask whether the user has the source (.docx, .pptx, .tex). If yes, edit that and export to PDF from its own app.
2. Otherwise rebuild: recreate the document as a .docx with the same headings, paragraphs, tables and images (extract images with `pypdf`, giving each a unique name because two pages can reuse the same image name: `for n, page in enumerate(reader.pages, 1): for k, img in enumerate(page.images, 1): open(f"p{n}_img{k}{Path(img.name).suffix}", "wb").write(img.data)`, and place each one back on its page), apply the default Word format, then export to PDF with Word or LibreOffice (below). Say in the report that the layout was rebuilt.

   Layout tips for the rebuild: put tall phone screenshots that share one figure caption side by side in a borderless two column table; put a page break after each figure caption so a caption never lands on the next page above the wrong picture; and mark table rows `w:cantSplit` (code listings too) so rows and listings do not break across pages. LibreOffice may ignore python-docx cell widths, so check the rendered tables, not the code.

**Metadata.** `scripts/clean_metadata.py` uses `pikepdf` to set the Info dictionary and XMP together.

## OpenDocument (.odt, .odp, .ods)

Easiest: convert with LibreOffice (`soffice --headless --convert-to docx file.odt`), edit as Word, convert back (`--convert-to odt`). Without LibreOffice, edit the text inside `content.xml` in the zip (`text:p` and `text:h` elements), keep everything else byte for byte, and keep the `mimetype` entry first and uncompressed.

## HTML, LaTeX, Markdown and plain text

Edit the text directly. Leave tags, LaTeX commands, math, citations keys (`\cite{...}`), code blocks, links and front matter keys alone. In LaTeX, rewrite only the prose between commands; ranges in text become "X to Y", but leave `--` inside the bibliography.

## Render and look at the result

After saving, turn the file into page images and look at each one: headings, numbering, yellow placeholders, lists, tables, and text that overflows a slide or cell.

**Windows with Microsoft Office** (PowerShell, one command per line):

```powershell
$word = New-Object -ComObject Word.Application
$doc = $word.Documents.Open("C:\full\path\report_humanized.docx", $false, $true)
$doc.ExportAsFixedFormat("C:\full\path\check.pdf", 17)
$doc.Close($false)
$word.Quit()
```

For PowerPoint use `PowerPoint.Application`, `$p.Presentations.Open($path, $true, $false, $false)` and `.SaveAs($pdfPath, 32)`. For Excel use `Excel.Application`, `$x.Workbooks.Open($path, 0, $true)` and `.ExportAsFixedFormat(0, $pdfPath)`.

**With LibreOffice** (any system): `soffice --headless --convert-to pdf --outdir <folder> <file>`.

**Then:** `pdftoppm -jpeg -r 80 check.pdf page` and read the `page-*.jpg` images.

The check PDF is only for looking. Delete it afterwards and do not hand it in; Word or LibreOffice is named as its producer, which is correct for that file but not for the output.

If nothing can render, read the saved file back with the "Read" code above, compare the structure with the original, and say in the report that you could not render it.

## Image files

Photo assignments (.jpg, .png) and images inside documents keep their pixels. `scripts/clean_metadata.py` strips GPS location and camera serial numbers only, and leaves any image that carries C2PA Content Credentials untouched.
