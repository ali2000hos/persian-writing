#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the chat-output RTL fallback (scripts/rtl_output.py)."""
import io
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.persian_cleanup import fix_bidi, RLM
from scripts.rtl_output import changed_lines

SCRIPT = os.path.join(ROOT, "scripts", "rtl_output.py")


class TestRtlOutput(unittest.TestCase):
    def test_leading_latin_gets_rlm(self):
        self.assertEqual(fix_bidi("React یک کتابخانه است."), RLM + "React یک کتابخانه است.")
        self.assertEqual(fix_bidi("- Docker لازم است."), "- " + RLM + "Docker لازم است.")
        self.assertEqual(fix_bidi("## API چیست؟"), "## " + RLM + "API چیست؟")
        self.assertEqual(fix_bidi("> React یک کتابخانه است."), "> " + RLM + "React یک کتابخانه است.")

    def test_table_cell_only(self):
        out = fix_bidi("| Git | Git برای کنترل نسخه است |")
        self.assertEqual(out, "| Git | " + RLM + "Git برای کنترل نسخه است |")

    def test_persian_lead_untouched(self):
        for text in [
            "کتابخانه‌ی React برای ساخت رابط کاربری است.",
            "این خط فارسی است.",
            "۲۰۲۶ سال خوبی بود.",
            "English only sentence.",
            "The word فارسی means Persian.",
        ]:
            self.assertEqual(fix_bidi(text), text)

    def test_code_and_quotes_untouched(self):
        text = "```js\nconst x = \"React یک کتابخانه است.\";\n```\n\n`React یک کتابخانه است.`\n\nاو گفت: «React یک کتابخانه است.»"
        self.assertEqual(fix_bidi(text), text)

    def test_idempotent(self):
        text = "React یک کتابخانه است.\n- Docker لازم است."
        once = fix_bidi(text)
        self.assertEqual(fix_bidi(once), once)
        self.assertEqual(len(changed_lines(text)), 2)
        self.assertEqual(changed_lines(once), [])

    def test_cli_check_exit_codes(self):
        bad = subprocess.run([sys.executable, "-B", SCRIPT, "--check"], input="React یک کتابخانه است.".encode(),
                             capture_output=True)
        self.assertEqual(bad.returncode, 1)
        good = subprocess.run([sys.executable, "-B", SCRIPT, "--check"], input="کتابخانه‌ی React خوب است.".encode(),
                              capture_output=True)
        self.assertEqual(good.returncode, 0)

    def test_cli_wrap_is_idempotent(self):
        first = subprocess.run([sys.executable, "-B", SCRIPT], input="## API چیست؟".encode(), capture_output=True)
        self.assertEqual(first.stdout.decode(), "## " + RLM + "API چیست؟")
        second = subprocess.run([sys.executable, "-B", SCRIPT], input=first.stdout, capture_output=True)
        self.assertEqual(second.stdout, first.stdout)


if __name__ == "__main__":
    unittest.main()
