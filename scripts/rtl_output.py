#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rtl_output.py: make a Persian chat or Markdown reply display right-to-left.

Three display faults are mechanical, so a script can catch them:

1. A Persian block that opens with a Latin word, a code span or a Latin digit
   run is laid out left-to-right. It gets an invisible U+200F after the
   Markdown marker (persian_cleanup.fix_bidi).
2. An arrow in a Persian line points against the reading direction
   (persian_cleanup.fix_arrows).
3. Persian prose or a Persian tree diagram inside a code fence: fences are
   always left-to-right, and no mark changes that. With --fix, a tree becomes a
   nested list, list lines become a list and prose becomes a blockquote. Fences
   that hold real code are never touched. Skip --fix when the fence is there so
   the reader can copy the Persian text.

Usage:
    python3 scripts/rtl_output.py --check reply.md      # report; exit 1 if any
    python3 scripts/rtl_output.py --in reply.md --out reply.md        # 1 and 2
    python3 scripts/rtl_output.py --fix --in reply.md --out reply.md  # all three
    cat reply.md | python3 scripts/rtl_output.py

Python 3.8+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from persian_cleanup import fix_arrows, fix_bidi  # noqa: E402

_FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")
_LIST_ITEM = re.compile(r"^[ \t]*(?:([-*•])|([0-9۰-۹]+)[.)])[ \t]+(?=\S)")
_TREE_PREFIX = re.compile(r"^[ \t\u00a0│┃├└┣┗╰╭─━]*")
_BRANCH = re.compile(r"[├└┣┗╰]")
# Fences with these info strings hold prose; a named language is always code.
_PROSE_LANGS = {"", "text", "txt", "plain", "plaintext", "md", "markdown", "fa", "persian"}
_CODE_LINE = re.compile(
    r"^\s*(?:def|class|function|import|from|return|const|let|var|if|for|while|switch|package|func|#include)\b"
    r"|[;{}]\s*$|=>|^\s*[$#>]\s")


def _is_persian(text: str) -> bool:
    """Persian prose, not code or English with a few Persian words in it."""
    fa = len(re.findall(r"[\u0621-\u06d3]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return (fa >= 3 and fa * 4 >= fa + latin
            and len(re.findall(r"[\u0621-\u06d3\u200c]+", text)) >= len(re.findall(r"[A-Za-z]+", text)))


def persian_fences(text: str) -> List[dict]:
    """Closed fences whose content is Persian prose or a Persian tree (0-based lines)."""
    lines, found, i = text.split("\n"), [], 0
    while i < len(lines):
        m = _FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        end = next((j for j in range(i + 1, len(lines))
                    if re.fullmatch(r"[ \t]*" + m[2][0] + "{%d,}[ \t]*" % len(m[2]), lines[j])), None)
        if end is None:
            break
        body = lines[i + 1:end]
        if _is_persian("\n".join(body)):
            info = m[3].split()
            if any(_BRANCH.search(ln) for ln in body):
                found.append({"start": i, "end": end, "kind": "tree", "indent": m[1], "body": body})
            elif (info[0].lower() if info else "") in _PROSE_LANGS and not any(map(_CODE_LINE.search, body)):
                found.append({"start": i, "end": end, "kind": "prose", "indent": m[1], "body": body})
        i = end + 1
    return found


def _tree_to_list(body: List[str]) -> List[str]:
    out, columns = [], []
    for line in body:
        prefix = _TREE_PREFIX.match(line)[0]
        item = line[len(prefix):].strip()
        if not item:
            continue
        branch = _BRANCH.search(prefix)
        column = branch.start() if branch else -1
        while columns and columns[-1] >= column:
            columns.pop()
        columns.append(column)
        out.append("  " * (len(columns) - 1) + "- " + item)
    return out


def _prose_to_markdown(body: List[str]) -> List[str]:
    if all(_LIST_ITEM.match(ln) for ln in body if ln.strip()):
        return [_LIST_ITEM.sub(lambda m: "- " if m[1] else "%d. " % int(m[2]), ln).rstrip()
                for ln in body if ln.strip()]
    # Two trailing spaces keep the line breaks of the original (verse, addresses).
    return [(">" if not ln.strip() else "> " + ln.strip()
             + ("  " if n + 1 < len(body) and body[n + 1].strip() else "")) for n, ln in enumerate(body)]


def fix_persian_fences(text: str) -> str:
    """Rewrite Persian fences as Markdown that can display right-to-left."""
    lines = text.split("\n")
    for block in reversed(persian_fences(text)):
        convert = _tree_to_list if block["kind"] == "tree" else _prose_to_markdown
        lines[block["start"]:block["end"] + 1] = [block["indent"] + ln for ln in convert(block["body"])]
    return "\n".join(lines)


def fix_display(text: str, fences: bool = False) -> str:
    """Direction marks and arrows, and with `fences` the Persian fences too."""
    return fix_arrows(fix_bidi(fix_persian_fences(text) if fences else text))


def report(text: str) -> List[Tuple[int, str, str]]:
    """(1-based line, kind, line text) for every fault, in line order."""
    lines = text.split("\n")
    marked = fix_bidi(text).split("\n")
    arrows = fix_arrows("\n".join(marked)).split("\n")
    out = [(n, "latin-start", ln) for n, (ln, new) in enumerate(zip(lines, marked), 1) if ln != new]
    out += [(n, "arrow", lines[n - 1]) for n, (a, b) in enumerate(zip(marked, arrows), 1) if a != b]
    out += [(f["start"] + 1, "fenced-" + f["kind"], lines[f["start"]]) for f in persian_fences(text)]
    return sorted(out)


_HELP = {
    "latin-start": "Persian block opens with Latin: start with a Persian word",
    "arrow": "arrow reads backwards in a right-to-left line: use ← or «از … به …»",
    "fenced-prose": "Persian text in a code fence is always left-to-right: use a list or a blockquote",
    "fenced-tree": "Persian tree in a code fence is always left-to-right: use nested lists",
}


def main(argv=None) -> int:
    # Windows consoles and pipes often default to cp1252, which has no Persian.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="rtl_output", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="input file (default: stdin)")
    ap.add_argument("--in", dest="in_path", help="input file")
    ap.add_argument("--out", dest="out_path", help="output file (default: stdout)")
    ap.add_argument("--check", action="store_true", help="report only; exit 1 when something needs work")
    ap.add_argument("--fix", action="store_true", help="also rewrite Persian code fences")
    ap.add_argument("--json", action="store_true", help="with --check: JSON on stdout")
    args = ap.parse_args(argv)

    path = args.in_path or args.file
    if path and path != "-":
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    if args.check:
        found = report(text)
        if args.json:
            print(json.dumps([{"line": n, "kind": k, "text": t} for n, k, t in found], ensure_ascii=False))
        else:
            for n, kind, line in found:
                print(f"L{n} [{kind}] {line.strip()[:100]}\n    {_HELP[kind]}")
        return 1 if found else 0

    fixed = fix_display(text, fences=args.fix)
    if args.out_path:
        with open(args.out_path, "w", encoding="utf-8") as fh:
            fh.write(fixed)
    else:
        sys.stdout.write(fixed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
