"""The scripts must work when the locale encoding is not UTF-8 (issues #15, #16)."""
import glob
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
TEXT = "سلام، این یک متن آزمایشی فارسی است."


def run(name, *args, stdin="", **env):
    full = dict(os.environ, PYTHONUTF8="0", PYTHONIOENCODING="cp1252")
    full.update(env)
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, name), *args],
                          input=stdin.encode("utf-8"), capture_output=True, env=full, timeout=120)


class TestConsoleEncoding(unittest.TestCase):
    def test_help(self):
        for path in sorted(glob.glob(os.path.join(SCRIPTS, "*.py"))):
            name = os.path.basename(path)
            if name in ("docx_rtl.py", "build_universal.py"):  # a library, and one that takes no options
                continue
            with self.subTest(script=name):
                result = run(name, "--help")
                self.assertNotIn(b"UnicodeEncodeError", result.stderr)
                (result.stdout + result.stderr).decode("utf-8")

    def test_persian_through_stdin_and_stdout(self):
        fixed = run("fa_lint.py", "--fix", "-", stdin="قیمت ۱,۲۵۰,۰۰۰ تومان است.\n")
        self.assertEqual(fixed.stdout.decode("utf-8").splitlines(), ["قیمت ۱٬۲۵۰٬۰۰۰ تومان است."])
        edited = run("persian_cleanup.py", "--edit", stdin="او می رود\n")
        self.assertEqual(edited.stdout.decode("utf-8").strip(), "او می\u200cرود")
        reply = run("rtl_output.py", stdin="مقدمه → روش\n")
        self.assertEqual(reply.stdout.decode("utf-8").strip(), "مقدمه ← روش")

    @unittest.skipIf(os.name == "nt", "uses a shell script in place of pdftotext")
    def test_pdf_text_is_decoded_as_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "out.txt"), "w", encoding="utf-8") as fh:
                fh.write(TEXT + "\n\f")
            tool = os.path.join(d, "pdftotext")
            with open(tool, "w") as fh:
                # Like Xpdf's pdftotext: without -enc UTF-8 there is no Persian in the output.
                fh.write('#!/bin/sh\ncase "$*" in *"-enc UTF-8"*) cat "%s/out.txt";; *) echo "?";; esac\n' % d)
            os.chmod(tool, os.stat(tool).st_mode | stat.S_IXUSR)
            code = ("import sys; sys.path.insert(0, %r); import verify_pdf; "
                    "print(ascii(verify_pdf.extract_pages('x.pdf')))" % SCRIPTS)
            env = dict(os.environ, PATH=d + os.pathsep + os.environ["PATH"], PYTHONUTF8="0",
                       PYTHONCOERCECLOCALE="0", LC_ALL="C")
            result = subprocess.run([sys.executable, "-c", code], capture_output=True, env=env, timeout=60)
            self.assertEqual(result.stdout.decode().strip(), ascii([TEXT + "\n"]), result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
