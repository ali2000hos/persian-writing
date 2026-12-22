#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rtl_output.py — deterministic RTL pass for Persian chat/Markdown output.

Two rendering failures are mechanical, not editorial:

1. A Persian block that opens with a Latin word, bold Latin label, code span or
   Latin digit renders left-to-right on surfaces that choose direction from the
   first strong character. This pass prefixes an invisible RIGHT-TO-LEFT MARK
   (U+200F) after any Markdown marker, leaving code, links, quotations and
   English lines untouched.

2. Persian prose or an ASCII tree inside a fenced code block is always
   left-to-right: code blocks are explicitly LTR in OpenCode Desktop, GitHub and
   most renderers, so no mark inside the fence fixes the alignment. `--fix`
   rewrites a Persian-dominant fence into RTL-safe Markdown: a tree becomes a
   nested list, list-like lines become a list, prose becomes a blockquote.
   Real code fences (Latin-dominant or code syntax) are never touched.

Usage:
    python3 scripts/rtl_output.py --check answer.md   # exit 1 if anything needs work
    python3 scripts/rtl_output.py --fix --in answer.md --out answer.md
    python3 scripts/rtl_output.py --in answer.md --out answer.md   # RLM only
    cat answer.md | python3 scripts/rtl_output.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import List, Tuple

try:
    from scripts.persian_cleanup import fix_bidi
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from persian_cleanup import fix_bidi

_FA_LETTER = re.compile(r"[\u0600-\u06FF]")
_LATIN_LETTER = re.compile(r"[A-Za-z\u00c0-\u024f]")
_FA_WORD = re.compile(r"[\u0600-\u06FF\u200c]+")
_LATIN_WORD = re.compile(r"[A-Za-z\u00c0-\u024f]+")

# Box-drawing glyphs used in ASCII trees (light and heavy variants).
TREE_CHARS = set("├└│─┌┐┘┤┬┼┣┫┳┻╋┃━┏┓┗┛╭╮╰╯")
_TREE_PREFIX = re.compile(r"^[ \t\u00a0" + re.escape("".join(sorted(TREE_CHARS))) + r"]*")
_LIST_MARKER = re.compile(r"^[ \t]*(?:[-*•]|\d+[.)]|[۰-۹]+[.)])[ \t]+")
_FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")
# Fences with these info strings hold prose, not code; a fence tagged with a
# programming language is never rewritten as prose.
_PROSE_LANGS = {"", "text", "txt", "plain", "plaintext", "md", "markdown", "fa", "persian"}
_CODE_LINE = re.compile(
    r"^\s*(?:def|class|function|import|from|return|const|let|var|if|for|while|switch|package|func|#include)\b"
    r"|[;{}]\s*$|=>"
)

# Arrows in RTL prose: the visual flow is right-to-left, so a rightwards arrow
# between two tokens reads backwards ("A → B" shows B → A). A sequence of two
# LTR tokens (Latin words, numbers, code spans) is isolated as a unit with
# LRI…PDI so it keeps its order; any other arrow in a Persian line is flipped
# to point along the RTL reading direction.
LRI = "\u2066"
PDI = "\u2069"
_LTR_TOKEN = r"(?:`[^`\n]+`|[A-Za-z0-9][A-Za-z0-9_.\-]*)"
_ARROW_LTR = re.compile(r"(" + _LTR_TOKEN + r")[ \t]*([→⇒])[ \t]*(" + _LTR_TOKEN + r")")
_ARROW_FIX = {"→": "←", "⇒": "⇐"}


def _protected_ranges(line: str):
    """(start, end) spans of inline code and existing LRI…PDI isolates."""
    ranges = []
    for m in re.finditer(r"`[^`\n]+`", line):
        ranges.append((m.start(), m.end()))
    depth_start = None
    for i, ch in enumerate(line):
        if ch == LRI:
            depth_start = i
        elif ch == PDI and depth_start is not None:
            ranges.append((depth_start, i + 1))
            depth_start = None
    return ranges


def _bare(line: str) -> str:
    """Line with inline code and LRI…PDI isolates blanked out (same length)."""
    chars = list(line)
    for a, b in _protected_ranges(line):
        for k in range(a, b):
            chars[k] = " "
    return "".join(chars)


def _rtl_base(line: str) -> bool:
    """True when the line's first strong letter outside protected spans is Persian."""
    m = re.search(r"[A-Za-z\u0600-\u06FF]", _bare(line))
    return bool(m and _FA_LETTER.match(m.group(0)))


def arrow_is_backwards(line: str) -> bool:
    """A →/⇒ in a context where it points against the logical flow.

    Two cases: the arrow sits between two Persian words (an RTL run reverses
    them in any paragraph), or the line itself starts with a Persian strong
    letter (RTL base), so LTR runs on both sides of the arrow swap places.
    Code spans and explicit LRI…PDI isolates are skipped.
    """
    if "→" not in line and "⇒" not in line:
        return False
    bare = _bare(line)
    rtl = _rtl_base(line)
    for m in re.finditer(r"(\S+)[ \t]*[→⇒][ \t]*(\S+)", bare):
        if rtl or (_FA_LETTER.search(m.group(1)) and _FA_LETTER.search(m.group(2))):
            return True
    return False


def _left_token(line: str, pos: int):
    i = pos
    while i > 0 and line[i - 1] in " \t":
        i -= 1
    if i == 0:
        return None
    if line[i - 1] == "`":
        j = line.rfind("`", 0, i - 1)
        return (j, i) if j != -1 else (i - 1, i)
    j = i
    while j > 0 and not line[j - 1].isspace():
        j -= 1
    return (j, i)


def _right_token(line: str, pos: int):
    i = pos
    while i < len(line) and line[i] in " \t":
        i += 1
    if i >= len(line):
        return None
    if line[i] == "`":
        j = line.find("`", i + 1)
        return (i, j + 1) if j != -1 else (i, i + 1)
    j = i
    while j < len(line) and not line[j].isspace():
        j += 1
    return (i, j)


def fix_arrows_line(line: str) -> str:
    """Fix →/⇒ that read backwards in Persian prose.

    In RTL prose the visual flow is right-to-left, so «A → B» reads B → A. An
    arrow between two LTR units (code spans or Latin/number tokens) in an RTL
    line is isolated with LRI…PDI so the pair keeps its left-to-right order;
    every other backwards arrow is flipped to «←» so it points along the
    reading direction. Code spans, existing isolates and English lines that
    quote Persian are never touched; the result is idempotent.
    """
    if not arrow_is_backwards(line):
        return line
    rtl = _rtl_base(line)
    protected = _protected_ranges(line)

    def inside(pos):
        return any(a <= pos < b for a, b in protected)

    edits = []  # (start, end, replacement)
    covered_until = -1
    for m in re.finditer(r"[→⇒]", line):
        pos = m.start()
        if inside(pos) or pos < covered_until:
            continue
        left = _left_token(line, pos)
        right = _right_token(line, pos + 1)
        if left and right:
            ltxt, rtxt = line[left[0]:left[1]], line[right[0]:right[1]]
            left_ltr = not _FA_LETTER.search(ltxt)
            right_ltr = not _FA_LETTER.search(rtxt)
            if rtl and left_ltr and right_ltr and ("`" in ltxt or "`" in rtxt):
                edits.append((left[0], right[1], LRI + line[left[0]:right[1]] + PDI))
                covered_until = right[1]
                continue
        edits.append((pos, pos + 1, _ARROW_FIX[m.group(0)]))
    for a, b, rep in sorted(edits, key=lambda e: e[0], reverse=True):
        line = line[:a] + rep + line[b:]
    return line


def fix_arrows(text: str) -> str:
    return "\n".join(fix_arrows_line(ln) for ln in text.split("\n"))


def arrow_changes(text: str) -> List[Tuple[int, str, str]]:
    before = text.split("\n")
    after = fix_arrows(text).split("\n")
    return [(i + 1, b, a) for i, (b, a) in enumerate(zip(before, after)) if b != a]


def changed_lines(text: str) -> List[Tuple[int, str, str]]:
    """(1-based line number, before, after) for lines fix_bidi would change."""
    before = text.split("\n")
    after = fix_bidi(text).split("\n")
    return [(i + 1, b, a) for i, (b, a) in enumerate(zip(before, after)) if b != a]


def _persian_dominant(content: str) -> bool:
    """True when the fence's prose is Persian, not code with a few Persian words.

    Same share rule as needs_rlm: Persian is at least a quarter of the letters
    and there are at least as many Persian words as Latin words. A code snippet
    with a Persian comment fails the word-count test.
    """
    fa = len(_FA_LETTER.findall(content))
    latin = len(_LATIN_LETTER.findall(content))
    if not (fa >= 3 and fa * 4 >= fa + latin):
        return False
    fa_words = len(_FA_WORD.findall(content))
    latin_words = len(_LATIN_WORD.findall(content))
    return fa_words >= latin_words


def _is_tree(lines: List[str]) -> bool:
    return any(any(ch in TREE_CHARS for ch in line) for line in lines)


def _tree_to_list(lines: List[str]) -> List[str]:
    """Turn an ASCII tree into nested Markdown list items (depth from the prefix)."""
    out: List[str] = []
    prev_depth = 0
    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            continue
        prefix = _TREE_PREFIX.match(line).group(0)
        body = line[len(prefix):].strip()
        if not body:
            continue
        depth = prefix.count("│") + prefix.count("┃")
        if any(ch in prefix for ch in "├└┣┗╰╭"):
            depth += 1
        if depth > prev_depth + 1:
            depth = prev_depth + 1
        prev_depth = depth
        out.append("  " * depth + "- " + body)
    return out


def _prose_to_markdown(lines: List[str]) -> List[str]:
    """Convert a Persian prose fence to a blockquote or list, keeping line breaks."""
    content = [ln.rstrip() for ln in lines if ln.strip()]
    if not content:
        return []
    if all(_LIST_MARKER.match(ln) for ln in content):
        return ["- " + _LIST_MARKER.sub("", ln).strip() for ln in content]
    out = []
    for i, ln in enumerate(content):
        hard_break = "  " if i < len(content) - 1 else ""
        out.append("> " + ln.strip() + hard_break)
    return out


def persian_fences(text: str) -> List[dict]:
    """Persian-dominant fenced blocks: [{'start', 'end', 'lang', 'kind', 'lines'}]."""
    lines = text.split("\n")
    found: List[dict] = []
    i = 0
    while i < len(lines):
        m = _FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        indent, fence, info = m.group(1), m.group(2), m.group(3).strip()
        j = i + 1
        body: List[str] = []
        while j < len(lines):
            m2 = _FENCE.match(lines[j])
            if m2 and m2.group(2)[0] == fence[0] and len(m2.group(2)) >= len(fence) and not m2.group(3).strip():
                break
            body.append(lines[j])
            j += 1
        if j >= len(lines):
            i += 1
            continue  # unclosed fence: leave it alone
        content = "\n".join(body)
        lang = info.split()[0] if info else ""
        if _persian_dominant(content):
            if _is_tree(body):
                kind = "tree"
            elif lang.lower() in _PROSE_LANGS and not any(_CODE_LINE.search(ln) for ln in body):
                kind = "prose"
            else:
                kind = None
            if kind:
                found.append({
                    "start": i + 1, "end": j + 1, "lang": lang,
                    "kind": kind, "lines": body,
                })
        i = j + 1
    return found


def fix_persian_fences(text: str) -> Tuple[str, int]:
    """Rewrite Persian-dominant fences as RTL-safe Markdown. Returns (text, count)."""
    fences = persian_fences(text)
    if not fences:
        return text, 0
    lines = text.split("\n")
    out: List[str] = []
    pos = 0
    for block in fences:
        start0, end0 = block["start"] - 1, block["end"] - 1
        out.extend(lines[pos:start0])
        if block["kind"] == "tree":
            out.extend(_tree_to_list(block["lines"]))
        else:
            out.extend(_prose_to_markdown(block["lines"]))
        pos = end0 + 1
    out.extend(lines[pos:])
    return "\n".join(out), len(fences)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="rtl_output",
        description="Make Persian Markdown output render right-to-left (RLM + RTL-safe fences).",
    )
    p.add_argument("text", nargs="?", help="Input text. If omitted, read from --in or stdin.")
    p.add_argument("--in", dest="in_path", help="Read input from this file.")
    p.add_argument("--out", dest="out_path", help="Write output to this file (atomic).")
    p.add_argument(
        "--check", action="store_true",
        help="Do not edit; report lines needing RLM and Persian fenced blocks; exit 1 if any.",
    )
    p.add_argument(
        "--fix", action="store_true",
        help="Also rewrite Persian-dominant fenced blocks (trees → nested lists, prose → blockquote).",
    )
    p.add_argument("--json", action="store_true", help="Report findings as JSON (with --check).")
    args = p.parse_args(argv)

    if args.text is not None:
        text = args.text
    elif args.in_path:
        with open(args.in_path, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    fences = persian_fences(text)
    changes = changed_lines(text)
    arrows = arrow_changes(text)
    if args.check:
        payload = {
            "needs_rtl": bool(changes or fences or arrows),
            "lines": [{"line": n, "before": b, "after": a} for n, b, a in changes],
            "arrows": [{"line": n, "before": b, "after": a} for n, b, a in arrows],
            "fences": [
                {"start": f["start"], "end": f["end"], "kind": f["kind"], "lang": f["lang"]}
                for f in fences
            ],
        }
        if args.json:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        else:
            for f in fences:
                sys.stderr.write(
                    "rtl-output: fenced block lines %d-%d holds Persian %s; code fences render LTR "
                    "(use --fix or a Markdown list/blockquote).\n" % (f["start"], f["end"], f["kind"])
                )
            for n, before, _after in changes:
                sys.stderr.write("rtl-output: line %d starts with Latin in Persian prose: %s\n" % (n, before[:120]))
            for n, before, _after in arrows:
                sys.stderr.write("rtl-output: line %d has an arrow that reads backwards in RTL prose: %s\n" % (n, before[:120]))
            if changes or fences or arrows:
                sys.stderr.write(
                    "rtl-output: %d line(s) need an RLM, %d Persian fence(s), %d arrow line(s).\n"
                    % (len(changes), len(fences), len(arrows))
                )
        return 1 if (changes or fences or arrows) else 0

    fixed = text
    if args.fix:
        fixed, _count = fix_persian_fences(fixed)
    fixed = fix_arrows(fixed)
    fixed = fix_bidi(fixed)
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
