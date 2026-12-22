#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rtl_output.py — deterministic RTL pass for Persian chat/Markdown output.

Weak models sometimes open a Persian block with a Latin product name, code
span or number even when the prompt says not to. Most chat surfaces choose a
block's direction from its first strong character, so such a block renders
left-to-right. This script is the mechanical fallback: it prefixes an
invisible RIGHT-TO-LEFT MARK (U+200F) to every Persian-bearing line and table
cell whose first strong character is Latin, after any Markdown marker.

It is intentionally limited to text meant to be read. Code fences, inline
code, URLs, placeholders, quotations and English lines are left untouched.
The output is idempotent. Prefer rewriting the sentence to start with a
Persian word; use this pass when a block must begin with a name or code.

Usage:
    python3 scripts/rtl_output.py --check answer.md   # exit 1 if a mark is needed
    python3 scripts/rtl_output.py --in answer.md --out answer.md
    cat answer.md | python3 scripts/rtl_output.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Tuple

try:
    from scripts.persian_cleanup import fix_bidi
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from persian_cleanup import fix_bidi


def changed_lines(text: str) -> List[Tuple[int, str, str]]:
    """(1-based line number, before, after) for lines fix_bidi would change."""
    before = text.split("\n")
    after = fix_bidi(text).split("\n")
    if len(before) != len(after):
        # fix_bidi never adds lines; guard against a future change.
        return [(i + 1, b, a) for i, (b, a) in enumerate(zip(before, after)) if b != a]
    return [(i + 1, b, a) for i, (b, a) in enumerate(zip(before, after)) if b != a]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="rtl_output",
        description="Prefix RLM to Persian Markdown blocks that start with Latin.",
    )
    p.add_argument("text", nargs="?", help="Input text. If omitted, read from --in or stdin.")
    p.add_argument("--in", dest="in_path", help="Read input from this file.")
    p.add_argument("--out", dest="out_path", help="Write output to this file (atomic).")
    p.add_argument(
        "--check", action="store_true",
        help="Do not edit; report lines that need an RLM and exit 1 if any.",
    )
    p.add_argument("--json", action="store_true", help="Report changed lines as JSON (with --check).")
    args = p.parse_args(argv)

    if args.text is not None:
        text = args.text
    elif args.in_path:
        with open(args.in_path, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    changes = changed_lines(text)
    if args.check:
        payload = {
            "needs_rtl": bool(changes),
            "lines": [{"line": n, "before": b, "after": a} for n, b, a in changes],
        }
        if args.json:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        else:
            for n, before, _after in changes:
                sys.stderr.write("rtl-output: line %d starts with Latin in Persian prose: %s\n" % (n, before[:120]))
            if changes:
                sys.stderr.write(
                    "rtl-output: %d block(s) need an RLM; run rtl_output.py (or rewrite to start with Persian).\n"
                    % len(changes)
                )
        return 1 if changes else 0

    fixed = fix_bidi(text)
    if args.out_path:
        tmp = args.out_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(fixed)
        os.replace(tmp, args.out_path)
    else:
        sys.stdout.write(fixed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
