import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:  # python-docx is a dev-only dependency; the toolkit itself is stdlib-only
    import docx
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
except ImportError:  # pragma: no cover
    docx = None
from scripts.verify_docx import (
    W,
    check,
    check_integrity,
    force_section_bidi,
    read_parts,
    write_parts,
)

_CONTENT_TYPES_XML = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    b'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    b'<Default Extension="xml" ContentType="application/xml"/>'
    b'</Types>'
)
_ROOT_RELS_XML = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    b'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    b'</Relationships>'
)
_DOC_RELS_XML = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    b'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    b'</Relationships>'
)
_STYLES_XML = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    b'<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    b'<w:pPr><w:bidi/></w:pPr>'
    b'<w:rPr><w:rFonts w:cs="Vazirmatn"/><w:szCs w:val="22"/><w:rtl/></w:rPr>'
    b'</w:style>'
    b'</w:styles>'
)


def _make_docx(path, document_xml):
    if isinstance(document_xml, str):
        document_xml = document_xml.encode("utf-8")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES_XML)
        z.writestr("_rels/.rels", _ROOT_RELS_XML)
        z.writestr("word/_rels/document.xml.rels", _DOC_RELS_XML)
        z.writestr("word/styles.xml", _STYLES_XML)
        z.writestr("word/document.xml", document_xml)


def _wrap_body(body_xml, ns_extra="", xml_decl='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'):
    return (
        f'{xml_decl}'
        f'<w:document xmlns:w="{W}"{ns_extra}>'
        f'<w:body>'
        f'<w:p><w:pPr><w:bidi/></w:pPr>'
        f'<w:r><w:rPr><w:rFonts w:cs="Vazirmatn"/><w:szCs w:val="22"/><w:rtl/></w:rPr>'
        f'<w:t>سلام</w:t></w:r></w:p>'
        f'{body_xml}'
        f'</w:body></w:document>'
    ).encode("utf-8")


def _active_sectpr_tags(xml_bytes):
    root = ET.fromstring(xml_bytes)
    sect_tag = f"{{{W}}}sectPr"
    change_tag = f"{{{W}}}sectPrChange"
    parent_map = {child: parent for parent in root.iter() for child in parent}
    out = []
    for sp in root.iter(sect_tag):
        cur = parent_map.get(sp)
        in_change = False
        while cur is not None:
            if cur.tag == change_tag:
                in_change = True
                break
            cur = parent_map.get(cur)
        if not in_change:
            out.append([c.tag.split("}")[-1] for c in sp])
    return out


class TestSectionBidi(unittest.TestCase):
    """Stdlib-only tests for ECMA-376 CT_SectPr <w:bidi> checking and repair."""

    def test_valid_word_libreoffice_order_passes_and_is_noop(self):
        doc_xml = _wrap_body(
            '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440"/>'
            '<w:cols w:space="708"/><w:bidi/><w:docGrid w:linePitch="360"/></w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "valid.docx")
            _make_docx(path, doc_xml)
            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [], f"Unexpected errors: {errors}")
            self.assertIn("sections: 1", notes)
            items = read_parts(path)
            before = items["word/document.xml"]
            self.assertEqual(force_section_bidi(items), 0)
            self.assertEqual(items["word/document.xml"], before)

    def test_valid_full_sectpr_with_headers_textdirection_w15(self):
        ns = (
            ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
            ' xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml"'
        )
        doc_xml = _wrap_body(
            '<w:sectPr>'
            '<w:headerReference w:type="default" r:id="rId2"/>'
            '<w:footerReference w:type="default" r:id="rId3"/>'
            '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440"/>'
            '<w:cols w:space="708"/><w:textDirection w:val="lrTb"/>'
            '<w:bidi/><w:rtlGutter/><w:docGrid w:linePitch="360"/>'
            '<w15:footnoteColumns w:val="1"/>'
            '</w:sectPr>',
            ns_extra=ns,
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "full.docx")
            _make_docx(path, doc_xml)
            errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [])
            items = read_parts(path)
            before = items["word/document.xml"]
            self.assertEqual(force_section_bidi(items), 0)
            self.assertEqual(items["word/document.xml"], before)

    def test_missing_bidi_detected_and_inserted_before_docgrid(self):
        doc_xml = _wrap_body(
            '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440"/>'
            '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "missing.docx")
            _make_docx(path, doc_xml)
            errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertTrue(any("missing enabled <w:bidi/>" in e for e in errors), errors)

            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 1)
            self.assertEqual(
                _active_sectpr_tags(items["word/document.xml"]),
                [["pgSz", "pgMar", "cols", "bidi", "docGrid"]],
            )
            self.assertEqual(force_section_bidi(items), 0)
            write_parts(path, items)
            errors2, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors2, [])

    def test_index0_misplaced_bidi_detected_and_relocated(self):
        doc_xml = _wrap_body(
            '<w:sectPr><w:bidi/><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "index0.docx")
            _make_docx(path, doc_xml)
            errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertTrue(any("out of ECMA-376 CT_SectPr order" in e for e in errors), errors)

            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 1)
            self.assertEqual(
                _active_sectpr_tags(items["word/document.xml"]),
                [["pgSz", "cols", "bidi", "docGrid"]],
            )
            write_parts(path, items)
            self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

    def test_trailing_bidi_after_docgrid_detected_and_relocated(self):
        doc_xml = _wrap_body(
            '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/><w:bidi/></w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "trailing.docx")
            _make_docx(path, doc_xml)
            errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertTrue(any("out of ECMA-376 CT_SectPr order" in e for e in errors), errors)

            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 1)
            self.assertEqual(
                _active_sectpr_tags(items["word/document.xml"]),
                [["pgSz", "cols", "bidi", "docGrid"]],
            )
            write_parts(path, items)
            self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

    def test_duplicate_bidi_detected_and_collapsed(self):
        cases = [
            '<w:sectPr><w:bidi/><w:pgSz w:w="11906"/><w:bidi/><w:docGrid/></w:sectPr>',
            '<w:sectPr><w:pgSz w:w="11906"/><w:bidi/><w:bidi/><w:docGrid/></w:sectPr>',
        ]
        with tempfile.TemporaryDirectory() as td:
            for i, sect in enumerate(cases):
                path = os.path.join(td, f"dup_{i}.docx")
                _make_docx(path, _wrap_body(sect))
                errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
                self.assertTrue(any("duplicate <w:bidi/>" in e for e in errors), errors)

                items = read_parts(path)
                self.assertEqual(force_section_bidi(items), 1)
                self.assertEqual(
                    _active_sectpr_tags(items["word/document.xml"]),
                    [["pgSz", "bidi", "docGrid"]],
                )
                write_parts(path, items)
                self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

    def test_disabled_and_enabled_bidi_val_forms(self):
        with tempfile.TemporaryDirectory() as td:
            for val in ("0", "false", "off"):
                path = os.path.join(td, f"off_{val}.docx")
                _make_docx(
                    path,
                    _wrap_body(f'<w:sectPr><w:pgSz/><w:bidi w:val="{val}"/><w:docGrid/></w:sectPr>'),
                )
                errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
                self.assertTrue(any("missing enabled <w:bidi/>" in e for e in errors), (val, errors))
                items = read_parts(path)
                self.assertEqual(force_section_bidi(items), 1)
                self.assertIn(b"<w:pgSz/><w:bidi/><w:docGrid/>", items["word/document.xml"])
                write_parts(path, items)
                self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

            for idx, frag in enumerate(('<w:bidi w:val="1"/>', '<w:bidi w:val="true"/>', '<w:bidi w:val="on"/>', '<w:bidi></w:bidi>')):
                path = os.path.join(td, f"on_{idx}.docx")
                _make_docx(path, _wrap_body(f'<w:sectPr><w:pgSz/>{frag}<w:docGrid/></w:sectPr>'))
                errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
                self.assertEqual(errors, [], (frag, errors))
                items = read_parts(path)
                before = items["word/document.xml"]
                self.assertEqual(force_section_bidi(items), 0)
                self.assertEqual(items["word/document.xml"], before)

    def test_nontrivial_xml_edge_cases(self):
        # 1. Pretty-printed, '>' inside quotes, comment with fake sectPr, UTF-8 BOM, non-self-closing misplaced bidi
        pretty = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="UTF-8"?>\n'
            b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">\n'
            b'  <w:body>\n'
            b'    <w:p><w:pPr><w:bidi/></w:pPr><w:r><w:rPr><w:rFonts w:cs="Vazirmatn"/><w:szCs w:val="22"/><w:rtl/></w:rPr><w:t>\xd8\xb3\xd9\x84\xd8\xa7\xd9\x85</w:t></w:r></w:p>\n'
            b'    <!-- <w:sectPr><w:pgSz/></w:sectPr> -->\n'
            b'    <w:sectPr w:rsidR="001A2B3C">\n'
            b'      <w:bidi></w:bidi>\n'
            b'      <w:pgSz w:w="11906"/>\n'
            b'      <w:docGrid w:type="default"/>\n'
            b'    </w:sectPr>\n'
            b'  </w:body>\n'
            b'</w:document>\n'
        )
        items = {"word/document.xml": pretty}
        self.assertEqual(force_section_bidi(items), 1)
        self.assertNotIn(b"</w:bidi>", items["word/document.xml"])
        self.assertIn(b"<!-- <w:sectPr><w:pgSz/></w:sectPr> -->", items["word/document.xml"])
        self.assertEqual(_active_sectpr_tags(items["word/document.xml"]), [["pgSz", "bidi", "docGrid"]])
        self.assertEqual(force_section_bidi(items), 0)

        # 2. Self-closing <w:sectPr .../> preserves attributes and '>' inside quotes
        self_closing = _wrap_body('<w:sectPr w:rsidR="001A2B3C"/>')
        items_sc = {"word/document.xml": self_closing}
        self.assertEqual(force_section_bidi(items_sc), 1)
        self.assertIn(b'<w:sectPr w:rsidR="001A2B3C"><w:bidi/></w:sectPr>', items_sc["word/document.xml"])
        self.assertEqual(force_section_bidi(items_sc), 0)

        # 3. Quoted '>' inside attributes on sectPr / sibling
        quoted_gt = (
            f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<w:document xmlns:w="{W}" xmlns:x="urn:x">'
            f'<w:body><w:sectPr x:note="a>b" x:other=\'c>d\'><w:pgSz x:t="1>0"/><w:docGrid/></w:sectPr></w:body>'
            f'</w:document>'
        ).encode("utf-8")
        items_gt = {"word/document.xml": quoted_gt}
        self.assertEqual(force_section_bidi(items_gt), 1)
        self.assertEqual(_active_sectpr_tags(items_gt["word/document.xml"]), [["pgSz", "bidi", "docGrid"]])

        # 4. Alternate namespace prefix (w0:) and default namespace (no prefix)
        alt_pfx = (
            f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<w0:document xmlns:w0="{W}">'
            f'<w0:body><w0:sectPr><w0:pgSz/><w0:docGrid/></w0:sectPr></w0:body>'
            f'</w0:document>'
        ).encode("utf-8")
        items_pfx = {"word/document.xml": alt_pfx}
        self.assertEqual(force_section_bidi(items_pfx), 1)
        self.assertIn(b"<w0:pgSz/><w0:bidi/><w0:docGrid/>", items_pfx["word/document.xml"])
        self.assertEqual(force_section_bidi(items_pfx), 0)

        default_ns = (
            f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<document xmlns="{W}">'
            f'<body><sectPr><pgSz/><docGrid/></sectPr></body>'
            f'</document>'
        ).encode("utf-8")
        items_def = {"word/document.xml": default_ns}
        self.assertEqual(force_section_bidi(items_def), 1)
        self.assertIn(b"<pgSz/><bidi/><docGrid/>", items_def["word/document.xml"])
        self.assertEqual(force_section_bidi(items_def), 0)

    def test_multi_section_document_checks_and_fixes_all_sections(self):
        body = (
            '<w:p><w:pPr><w:bidi/>'
            '<w:sectPr><w:pgSz w:w="11906"/><w:docGrid/></w:sectPr>'
            '</w:pPr></w:p>'
            '<w:sectPr><w:pgSz w:w="16838"/><w:rtlGutter/><w:docGrid/></w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "multi.docx")
            _make_docx(path, _wrap_body(body))
            errors, _, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertIn("sections: 2", notes)
            self.assertTrue(any("2/2 <w:sectPr> missing enabled" in e for e in errors), errors)

            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 2)
            self.assertEqual(
                _active_sectpr_tags(items["word/document.xml"]),
                [["pgSz", "bidi", "docGrid"], ["pgSz", "bidi", "rtlGutter", "docGrid"]],
            )
            write_parts(path, items)
            self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

    def test_track_changes_sectprchange_skipped_and_preceded_by_bidi(self):
        body = (
            '<w:sectPr><w:pgSz w:w="11906"/>'
            '<w:sectPrChange w:id="1" w:author="editor">'
            '<w:sectPr><w:pgSz w:w="12240"/></w:sectPr>'
            '</w:sectPrChange>'
            '</w:sectPr>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "track_changes.docx")
            _make_docx(path, _wrap_body(body))
            errors, _, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertIn("sections: 1", notes)
            self.assertTrue(any("1/1 <w:sectPr> missing enabled" in e for e in errors), errors)

            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 1)
            xml = items["word/document.xml"]
            self.assertIn(b'<w:pgSz w:w="11906"/><w:bidi/><w:sectPrChange', xml)
            # Historical inner <w:sectPr> must remain untouched
            self.assertIn(b'<w:sectPr><w:pgSz w:w="12240"/></w:sectPr></w:sectPrChange>', xml)
            write_parts(path, items)
            self.assertEqual(check(path, expect_fonts=["Vazirmatn"])[0], [])

    def test_byte_preservation_of_unrelated_xml_and_package_integrity(self):
        ns = (
            ' xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"'
            ' xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
            ' mc:Ignorable="w14"'
        )
        decl = "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        body = '<!-- keep me --><w:sectPr><w:pgSz w:w="11906"/><w:docGrid/></w:sectPr>'
        doc_xml = _wrap_body(body, ns_extra=ns, xml_decl=decl)

        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "preserve.docx")
            _make_docx(path, doc_xml)
            items = read_parts(path)
            self.assertEqual(force_section_bidi(items), 1)
            patched = items["word/document.xml"]
            expected = doc_xml.replace(b"<w:docGrid/>", b"<w:bidi/><w:docGrid/>")
            self.assertEqual(patched, expected)

            write_parts(path, items)
            ierr, iwarn = check_integrity(path)
            self.assertEqual(ierr, [])
            self.assertEqual(iwarn, [])
            with zipfile.ZipFile(path) as z:
                self.assertEqual(z.namelist()[0], "[Content_Types].xml")


@unittest.skipIf(docx is None, "python-docx not installed")
class TestVerifyDocx(unittest.TestCase):
    def test_persianize_styles_inheritance(self):
        """Documents with style-level RTL and complex script definitions must inherit properly and pass verify_docx."""
        doc = docx.Document()
        # Set style-level RTL and complex script on Normal style
        st = doc.styles["Normal"]
        st.font.name = "Vazirmatn"
        rPr = st.element.get_or_add_rPr()
        rF = OxmlElement("w:rFonts")
        rF.set(qn("w:cs"), "Vazirmatn")
        rPr.append(rF)
        rPr.append(OxmlElement("w:rtl"))
        rPr.append(OxmlElement("w:szCs"))
        st.element.get_or_add_pPr().append(OxmlElement("w:bidi"))
        # Section bidi in ECMA-376 CT_SectPr order
        doc.sections[0]._sectPr.insert_element_before(
            OxmlElement("w:bidi"),
            "w:rtlGutter",
            "w:docGrid",
            "w:printerSettings",
            "w:sectPrChange",
        )

        doc.add_paragraph("متن تستی با ارثبری از استایل پیشفرض")
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "test_persianize_styles_unit.docx")
            doc.save(path)

            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [], f"Expected 0 errors with style inheritance, got: {errors}")
            self.assertTrue(
                any("styles.xml" in n for n in notes),
                f"Notes should indicate inheritance from styles.xml: {notes}",
            )

    def test_missing_rtl_and_cs(self):
        """Documents lacking RTL and complex-script font at both run and style levels must report hard errors."""
        doc = docx.Document()
        doc.add_paragraph("متن خام بدون هیچ تنظیمی")
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "test_missing_rtl_unit.docx")
            doc.save(path)

            errors, warnings, notes = check(path, expect_fonts=[])
            self.assertTrue(any("no <w:rtl/>" in e for e in errors), "Must report missing <w:rtl/>.")
            self.assertTrue(any("no w:cs" in e for e in errors), "Must report missing w:cs font.")

    def test_rtl_section_insert_element_before(self):
        """python-docx insert_element_before places <w:bidi/> between w:cols and w:docGrid."""
        doc = docx.Document()
        st = doc.styles["Normal"]
        rPr = st.element.get_or_add_rPr()
        rF = OxmlElement("w:rFonts")
        rF.set(qn("w:cs"), "Vazirmatn")
        rPr.append(rF)
        rPr.append(OxmlElement("w:rtl"))
        rPr.append(OxmlElement("w:szCs"))
        st.element.get_or_add_pPr().append(OxmlElement("w:bidi"))

        sectPr = doc.sections[0]._sectPr
        for existing in sectPr.findall(qn("w:bidi")):
            sectPr.remove(existing)
        sectPr.insert_element_before(
            OxmlElement("w:bidi"),
            "w:rtlGutter",
            "w:docGrid",
            "w:printerSettings",
            "w:sectPrChange",
        )
        doc.add_paragraph("متن تستی")
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "test_rtl_section_unit.docx")
            doc.save(path)

            items = read_parts(path)
            self.assertEqual(
                _active_sectpr_tags(items["word/document.xml"]),
                [["pgSz", "pgMar", "cols", "bidi", "docGrid"]],
            )
            self.assertEqual(force_section_bidi(items), 0)
            errors, _, _ = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [], f"Expected 0 errors, got: {errors}")


    def test_raw_latex_warning_in_docx(self):
        """Raw unrendered $...$ LaTeX in text runs must trigger a warning in verify_docx."""
        doc = docx.Document()
        st = doc.styles["Normal"]
        rPr = st.element.get_or_add_rPr()
        rF = OxmlElement("w:rFonts")
        rF.set(qn("w:cs"), "Vazirmatn")
        rPr.append(rF)
        rPr.append(OxmlElement("w:rtl"))
        rPr.append(OxmlElement("w:szCs"))
        st.element.get_or_add_pPr().append(OxmlElement("w:bidi"))
        doc.sections[0]._sectPr.insert_element_before(
            OxmlElement("w:bidi"),
            "w:rtlGutter",
            "w:docGrid",
            "w:printerSettings",
            "w:sectPrChange",
        )

        p = doc.add_paragraph()
        p._p.get_or_add_pPr().append(OxmlElement("w:bidi"))
        p.add_run("طبق رابطه‌ی $E = mc^2$ انرژی محاسبه می‌شود.")
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "test_raw_latex.docx")
            doc.save(path)
            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [])
            self.assertTrue(
                any("raw LaTeX math" in w for w in warnings),
                f"Expected raw LaTeX warning, got: {warnings}",
            )


if __name__ == "__main__":
    unittest.main()
