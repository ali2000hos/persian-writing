import os
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import compare_docx  # noqa: E402
import lookup  # noqa: E402

try:
    import docx
    import docx_rtl
except ImportError:
    docx = None

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class TestTermBank(unittest.TestCase):
    def test_every_row_has_five_columns_or_fewer_and_no_duplicates(self):
        seen = set()
        with open(os.path.join(ROOT, "scripts", "data", "glossary.tsv"), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("#") or not line.strip():
                    continue
                cols = line.rstrip("\n").split("\t")
                self.assertTrue(2 <= len(cols) <= 5, line)
                self.assertNotIn(cols[0].lower(), seen)
                seen.add(cols[0].lower())
                if len(cols) == 5 and cols[4]:
                    re.compile(cols[4])

    def test_near_concepts_do_not_cross_match(self):
        rows = lookup.load("glossary.tsv")
        hit = {r[0] for r in lookup.find_en(rows, "A pre-feasibility study. A pilot flew home. The IRR is 12%.")}
        self.assertIn("pre-feasibility study", hit)
        self.assertIn("internal rate of return", hit)
        self.assertNotIn("feasibility study", hit)
        self.assertNotIn("pilot", hit)


@unittest.skipIf(docx is None, "python-docx not installed")
class TestReportTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def path(self, name):
        return os.path.join(self.tmp.name, name)

    def build(self, name, word="قیمت", toc=True):
        d = docx_rtl.persianize_document(docx.Document())
        if toc:
            docx_rtl.add_toc(d)
        docx_rtl.add_paragraph(d, "یافته‌ها", style="Heading 1")
        p = docx_rtl.add_paragraph(d, "تحلیل حساسیت")
        docx_rtl.add_english_footnote(p, "Sensitivity Analysis")
        docx_rtl.fill_paragraph(p, " نشان داد که %s مهم است. تاریخ ۱۴۰۵-۰۹-۲۹ است." % word)
        docx_rtl.add_table(d, [["نام", "مقدار"], ["الف", "۳۰"]])
        docx_rtl.add_page_number(d.sections[0])
        d.save(self.path(name))
        return self.path(name)

    def part(self, path, name):
        with zipfile.ZipFile(path) as z:
            return z.read(name).decode("utf-8")

    def test_toc_field_and_settings(self):
        f = self.build("a.docx")
        self.assertIn(' TOC \\o "1-3" \\h \\z \\u ', self.part(f, "word/document.xml"))
        settings = self.part(f, "word/settings.xml")
        self.assertEqual(settings.count("<w:updateFields"), 1)
        self.assertLess(settings.index("<w:updateFields"), settings.index("<w:compat"))

    def test_footnotes_get_unique_ids_and_page_restart(self):
        d = docx_rtl.persianize_document(docx.Document())
        p = docx_rtl.add_paragraph(d, "الف")
        ids = [docx_rtl.add_english_footnote(p, t) for t in ("One", "Two")]
        self.assertEqual(ids, [1, 2])
        d.save(self.path("n.docx"))
        again = docx.Document(self.path("n.docx"))           # an existing footnotes part is extended
        self.assertEqual(docx_rtl.add_english_footnote(again.paragraphs[0], "Three"), 3)
        again.save(self.path("n2.docx"))
        notes = self.part(self.path("n2.docx"), "word/footnotes.xml")
        self.assertTrue(all(t in notes for t in ("One", "Two", "Three")))
        body = self.part(self.path("n2.docx"), "word/document.xml")
        self.assertLess(body.index("<w:footnotePr>"), body.index("<w:pgSz"))
        self.assertEqual(body.count('w:numRestart w:val="eachPage"'), 1)

    def test_dates_keep_their_order(self):
        d = docx.Document()
        mark = docx_rtl.LRM
        for text, expect in (("تاریخ ۱۴۰۵-۰۹-۲۹ است", mark + "۱۴۰۵-۰۹-۲۹" + mark),
                             ("تاریخ ۱۴۰۵/۰۹/۲۹ است", mark + "۱۴۰۵/۰۹/۲۹" + mark)):
            self.assertIn(expect, docx_rtl.add_paragraph(d, text).text)
        self.assertNotIn(mark, docx_rtl.add_paragraph(d, "از ۱۰-۲۰ نفر و ۱۲/۵ درصد").text)
        self.assertNotIn(mark, docx_rtl.add_paragraph(d, "Released on 2026-12-22 in Amsterdam").text)

    def test_verifier_flags_unmarked_hyphen_date_only(self):
        import verify_docx
        d = docx_rtl.persianize_document(docx.Document())
        docx_rtl.add_paragraph(d, "تاریخ ۱۴۰۵-۰۹-۲۹ است")
        d.save(self.path("ok.docx"))
        d.paragraphs[0].runs[0].text = "تاریخ ۱۴۰۵-۰۹-۲۹ است"
        d.save(self.path("bad.docx"))

        def flagged(name):
            return any("hyphenated date" in w for w in verify_docx.check(self.path(name), None)[1])

        self.assertFalse(flagged("ok.docx"))
        self.assertTrue(flagged("bad.docx"))

    def test_compare_ignores_layout_but_not_words(self):
        a, same, changed = self.build("a.docx"), self.build("b.docx", toc=False), self.build("c.docx", "فروش")
        self.assertEqual(compare_docx.differences(compare_docx.read(a), compare_docx.read(same)), [])
        diff = compare_docx.differences(compare_docx.read(a), compare_docx.read(changed))
        self.assertEqual(len(diff), 1)
        self.assertIn("فروش", diff[0][2][0])
        self.assertIn("[پانویس] Sensitivity Analysis", compare_docx.read(a))


if __name__ == "__main__":
    unittest.main()
