import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.persian_cleanup import RLM, fix_arrows
from scripts.rtl_output import fix_display, main, report

LRI, PDI = "\u2066", "\u2069"


class TestArrows(unittest.TestCase):
    def test_arrows(self):
        cases = {
            "مقدمه → روش → نتیجه": "مقدمه ← روش ← نتیجه",
            "نسخهٔ قدیم → React": "نسخهٔ قدیم ← React",
            "۱۰ → ۲۰ درصد": "۱۰ ← ۲۰ درصد",
            # Bare numbers swap sides in a right-to-left line; Latin names do not.
            "- `1.9.1` → `1.10.0`: ارتقا": f"- {LRI}`1.9.1` → `1.10.0`{PDI}: ارتقا",
            "نسخهٔ 1.9 → 1.10. تمام": f"نسخهٔ {LRI}1.9 → 1.10{PDI}. تمام",
        }
        for source, expected in cases.items():
            self.assertEqual(fix_arrows(source), expected)
            self.assertEqual(fix_arrows(expected), expected)

    def test_arrows_left_alone(self):
        for text in ("English A → B sentence.", "دستور `a → b` است.", "از React → Vue رفتیم",
                     "- out of the blue → «یک‌دفعه»", "کلید → را بزنید", "```\nالف → ب\n```"):
            self.assertEqual(fix_arrows(text), text)


class TestFences(unittest.TestCase):
    def test_tree_becomes_nested_list(self):
        tree = "```\nپیام کاربر\n├─ گام نخست\n│  └─ زیرگام\n└─ پاسخ مدل\n   └─ آخرین شاخه\n```"
        self.assertEqual(fix_display(tree, fences=True),
                         "- پیام کاربر\n  - گام نخست\n    - زیرگام\n  - پاسخ مدل\n    - آخرین شاخه")

    def test_prose_and_lists(self):
        self.assertEqual(fix_display("```text\nخط اول فارسی.\nخط دوم فارسی.\n```", fences=True),
                         "> خط اول فارسی.  \n> خط دوم فارسی.")
        self.assertEqual(fix_display("```\n۱. یک مورد\n۲. دو مورد\n```", fences=True), "1. یک مورد\n2. دو مورد")

    def test_code_and_default_mode_leave_fences(self):
        code = "```python\n# این یک کامنت فارسی است\ndef f(x):\n    return x + 1\n```"
        self.assertEqual(fix_display(code, fences=True), code)
        prose = "```\nمتن فارسی برای کپی\n```"
        self.assertEqual(fix_display(prose), prose)


class TestCommand(unittest.TestCase):
    TEXT = "React یک کتابخانه است.\n\nمقدمه → روش\n\n```\nمتن فارسی اینجاست\n```\n"

    def test_report(self):
        self.assertEqual([(n, k) for n, k, _ in report(self.TEXT)],
                         [(1, "latin-start"), (3, "arrow"), (5, "fenced-prose")])

    def test_check_and_fix(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "reply.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.TEXT)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--check", path]), 1)
                self.assertEqual(main(["--fix", "--in", path, "--out", path]), 0)
                self.assertEqual(main(["--check", path]), 0)
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), RLM + "React یک کتابخانه است.\n\nمقدمه ← روش\n\n> متن فارسی اینجاست\n")


if __name__ == "__main__":
    unittest.main()
