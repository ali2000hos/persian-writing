import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import iran_ids as I  # noqa: E402


def make_national_id(prefix9):
    r = sum(int(d) * (10 - i) for i, d in enumerate(prefix9)) % 11
    return prefix9 + str(r if r < 2 else 11 - r)


def make_sheba(bban24_without_check):
    # bban24_without_check: 22 digits; compute the two check digits
    n = int(bban24_without_check + "182700")
    check = 98 - n % 97
    return "IR%02d%s" % (check, bban24_without_check)


def make_card(prefix15):
    for last in "0123456789":
        if I.is_card(prefix15 + last):
            return prefix15 + last
    raise AssertionError


class TestIranIds(unittest.TestCase):
    def test_national_id(self):
        good = make_national_id("008457594")
        self.assertTrue(I.is_national_id(good))
        self.assertTrue(I.is_national_id(I.to_persian_digits(good)))
        bad = good[:9] + str((int(good[9]) + 1) % 10)
        self.assertFalse(I.is_national_id(bad))
        self.assertFalse(I.is_national_id("1111111111"))
        self.assertFalse(I.is_national_id("12345"))

    def test_mobile(self):
        for v in ("09123456789", "+989123456789", "00989123456789", "۰۹۱۲ ۳۴۵ ۶۷۸۹"):
            self.assertEqual(I.mobile_local(v), "09123456789", v)
        self.assertFalse(I.is_mobile("02112345678"))
        self.assertEqual(I.fmt("mobile", "+989123456789"), "۰۹۱۲ ۳۴۵ ۶۷۸۹")

    def test_landline(self):
        self.assertTrue(I.is_landline("021-12345678"))
        self.assertFalse(I.is_landline("09123456789"))

    def test_sheba(self):
        good = make_sheba("0170000000123456789012")
        self.assertTrue(I.is_sheba(good))
        self.assertTrue(I.is_sheba(good[2:]))          # without IR
        self.assertTrue(I.is_sheba(I.to_persian_digits(good[2:])))
        self.assertFalse(I.is_sheba(good[:-1] + str((int(good[-1]) + 1) % 10)))
        self.assertFalse(I.is_sheba("IR12"))

    def test_card(self):
        good = make_card("603799123456789")
        self.assertTrue(I.is_card(good))
        self.assertTrue(I.is_card(" ".join(good[i:i + 4] for i in range(0, 16, 4))))
        self.assertFalse(I.is_card(good[:-1] + str((int(good[-1]) + 1) % 10)))
        self.assertEqual(len(I.fmt("card", good).split()), 4)

    def test_postal_code(self):
        self.assertTrue(I.is_postal_code("12345-67890"))
        self.assertEqual(I.fmt("postal-code", "1234567890"), "۱۲۳۴۵-۶۷۸۹۰")
        self.assertFalse(I.is_postal_code("123456789"))


if __name__ == "__main__":
    unittest.main()
