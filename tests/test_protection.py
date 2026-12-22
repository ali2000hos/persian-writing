"""Regression tests for the content-safety hardening of the editor and linter.

The fixtures are the adversarial cases that changed real content before the
hardening: code, URLs, placeholders, quotes, lists, numbers and technical
tokens must come back byte-identical. Positive controls sit beside them so the
protection cannot be "fixed" by simply turning the editor off.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.persian_cleanup import edit_persian, spellcheck, spellcheck_suggestions
from scripts import fa_lint

ZWNJ = "\u200c"
RLM = "\u200f"

PRESERVE = {
    "verbatim": [
        "او گفت: «من 2 كتاب دارم.»",
        "او گفت: «خانه‌ی من».",
        "متن اصلی: «كيف حالك؟»",
        "This is English, right?",
        "English: \"Count 3, stop?\"\nفارسی: سه بار.",
        "او گفت: «دو بار».",
        "ترکیب 👩‍👩‍👦 و 🌱",
    ],
    "markdown": [
        "1. یک\n2. دو",
        "خط اول  \nخط دوم",
        "    print(\"hello?\", 12)\n",
        "```js\nconst x = \"a?\", y=42;",
        "> ```js\n> const key = \"سلام 12?\";\n> ```",
        "لینک [راهنما](../help/42?a=2)",
        "[متن](https://example.org/p(1)/?x=2&y=3)",
        "---\nweight: 20\n---\nمتن",
        "به&zwnj;روز",
        "```js\nconst key = \"سلام 12?\";\n```",
        "متن `print(1)` است.",
        "فرمول $x+2=y$ است.",
    ],
    "technical": [
        "https://example.org/p?q=1",
        "a+12@example.org",
        "IR820170000000201847520003",
        "+98 912 345 6789",
        "0098 912 345 6789",
        "IR82 0540 1026 8002 0817 9090 02",
        "HTTP 404",
        "U+200C",
        "نسخه 1.2.3",
        "v1.2.3-beta.1+build.42",
        "report_123.txt",
        "@user_123",
        "صفحه /api/23?ref=y",
        "[2001:db8::1]:443",
        "192.0.2.1:4040",
        "Python 3.11.4",
    ],
    "i18n": [
        "{0}", "%1$s", "%2$d", "{{count}}", "%1$02d", "%1$.2f", "%.2f",
        "{0:.2f}", "%02d", "%1", "${user_2}", "%(name)03d",
        "{count, plural, =0 {هیچ} one {یک} other {# فایل}}",
        "{gender, select, male {او} other {کاربر}}",
        '<b class="red" data-id="2">برچسب</b>',
        "\\n\\t\\u200c\\\"",
    ],
}

POSITIVE = [
    ("می روم", "می‌روم"),
    ("نمی شود", "نمی‌شود"),
    ("خانه ام", "خانه‌ام"),
    ("کتاب ها", "کتاب‌ها"),
    ("بزرگ ترین", "بزرگ‌ترین"),
    ("سخت تر و پیچیده تر", "سخت‌تر و پیچیده‌تر"),
    ("قیمت 2.5 میلیون", "قیمت ۲٫۵ میلیون"),
    ("مبلغ 5 تومان است.", "مبلغ ۵ تومان است."),
    ("این سؤال درست است, نه؟", "این سؤال درست است، نه؟"),
    ("فرا گرفتن", "فراگرفتن"),
    ("باز گشتن", "بازگشتن"),
    ("کتاب تان را بدهید.", "کتاب‌تان را بدهید."),
]


class TestProtection(unittest.TestCase):
    def test_preservation_fixtures(self):
        for group, values in PRESERVE.items():
            for text in values:
                if group in ("technical", "i18n"):
                    text = "نمونه " + text + " است."
                with self.subTest(group=group, text=text):
                    self.assertEqual(edit_persian(text), text)

    def test_positive_controls_still_fixed(self):
        for text, expected in POSITIVE:
            with self.subTest(text=text):
                self.assertEqual(edit_persian(text), expected)

    def test_idempotent(self):
        for values in PRESERVE.values():
            for text in values:
                out = edit_persian("نمونه " + text + " است.")
                self.assertEqual(edit_persian(out), out, text)

    def test_quotes_never_edited(self):
        text = "او گفت: «می روم خانه ام و كتاب ها را می آورم»."
        self.assertEqual(edit_persian(text), text)

    def test_word_safety(self):
        # A function word plus a following word is not an enclitic.
        for text in ("من یک مان دارم.", "در باز شد.", "کودک در را باز کرد.",
                     "این راه ارزان‌تر و مطمئن است.", "لباس تر را بیاور.",
                     "ماه می میلادی بود.", "خانه\nاش"):
            with self.subTest(text=text):
                self.assertEqual(edit_persian(text), text)

    def test_digits_in_context(self):
        self.assertEqual(edit_persian("English keeps 3 and 4."), "English keeps 3 and 4.")
        self.assertEqual(edit_persian("فارسی 3 و 4 دارد."), "فارسی ۳ و ۴ دارد.")
        self.assertEqual(edit_persian("بیمار 1.5 mg دارو گرفت."), "بیمار 1.5 mg دارو گرفت.")

    def test_spellcheck_only_curated(self):
        # Never guesses from edit distance, never touches numbers or placeholders.
        for text in ("مؤلف این رأی را گفت.", "گُل سرخ", "نمونه %1$s و 5 و {count}"):
            self.assertEqual(spellcheck(text), text)
        # Curated misspelling still applied.
        self.assertEqual(spellcheck("میتوان این کار را کرد."), "می‌توان این کار را کرد.")

    def test_spellcheck_suggestions_never_edit(self):
        self.assertIsInstance(spellcheck_suggestions("کتابی"), list)
        self.assertEqual(spellcheck_suggestions("نمونه %1$s و 1234"), [])


class TestLintHardening(unittest.TestCase):
    def setUp(self):
        fa_lint.ISSUES.clear()

    def kinds(self, text):
        fa_lint.ISSUES.clear()
        fa_lint.check_remaining(text)
        return {i[0] for i in fa_lint.ISSUES}

    def test_new_checks(self):
        self.assertIn("doubled-zwnj", self.kinds("متن" + ZWNJ + ZWNJ + "متن"))
        self.assertIn("invisible-char", self.kinds("متن\u200bمتن"))
        self.assertIn("bidi-control", self.kinds("متن\u202e"))
        self.assertIn("decimal-separator", self.kinds("عدد ۱۲.۵ است."))
        self.assertIn("persian-list-marker", self.kinds("۱. یک مورد"))
        self.assertIn("attached-mi", self.kinds("میشود این کار را کرد."))
        self.assertIn("bidi-arrow", self.kinds("مقدمه → روش"))
        self.assertIn("bidi-arrow", self.kinds("- `1.9.1` → `1.10.0`: ارتقا"))
        self.assertNotIn("bidi-arrow", self.kinds("English A → B sentence."))

    def test_bidi_per_line_not_document(self):
        # A Persian line led by Latin is flagged even in an English document.
        text = "English paragraph first.\nReact یک کتابخانه است."
        self.assertIn("bidi-start", self.kinds(text))
        # An English sentence quoting a Persian word is not.
        self.assertNotIn("bidi-start", self.kinds("The word فارسی means Persian."))
        # A Persian line with an inline code span at the start is still Persian.
        self.assertNotIn("bidi-start", self.kinds("`npm` یک ابزار است."))

    def test_table_cells_checked(self):
        text = "| Git | Git برای کنترل نسخه است |"
        self.assertIn("bidi-start", self.kinds(text))

    def test_machine_tokens_not_digits(self):
        self.assertNotIn("latin-digits", self.kinds("نمونه %1$02d و /api/v2 و 1.2.3."))
        self.assertIn("latin-digits", self.kinds("عدد 12.5 است."))


if __name__ == "__main__":
    unittest.main()
