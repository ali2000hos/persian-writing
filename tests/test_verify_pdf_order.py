import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from verify_pdf import compare_with_source, word_order_hint  # noqa: E402

SOURCE = ["این یک متن آزمایشی برای بررسی ترتیب حروف است",
          "کتاب‌ها روی میز هستند و باید مرتب شوند"]


class TestLetterOrder(unittest.TestCase):
    def test_forward_text_matches_source(self):
        n_rev, _, n_dec, missing, checked = compare_with_source(SOURCE, SOURCE)
        self.assertEqual(n_rev, 0)
        self.assertGreater(n_dec, 0)
        self.assertEqual(missing, [])

    def test_reversed_text_is_caught(self):
        reversed_pdf = [line[::-1] for line in SOURCE]
        n_rev, example, _, _, _ = compare_with_source(reversed_pdf, SOURCE)
        self.assertGreater(n_rev, 0)
        self.assertIsNotNone(example)

    def test_missing_source_line_reported(self):
        _, _, _, missing, checked = compare_with_source(SOURCE[:1], SOURCE)
        self.assertEqual(len(missing), 1)
        self.assertEqual(checked, 2)

    def test_changed_number_reported(self):
        src = ["مبلغ قرارداد ۱۰۰ میلیون تومان است و در سه قسط پرداخت می‌شود"]
        same = compare_with_source([src[0].replace("۱۰۰", "100")], src)
        self.assertEqual(same[3], [])
        changed = compare_with_source([src[0].replace("۱۰۰", "۹۰۰")], src)
        self.assertEqual(changed[3], src)

    def test_common_words_hint_without_source(self):
        text = " ".join(SOURCE)
        fwd, rev = word_order_hint(text)
        self.assertGreater(fwd, 0)
        self.assertEqual(rev, [])
        fwd_r, rev_r = word_order_hint(" ".join(w[::-1] for w in text.split()))
        self.assertGreaterEqual(len(rev_r), 3)


if __name__ == "__main__":
    unittest.main()
