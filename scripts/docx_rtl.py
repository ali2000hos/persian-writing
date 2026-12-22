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
    add_toc(doc)                             # table of contents; Word fills it when the file opens
    add_english_footnote(paragraph, "Sensitivity Analysis")   # English term at the page foot
    doc.save("out.docx")                      # then: python3 scripts/verify_docx.py out.docx

Nothing here adds colours or branding: persianize_document removes the template's heading colour.
"""
import re

from docx.enum.style import WD_STYLE_TYPE
from docx.opc.constants import CONTENT_TYPE, RELATIONSHIP_TYPE
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from lxml import etree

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



__all__ = ["persianize_document", "add_paragraph", "add_table", "fill_paragraph", "add_page_number",
           "add_toc", "add_english_footnote", "keep_order"]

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


LRM = "\u200e"
_DIGIT = "0-9\u06f0-\u06f9"
_DATE = re.compile(r"(?<![%s/\-\u200e])[%s]{4}([/-])[%s]{1,2}\1[%s]{1,2}(?![%s/\-])" % ((_DIGIT,) * 5))


def keep_order(token):
    """Wrap a number made of groups (date, phone, postal code) in left-to-right marks, so that its
    groups keep their order inside Persian text: keep_order("۰۲۱-۱۲۳۴۵۶۷۸").

    After a Persian letter, digits joined by a hyphen are laid out as separate right-to-left groups
    (Unicode bidi rules W2 and W4), so «۱۴۰۳-۰۹-۰۴» shows as ۰۴-۰۹-۱۴۰۳. Do not use it for a range:
    write «۱۰ تا ۲۰»."""
    return LRM + token.strip(LRM) + LRM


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
    w:bidi="0" for a Latin paragraph), no w:jc, and one run per script with w:rtl set or cleared.
    Numeric dates in a right-to-left paragraph get left-to-right marks (see keep_order)."""
    if rtl is None:
        rtl = _direction(text)
    if rtl:
        text = _DATE.sub(lambda m: keep_order(m.group(0)), text)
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


def _paragraph_style(doc, name, font, size_pt=None):
    """Get or create a right-to-left paragraph style based on Normal, with the given font."""
    try:
        style = doc.styles[name]
    except KeyError:
        style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = doc.styles["Normal"]
    _set_on(style.element.get_or_add_pPr(), "w:bidi")
    rpr = style.element.get_or_add_rPr()
    _fonts(rpr, font)
    if size_pt:
        _size(rpr, size_pt)
    return style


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
    # The font also goes on a paragraph style: in a document with a table of contents, LibreOffice
    # drops the field's own run formatting and the number would come out in Latin digits.
    p.style = _paragraph_style(section._document_part.document, "Persian Page Number", font, size_pt)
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


def _fld_char(kind, dirty=False):
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), kind)
    if dirty:
        e.set(qn("w:dirty"), "true")
    return e


def add_toc(doc, levels="1-3", title="فهرست مطالب", placeholder="برای ساخت فهرست، F9 را بزنید.",
            font="Vazirmatn FD"):
    """Add a table of contents field at the end of doc; return its paragraph.

    Call it where the contents page belongs, before the body. Word builds the list when the file is
    opened (it asks once whether to update the fields); LibreOffice's converter does not, so for a
    PDF made without Word run scripts/update_toc.py first. The title is not a heading style, or it
    would list itself. Start the body with paragraph_format.page_break_before = True on its first
    paragraph: a separate paragraph holding a page break leaves a blank page when the contents
    exactly fill theirs. font: Vazirmatn FD draws page numbers as Persian digits, and with them any
    Latin digit in a heading; pass "Vazirmatn" when headings hold names such as "Python 3"."""
    if title:
        fill_paragraph(doc.add_paragraph(), title, bold=True, rtl=True)
    usable = doc.sections[-1]
    width = int((usable.page_width - usable.left_margin - usable.right_margin) / 635)   # EMU -> twips
    first, last = (int(x) for x in levels.split("-"))
    for level in range(first, last + 1):
        ppr = _paragraph_style(doc, "toc %d" % level, font).element.get_or_add_pPr()
        tabs = _child(ppr, "w:tabs")
        for old in list(tabs):
            tabs.remove(old)
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        tab.set(qn("w:pos"), str(width))
        tabs.append(tab)
        _child(ppr, "w:ind").set(qn("w:left"), str(240 * (level - first)))

    p = doc.add_paragraph()
    _set_on(p._p.get_or_add_pPr(), "w:bidi")
    instr = OxmlElement("w:instrText")
    instr.text = ' TOC \\o "%s" \\h \\z \\u ' % levels
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    for child in (_fld_char("begin", dirty=True), instr, _fld_char("separate")):
        p.add_run()._r.append(child)
    _set_on(p.add_run(placeholder)._r.get_or_add_rPr(), "w:rtl")
    p.add_run()._r.append(_fld_char("end"))

    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        # CT_Settings order: updateFields comes before these.
        settings.insert_element_before(
            update, "w:hdrShapeDefaults", "w:footnotePr", "w:endnotePr", "w:compat", "w:docVars",
            "w:rsids", "m:mathPr", "w:attachedSchema", "w:themeFontLang", "w:clrSchemeMapping",
            "w:doNotIncludeSubdocsInStats", "w:shapeDefaults", "w:decimalSymbol", "w:listSeparator")
    return p


_EMPTY_NOTES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:footnotes xmlns:w="%s">'
    '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>'
    '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:continuationSeparator/></w:r>'
    '</w:p></w:footnote></w:footnotes>' % W).encode("utf-8")


def add_english_footnote(paragraph, term, font="Vazirmatn", marker_font="Vazirmatn FD", size_pt=9,
                         restart_each_page=True):
    """Add a footnote with an English term after the paragraph's last run; return the note's id.

    The Persian academic habit: the Persian term in the text, its English at the foot of the page.
    The note is a left-to-right paragraph; its number in the text uses Vazirmatn FD, so it shows a
    Persian digit. Numbering restarts on every page unless restart_each_page is False. For a term in
    mid-sentence, add the text up to the term, then the note, then the rest with
    paragraph.add_run() or fill_paragraph(paragraph, rest)."""
    term = " ".join(term.split())
    if not term:
        raise ValueError("the footnote needs a term")
    main = paragraph.part
    part = next((r.target_part for r in main.rels.values()
                 if r.reltype == RELATIONSHIP_TYPE.FOOTNOTES), None)
    if part is None:
        part = Part(PackURI("/word/footnotes.xml"), CONTENT_TYPE.WML_FOOTNOTES, _EMPTY_NOTES, main.package)
        main.relate_to(part, RELATIONSHIP_TYPE.FOOTNOTES)
    notes = parse_xml(part.blob)
    note_id = max([0] + [int(n.get(qn("w:id"))) for n in notes]) + 1

    note, p = OxmlElement("w:footnote"), OxmlElement("w:p")
    note.set(qn("w:id"), str(note_id))
    ppr = OxmlElement("w:pPr")
    p.append(ppr)
    _set_on(ppr, "w:bidi", False)
    for tag in ("w:footnoteRef", None):
        r, rpr = OxmlElement("w:r"), OxmlElement("w:rPr")
        r.append(rpr)
        _fonts(rpr, font)
        _size(rpr, size_pt)
        _set_on(rpr, "w:rtl", False)
        if tag:
            _child(rpr, "w:vertAlign").set(qn("w:val"), "superscript")
            r.append(OxmlElement(tag))
        else:
            t = OxmlElement("w:t")
            t.text = " " + term
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            r.append(t)
        p.append(r)
    note.append(p)
    notes.append(note)
    part._blob = etree.tostring(notes, xml_declaration=True, encoding="UTF-8", standalone=True)

    marker = paragraph.add_run()._r
    rpr = marker.get_or_add_rPr()
    _fonts(rpr, marker_font)
    _child(rpr, "w:vertAlign").set(qn("w:val"), "superscript")
    _set_on(rpr, "w:rtl")
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:id"), str(note_id))
    marker.append(ref)

    if restart_each_page:
        for section in main.document.sections:
            props = _child(section._sectPr, "w:footnotePr")
            if props.find(qn("w:numRestart")) is None:
                restart = OxmlElement("w:numRestart")
                restart.set(qn("w:val"), "eachPage")
                props.append(restart)
    return note_id
