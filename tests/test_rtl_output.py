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
from scripts.rtl_output import changed_lines, fix_arrows, fix_persian_fences, persian_fences, arrow_is_backwards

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

    def test_persian_tree_fence_becomes_nested_list(self):
        fence = (
            "```\n"
            "پیام کاربر\n"
            "├─ session.hook(\"prompt\")\n"
            "│  └─ افزونهٔ skill-router\n"
            "└─ پاسخ مدل\n"
            "```"
        )
        out, count = fix_persian_fences(fence)
        self.assertEqual(count, 1)
        self.assertNotIn("```", out)
        self.assertNotIn("├", out)
        self.assertEqual(
            out.split("\n"),
            [
                "- پیام کاربر",
                "  - session.hook(\"prompt\")",
                "    - افزونهٔ skill-router",
                "  - پاسخ مدل",
            ],
        )

    def test_persian_prose_fence_becomes_blockquote(self):
        fence = "```text\nخط اول فارسی است.\nخط دوم فارسی است.\n```"
        out, count = fix_persian_fences(fence)
        self.assertEqual(count, 1)
        self.assertEqual(out, "> خط اول فارسی است.  \n> خط دوم فارسی است.")

    def test_real_code_fence_with_persian_comment_untouched(self):
        fence = "```python\n# این یک کامنت فارسی است\ndef f(x):\n    return x + 1\n```"
        out, count = fix_persian_fences(fence)
        self.assertEqual(count, 0)
        self.assertEqual(out, fence)

    def test_check_reports_persian_fence(self):
        r = subprocess.run([sys.executable, "-B", SCRIPT, "--check", "--json"],
                           input="```\nپیام کاربر\n└─ پاسخ مدل\n```".encode(), capture_output=True)
        self.assertEqual(r.returncode, 1)
        import json
        payload = json.loads(r.stdout.decode())
        self.assertTrue(payload["needs_rtl"])
        self.assertEqual(payload["fences"][0]["kind"], "tree")

    def test_fix_cli_is_idempotent(self):
        text = "```\nپیام کاربر\n└─ پاسخ مدل\n```\nReact یک کتابخانه است."
        first = subprocess.run([sys.executable, "-B", SCRIPT, "--fix"], input=text.encode(), capture_output=True)
        out1 = first.stdout.decode()
        self.assertNotIn("```", out1)
        self.assertIn("- پیام کاربر", out1)
        self.assertIn(RLM + "React", out1)
        second = subprocess.run([sys.executable, "-B", SCRIPT, "--fix"], input=out1.encode(), capture_output=True)
        self.assertEqual(second.stdout.decode(), out1)

    def test_arrow_between_persian_words_flips(self):
        self.assertEqual(fix_arrows("مقدمه → روش → نتیجه"), "مقدمه ← روش ← نتیجه")

    def test_arrow_between_latin_code_tokens_is_isolated(self):
        out = fix_arrows("- `1.9.1` → `1.10.0`: سخت‌سازی")
        self.assertEqual(out, "- \u2066`1.9.1` → `1.10.0`\u2069: سخت‌سازی")
        self.assertEqual(fix_arrows(out), out)

    def test_arrows_in_english_and_code_untouched(self):
        for text in ["English A → B sentence.", "`a → b` کد است.", "- out of the blue → «یک‌دفعه»"]:
            self.assertFalse(arrow_is_backwards(text))
            self.assertEqual(fix_arrows(text), text)

    def test_cli_check_reports_arrow(self):
        r = subprocess.run([sys.executable, "-B", SCRIPT, "--check", "--json"],
                           input="مقدمه → روش".encode(), capture_output=True)
        self.assertEqual(r.returncode, 1)
        import json
        payload = json.loads(r.stdout.decode())
        self.assertEqual(len(payload["arrows"]), 1)

    def test_cli_fix_handles_arrow(self):
        r = subprocess.run([sys.executable, "-B", SCRIPT, "--fix"], input="- `1.9.1` → `1.10.0`: ارتقا".encode(),
                           capture_output=True)
        self.assertIn("\u2066`1.9.1` → `1.10.0`\u2069", r.stdout.decode())

    def test_cli_wrap_is_idempotent(self):
        first = subprocess.run([sys.executable, "-B", SCRIPT], input="## API چیست؟".encode(), capture_output=True)
        self.assertEqual(first.stdout.decode(), "## " + RLM + "API چیست؟")
        second = subprocess.run([sys.executable, "-B", SCRIPT], input=first.stdout, capture_output=True)
        self.assertEqual(second.stdout, first.stdout)


if __name__ == "__main__":
    unittest.main()
