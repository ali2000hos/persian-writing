# Persian DOCX + PDF: RTL and pagination recipes

Battle-tested fixes from real Persian proposal production. The docx-js (npm `docx`)
examples are the reference implementation; python-docx equivalents follow at the
end. Read the whole file before generating a Persian Word document — most of these
failures are invisible until you convert to PDF and look.

**Pick your library FIRST, in 10 seconds:** if `docx` (npm) is already importable,
use the docx-js recipes. If not — and in sandboxed environments npm installs are
often blocked — do NOT spend time fighting the package manager: go straight to
python-docx (§6), which ships in most sandboxes and sets the exact same OOXML
flags. The concepts in §1–§5 (START-not-RIGHT, bidi, cs fonts, keepNext,
cantSplit) apply identically to both libraries.

**Colors in this file are placeholders.** Where an example sets `color`, a
border, or a fill, it uses neutral grey/black purely to show the property's
position. Do NOT reproduce these values as a look. Default to unstyled (black
text, no accent). Pull real colors only from the user's request, an attached
brand skill, or a template you're matching. The RTL/pagination structure is the
reusable part; the styling is not.

## Table of contents

1. RTL: alignment, runs, tables, numbers, symbols, sections, styles
2. Divider/full-bleed pages (empty headers, titlePage, white-bar fix)
3. Pagination: orphan headings, unsplittable cards, blank pages, FAQ/tables
4. Fonts and PDF conversion workflow
5. Verification checklist (mandatory)
6. python-docx equivalents
7. Equations: LaTeX → native Word OMML (`<m:oMath>`)

---

## 1. RTL correctness

### 1.1 The core trap: RIGHT means visual LEFT in RTL

In OOXML, when `bidirectional: true` is set, `AlignmentType.RIGHT` is interpreted
as "end of text" — and in RTL, "end" is the **visual left**. Persian text aligned
RIGHT renders left-aligned. Use `START`, which in RTL always means visual right.

```javascript
// ❌ WRONG — left-aligns Persian in RTL
new Paragraph({
  alignment: AlignmentType.RIGHT,
  bidirectional: true,
  children: [new TextRun({ text: "متن فارسی", font: { name: "Vazirmatn" } })]
})

// ✅ RIGHT — visually right-aligned
new Paragraph({
  alignment: AlignmentType.START,
  bidirectional: true,
  children: [new TextRun({
    text: "متن فارسی",
    font: { name: "Vazirmatn", hint: "cs" },
    rightToLeft: true
  })]
})
```

`hint: "cs"` (Complex Script) tells Word this font applies to the Persian/Arabic
script run. Without it Word may pick a different font for Persian glyphs.
Audit rule: **grep your generator for `AlignmentType.RIGHT` — every hit is a bug**
(use `END` only when you deliberately want visual left, e.g. a Latin code block).

Define a helper once and use it for all Persian runs:

```javascript
const fa = (text, opts = {}) => new TextRun({
  text,
  rightToLeft: true,
  font: { name: "Vazirmatn", hint: "cs" },
  ...opts,
});
```

### 1.2 Tables must flow right→left

For any table where the first column belongs on the right (all Persian tables):

```javascript
new Table({
  width: { size: 100, type: WidthType.PERCENTAGE },
  visuallyRightToLeft: true,  // ← the key: first cell = visual right
  borders: allNoBorders,
  rows: [new TableRow({
    cantSplit: true,
    children: [
      new TableCell({ children: [/* first item — visual RIGHT */] }),
      new TableCell({ children: [/* second item — visual LEFT */] }),
    ]
  })]
})
```

Without `visuallyRightToLeft`, a two-column module list reads backwards.

### 1.3 Persian digits keep paragraphs RTL

A Latin digit at paragraph start flips the bidi direction of the line. Use
Persian digits in all Persian text, including list numbering:

```javascript
// ❌ Latin digit makes the paragraph LTR
fa((i + 1) + ".  ", { bold: true })

// ✅ Persian digit preserves RTL
const faDigits = "۰۱۲۳۴۵۶۷۸۹";
const toFa = (n) => String(n).replace(/[0-9]/g, d => faDigits[+d]);
fa(toFa(i + 1) + ".  ", { bold: true })
```

Prices too: «۲۵٬۰۰۰٬۰۰۰ تومان» (U+066C or ، as thousands separator — pick one
and be consistent).

### 1.4 Symbols: verify glyphs exist

Persian fonts miss many symbols; missing glyphs silently fall back to an ugly
substitute font in the PDF. Check before using:

```python
from fontTools.ttLib import TTFont
cmap = TTFont("Vazirmatn-Regular.ttf").getBestCmap()
print(0x2299 in cmap)  # ⊙ supported?
```

Verified safe in the bundled Vazirmatn and Lalezar: `•` (U+2022), `·` (U+00B7).
NOT in Vazirmatn/Lalezar (falls back to DejaVu): ▪ ■ ⊙ ◆ ✓ ✕ ● ○ and emoji.
Other Persian fonts have different coverage — run the check above before using
any symbol; a fallback shows up later as a DejaVu row in `pdffonts`.

### 1.5 Every section: bidi — and VERIFY it reached the XML

```javascript
sections.push({
  properties: {
    page: { size: { width: 11906, height: 16838 } },  // A4 portrait, twips
    bidi: true,  // ← required per section
  },
  children: [...]
})
```

**Setting it is not the same as it being written.** `docx-js` (`dolanmiu/docx`)
omits `bidi` on `SectionProperties`, and in `python-docx` calling `.append()`
places `<w:bidi/>` after `<w:docGrid/>`. OOXML (`CT_SectPr`, ECMA-376) enforces
child order: `<w:bidi/>` belongs **after** `<w:textDirection>` (so after
`headerReference`, `footerReference`, `pgSz`, `pgMar`, `cols`, etc.) and
**before** `<w:rtlGutter>`, `<w:docGrid>`, `<w:printerSettings>`,
`<w15:footnoteColumns>`, and `<w:sectPrChange>` — neither first child nor
appended after `<w:docGrid/>`. Always check the produced file, not your source
code:

```bash
python3 -c "import zipfile, xml.etree.ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
with zipfile.ZipFile('output.docx') as z:
    root = ET.fromstring(z.read('word/document.xml'))
parent = {c: p for p in root.iter() for c in p}
for sp in root.iter(W + 'sectPr'):
    if parent.get(sp) is None or parent[sp].tag != W + 'sectPrChange':
        print([c.tag.split('}')[-1] for c in sp])"
# want: ['pgSz', 'pgMar', 'cols', 'bidi', 'docGrid']
# missing 'bidi', duplicate 'bidi', or 'bidi' before 'pgSz' / after 'docGrid' is invalid
```

**What section bidi actually controls** (measured, LibreOffice render):
it sets the section's BASE direction, which every element without its own
explicit direction inherits. A table with no `bidiVisual` renders its first
column on the LEFT without section bidi, and on the RIGHT with it — a silent
column-order reversal. Paragraphs and runs that DO carry their own
`bidirectional`/`rightToLeft` flags render correctly either way, so a
fully-flagged document may look fine and still be a trap: the first element
someone adds later without flags inherits the wrong direction.

Treat section bidi as the safety net, not the mechanism: set it, verify it in
the XML, AND set the per-paragraph/run/table flags. Belt and braces, because
each covers what the other misses.

**Patch it post-generation when the library omits or misplaces it** — language-agnostic,
works on any `.docx` from any toolchain:

```bash
python3 scripts/verify_docx.py output.docx --fix
```

`scripts/verify_docx.py --fix` parses active `<w:sectPr>` elements with
`xml.parsers.expat` (skipping `<w:sectPrChange>` history), inserts, enables,
deduplicates, or relocates `<w:bidi/>` into the ECMA-376 slot without
re-serialising unrelated XML, and rewrites the ZIP with `[Content_Types].xml`
first. It is idempotent: running it twice on a valid file makes zero edits.
From Python you can call `scripts.verify_docx.force_section_bidi(items)`
directly rather than maintaining a separate regex patch.

### 1.6 Document default styles

```javascript
styles: {
  default: {
    document: {
      run: {
        font: { name: "Vazirmatn", hint: "cs" },
        size: 22,            // 11pt — half-points
        rightToLeft: true,
      },
      paragraph: {
        spacing: { line: 312 },   // ≈1.3 lines; Persian needs ≥1.3, tight leading clips
        bidirectional: true,
      },
    },
  },
}
```

---

## 2. Divider / full-bleed pages (OPTIONAL — only if the design calls for them)

This whole section is a technique, not a recommendation. Plain documents need
no divider pages. Build them only when the user's design or brand asks for
full-bleed color pages; otherwise skip §2 entirely.

Full-color divider pages must not show the running header/footer. Headers
inherit from the previous section unless you override with an *empty* header:

```javascript
const emptyPara = [new Paragraph({
  spacing: { before: 0, after: 0, line: 1, lineRule: "exact" },
  children: [new TextRun({ text: "", size: 1 })]
})];
const emptyHeader = {
  first: new Header({ children: emptyPara }),
  default: new Header({ children: emptyPara })
};
const emptyFooter = {
  first: new Footer({ children: emptyPara }),
  default: new Footer({ children: emptyPara })
};

sections.push({
  properties: {
    page: { margin: { top: 0, bottom: 0, left: 0, right: 0 } },
    bidi: true,
    titlePage: true,  // ← required for the empty first-page header to apply
  },
  headers: emptyHeader,
  footers: emptyFooter,
  children: buildDivider(...)
});
```

### White bars on dark pages (LibreOffice)

LibreOffice enforces a minimum header/footer margin, leaving white strips on
full-bleed dark pages. Fix in PDF post-processing with PyMuPDF — paint the
background color over the strips (set `BG` to the page's own color):

```python
import fitz  # PyMuPDF

BG = (r/255, g/255, b/255)  # set to the divider page's own background color

def fix_white_bars(pdf_path, is_dark_bg_page):
    doc = fitz.open(pdf_path)
    for page in doc:
        if is_dark_bg_page(page.get_text()):   # detect by known divider text
            r, over, bar, edge = page.rect, 5, 85, 5
            for box in [
                fitz.Rect(-over, -over, r.width + over, bar),                      # top
                fitz.Rect(-over, r.height - bar, r.width + over, r.height + over), # bottom
                fitz.Rect(-over, -over, edge, r.height + over),                    # left
                fitz.Rect(r.width - edge, -over, r.width + over, r.height + over), # right
            ]:
                page.draw_rect(box, color=BG, fill=BG, width=0)
    tmp = pdf_path + ".tmp"
    doc.save(tmp, deflate=True); doc.close()
    import os; os.replace(tmp, pdf_path)
```

---

## 3. Pagination

Four failure modes: orphan headings, split cards, blank pages, mid-sentence
breaks. All preventable at generation time.

### 3.1 No orphan headings

Every heading paragraph gets `keepNext` (stays with following content) and
`keepLines` (its own lines don't split):

```javascript
function sectionHeading(text) {
  return new Paragraph({
    alignment: AlignmentType.START,
    bidirectional: true,
    spacing: { before: 480, after: 280, line: 600, lineRule: "atLeast" },
    keepNext: true,
    keepLines: true,
    // border/color OPTIONAL and neutral — omit for plain output; set only
    // from the user's brief or brand. Structure is what matters here.
    children: [
      fa("•  ", { size: 32, bold: true }),   // • verified in Vazirmatn; ▪ is NOT
      fa(text, { size: 36, bold: true }),
    ],
  });
}
```

Apply to every heading level, FAQ questions (keep with their answer), and
workflow-step titles (keep with their description).

### 3.2 Unsplittable cards

Wrap each card/box in a single-cell table with `cantSplit` — if it doesn't fit,
the whole card moves to the next page instead of tearing in half:

```javascript
const cardChildren = [
  new Paragraph({ /* card title */ }),
  new Paragraph({ /* description */ }),
  new Paragraph({ /* price */ }),
  new Table({ /* module list */ }),
  new Paragraph({ /* delivery time */ }),
];

items.push(new Table({
  width: { size: 100, type: WidthType.PERCENTAGE },
  borders: allNoBorders,
  rows: [new TableRow({
    cantSplit: true,  // ← the whole card stays together
    children: [new TableCell({
      width: { size: 100, type: WidthType.PERCENTAGE },
      borders: allNoBorders,
      margins: { top: 0, bottom: 0, left: 0, right: 0 },
      children: cardChildren,
    })],
  })],
}));
```

Caveat: a card taller than one page will overflow — keep cards under ~¾ page.

### 3.3 No blank pages

Two causes. First, separators added after the *last* item:

```javascript
for (let i = 0; i < list.length; i++) {
  items.push(buildCard(list[i]));
  if (i < list.length - 1) {          // ← separator only BETWEEN items
    items.push(new Paragraph({
      spacing: { before: 100, after: 0 },
      // separator line optional; neutral grey placeholder if used at all
      border: { bottom: { style: BorderStyle.SINGLE, size: 3, color: "CCCCCC", space: 2 } },
      children: [new TextRun({ text: "" })],
    }));
  }
}
```

Second, manual `PageBreak` right before a section break:

```javascript
// ❌ empty paragraph + PageBreak at section end = blank page
items.push(new Paragraph({ children: [new TextRun({ text: "" })] }));
items.push(new Paragraph({ children: [new PageBreak()] }));

// ✅ a new section already starts a new page — no PageBreak needed
```

### 3.4 Paragraph integrity

```javascript
// Important/short paragraphs: don't strand them
new Paragraph({ keepNext: true, keepLines: true, /* ... */ });

// FAQ: question stays with answer
items.push(new Paragraph({
  keepNext: true, keepLines: true,
  children: [fa("۱. ", { bold: true }), fa(question, { bold: true })],
}));
items.push(new Paragraph({ children: [fa(answer)] }));
```

### 3.5 Multi-page data tables

```javascript
new TableRow({ tableHeader: true, cantSplit: true, children: headerCells }); // header repeats per page
new TableRow({ cantSplit: true, children: dataCells });                      // rows never split
```

---

## 4. Fonts and PDF conversion

1. Install fonts BEFORE converting (else LibreOffice substitutes silently):
   ```bash
   bash scripts/install_fonts.sh && fc-list | grep -i vazir
   ```
2. Convert: `soffice --headless --convert-to pdf output.docx`
3. Post-process white bars if you have full-bleed pages (§2).
4. Verify (§5).

Persian sizing guidance: body 11–12pt, line spacing ≥1.3 (`line: 312+`);
headings need `lineRule: "atLeast"` with generous values — Persian ascenders/
descenders clip in tight exact line heights.

---

## 4.5 Package integrity — "Word says the file is corrupt"

RTL correctness is worthless if Word refuses to open the file at all. A .docx is
a ZIP of XML parts, and a few structural rules decide whether Office accepts it:

| Requirement | Why it matters |
|---|---|
| `[Content_Types].xml` is the FIRST ZIP entry | Word may reject the package outright if it isn't |
| Every part's extension declared in `[Content_Types].xml` | undeclared part = "unreadable content" |
| Every `.rels` Target resolves to a real part | dangling relationship = repair prompt |
| Every XML part well-formed, no control chars (<0x20 except tab/LF/CR) | one stray byte kills the whole document |
| No duplicate part names | only the first wins; Word complains |

**python-docx ships a Word-for-Mac-2011 template — verified, not folklore.**
Every document created with `Document()` inherits these artifacts:

```
word/stylesWithEffects.xml            ← Mac-only part
docProps/thumbnail.jpeg               ← often malformed
xmlns:mo=... in document.xml          ← Mac namespace
<Application>Microsoft Macintosh Word</Application>, <AppVersion>14.0000
<?xml version='1.0' ...?>             ← single quotes, not Office's form
```

These usually open fine, but they are exactly the fingerprint found in files
that Word reports as corrupt on Windows. For anything you hand to a client,
clear them:

```bash
python3 scripts/verify_docx.py out.docx --fix --sanitize
```

`--sanitize` removes the stray parts, strips their references from
`[Content_Types].xml` and the `.rels` files (leaving them would create dangling
relationships — worse than the artifacts), and normalises the XML declarations.
It re-validates afterwards and refuses to hand back a package it just broke.
Measured on a real proposal: 17 parts → 15, content and RTL flags identical,
PDF conversion still clean.

**The nuclear option — LibreOffice round-trip.** LibreOffice parses leniently
and re-serialises into a clean, Office-compliant package, which fixes most
inherited corruption in one step:

```bash
soffice --headless --convert-to docx --outdir <OTHER_dir> input.docx
```

Input and output directories must differ, or soffice silently fails. Caveat:
a round-trip re-renders styles, so re-run the RTL checks afterwards — it can
also drop or alter formatting you set deliberately. Prefer `--sanitize` for
files you generated; keep the round-trip for files that arrive already broken.

**If a file is already corrupt**, work in this order: confirm it starts with the
bytes `PK\x03\x04`; run `verify_docx.py` to name the defective part; try the
LibreOffice round-trip; only then do manual surgery (rebuild the ZIP with
`[Content_Types].xml` first, dropping the offending part and every reference to
it). Never edit the user's original — always work on a copy.

## 5. Verification checklist (run every time)

`python3 scripts/verify_pdf.py output.pdf --expect-font Vazirmatn` automates
these; the manual equivalents:

```bash
# 1. Near-empty pages (orphaned headings / stray breaks)
pdftotext -layout output.pdf check.txt
python3 - <<'EOF'
pages = open('check.txt').read().split('\x0c')
for i, p in enumerate(pages, 1):
    lines = [l.strip() for l in p.split('\n') if l.strip()]
    content = [l for l in lines if not l.isdigit()]   # drop bare page numbers
    if len(content) < 3 and i < len(pages):
        print(f'page {i}: possibly empty ({len(content)} content lines)')
EOF

# 2. Template leaks
grep -iE "undefined|NaN|null" check.txt

# 3. Fonts actually embedded (every row should say your font, emb=yes;
#    any DejaVu/Liberation row = fallback happened somewhere)
pdffonts output.pdf

# 4. Page count sanity
python3 -c "from pypdf import PdfReader; print(len(PdfReader('output.pdf').pages))"
```

Then open the PDF (or render pages to PNG with PyMuPDF and *look*): right
alignment on every page, no orphan headings, no split cards, digits Persian.

---

## 6. python-docx equivalents

python-docx has no first-class RTL API; set the OOXML elements directly.

```python
from docx import Document
from docx.enum.table import WD_TABLE_DIRECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

_PPR_AFTER_BIDI = (
    'w:adjustRightInd', 'w:snapToGrid', 'w:spacing', 'w:ind',
    'w:contextualSpacing', 'w:mirrorIndents', 'w:suppressOverlap', 'w:jc',
    'w:textDirection', 'w:textAlignment', 'w:textboxTightWrap', 'w:outlineLvl',
    'w:divId', 'w:cnfStyle', 'w:rPr', 'w:sectPr', 'w:pPrChange',
)
_RPR_AFTER_SZCS = (
    'w:highlight', 'w:u', 'w:effect', 'w:bdr', 'w:shd', 'w:fitText',
    'w:vertAlign', 'w:rtl', 'w:cs', 'w:em', 'w:lang', 'w:eastAsianLayout',
    'w:specVanish', 'w:oMath',
)
_TRPR_AFTER_CANT_SPLIT = (
    'w:trHeight', 'w:tblHeader', 'w:tblCellSpacing', 'w:jc',
    'w:hidden', 'w:ins', 'w:del', 'w:trPrChange',
)
_TRPR_AFTER_TBL_HEADER = _TRPR_AFTER_CANT_SPLIT[2:]

def _ensure(parent, tag, after):
    """Return existing child <tag> or insert it before the first tag in after."""
    el = parent.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        parent.insert_element_before(el, *after)
    return el

def rtl_paragraph(p):
    """bidi paragraph; leave w:jc unset (bidi default start = visual right),
    or set start explicitly. NEVER set alignment RIGHT on a bidi paragraph."""
    pPr = p._p.get_or_add_pPr()
    _ensure(pPr, 'w:bidi', _PPR_AFTER_BIDI).set(qn('w:val'), '1')
    pPr.get_or_add_jc().set(qn('w:val'), 'start')
    return p

def fa_run(p, text, font='Vazirmatn', size=11, bold=False):
    run = p.add_run(text)
    run.bold = bold
    if bold:
        run.font.cs_bold = True                            # CS bold (after w:b)
    run.font.size = Pt(size)
    run.font.rtl = True                                    # complex-script run
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rFonts.set(qn(attr), font)
    _ensure(rPr, 'w:szCs', _RPR_AFTER_SZCS).set(qn('w:val'), str(int(size * 2)))
    return run

def rtl_table(table):
    table.table_direction = WD_TABLE_DIRECTION.RTL         # first col = visual right

def rtl_section(section):
    sectPr = section._sectPr
    for existing in sectPr.findall(qn('w:bidi')):
        sectPr.remove(existing)
    # ECMA-376 CT_SectPr order; python-docx omits w15 from nsmap, so
    # verify_docx.py --fix handles w15:footnoteColumns when present.
    sectPr.insert_element_before(
        OxmlElement('w:bidi'),
        'w:rtlGutter', 'w:docGrid', 'w:printerSettings', 'w:sectPrChange',
    )

def keep_with_next(p):
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True

def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    _ensure(trPr, 'w:cantSplit', _TRPR_AFTER_CANT_SPLIT)

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    _ensure(trPr, 'w:tblHeader', _TRPR_AFTER_TBL_HEADER)   # CT_OnOffOnly: omitted = enabled
```

Notes that bite in python-docx specifically:
- `w:szCs` matters: without it, complex-script text ignores your size.
- `w:bCs` matters: bold Persian needs it, or only Latin runs embolden.
- The unsplittable-card trick is identical: 1×1 table + `cant_split(row)`.
- Same digits/symbols/verification rules as above — they're format rules,
  not library rules.

### 6.1 Three failures the per-paragraph helpers do NOT fix

Setting bidi on every paragraph you create still leaves three holes, because
Word/LibreOffice pull from `styles.xml` and `numbering.xml`, which python-docx
generates from a Latin default template. All three are verified failures, not
theory: without the fix below, a test document rendered `.1` (Latin digit,
wrong side) for list items, a blue Heading nobody asked for, and pulled DejaVu +
OpenSymbol into the PDF. With it: Persian «۱.», black heading, Vazirmatn only.

**Run this once, right after `Document()`, before adding content:**

```python
from docx.shared import Pt, RGBColor

def persianize_styles(doc, font='Vazirmatn', size=11):
    """Fix the document-wide defaults python-docx inherits from its Latin template.
    Without this: Latin list numbers, Word's blue headings, DejaVu fallback."""
    st = doc.styles['Normal']
    st.font.name = font
    st.font.size = Pt(size)
    st.font.rtl = True
    rPr = st.element.get_or_add_rPr()
    rF = rPr.get_or_add_rFonts()
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rF.set(qn(a), font)                       # cs = the Persian-shaping slot
    _ensure(rPr, 'w:szCs', _RPR_AFTER_SZCS).set(qn('w:val'), str(int(size * 2)))
    # python-docx's template tags complex-script text ar-SA: Persian spell-check
    # and digit shaping need fa-IR.
    _ensure(rPr, 'w:lang', ('w:eastAsianLayout', 'w:specVanish', 'w:oMath')
            ).set(qn('w:bidi'), 'fa-IR')
    _ensure(st.element.get_or_add_pPr(), 'w:bidi', _PPR_AFTER_BIDI)

    # Built-in Heading styles: Persian font, bidi, and NO inherited color.
    # Word's Heading 1-4 default to blue — an accent the user never asked for.
    for i in range(1, 5):
        try:
            h = doc.styles[f'Heading {i}']
        except KeyError:
            continue
        h.font.name = font
        h.font.color.rgb = RGBColor(0, 0, 0)      # neutral; see SKILL.md visual neutrality
        h.font.rtl = True
        hr = h.element.get_or_add_rPr()
        hf = hr.get_or_add_rFonts()
        for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
            hf.set(qn(a), font)
        _ensure(h.element.get_or_add_pPr(), 'w:bidi', _PPR_AFTER_BIDI)
```

**Ready-made alternative:** `scripts/docx_rtl.py` (from persian-skill, MIT) packages the same
rules as importable helpers — `persianize_document(doc)` (styles, `fa-IR`, `szCs`/`bCs` twins,
heading colours removed, section `bidi` in schema order), `add_paragraph(doc, text)` (one run
per script, so a Latin word inside Persian keeps its own direction) and `add_table(doc, rows)`
(with `bidiVisual`). Use it when you don't need the fine control of the snippets above:

```python
import sys; sys.path.insert(0, "scripts")
from docx import Document
from docx_rtl import persianize_document, add_paragraph, add_table
doc = persianize_document(Document())
add_paragraph(doc, "عنوان گزارش", style="Heading 1")
add_paragraph(doc, "متن فارسی با واژهٔ React و Python 3.12.")
add_table(doc, [["نام", "سن"], ["علی", "۳۰"]])
doc.save("out.docx")   # then: python3 scripts/verify_docx.py out.docx
```

`verify_docx.py` validates `w:rtl`, `w:cs`, and `w:szCs` at both run level and style level (`styles.xml`), so documents initialized with `persianize_styles()` pass cleanly without requiring redundant inline properties on every single run.

**Numbered and bulleted lists: do NOT use the built-in list styles.**
`doc.add_paragraph(style='List Number')` writes numbering into `numbering.xml`,
which carries no bidi and renders Latin `1.` on the wrong side; the `List
Bullet` glyph comes from OpenSymbol and drags a fallback font into the PDF.
Number manually instead — the marker becomes a normal Persian run you control:

```python
FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
to_fa = lambda n: str(n).translate(str.maketrans("0123456789", FA_DIGITS))

for i, item in enumerate(items, 1):
    p = rtl_paragraph(doc.add_paragraph())
    fa_run(p, f"{to_fa(i)}.  ")     # ۱.  ۲.  ۳. — stays RTL, right side
    fa_run(p, item)

for item in bullets:
    p = rtl_paragraph(doc.add_paragraph())
    fa_run(p, "•  ")                # • verified in Vazirmatn; ▪ is NOT
    fa_run(p, item)
```
Indent with `p.paragraph_format.right_indent` (RTL side), not `left_indent`.

**Headers and footers are separate XML parts** (`header1.xml`, `footer1.xml`)
and inherit nothing from the body — apply `rtl_paragraph` + `fa_run` to each:

```python
for section in doc.sections:
    for part in (section.header, section.footer):
        for p in part.paragraphs:
            rtl_paragraph(p)
            # rebuild text through fa_run so the cs font/rtl flags exist
```
Page numbers in footers: LibreOffice prints a `PAGE` field in Latin digits
whatever its format switch (`hindiNumbers` included). Set every run of the field
to `Vazirmatn FD` (bundled: Vazirmatn with ASCII digits drawn as Persian) and use
a complex field (`fldChar` begin / `instrText` / separate / result / end),
because LibreOffice drops run formatting inside `w:fldSimple`.
`scripts/docx_rtl.py` does this: `add_page_number(doc.sections[0])`. A reader
without Vazirmatn FD installed sees Latin page numbers and nothing else changes,
so send the PDF when the page numbers matter.

Theme fonts: Word templates and pandoc put `w:asciiTheme`, `w:hAnsiTheme`,
`w:cstheme` and similar attributes on `w:rFonts`. A theme attribute wins over the
named font, so Persian text falls back to the theme's font. Delete every
attribute ending in `theme` (any case) when you set fonts (`docx_rtl.py` does);
`verify_docx.py` reports `w:cs` fonts that cannot draw Persian.

**Confirm the fix in the output, not the code:** `pdffonts out.pdf` must list
your Persian font and nothing else (plus `CambriaMath` when the document has
equations). A `DejaVu` or `OpenSymbol` row on prose means a glyph fell back —
usually a list bullet or a symbol from §1.4. `scripts/verify_pdf.py` flags this
automatically.

---

### 6.2 Reports: contents list, English footnotes, dates, text check

All in `scripts/docx_rtl.py`, tested through LibreOffice:

```python
from docx import Document
from docx_rtl import (persianize_document, add_toc, add_paragraph, fill_paragraph,
                      add_english_footnote, add_page_number, keep_order)
doc = persianize_document(Document())
add_toc(doc)                                          # «فهرست مطالب», Heading 1–3
h = add_paragraph(doc, "یافته‌ها", style="Heading 1")
h.paragraph_format.page_break_before = True           # start the body on a new page
p = add_paragraph(doc, "تحلیل حساسیت")
add_english_footnote(p, "Sensitivity Analysis")       # note at the foot of the page
fill_paragraph(p, " نشان داد که قیمت مهم‌ترین فرض است.")
add_paragraph(doc, "تلفن " + keep_order("۰۲۱-۱۲۳۴۵۶۷۸") + " است.")
add_page_number(doc.sections[0])
doc.save("report.docx")
```

- **Contents list.** Word builds it when the file opens and asks once whether to update the
  fields: tell the user to answer yes. LibreOffice's `--convert-to pdf` does **not** build it, so
  the PDF would show only the placeholder. Make the PDF with
  `python3 scripts/update_toc.py report.docx report.pdf`. Use it for documents with about four
  headings or more; a two-page report doesn't need one.
- **New page after the list:** `page_break_before` on the first body paragraph. A separate paragraph
  that holds a page break leaves a blank page when the contents exactly fill theirs.
- **English footnotes:** at the first use of a term the reader may not know; the numbering restarts
  on each page (`restart_each_page=False` for a template that numbers through).
- **Dates and grouped numbers:** `add_paragraph` keeps «۱۴۰۵/۰۹/۲۹» and «۱۴۰۵-۰۹-۲۹» in order by
  itself. Wrap phone numbers and postal codes with `keep_order()`. Never wrap a range.
- **Did layout change the text?** After moving an approved text into a template:
  `python3 scripts/compare_docx.py approved.docx final.docx` (or `approved.txt`, one paragraph per
  line). It compares paragraphs, table cells and footnotes and ignores styling.

## 7. Equations: LaTeX → native Word OMML (`<m:oMath>`)

Writing raw `$x^2 + y^2 = z^2$` into a Word run leaves literal dollar signs in
the document — Word never auto-compiles `$...$` strings stored in XML. Writing
Unicode math (`x² + y² = z²`) inside an RTL Persian paragraph fails differently:
the bidi algorithm reverses operators and parentheses across the Persian line.

Word's native editable equation format is **OMML** (`<m:oMath>` inline,
`<m:oMathPara>` for display blocks). Bundled `scripts/latex_to_omml.py`
(Python stdlib only) converts LaTeX math — fractions, roots, sums/integrals,
limits, matrices, `cases`, `aligned`, accents, Greek letters, `\mathbb`,
`\mathcal`, and `\text{...}` — directly into valid OMML.

Three RTL rules govern equations in a Persian `.docx`:

1. **Math runs use `Cambria Math` (`ascii`/`hAnsi` only) with `w:rtl="0"`.**
   Otherwise `Normal` style's Persian font and `<w:rtl/>` from `persianize_styles()`
   bleed into the equation. Leaving `w:cs` unset on math runs keeps `verify_docx.py`
   happy unless `\text{...}` actually contains Persian words.
2. **Display equation paragraphs set `<w:bidi w:val="0"/>`.** Because `Normal`
   carries `<w:bidi/>`, an unflagged paragraph inherits RTL direction and can
   mirror the entire formula in RTL-enabled Word installations.
3. **Numbered display equations («(۱)» or «(۲-۱)») use a 3-column borderless
   `cantSplit` RTL table** (`15%` empty visual right | `70%` centered LTR
   `<m:oMathPara>` | `15%` Persian label on the visual left). Mixing an LTR
   formula and an RTL Persian number in one paragraph either loses true
   centering or scrambles parentheses around `(۲-۱)`.

### 7.1 In `python-docx`

```python
from scripts.latex_to_omml import add_inline_math, add_display_math

# Inline equation inside an RTL Persian sentence
p = doc.add_paragraph()
rtl_paragraph(p)
fa_run(p, "ضریب همبستگی از رابطه‌ی ")
add_inline_math(p, r"r = \frac{\sum_{i=1}^{n}(x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum_{i=1}^{n}(x_i - \bar{x})^2 \sum_{i=1}^{n}(y_i - \bar{y})^2}}")
fa_run(p, " محاسبه می‌شود.")

# Centered LTR display equation (unnumbered)
add_display_math(doc, r"\sigma^2 = \frac{1}{n - 1} \sum_{i=1}^{n} (x_i - \bar{x})^2")

# Numbered display equation — builds the 3-col borderless cantSplit RTL table
# Digits in number= or \tag{...} are automatically converted to Persian: "2-1" → "(۲-۱)"
add_display_math(doc, r"\hat{y}_i = \beta_0 + \sum_{j=1}^{p} \beta_j x_{ij} + \varepsilon_i", number="۲-۱")
```

### 7.2 From `docx-js`, templates, or CLI (`--docx`)

If you generate the `.docx` in JavaScript (`docx-js`) or from a template, write
standard LaTeX delimiters in your text runs — `$...$` for inline equations, and
a standalone `$$...$$` paragraph for display equations (add `\tag{۲-۱}` inside
`$$...$$` when you want a numbered 3-column equation row) — then run the
post-processor before `verify_docx.py`:

```bash
python3 scripts/latex_to_omml.py --docx output.docx
python3 scripts/verify_docx.py output.docx --expect-font Vazirmatn --fix --sanitize
```

`verify_docx.py` reports the `<m:oMath>` count and warns if any raw `$...$` or
`\frac{...}` LaTeX leaked into `<w:t>` runs unconverted, or if an
`<m:oMathPara>` paragraph inherited RTL direction without `<w:bidi w:val="0"/>`.
