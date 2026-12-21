# -*- coding: utf-8 -*-
"""docx_rtl.py - right-to-left Persian Word files with python-docx (optional: pip install python-docx).

From persian-skill by Mojtaba Alehosseini (MIT,
https://github.com/Mojtaba-Alehosseini/persian-skill; see THIRD_PARTY_NOTICES.md), made standalone
for persian-writing. Reference: references/docx-pdf.md. python-docx has no API for right-to-left text, and XML added by hand
easily breaks Word: elements out of schema order, a second w:jc, w:sz without w:szCs (Persian then
ignores the size), w:jc="right" (which Word shows on the LEFT of a right-to-left paragraph). These
helpers write it correctly; verify_docx.py checks the result.

    import sys; sys.path.insert(0, "scripts")   # this skill's scripts folder
    from docx import Document
    from docx_rtl import persianize_document, add_paragraph, add_table

    doc = Document()                          # or Document("their-template.docx")
    persianize_document(doc)                  # Vazirmatn, right-to-left styles and sections
    add_paragraph(doc, "عنوان گزارش", style="Heading 1")
    add_paragraph(doc, "متن فارسی با واژهٔ React و Python 3.12.")
    add_paragraph(doc, "• یک مورد فهرست")     # bullets as text: Word's list numbers are Latin digits
    add_table(doc, [["نام", "سن"], ["علی", "۳۰"]])
    add_page_number(doc.sections[0])         # Persian page numbers (needs Vazirmatn FD installed)
    doc.save("out.docx")                      # then: python3 scripts/verify_docx.py out.docx

Nothing here adds colours or branding: persianize_document removes the template's heading colour.
"""
import re

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def w(tag):
    return "{%s}%s" % (W, tag)


# Schema sequences (ECMA-376 Part 1: CT_PPr, CT_RPr / CT_ParaRPr, CT_SectPr, CT_TblPr).
PPR_ORDER = ("pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
             "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
             "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
             "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
             "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
             "sectPr", "pPrChange")
RPR_ORDER = ("ins", "del", "moveFrom", "moveTo", "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps",
             "smallCaps", "strike", "dstrike", "outline", "shadow", "emboss", "imprint", "noProof",
             "snapToGrid", "vanish", "webHidden", "color", "spacing", "w", "kern", "position", "sz", "szCs",
             "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
             "eastAsianLayout", "specVanish", "oMath", "rPrChange")
SECTPR_ORDER = (("headerReference", "footerReference"), "footnotePr", "endnotePr", "type", "pgSz", "pgMar",
                "paperSrc", "pgBorders", "lnNumType", "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
                "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid", "printerSettings", "sectPrChange")
TBLPR_ORDER = ("tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
               "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar",
               "tblLook", "tblCaption", "tblDescription", "tblPrChange")


def _ranks(order):
    out = {}
    for i, names in enumerate(order):
        for n in names if isinstance(names, tuple) else (names,):
            out[w(n)] = i
    return out


ORDERS = {w("pPr"): _ranks(PPR_ORDER), w("rPr"): _ranks(RPR_ORDER),
          w("sectPr"): _ranks(SECTPR_ORDER), w("tblPr"): _ranks(TBLPR_ORDER)}
FA = "\u0620-\u064a\u066e-\u06d3\u06d5\u06fa-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufefc"
FA_WORD = re.compile("[" + FA + "]+")
LAT_WORD = re.compile("[A-Za-z\u00c0-\u024f]+")


def insert_ordered(parent, el):
    rank = ORDERS.get(parent.tag, {})
    mine, pos = rank.get(el.tag), len(parent)
    if mine is not None:
        for i, c in enumerate(parent):
            r = rank.get(c.tag)
            if r is not None and r > mine:
                pos = i
                break
    parent.insert(pos, el)
    return el



__all__ = ["persianize_document", "add_paragraph", "add_table", "fill_paragraph", "add_page_number"]

_LATIN = "A-Za-z0-9\u00c0-\u024f"
_ARABIC = "\u0600-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufeff"
_ARABIC_LETTERS = "\u0620-\u064a\u066e-\u06d3\u06d5\u06fa-\u06ff\u0750-\u077f"
# In a right-to-left paragraph a Latin run starts and ends with a Latin letter or digit; spaces and
# punctuation around it stay in the right-to-left runs, so Word places them correctly.
_LATIN_SPAN = re.compile("[%s](?:[^%s\n]*[%s])?" % (_LATIN, _ARABIC, _LATIN))
_PERSIAN_SPAN = re.compile("[%s](?:[^%s\n]*[%s])?" % (_ARABIC_LETTERS, _LATIN, _ARABIC_LETTERS))
_HEADING = re.compile(r"^(heading \d|title|subtitle)( char)?$", re.I)


def _child(parent, tag):
    el = parent.find(qn(tag))
    return el if el is not None else insert_ordered(parent, OxmlElement(tag))


def _set_on(parent, tag, value=True):
    el = _child(parent, tag)
    if value:
        el.attrib.pop(qn("w:val"), None)
    else:
        el.set(qn("w:val"), "0")


def _fonts(rpr, font):
    rf = _child(rpr, "w:rFonts")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme"):  # a theme attribute hides the named font
        rf.attrib.pop(qn(a), None)
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), font)


def _cs_twins(rpr):
    """Persian text reads only szCs, bCs and iCs: mirror sz, b and i."""
    for a, b in (("w:sz", "w:szCs"), ("w:b", "w:bCs"), ("w:i", "w:iCs")):
        el = rpr.find(qn(a))
        if el is not None and rpr.find(qn(b)) is None:
            twin = _child(rpr, b)
            if el.get(qn("w:val")) is not None:
                twin.set(qn("w:val"), el.get(qn("w:val")))


def _size(rpr, size_pt):
    for tag in ("w:sz", "w:szCs"):
        _child(rpr, tag).set(qn("w:val"), str(int(round(size_pt * 2))))


def _direction(text, default=True):
    fa, lat = len(FA_WORD.findall(text)), len(LAT_WORD.findall(text))
    if fa and fa >= lat:
        return True
    return False if lat else default


def _segments(text, rtl):
    """Split text into (piece, is_rtl) runs: the other script's spans get their own runs."""
    span = _LATIN_SPAN if rtl else _PERSIAN_SPAN
    out, pos = [], 0
    for m in span.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], rtl))
        out.append((m.group(0), not rtl))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], rtl))
    return out


def persianize_document(doc, font="Vazirmatn", size=None):
    """Make doc's defaults, styles and sections right-to-left Persian, in place; return doc.

    Normal and Heading 1-3: w:bidi, w:rtl, the font on ascii/hAnsi/cs, w:lang w:bidi="fa-IR",
    w:szCs/w:bCs matching w:sz/w:b, and no heading colour. Every style that used a theme font gets
    the named font. Every section gets w:bidi in schema position. size: Normal's size in points."""
    styles = doc.styles.element
    dd = styles.find(qn("w:docDefaults"))
    if dd is None:
        dd = OxmlElement("w:docDefaults")
        styles.insert(0, dd)
    rd = dd.find(qn("w:rPrDefault"))
    if rd is None:
        rd = OxmlElement("w:rPrDefault")
        dd.insert(0, rd)
    rpr = rd.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        rd.append(rpr)
    _fonts(rpr, font)
    _child(rpr, "w:lang").set(qn("w:bidi"), "fa-IR")
    _cs_twins(rpr)

    for srpr in list(styles.iter(qn("w:rPr"))):  # styles, and table styles' conditional formats
        rf = srpr.find(qn("w:rFonts"))
        if rf is not None and any(rf.get(qn(a)) for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme")):
            _fonts(srpr, font)
        _cs_twins(srpr)
    for s in styles.findall(qn("w:style")):
        name_el = s.find(qn("w:name"))
        srpr = s.find(qn("w:rPr"))
        if srpr is not None and name_el is not None and _HEADING.match(name_el.get(qn("w:val"), "")):
            for c in srpr.findall(qn("w:color")):
                srpr.remove(c)

    for style_name in ("Normal", "Heading 1", "Heading 2", "Heading 3"):
        try:
            style = doc.styles[style_name]
        except KeyError:
            continue
        el = style.element
        ppr = el.get_or_add_pPr()
        _set_on(ppr, "w:bidi")
        jc = ppr.find(qn("w:jc"))
        if jc is not None and jc.get(qn("w:val")) in ("right", "end"):
            ppr.remove(jc)
        srpr = el.get_or_add_rPr()
        _fonts(srpr, font)
        _set_on(srpr, "w:rtl")
        _child(srpr, "w:lang").set(qn("w:bidi"), "fa-IR")
        for c in srpr.findall(qn("w:color")):
            srpr.remove(c)
        if size and style_name == "Normal":
            _size(srpr, size)
        _cs_twins(srpr)

    for section in doc.sections:
        _set_on(section._sectPr, "w:bidi")
    return doc


def fill_paragraph(paragraph, text, bold=False, rtl=None):
    """Write text into an (empty) python-docx paragraph: w:bidi on the paragraph (or an explicit
    w:bidi="0" for a Latin paragraph), no w:jc, and one run per script with w:rtl set or cleared."""
    if rtl is None:
        rtl = _direction(text)
    _set_on(paragraph._p.get_or_add_pPr(), "w:bidi", rtl)
    for piece, piece_rtl in _segments(text, rtl):
        run = paragraph.add_run(piece)
        rpr = run._r.get_or_add_rPr()
        if bold:
            _set_on(rpr, "w:b")
            _set_on(rpr, "w:bCs")
        _set_on(rpr, "w:rtl", piece_rtl)
    return paragraph


def add_paragraph(doc, text, style=None, bold=False, rtl=None):
    """Add a right-to-left paragraph to doc (or to a table cell, header or footer).

    rtl=None decides from the words: Persian unless Latin words outnumber the Persian ones; text with
    no letters stays right-to-left. Never sets w:jc: a right-to-left paragraph starts on the right."""
    return fill_paragraph(doc.add_paragraph(style=style), text, bold=bold, rtl=rtl)


def add_table(doc, rows, style="Table Grid", rtl=None):
    """Add a table from a list of rows (lists of strings). A Persian table gets w:bidiVisual, so its
    first column is on the right. style=None for no table style (the default draws grid lines)."""
    rows = [[str(c) for c in r] for r in rows]
    ncols = max((len(r) for r in rows), default=0)
    table = doc.add_table(rows=len(rows), cols=ncols)
    if style:
        try:
            table.style = style
        except (KeyError, ValueError):
            pass
    if rtl is None:
        rtl = _direction(" ".join(c for r in rows for c in r))
    if rtl:
        _set_on(table._tbl.tblPr, "w:bidiVisual")
    for i, row in enumerate(rows):
        for j, text in enumerate(row):
            fill_paragraph(table.cell(i, j).paragraphs[0], text, rtl=_direction(text, default=rtl))
    return table


def add_page_number(section, font="Vazirmatn FD", size_pt=10):
    """Put a centred PAGE field in section's footer that shows Persian digits in Word and
    LibreOffice; return the footer paragraph.

    LibreOffice prints a PAGE field in Latin digits whatever its number-format switch, so every
    run of the field uses Vazirmatn FD, which draws ASCII digits with Persian shapes (bundled in
    assets/fonts/). A complex field (begin / instrText / separate / result / end) is used because
    LibreOffice drops run formatting inside <w:fldSimple>. Technique from the h3sam fork of
    persian-writing (MIT)."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    for r in list(p._p.findall(qn("w:r"))):
        p._p.remove(r)
    ppr = p._p.get_or_add_pPr()
    _set_on(ppr, "w:bidi")
    _child(ppr, "w:jc").set(qn("w:val"), "center")

    def run(child=None, text=""):
        r = p.add_run(text)
        rpr = r._r.get_or_add_rPr()
        _fonts(rpr, font)
        _size(rpr, size_pt)
        if child is not None:
            for t in r._r.findall(qn("w:t")):
                r._r.remove(t)
            r._r.append(child)
        return r

    def fld(kind):
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
        return e

    instr = OxmlElement("w:instrText")
    instr.text = " PAGE "
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    run(fld("begin"))
    run(instr)
    run(fld("separate"))
    run(text="1")
    run(fld("end"))
    return p
