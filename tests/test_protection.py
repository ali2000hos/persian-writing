"""Machine-readable text must survive the editorial pass byte for byte."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.fa_lint import ISSUES, check_remaining, protect_regions
from scripts.persian_cleanup import edit_persian, fix_bidi, spellcheck, spellcheck_suggestions

TOKENS = [
    "https://example.org/p?q=1", "+98 912 345 6789", "نسخه 1.2.3", "v1.2.3-beta.1+build.42",
    "report_123.txt", "docs/v2/3.html", "/api/23?ref=y", "user_1", "192.0.2.1:4040",
    "{0}", "{0:.2f}", "{{count}}", "${user_2}", "{% if x == 1 %}", "%1$s", "%1$02d", "%.2f", "%(name)03d",
    "{count, plural, =0 {هیچ} one {1 فایل} other {# فایل}}", "&#8204;", "متن[^1]",
]
BLOCKS = [
    "1. یک\n2. دو",
    "```js\nconst x = \"سلام 12?\", y=42;",
    "> ```js\n> const key = \"سلام 12?\";\n> ```",
    "---\ntitle: \"متن 2\"\ntags:\n  - یک, دو\n---\nمتن",
    "[متن](docs/a_1.md \"عنوان 2\")",
    "[متن](https://example.org/p(1)/?x=2&y=3)",
    "[متن][1]\n\n[1]: ../a/1.md \"عنوان 2\"",
    "به&zwnj;روز",
    "This is English, right? Count 3; ok",
    "او گفت: «Count 3, stop?»",
]


class TestProtection(unittest.TestCase):
    def test_unchanged(self):
        for text in BLOCKS + [f"نمونه {t} است." for t in TOKENS]:
            with self.subTest(text=text):
                self.assertEqual(edit_persian(text), text)

    def test_prose_is_still_edited(self):
        for text, expected in {
            "رشد 50% در سال": "رشد ۵۰% در سال",
            "از React, Vue و 3 ابزار?": "از React، Vue و ۳ ابزار؟",
            '"متن" React 3 "متن"': "«متن» React ۳ «متن»",
            "تاریخ 1404.9.29": "تاریخ ۱۴۰۴.۹.۲۹",
            "1. مورد 2, 3": "1. مورد ۲، ۳",
            "[^1]: توضیح 2": "[^1]: توضیح ۲",
            "[متن 2](a.md) و 3": "[متن ۲](a.md) و ۳",
            "---\n\nمتن 2\n\n---\n\nمتن 3": "---\n\nمتن ۲\n\n---\n\nمتن ۳",
        }.items():
            with self.subTest(text=text):
                self.assertEqual(edit_persian(text), expected)

    def test_words_that_look_like_prefixes_and_suffixes(self):
        for text in ("ماه می میلادی بود.", "۵ می در تهران", "لباس تر را بیاور.", "من یک مان دارم."):
            self.assertEqual(edit_persian(text), text)
        self.assertEqual(edit_persian("ماه می رود و کتاب ها و خانه مان"), "ماه می‌رود و کتاب‌ها و خانه‌مان")

    def test_spellcheck_never_guesses(self):
        text = "مؤلف این رأی را در 5 بخش نوشت"
        self.assertEqual(spellcheck(text), text)
        self.assertEqual(spellcheck("لطفا میتوان رفت"), "لطفاً می‌توان رفت")
        self.assertEqual(spellcheck_suggestions("مؤلف این متتن"), [("متتن", "متن")])

    def test_long_latin_name_in_a_persian_question(self):
        self.assertNotEqual(fix_bidi("Kubernetes چیست؟"), "Kubernetes چیست؟")
        self.assertEqual(fix_bidi("The word فارسی means Persian."), "The word فارسی means Persian.")

    def test_linter_agrees(self):
        def kinds(source):
            ISSUES.clear()
            masked, tokens = protect_regions(source)
            check_remaining(masked, tokens)
            return {i[0] for i in ISSUES}
        self.assertEqual(kinds("1. ماه می میلادی و لباس تر\n2. فایل report_123.txt و %1$02d"), set())
        self.assertIn("bidi-arrow", kinds("مقدمه → روش"))
        ISSUES.clear()


if __name__ == "__main__":
    unittest.main()
