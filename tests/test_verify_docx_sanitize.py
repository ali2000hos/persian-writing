import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.verify_docx import W, check, read_parts, sanitize_package

_CONTENT_TYPES = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    b'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    b'<Default Extension="xml" ContentType="application/xml"/>'
    b'</Types>'
)
_ROOT_RELS = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    b'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    b'</Relationships>'
)
_DOC_RELS = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    b'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    b'</Relationships>'
)
_STYLES = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    b'<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    b'<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    b'<w:pPr><w:bidi/></w:pPr>'
    b'<w:rPr><w:rFonts w:cs="Vazirmatn"/><w:szCs w:val="22"/><w:rtl/></w:rPr>'
    b'</w:style>'
    b'</w:styles>'
)


def _make_docx(path, body_xml, xml_decl=b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', root_rels=_ROOT_RELS):
    doc_xml = (
        xml_decl
        + f'<w:document xmlns:w="{W}"><w:body>{body_xml}<w:sectPr><w:bidi/></w:sectPr></w:body></w:document>'.encode("utf-8")
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("word/_rels/document.xml.rels", _DOC_RELS)
        z.writestr("word/styles.xml", _STYLES)
        z.writestr("word/document.xml", doc_xml)


class TestVerifyDocxSanitizeAndBidiCount(unittest.TestCase):
    """Stdlib-only tests for sanitize_package() reporting and paragraph w:bidi counting."""

    def test_sanitize_clean_double_quoted_is_noop(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "clean.docx")
            _make_docx(path, "<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>سلام</w:t></w:r></w:p>")

            items = read_parts(path)
            before = dict(items)
            self.assertEqual(sanitize_package(items), [])
            self.assertEqual(items, before)

            with open(path, "rb") as fh:
                h0 = hashlib.sha256(fh.read()).hexdigest()
            res = subprocess.run(
                [sys.executable, os.path.join(ROOT, "scripts", "verify_docx.py"), path, "--sanitize"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("no Mac-template artifacts found", res.stdout)
            self.assertNotIn("normalised XML declarations", res.stdout)
            with open(path, "rb") as fh:
                h1 = hashlib.sha256(fh.read()).hexdigest()
            self.assertEqual(h1, h0)

    def test_sanitize_single_quoted_xml_and_idempotency(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "single.docx")
            _make_docx(
                path,
                "<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>سلام</w:t></w:r></w:p>",
                xml_decl=b"<?xml version='1.0' encoding='UTF-8' standalone='yes'?>",
            )
            items = read_parts(path)
            actions1 = sanitize_package(items)
            self.assertEqual(actions1, ["normalised XML declarations to double quotes"])
            self.assertTrue(
                items["word/document.xml"].startswith(
                    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                )
            )
            # Second run must be a no-op
            self.assertEqual(sanitize_package(items), [])

    def test_sanitize_single_quoted_rels_reported(self):
        single_rels = _ROOT_RELS.replace(
            b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            b"<?xml version='1.0' encoding='UTF-8' standalone='yes'?>",
            1,
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "single_rels.docx")
            _make_docx(
                path,
                "<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>سلام</w:t></w:r></w:p>",
                root_rels=single_rels,
            )
            items = read_parts(path)
            self.assertEqual(
                sanitize_package(items),
                ["normalised XML declarations to double quotes"],
            )
            self.assertTrue(
                items["_rels/.rels"].startswith(
                    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                )
            )

    def test_sanitize_drops_only_the_template_thumbnail(self):
        rel = '<Relationship Id="{}" Type="t" Target="{}"/>'
        ns = 'xmlns="http://schemas.openxmlformats.org/package/2006/relationships"'
        items = {
            "docProps/thumbnail.jpeg": b"x",
            "word/media/thumbnail.jpeg": b"y",
            "_rels/.rels": f"<Relationships {ns}>{rel.format('a', 'docProps/thumbnail.jpeg')}</Relationships>".encode(),
            "word/_rels/document.xml.rels":
                f"<Relationships {ns}>{rel.format('b', 'media/thumbnail.jpeg')}</Relationships>".encode(),
        }
        sanitize_package(items)
        self.assertNotIn(b"thumbnail", items["_rels/.rels"])
        self.assertNotIn(b"ns0:", items["_rels/.rels"])
        self.assertIn(b"media/thumbnail.jpeg", items["word/_rels/document.xml.rels"])

    def test_switched_off_rtl_run_is_an_error(self):
        body = ('<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:rPr><w:rtl w:val="0"/></w:rPr>'
                '<w:t>متن فارسی</w:t></w:r></w:p>')
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "off.docx")
            _make_docx(path, body)
            errors, _, _ = check(path, [])
            self.assertTrue(any("switch right-to-left off" in e for e in errors), errors)
            _make_docx(path, body.replace(' w:val="0"', ""))
            errors, _, _ = check(path, [])
            self.assertEqual(errors, [])

    def test_sanitize_unmatched_single_quoted_not_falsely_reported(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "unmatched.docx")
            _make_docx(
                path,
                "<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>سلام</w:t></w:r></w:p>",
                xml_decl=b"<?xml version='1.0' encoding='UTF-8'?>",
            )
            items = read_parts(path)
            before = dict(items)
            self.assertEqual(sanitize_package(items), [])
            self.assertEqual(items, before)

    def test_check_excludes_section_bidi_from_paragraph_count(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "sect_only_bidi.docx")
            _make_docx(
                path,
                "<w:p><w:r><w:t>سلام</w:t></w:r></w:p><w:p><w:r><w:t>دنیا</w:t></w:r></w:p>",
            )
            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [])
            self.assertTrue(any("paragraphs: 2 | w:bidi: 0 |" in n for n in notes), notes)
            self.assertTrue(any("only 0 of ~2 paragraphs carry <w:bidi>" in w for w in warnings), warnings)

    def test_check_excludes_inline_sectpr_and_disabled_bidi(self):
        body = (
            "<w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>یک</w:t></w:r></w:p>"
            '<w:p><w:pPr><w:bidi w:val="1"/></w:pPr><w:r><w:t>دو</w:t></w:r></w:p>'
            "<w:p><w:pPr><w:sectPr><w:bidi/></w:sectPr></w:pPr><w:r><w:t>سه</w:t></w:r></w:p>"
            '<w:p><w:pPr><w:bidi w:val="0"/></w:pPr><w:r><w:t>چهار</w:t></w:r></w:p>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "mixed_bidi.docx")
            _make_docx(path, body)
            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [])
            self.assertTrue(any("paragraphs: 4 | w:bidi: 2 |" in n for n in notes), notes)
            self.assertEqual(warnings, [])

    def test_check_counts_self_closing_paragraphs_and_ignores_false_off(self):
        body = (
            "<w:p/>"
            '<w:p><w:pPr><w:bidi w:val="false"/></w:pPr><w:r><w:t>یک</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:bidi w:val="off"/></w:pPr><w:r><w:t>دو</w:t></w:r></w:p>'
        )
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "self_closing.docx")
            _make_docx(path, body)
            errors, warnings, notes = check(path, expect_fonts=["Vazirmatn"])
            self.assertEqual(errors, [])
            self.assertTrue(any("paragraphs: 3 | w:bidi: 0 |" in n for n in notes), notes)
            self.assertTrue(any("only 0 of ~3 paragraphs carry <w:bidi>" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
