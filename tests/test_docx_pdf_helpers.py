import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

try:  # python-docx is a dev-only dependency; the toolkit itself is stdlib-only
    import docx
    from docx.oxml.ns import qn
    from docx.shared import Pt
except ImportError:  # pragma: no cover
    docx = None


def _load_doc_helpers():
    md_path = os.path.join(ROOT, "references", "docx-pdf.md")
    with open(md_path, "r", encoding="utf-8") as fh:
        md = fh.read()
    blocks = re.findall(r"```python\n(.*?)\n```", md, re.S)
    ns = {}
    for block in blocks:
        if "def rtl_paragraph(" in block or "def persianize_styles(" in block:
            exec(block, ns)
    return ns


def _child_tags(el):
    return [c.tag.split("}")[-1] for c in el]


@unittest.skipIf(docx is None, "python-docx not installed")
class TestDocxPdfHelpers(unittest.TestCase):
    """Validate the python-docx snippets in references/docx-pdf.md §6 and §6.1."""

    @classmethod
    def setUpClass(cls):
        cls.helpers = _load_doc_helpers()

    def test_rtl_paragraph_returns_paragraph_and_orders_ppr(self):
        doc = docx.Document()
        p = doc.add_paragraph()
        ret = self.helpers["rtl_paragraph"](p)
        self.assertIs(ret, p)

        # Chained usage from §6.1 list examples must work without AttributeError
        p2 = self.helpers["rtl_paragraph"](doc.add_paragraph())
        self.helpers["fa_run"](p2, "سلام")

        self.helpers["keep_with_next"](p)
        pPr = p._p.pPr
        self.assertEqual(_child_tags(pPr), ["keepNext", "keepLines", "bidi", "jc"])
        self.assertEqual(pPr.find(qn("w:bidi")).get(qn("w:val")), "1")
        self.assertEqual(pPr.find(qn("w:jc")).get(qn("w:val")), "start")

    def test_fa_run_rpr_schema_order(self):
        doc = docx.Document()
        p = doc.add_paragraph()
        run = self.helpers["fa_run"](p, "سلام دنیا", font="Vazirmatn", size=12, bold=True)
        rPr = run._r.rPr
        self.assertEqual(_child_tags(rPr), ["rFonts", "b", "bCs", "sz", "szCs", "rtl"])
        self.assertEqual(rPr.find(qn("w:rFonts")).get(qn("w:cs")), "Vazirmatn")
        self.assertEqual(rPr.find(qn("w:szCs")).get(qn("w:val")), "24")

    def test_rtl_table_tblpr_schema_order(self):
        doc = docx.Document()
        table = doc.add_table(rows=1, cols=2)
        self.helpers["rtl_table"](table)
        self.helpers["rtl_table"](table)
        self.assertEqual(_child_tags(table._tbl.tblPr), ["bidiVisual", "tblW", "tblLook"])

    def test_row_helpers_trpr_schema_order(self):
        doc = docx.Document()
        table = doc.add_table(rows=1, cols=2)
        row = table.rows[0]
        row.height = Pt(20)
        self.helpers["repeat_header"](row)
        self.helpers["cant_split"](row)
        # Idempotency check
        self.helpers["repeat_header"](row)
        self.helpers["cant_split"](row)
        trPr = row._tr.trPr
        self.assertEqual(_child_tags(trPr), ["cantSplit", "trHeight", "tblHeader"])
        tbl_header = trPr.find(qn("w:tblHeader"))
        self.assertNotIn(qn("w:val"), tbl_header.attrib)

    def test_persianize_styles_order_and_idempotency(self):
        doc = docx.Document()
        self.helpers["persianize_styles"](doc, font="Vazirmatn", size=11)
        self.helpers["persianize_styles"](doc, font="Vazirmatn", size=11)

        normal_rpr = doc.styles["Normal"].element.rPr
        normal_tags = _child_tags(normal_rpr)
        for tag in ("rFonts", "sz", "szCs", "rtl"):
            self.assertEqual(normal_tags.count(tag), 1, (tag, normal_tags))
        self.assertLess(normal_tags.index("rFonts"), normal_tags.index("sz"))
        self.assertLess(normal_tags.index("sz"), normal_tags.index("szCs"))
        self.assertLess(normal_tags.index("szCs"), normal_tags.index("rtl"))
        self.assertEqual(_child_tags(doc.styles["Normal"].element.pPr).count("bidi"), 1)

        for i in range(1, 5):
            h = doc.styles[f"Heading {i}"]
            ppr_tags = _child_tags(h.element.pPr)
            self.assertEqual(ppr_tags.count("bidi"), 1, (i, ppr_tags))
            self.assertLess(ppr_tags.index("keepLines"), ppr_tags.index("bidi"))
            self.assertLess(ppr_tags.index("bidi"), ppr_tags.index("spacing"))
            self.assertLess(ppr_tags.index("bidi"), ppr_tags.index("outlineLvl"))
            rpr_tags = _child_tags(h.element.rPr)
            self.assertEqual(rpr_tags.count("rFonts"), 1, (i, rpr_tags))
            self.assertEqual(rpr_tags.count("rtl"), 1, (i, rpr_tags))


if __name__ == "__main__":
    unittest.main()
