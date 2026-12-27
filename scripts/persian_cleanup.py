#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
persian_cleanup.py
==================

A self-contained Persian-text cleanup, normalization, and editorial toolkit
that merges two open-source projects:

* **paknevis** (https://github.com/afshin-ir/paknevis) — a LibreOffice macro
  for conservative Persian copy-editing: ZWNJ fixing for verbs / suffixes /
  possessives, Arabic→Persian character mapping, English→Persian punctuation
  and digits, ezafe kasre fixing, ellipsis fixing, repeated punctuation
  collapsing, and dictionary-assisted spell-checking.

* **davat** (https://github.com/mh-salari/davat) — a Python library for
  aggressive Persian-text cleaning: link / mention / hashtag / emoji /
  markdown removal, multi-script stripping, extra-space collapsing, and a
  composable pipeline (`clean()` + `PERSIAN_STEPS` / `MINIMAL_STEPS`).

Design goals
------------
* **Zero external dependencies** — only Python 3.8+ and the standard library.
* **Both APIs available** — call `clean()` (davat-style aggressive pipeline)
  or `edit_persian()` (paknevis-style conservative editorial pass), or any
  individual function.
* **CLI-friendly** — every function is reachable from the command line so an
  AI agent can shell out without writing Python.
* **Idempotent** — running `edit_persian()` twice gives the same output as
  running it once.

Usage as a Python module
------------------------
    from persian_cleanup import (
        clean, edit_persian, normalize_persian, convert_digits,
        remove_links, remove_mentions, remove_hashtags, remove_emojis,
        remove_markdown, remove_punctuations, fix_multiple_punctuations,
        remove_ellipsis, strip_characters, remove_extra_spaces,
        fix_zwnj_verbs, fix_zwnj_suffixes, fix_zwnj_possessives,
        fix_arabic_chars, fix_persian_punctuation,
        fix_punctuation_spacing, fix_ezafe, fix_ellipsis,
        fix_repeated_punctuation, spellcheck,
        PERSIAN_STEPS, MINIMAL_STEPS, EDITOR_STEPS,
    )

Usage from CLI
--------------
    # Full aggressive clean (davat PERSIAN_STEPS)
    python3 persian_cleanup.py "متنی برای پاکسازی"

    # Paknevis-style editorial pass (conservative)
    python3 persian_cleanup.py --edit "می رود و خانه اش و 123 و ?"

    # Single function
    python3 persian_cleanup.py --fn convert_digits --to fa "123"
    python3 persian_cleanup.py --fn remove_links "سلام https://x.com"

    # Custom pipeline (comma-separated)
    python3 persian_cleanup.py --steps "remove_links,remove_emojis,normalize_persian" "..."

    # Read input from file, write output to file
    python3 persian_cleanup.py --edit --in input.txt --out output.txt

    # JSON output (also reports which steps were applied)
    python3 persian_cleanup.py --edit --json "..."
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from functools import lru_cache
from functools import partial
from typing import Callable, Iterable, List, Optional, Sequence, Union

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

__version__ = "2.1.1"  # keep in sync with SKILL.md and .claude-plugin/plugin.json

# Zero-Width Non-Joiner (نیم‌فاصله) — the heart of Persian typography
ZWNJ = "\u200c"

# Persian digit map (Western Arabic → Persian)
FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
EN_DIGITS = "0123456789"
AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"

_EN_TO_FA = {ord(e): f for e, f in zip(EN_DIGITS, FA_DIGITS)}
_AR_TO_FA = {ord(a): f for a, f in zip(AR_DIGITS, FA_DIGITS)}
_FA_TO_EN = {ord(f): e for f, e in zip(FA_DIGITS, EN_DIGITS)}

# Arabic characters that have canonical Persian equivalents
# Note: أ and ؤ are standard in Persian orthography (مؤلف، تأکید، سؤال)
# and must NOT be stripped of hamza.
_ARABIC_TO_PERSIAN = {
    ord("ي"): "ی",  # Arabic yeh → Persian yeh
    ord("ك"): "ک",  # Arabic kaf → Persian kaf
    ord("إ"): "ا",  # Arabic alef with hamza below → alef
    ord("آ"): "آ",
    ord("ة"): "ه",  # ta marbuta → heh
    ord("ٰ"): "",    # superscript alef
}

# Persian diacritics (harakat) — removed by normalize_persian()
_DIACRITICS = (
    "\u064b",  # fathatan
    "\u064c",  # dammatan
    "\u064d",  # kasratan
    "\u064e",  # fatha
    "\u064f",  # damma
    "\u0650",  # kasra
    "\u0651",  # shadda
    "\u0652",  # sukun
    "\u0653",  # maddah above
    "\u0654",  # hamza above
    "\u0655",  # hamza below
    "\u0670",  # superscript alef
    "\u0640",  # tatweel/keshide
)

# English → Persian punctuation
_PUNCT_TO_FA = {
    "?": "؟",
    ";": "؛",
    ",": "،",
    '"': None,  # handled separately for paired guillemets
}

# Common Persian verb prefixes that take ZWNJ
_VERB_PREFIXES = ("می", "نمی", "بر", "باز", "بی", "می\u200c")  # last one is already-correct

# Match complete pairs. Combining every prefix with every stem would turn
# ordinary phrases such as «در را باز کرد» into a single verb.
_COMPOUND_VERB = re.compile(
    r"\b(?:فرا[ \t]+(?:گرفتن|گرفت|گرفته|رسید|رسیدن|خواند|خواندن)"
    r"|باز[ \t]+(?:گشتن|گشت|گشتم|گشته|یافت|یافتن|گرفتن|گرفت)"
    r"|وا[ \t]+(?:گذاشت|گذاشتن|داشت|داشتن|ایستاد|ایستادن))\b"
)

# Suffixes that attach with ZWNJ
_SUFFIXES = ("تر", "ترین", "ها", "های", "هایی", "هایی که", "ام", "ات", "اش")

# Possessive enclitics that attach with ZWNJ
_POSSESSIVES = ("ام", "ات", "اش", "مان", "تان", "شان")

# URL regex (http/https/www)
_URL_RE = re.compile(
    r"(https?://[^\s\u060c\u061b\u061f]+|www\.[^\s\u060c\u061b\u061f]+)",
    flags=re.IGNORECASE,
)

# Mention regex (@username, max 32 chars)
_MENTION_RE = re.compile(r"@[A-Za-z0-9_]{1,32}")

# Hashtag regex
_HASHTAG_RE = re.compile(r"#[^\s\u060c\u061b\u061f@#]+")

# Markdown regexes (bold/italic/strike/code/link/image/list/headings)
_MD_BOLD = re.compile(r"\*\*([^*]+)\*\*|__([^_]+)__")
_MD_ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)|(?<!_)_([^_]+)_(?!_)")
_MD_STRIKE = re.compile(r"~~([^~]+)~~")
_MD_CODE = re.compile(r"`([^`]+)`")
_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_MD_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]+\)")
_MD_HEADING = re.compile(r"^#{1,6}\s+", flags=re.MULTILINE)
_MD_LIST = re.compile(r"^\s*[-*+]\s+|^\s*\d+\.\s+", flags=re.MULTILINE)

# Ellipsis regexes (3+ dots with optional spaces → single …)
# We don't consume trailing whitespace — that's remove_extra_spaces's job.
_ELLIPSIS_DOTS = re.compile(r"(?:\.[ \t]*){2,}\.")        # ... or . . .
_ELLIPSIS_MANY = re.compile(r"\.{4,}")                  # 4+ raw dots → …
_ELLIPSIS_COLLAPSE = re.compile(r"\u2026{2,}")          # ……… → …

# Repeated punctuation: ???→? !!!→! ؟؟؟→؟
_REPEATED_PUNCT = re.compile(r"([!?؟])\1+")

# Extra spaces around punctuation: "hello ? world" → "hello? world"
# Punctuation spacing is a WITHIN-LINE concern: use [ \t], never \s.
# \s matches newlines, so "پایان.\n\nشروع" would collapse to "پایان. شروع" —
# merging paragraphs and destroying Markdown structure (lists, headings, code
# fences). That silent damage is worse than the spacing it fixes.
_PUNCT_SPACE_BEFORE = re.compile(r"[ \t]+([!?؟:;,؛،.])")
_PUNCT_SPACE_AFTER_DOT = re.compile(r"([،؛:!?.])[ \t]{2,4}(?![ \t])")

# Accidental consecutive spaces (2-4 spaces to collapse, while preserving 5+ for column alignment)
_MULTI_SPACE = re.compile(r"[ \t]{2,}")
_ACCIDENTAL_SPACE = re.compile(r"(?<![ \t])[ \t]{2,4}(?![ \t])")

# ---------------------------------------------------------------------------
# Protected regions
# ---------------------------------------------------------------------------
# Typographic rules are correct for prose and wrong for code. Straight quotes
# become «guillemets», ASCII digits become Persian, runs of spaces collapse —
# all of which silently break a code block, a command, or a table's alignment.
# So the editorial pass lifts those regions out, processes the prose that is
# left, and puts them back byte-identical.
#
# Placeholders use private-use codepoints and Latin letters only: no digits
# (convert_digits would rewrite them), no Persian or ASCII punctuation (the
# other rules would rewrite those).
_PROTECT_OPEN = ""
_PROTECT_CLOSE = ""

# Fenced code first — it can legitimately contain ` and | characters.
# A fence may sit inside a blockquote, and an unclosed one runs to the end of
# the text, as in Markdown.
_FENCED_CODE = re.compile(
    r"^(?:[ \t]*>)*[ \t]*(`{3,}|~{3,})[^\n]*\n"
    r"(?:(?:[\s\S]*?\n)??(?:[ \t]*>)*[ \t]*\1[^\n]*$|[\s\S]*\Z)", re.MULTILINE)
# YAML front matter: only when every line looks like YAML, so a document that
# merely opens with a horizontal rule keeps its prose editable.
_FRONT_MATTER = re.compile(
    r"\A\ufeff?---[ \t]*\r?\n(?:(?:[\w.-]+:(?:[ \t].*)?|[ \t]+\S.*|-[ \t].*|#.*|[ \t]*)\r?\n)*?(?:---|\.\.\.)[ \t]*$",
    re.MULTILINE)
# «۱.» is not a Markdown list marker: the list would turn into plain text.
_LIST_MARKER = re.compile(r"^(?:[ \t]*>)*[ \t]*\d{1,3}[.)](?=[ \t])", re.MULTILINE)
_TABLE_ROW = re.compile(r"^[ \t]*\|.*$", re.MULTILINE)
_INLINE_CODE = re.compile(r"`[^`\n]+`")
# Elements whose content is code, then every other HTML tag. A tag may span
# lines and hold «>» inside a quoted value. Requiring well-formed attributes
# keeps comparisons in prose («اگر a < b و c > d») out of the match. Comments
# are left alone: the linter reads its ignore directives from them.
_HTML_CODE = re.compile(r"<(script|style|pre|code)\b[^>]*>[\s\S]*?</\1\s*>", re.IGNORECASE)
_HTML_TAG = re.compile(
    r"""</?[A-Za-z][A-Za-z0-9:-]*"""
    r"""(?:\s+[A-Za-z_:@][A-Za-z0-9_:.@-]*(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*"""
    r"""\s*/?>"""
)

# Additional regions that must stay Latin/exact: URLs, emails, phone numbers,
# IBANs, DOIs, English citations, software versions, and technical identifiers.
_PROTECTED_PATTERNS = (
    _FRONT_MATTER,
    _FENCED_CODE,
    _TABLE_ROW,
    _INLINE_CODE,
    _HTML_CODE,
    _HTML_TAG,
    _LIST_MARKER,
    # Link and image targets, reference definitions and labels, footnote labels.
    re.compile(r"(?<=\]\()(?:[^()\n]|\([^()\n]*\))+(?=\))"),
    re.compile(r"^[ ]{0,3}\[[^\]^\n][^\]\n]*\]:[ \t]*[^\s\u0600-\u06ff]\S*(?:[ \t]+[\"'(].*)?$", re.MULTILINE),
    re.compile(r"(?<=[^\W\d]\])\[[A-Za-z0-9_-]+\]"),
    re.compile(r"\[\^[^\]\s]+\]"),
    # HTML entities, and message placeholders: ICU blocks, {{count}}, ${user_1},
    # {% if %}, %(name)03d, %1$02d, %.2f. «50%» in prose is not one of them.
    re.compile(r"&(?:#[0-9]+|#[xX][0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);"),
    re.compile(r"\{[ \t]*\w+[ \t]*,[ \t]*(?:plural|selectordinal|select|number|date|time)\b"
               r"(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}"),
    re.compile(r"\{%.*?%\}|\$?\{\{?[ \t]*[A-Za-z0-9_][A-Za-z0-9_.:,#%+| \t\[\]-]*\}\}?"),
    re.compile(r"%(?:\([A-Za-z_]\w*\)|[1-9][0-9]*\$)?[-+0#]*[0-9]*(?:\.[0-9]+)?[sdifxXeEgGcu@](?![A-Za-z0-9_])"),
    # Two trailing spaces signal a Markdown hard line break.
    re.compile(r"(?<=\S) {2,}(?=\r?\n)"),
    # LaTeX display and inline math (protected so digits, commas and quotes stay valid TeX;
    # inline $...$ follows Pandoc tex_math_dollars rules to avoid matching $100 currency)
    re.compile(r"\$\$[\s\S]+?\$\$"),
    re.compile(r"\\\[[\s\S]+?\\\]"),
    re.compile(r"\\\([^\n]+?\\\)"),
    re.compile(r"(?<![\\$])\$(?![ \t\n$])(?:\\text\{[^}\n]*\}|\\.|[^$\n\u0600-\u06ff])+?(?<![ \t\n\\$])\$(?![0-9$])"),
    # English bibliography lines starting with [digit] followed by Latin author
    re.compile(r"^[ \t]*\[\d+\]\s+[A-Za-z].*$", re.MULTILINE),
    # Full URLs (http/https/www)
    re.compile(r"https?://[^\s)\]}>\"'\u060c\u061b\u061f]+|www\.[^\s)\]}>\"'\u060c\u061b\u061f]+"),
    # Email addresses
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    # Keep account handles intact, including digits after underscores.
    re.compile(r"(?<!\w)@[A-Za-z0-9_]+"),
    # IBAN
    re.compile(r"\b[A-Z]{2}\d{2}[A-Za-z0-9]{12,30}\b"),
    # International phone numbers with + or 00
    re.compile(r"(?<!\w)(?:\+\d{1,4}[-.\s]?(?:\(?\d{1,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}|00\d{2,4}[-.\s]?\d{3,4}[-.\s]?\d{3,4})\b"),
    # DOIs
    re.compile(r"\b(?:doi:\s*)?10\.\d{4,9}/[-._;()/:A-Za-z0-9]+"),
    # English parenthetical citations (e.g. (Habermas, 1984: 86))
    re.compile(r"\([A-Za-z][^)\n]*\d{4}[^)\n]*\)"),
    # IPv4 endpoints.
    re.compile(r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?::[0-9]{1,5})?\b"),
    # Software versions: standalone starting with v/V (v1.28.2), or following a Latin name (Python 3.11, Ubuntu 22.04)
    # Standalone decimals in Persian prose (e.g. 2.5 میلیون تومان) are intentionally NOT protected.
    re.compile(r"\b[vV]\d+(?:\.\d+)+(?:[a-zA-Z0-9_.+-]*)\b"),
    re.compile(r"\b[A-Za-z][A-Za-z0-9_.-]*[ \t:=]+\d+(?:\.\d+)+(?:[a-zA-Z0-9_.-]*)\b"),
    # Bare versions (1.2.3), but not dates written with dots (1404.9.29, 20.12.2026)
    re.compile(r"(?<![\d.])(?!1[34]\d\d\.|(?:19|20)\d\d\.|\d+\.\d+\.\d{4}\b)\d+(?:\.\d+){2,}(?:[-+][A-Za-z0-9.+-]+)?"),
    # File names and paths (report_123.txt, docs/v2/3.html, /api/23?ref=y) and
    # identifiers (user_1)
    re.compile(r"(?<![\w/])(?:~|\.{1,2})?/(?=[^\s/]*[A-Za-z])[A-Za-z0-9_./?=&%#~+-]*[A-Za-z0-9_/]"),
    re.compile(r"\b[A-Za-z][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_.-]*[A-Za-z0-9_])+"),
    re.compile(r"(?<![\w.-])[A-Za-z0-9][A-Za-z0-9_.-]*\.[A-Za-z][A-Za-z0-9]{0,5}\b"),
    re.compile(r"\b[A-Za-z_][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b"),
    # Alphanumeric hardware/model tokens: H100, B200, WH-1000XM5, MP3, QN1, V1, X1, β1, etc.
    re.compile(r"\b[A-Za-z0-9]+-[A-Za-z0-9-]*\d+[A-Za-z0-9-]*\b"),
    re.compile(r"\b[A-Za-z\u0370-\u03ff\u1f00-\u1fff]+[0-9]+[A-Za-z0-9]*\b"),
    # HTTP status codes
    re.compile(r"\bHTTP\s+\d{3}\b"),
    # Technical units
    re.compile(r"\b\d+(?:\.\d+)?\s*(?:mm|cm|m|km|kbps|Mbps|Gbps|kHz|MHz|GHz|ms|s|Mi|Gi|MB|GB)\b"),
    # A quotation or a whole line with Latin letters and no Persian ones is
    # English: its commas, question marks and digits stay English.
    re.compile(r"(?<=«)(?=[^»\n]*[A-Za-z])[^«»\n\u0600-\u06ff]+(?=»)"),
    re.compile(r"(?:(?<=[\s(]\")|(?<=^\"))(?=[^\"\n]*[A-Za-z])[^\"\n\u0600-\u06ff]+(?=\")", re.MULTILINE),
    # HTML comments stay visible: the linter reads its directives from them.
    re.compile(r"^(?![ \t]*<!--)(?=(?:\ue000[A-Z]+\ue001|[^\nA-Za-z\ue000])*[A-Za-z])"
               r"(?:\ue000[A-Z]+\ue001|[^\n\u0600-\u06ff\ue000\ue001])+$", re.MULTILINE),
)


def _encode_index(i: int) -> str:
    """Index → letters only (no digits, which convert_digits would rewrite)."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def protect_regions(text: str):
    """Replace code fences, table rows, inline code, HTML tags, URLs, emails,
    versions, and other technical tokens with placeholders.

    Returns (masked_text, tokens). Restore with restore_regions().
    """
    tokens: List[str] = []

    def _stash(m):
        tokens.append(m.group(0))
        return _placeholder(len(tokens) - 1, m.group(0))

    for pattern in _PROTECTED_PATTERNS:
        text = pattern.sub(_stash, text)
    return text, tokens


def _placeholder(i: int, original: str) -> str:
    """Placeholder for a protected region, carrying the region's newlines.

    A fenced code block spans many lines; collapsing it to a one-line token
    shifts every later line number, so the linter reports issues on the wrong
    line and line-based suppressions (fa-lint-ignore) point at the wrong text.
    Keeping the newlines inside the placeholder keeps the masked text
    line-aligned with the original.
    """
    return f"{_PROTECT_OPEN}{_encode_index(i)}{chr(10) * original.count(chr(10))}{_PROTECT_CLOSE}"


def drop_markup(text: str, tokens: Sequence[str]) -> str:
    """Remove protected HTML tags and list markers from masked text, keeping
    its line numbers.

    They are not words, so they must not count as the Latin word a Persian
    line starts with.
    """
    for i, original in enumerate(tokens):
        if _HTML_TAG.fullmatch(original) or re.fullmatch(r"[ \t>]*\d{1,3}[.)]", original):
            text = text.replace(_placeholder(i, original), "\n" * original.count("\n"))
    return text


def restore_regions(text: str, tokens: Sequence[str]) -> str:
    """Put the protected regions back exactly as they were."""
    # Later matches can contain earlier placeholders (e.g. code inside math).
    for i in reversed(range(len(tokens))):
        original = tokens[i]
        text = text.replace(_placeholder(i, original), original)
    return text

# Collapsed-letter pattern: عااااللللیییی → عالی (3+ repeats → 1)
_REPEATED_LETTER = re.compile(r"([ء-غف-يپچژکگی])\1{2,}")

# Common Persian misspellings → correct form (curated subset for spellcheck)
# This is NOT a full dictionary — it covers frequent mistakes.
_COMMON_MISSPELLINGS = {
    "لطفا": "لطفاً",
    "انشاالله": "ان‌شاءالله",
    "انشاءالله": "ان‌شاءالله",
    "ان شا الله": "ان‌شاءالله",
    "بهرحال": "به‌هرحال",
    "به هر حال": "به‌هرحال",
    "میتوان": "می‌توان",
}


# ---------------------------------------------------------------------------
# Bundle dictionary loading (optional, for dictionary-aware collapse + spellcheck)
# ---------------------------------------------------------------------------

DICT_FILENAME = "persian_words.txt"
DICT_ENV_VAR = "PERSIAN_WORDS"


def dictionary_candidates() -> List[str]:
    """Places the word list may live, in priority order.

    The dictionary is ~7 MB, so the repository keeps exactly ONE copy, in
    `assets/`. Robustness therefore has to come from looking in several places
    rather than from shipping several copies — the trap a second copy sets is
    that the two drift apart and nobody can tell which one is authoritative.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    roots = [
        os.environ.get(DICT_ENV_VAR),                      # explicit override
        os.path.join(os.path.dirname(here), "assets"),     # repo layout
        os.path.join(here, "assets"),                      # script beside assets
        os.path.join(os.getcwd(), "assets"),               # run from repo root
        os.path.expanduser("~/.claude/skills/persian-writing/assets"),
    ]
    out = []
    for root in roots:
        if not root:
            continue
        path = root if root.endswith(".txt") else os.path.join(root, DICT_FILENAME)
        if path not in out:
            out.append(path)
    return out


def resolve_dictionary_path() -> Optional[str]:
    """First candidate that exists, or None."""
    for path in dictionary_candidates():
        if os.path.isfile(path):
            return path
    return None


# Back-compatible name; None when the word list is not installed.
_BUNDLED_DICT_PATH = resolve_dictionary_path()


def load_dictionary(path: Optional[str] = None) -> set:
    """Load a Persian word list (one word per line).

    If `path` is None, searches `dictionary_candidates()`. Returns an empty
    set if no file is found — callers should treat this as "no dictionary".
    """
    if path is None:
        path = resolve_dictionary_path()
    if not path or not os.path.isfile(path):
        return set()
    words = set()
    rank = {}
    with open(path, "r", encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            w = line.strip()
            if w and w not in words:
                words.add(w)
                rank[w] = i
    # Frequency ranking: bundled dictionary is frequency-ordered (most common
    # first), so file position doubles as a frequency rank for spellcheck.
    global _DICT_RANK
    _DICT_RANK = rank
    return words


@lru_cache(maxsize=None)
def _bundled_words() -> frozenset:
    """The bundled word list, read once and only when a rule needs it."""
    return frozenset(load_dictionary())


_DICT_RANK: dict = {}


# ---------------------------------------------------------------------------
# Individual functions (davat-style API)
# Each function: (str) -> str  (one job, composable)
# ---------------------------------------------------------------------------

# Unicode codepoint notation is metalanguage about characters, not a number in
# the text. «U+06CC» converted to «U+۰۶CC» no longer names anything, and the
# damage lands hardest on documents that discuss Persian typography — exactly
# the documents this toolkit is written for.
_CODEPOINT_RE = re.compile(r"U\+[0-9A-Fa-f]{4,6}(?:\.\.)?")


def _translate_outside_codepoints(text: str, mapping: dict) -> str:
    """Apply a character map to everything except U+XXXX notation."""
    parts = []
    last = 0
    for m in _CODEPOINT_RE.finditer(text):
        parts.append(text[last:m.start()].translate(mapping))
        parts.append(m.group(0))
        last = m.end()
    parts.append(text[last:].translate(mapping))
    return "".join(parts)


def convert_digits(text: str, to: str = "fa") -> str:
    """Convert digits between Persian, Arabic, and English.

    Unicode codepoint notation such as ``U+06CC`` is preserved exactly.

    `to="fa"` → Persian (default)
    `to="en"` → English
    `to="ar"` → Arabic
    """
    if not isinstance(text, str):
        raise TypeError("text must be str")
    if to == "fa":
        return _translate_outside_codepoints(text, {**_EN_TO_FA, **_AR_TO_FA})
    if to == "en":
        en_map = {**_FA_TO_EN, **{ord(a): e for a, e in zip(AR_DIGITS, EN_DIGITS)}}
        return _translate_outside_codepoints(text, en_map)
    if to == "ar":
        ar_map = {**{ord(e): a for e, a in zip(EN_DIGITS, AR_DIGITS)},
                  **{ord(f): a for f, a in zip(FA_DIGITS, AR_DIGITS)}}
        return _translate_outside_codepoints(text, ar_map)
    raise ValueError(f"to must be 'fa', 'en', or 'ar', got {to!r}")


def remove_links(text: str) -> str:
    """Remove http(s):// and www. URLs."""
    return _URL_RE.sub("", text)


def remove_mentions(text: str) -> str:
    """Remove @username mentions."""
    return _MENTION_RE.sub("", text)


def remove_hashtags(text: str, keep_text: bool = True) -> str:
    """Remove hashtags. If keep_text=True (default), the hashtag body is
    preserved (just the # is stripped). If False, the whole hashtag is removed.
    """
    if keep_text:
        # Replace '#' with empty — leaves the word behind
        return re.sub(r"#(\S+)", r"\1", text)
    return _HASHTAG_RE.sub("", text)


def remove_emojis(text: str) -> str:
    """Remove emoji and pictographic symbols.

    Removes Unicode ranges commonly used for emojis: emoticons, pictographs,
    transport/map, supplemental symbols, flags, variation selectors, ZWJ.
    """
    # Range covers: Emoticons, Misc Symbols & Pictographs, Transport & Map,
    # Supplemental Symbols, Flags, Variation Selector-16, ZWJ.
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map
        "\U0001F1E0-\U0001F1FF"  # flags (regional indicators)
        "\U00002500-\U00002BEF"  # chinese char / box drawing subset
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001F900-\U0001F9FF"  # supplemental symbols and pictographs
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-A
        "\U0001F000-\U0001F02F"  # mahjong / dominoes
        "\U00002600-\U000026FF"  # misc symbols (☀ ☂ ☎ etc.)
        "\U00002700-\U000027BF"  # dingbats
        "\u200d"                  # zero-width joiner (part of emoji sequences)
        "\ufe0f"                  # variation selector-16
        "]+",
        flags=re.UNICODE,
    )
    return emoji_pattern.sub("", text)


def remove_markdown(text: str) -> str:
    """Strip common Markdown formatting, keeping the text content."""
    text = _MD_IMAGE.sub(r"\1", text)
    text = _MD_LINK.sub(r"\1", text)
    text = _MD_BOLD.sub(r"\1\2", text)
    text = _MD_ITALIC.sub(r"\1\2", text)
    text = _MD_STRIKE.sub(r"\1", text)
    text = _MD_CODE.sub(r"\1", text)
    text = _MD_HEADING.sub("", text)
    text = _MD_LIST.sub("", text)
    return text


def remove_punctuations(text: str) -> str:
    """Remove ALL punctuation (Persian + English). Keeps letters, digits, spaces."""
    return re.sub(r"[!-/:-@\[-`{-~\u00A1-\u00BF\u2000-\u206F\u2018-\u201F\u2026\u060c\u061b\u061f\u066a\u066b\u066c\u06d4\u066a\u060d\u066d\uff00-\uffef]+", " ", text)


def fix_multiple_punctuations(text: str) -> str:
    """Collapse repeated punctuation marks: ??? → ?, !!! → !, ؟؟؟ → ؟."""
    text = _REPEATED_PUNCT.sub(r"\1", text)
    # Also collapse multiple commas / periods
    text = re.sub(r"([،,.])\1+", r"\1", text)
    return text


def remove_ellipsis(text: str) -> str:
    """Remove ellipses (... or …) entirely."""
    text = _ELLIPSIS_DOTS.sub(" ", text)
    text = _ELLIPSIS_MANY.sub(" ", text)
    text = _ELLIPSIS_COLLAPSE.sub(" ", text)
    # Also drop any single U+2026 left over
    text = text.replace("\u2026", " ")
    return text


def strip_characters(text: str, keep: Union[str, Sequence[str]] = "fa") -> str:
    """Keep only letters from the specified scripts. Drops everything else
    (digits, punctuation, etc.) — replace with space.

    `keep` may be "fa", "en", "ar", or a list like ["fa", "en"].
    """
    if isinstance(keep, str):
        keep = [keep]
    keep = set(keep)

    # Build allowed character ranges
    ranges = []
    if "fa" in keep or "ar" in keep:
        # Arabic block (covers Persian too)
        ranges.append(("\u0600", "\u06FF"))
        ranges.append(("\u0750", "\u077F"))  # Arabic Supplement
        ranges.append(("\uFB50", "\uFDFF"))  # Arabic Presentation-A
        ranges.append(("\uFE70", "\uFEFF"))  # Arabic Presentation-B
    if "en" in keep:
        ranges.append(("\u0000", "\u007F"))  # Basic Latin
        ranges.append(("\u00C0", "\u024F"))  # Latin Extended

    # Build a regex of disallowed characters
    if not ranges:
        return text  # nothing to keep

    # Build negated class: keep whitespace + ranges, drop everything else.
    # We use chr() to insert literal characters (not \x escape sequences,
    # which collide with f-string parsing).
    keep_pattern_parts = [r"\s"]
    for lo, hi in ranges:
        keep_pattern_parts.append(f"{lo}-{hi}")
    keep_pattern = "".join(keep_pattern_parts)
    drop_pattern = re.compile(f"[^{keep_pattern}]", flags=re.UNICODE)
    return drop_pattern.sub(" ", text)


def remove_extra_spaces(text: str) -> str:
    """Collapse accidental multiple spaces/tabs (2-4 spaces) into one.
    Preserves newlines, markdown indentation, and wide spacing (5+ spaces)
    used for multi-column / signature alignment.
    """
    # Collapse runs of 2-4 spaces INSIDE each line, but never the leading indent
    # or wide spacing (5+ spaces) used for columnar/signature alignment.
    lines = []
    for line in text.split("\n"):
        indent = re.match(r"[ \t]*", line).group(0)
        body = _ACCIDENTAL_SPACE.sub(" ", line[len(indent):]).rstrip()
        lines.append(indent + body if body else "")
    text = "\n".join(lines)
    # Trim surrounding blank space, but keep one trailing newline if the input
    # had one: files normally end with a newline, and dropping it shows up as a
    # spurious diff in every version-controlled document the tool touches.
    ends_with_newline = text.endswith("\n")
    text = text.strip("\n")
    if ends_with_newline:
        text += "\n"
    return text


# ---------------------------------------------------------------------------
# paknevis-style editorial fixes (typographic, conservative, idempotent)
# ---------------------------------------------------------------------------

def fix_arabic_chars(text: str) -> str:
    """Normalize Arabic letter variants while preserving أ and ؤ."""
    return text.translate(_ARABIC_TO_PERSIAN)


def fix_persian_punctuation(text: str) -> str:
    """Convert English punctuation to Persian equivalents:
    ? → ؟, ; → ؛, , → ،, and "..." → «...» (paired guillemets).
    English comma between digits is converted to Persian thousands separator (٬ U+066C).
    """
    # Convert comma between digits to Persian thousands separator (٬ U+066C)
    text = re.sub(r"(?<=[0-9۰-۹]),(?=[0-9۰-۹])", "\u066c", text)
    text = text.replace("?", "؟").replace(";", "؛").replace(",", "،")
    # Paired double quotes → guillemets
    # Find pairs of " and replace them with « »
    out = []
    open_quote = True
    for ch in text:
        if ch == '"':
            out.append("«" if open_quote else "»")
            open_quote = not open_quote
        else:
            out.append(ch)
    # Single quotes '...' → «» too (common Persian style)
    result = "".join(out)
    # Convert '...' (apostrophe-wrapped) → «...», but skip apostrophes used as
    # English possessives (after a letter): only convert when the opening quote
    # is at start-of-string or preceded by whitespace.
    result = re.sub(r"(^|\s)'([^']+)'", r"\1«\2»", result)
    return result


def fix_punctuation_spacing(text: str) -> str:
    """Remove space before punctuation: 'hello ?' → 'hello?'.
    Collapse multiple spaces after punctuation to a single space.
    """
    text = _PUNCT_SPACE_BEFORE.sub(r"\1", text)
    text = _PUNCT_SPACE_AFTER_DOT.sub(r"\1 ", text)
    return text


def fix_ezafe(text: str) -> str:
    """Convert the ezafe marker 'ی' after silent heh (خانه‌ی → خانهٔ).
    Uses combining ARABIC HAMZA ABOVE (U+0654), which attaches to the final heh
    without duplicating the letter.
    """
    # خانه‌ی → خانهٔ  (U+0654 = combining ARABIC HAMZA ABOVE on existing heh)
    text = re.sub(r"([هة])" + ZWNJ + r"ی\b", lambda m: m.group(1) + "\u0654", text)
    return text


def fix_ellipsis(text: str) -> str:
    """Normalize ellipsis to a single U+2026 (…).
    '...' or '. . .' or '……' → '…'. Does NOT consume surrounding whitespace.
    """
    text = _ELLIPSIS_DOTS.sub("…", text)
    text = _ELLIPSIS_MANY.sub("…", text)
    text = _ELLIPSIS_COLLAPSE.sub("…", text)
    return text


def fix_repeated_punctuation(text: str) -> str:
    """Collapse repeated ?/!/?/? marks: ??? → ?, !!! → !, ؟؟؟ → ؟."""
    return fix_multiple_punctuations(text)


_MAY_BEFORE = re.compile(r"(?:\bماه|[0-9۰-۹])[ \t]+$")
_NOT_VERB_STEMS = frozenset("میلادی سال ماه امسال در از به تا که را با برای این آن هر".split())


def fix_zwnj_verbs(text: str) -> str:
    """Insert ZWNJ between verb prefix and verb stem.
    'می روم' → 'می‌روم', 'نمی شود' → 'نمی‌شود'.
    """
    def _join(m):
        # «می» is also the month of May: «ماه می میلادی», «۵ می در تهران».
        # Never join before a function word, and after a month word or a number
        # join only a form the dictionary knows.
        joined = m[1] + ZWNJ + m[2]
        if m[1] == "می" and (m[2] in _NOT_VERB_STEMS or (
                _MAY_BEFORE.search(text[max(0, m.start() - 12):m.start()])
                and joined not in _bundled_words())):
            return m[0]
        return joined

    return re.sub(r"\b(ن?می)[ \t]+([ء-غف-يپچژکگی]{2,})", _join, text)


def fix_zwnj_compound_verbs(text: str) -> str:
    """Remove the space inside compound verbs formed from preverb + verb stem.
    'فرا گرفتن' → 'فراگرفتن', 'باز گشتن' → 'بازگشتن'.
    """
    return _COMPOUND_VERB.sub(lambda m: "".join(m.group().split()), text)


# Only undo a ZWNJ when both sides identify a familiar noun phrase.
# A following «و» alone says nothing about the preceding comparative.
_TAR_NOUNS = frozenset(
    "خانه آشپزخانه اتاق میز پنجره صفحه سایت لباس کفش ظرف زمین کوزه "
    "سبزی میوه گل نان شیرینی خیار سیب غذا آدم بچه پوست موی مو نسیم هوا".split()
)
_TAR_ADJECTIVES = frozenset(
    "تمیز پاک مرتب تازه فرز خشک خالی چابک کثیف شاداب ترد باریک برشته "
    "نرم براق شیرین خنک مرطوب".split()
)

_LEXICAL_COMPARATIVES = {"بهتر", "بیشتر", "کمتر", "پیشتر", "بدتر", "مهتر", "کهتر"}
_COORD_COMP_AHEAD = re.compile(r"^[ \t]+و[ \t]+([ء-غف-يپچژکگی]+)(?:[ \t]+تر\b|\u200cتر\b)")


def _is_coord_comparative(tail: str) -> bool:
    """Check if ' و Y' represents a coordinated comparative (e.g. ' و پیچیده‌تر', ' و بهتر')."""
    if _COORD_COMP_AHEAD.match(tail):
        return True
    m_lex = re.match(r"^[ \t]+و[ \t]+([ء-غف-يپچژکگی]+)\b", tail)
    return bool(m_lex and m_lex.group(1) in _LEXICAL_COMPARATIVES)


def fix_zwnj_suffixes(text: str) -> str:
    """Insert ZWNJ before comparative/superlative/plural suffixes.
    'کثیف تر' → 'کثیف‌تر', 'کتاب ها' → 'کتاب‌ها', 'خوب ترین' → 'خوب‌ترین'.

    Rule-based 'تر':
    - Coordinated comparatives ('سخت تر و پیچیده تر', 'قوی تر و شجاع تر', 'بزرگ تر و بهتر'):
      both 'تر' elements are comparative suffixes and receive ZWNJ.
    - Coordinated non-comparative compounds ('تر و تمیز', 'تر و تازه', 'تر و فرز', 'تر و خشک'):
      'تَر' is an independent adjective in a hendiadys compound; it stays detached.
      Also un-joins recognized cases of 'X‌تر و Y' (e.g. 'سایت‌تر و تمیز' → 'سایت تر و تمیز').
    """
    # 1. plural suffixes: ها, های, هایی
    text = re.sub(r"([ء-غف-يپچژکگی]+)[ \t]+(ها(?:ی|یی)?)\b", r"\1" + ZWNJ + r"\2", text)
    # 2. superlative suffix 'ترین' (always a suffix, never independent)
    text = re.sub(r"([ء-غف-يپچژکگی]{2,})[ \t]+(ترین)\b", r"\1" + ZWNJ + r"\2", text)

    # 3. un-join mistakenly attached 'تر' ONLY in non-comparative idioms (e.g. 'سایت‌تر و تمیز' → 'سایت تر و تمیز')
    def _unjoin_if_idiom(m):
        if m[1] not in _TAR_NOUNS or m[2] not in _TAR_ADJECTIVES:
            return m[0]
        if _is_coord_comparative(text[m.end():m.end() + 40]):
            return m[0]
        return m[1] + " تر"

    text = re.sub(r"\b([ء-غف-يپچژکگی]+)‌تر(?= و ([ء-غف-يپچژکگی]+)\b)", _unjoin_if_idiom, text)

    # 4. comparative suffix 'تر':
    def _join_tar(m):
        w = m.group(1)
        if w in _TAR_NOUNS:
            return m.group(0)  # «لباس تر»: wet clothes, not a comparative
        tail = text[m.end():m.end() + 40]
        if tail.startswith(" و "):
            if _is_coord_comparative(tail):
                return w + ZWNJ + "تر"
            return m.group(0)  # Keep detached: تر و تمیز
        return w + ZWNJ + "تر"

    text = re.sub(r"([ء-غف-يپچژکگی]{2,})[ \t]+تر\b", _join_tar, text)
    return text


_NO_ENCLITIC = frozenset("یک و یا را به از در تا که با بر هر این آن".split())


def fix_zwnj_possessives(text: str) -> str:
    """Insert ZWNJ before possessive enclitics.
    'خانه ام' → 'خانه‌ام', 'کتابت' (no space — already joined correctly).
    """
    pattern = re.compile(
        r"([ء-غف-يپچژکگی]+?)[ \t]+(" + "|".join(_POSSESSIVES) + r")\b"
    )
    # A function word carries no enclitic: «یک مان» is not «یک‌مان».
    return pattern.sub(
        lambda m: m[0] if m[1] in _NO_ENCLITIC else m[1] + ZWNJ + m[2], text)


# ---------------------------------------------------------------------------
# normalize_persian (davat-style comprehensive normalization)
# ---------------------------------------------------------------------------

def normalize_persian(
    text: str,
    use_dictionary: bool = False,
    dictionary: Optional[set] = None,
) -> str:
    """Comprehensive Persian normalization.

    Steps (in order):
      1. Unicode NFC normalization
      2. Arabic → Persian character mapping (ي/ك/ة/...)
      3. Diacritic removal (harakat)
      4. Keshide (tatweel ـ) removal
      5. Digit conversion to Persian
      6. Quotation marks → «»
      7. Punctuation spacing fix
      8. ZWNJ fixes for verbs / suffixes / possessives (paknevis rules)
      9. Ezafe kasre fix
     10. Ellipsis normalization
     11. Repeated-letter collapse (عاااالی → عالی)
     12. Extra space collapse

    If `use_dictionary=True`, the repeated-letter collapse becomes
    dictionary-aware: legitimate doubled letters in words like الله, موسسه,
    تردد are preserved. The dictionary is loaded from the bundled
    `assets/persian_words.txt` (or override with `dictionary=set(...)`).
    """
    if not isinstance(text, str):
        return text

    # 1. NFC
    text = unicodedata.normalize("NFC", text)

    # 2. Arabic → Persian
    text = fix_arabic_chars(text)

    # 3-4. Diacritics + keshide removal
    for d in _DIACRITICS:
        if d == "\u0654":
            # Keep ezafe on final heh, including on a second normalization.
            text = re.sub(r"(?<!ه)\u0654", "", text)
        else:
            text = text.replace(d, "")
    text = text.replace("\u0640", "")  # tatweel/keshide

    # 5. Digits → Persian
    text = convert_digits(text, to="fa")

    # 6. Quotes → guillemets (only paired)
    text = fix_persian_punctuation(text)

    # 7. Punctuation spacing
    text = fix_punctuation_spacing(text)

    # 8. ZWNJ fixes (paknevis)
    text = fix_zwnj_verbs(text)
    text = fix_zwnj_suffixes(text)
    text = fix_zwnj_possessives(text)
    text = fix_zwnj_compound_verbs(text)

    # 9. Ezafe
    text = fix_ezafe(text)

    # 10. Ellipsis
    text = fix_ellipsis(text)

    # 11. Repeated-letter collapse
    if use_dictionary:
        if dictionary is None:
            dictionary = load_dictionary()
        text = _dict_aware_collapse(text, dictionary)
    else:
        text = _REPEATED_LETTER.sub(r"\1", text)

    # 12. Extra spaces
    text = remove_extra_spaces(text)
    return text


def _dict_aware_collapse(text: str, dictionary: set) -> str:
    """Collapse 3+ repeated letters, but preserve legitimate doubles that the
    dictionary knows about (الله, موسسه, تردد, محقق).

    Algorithm per word:
      1. If word is already in dictionary → leave alone.
      2. Try least-aggressive collapse (4+ → 2) — preserves legitimate doubles.
      3. Try 3+ → 2 — preserves legitimate doubles in 3-letter runs.
      4. Try 3+ → 1 — most aggressive, may break legitimate doubles.
      5. Pick the first candidate that's in the dictionary; else fall back to (4).
    """
    if not dictionary:
        return _REPEATED_LETTER.sub(r"\1", text)

    def _collapse_word(w: str) -> str:
        m = re.match(r"^(\W*)(\S+?)(\W*)$", w)
        if not m:
            return _REPEATED_LETTER.sub(r"\1", w)
        pre, core, post = m.groups()
        if core in dictionary:
            return w
        # Build candidates from least to most aggressive
        c_4to2 = re.sub(r"([ء-غف-يپچژکگی])\1{3,}", r"\1\1", core)         # 4+ → 2
        c_3to2 = re.sub(r"([ء-غف-يپچژکگی])\1{2,}", r"\1\1", core)         # 3+ → 2
        c_3to1 = _REPEATED_LETTER.sub(r"\1", core)             # 3+ → 1
        for c in (c_4to2, c_3to2, c_3to1):
            if c != core and c in dictionary:
                return pre + c + post
        # No candidate in dict → use most-aggressive collapse
        return pre + (c_3to1 if c_3to1 != core else core) + post

    return " ".join(_collapse_word(w) for w in text.split(" "))


# ---------------------------------------------------------------------------
# Spellcheck (paknevis-style, dictionary-assisted)
# ---------------------------------------------------------------------------

def spellcheck(text: str) -> str:
    """Fix only the misspellings in the curated table.

    Replacing every unknown word with its nearest neighbour changed correct
    ones: «مؤلف» became «مکلف» and «رأی» became «روی». Everything outside the
    table is a suggestion for a person to accept: spellcheck_suggestions().
    """
    for wrong, right in _COMMON_MISSPELLINGS.items():
        text = re.sub(r"(?<![\w\u200c])" + wrong + r"(?![\w\u200c])", right, text)
    return text


# The word list spells «مؤلف» and «رأی» without hamza.
_HAMZA_TO_PLAIN = str.maketrans("أؤئ", "اوی")


def spellcheck_suggestions(text: str, dictionary: Optional[set] = None,
                           max_distance: int = 1) -> List[tuple]:
    """(word, closest dictionary word) for each unknown word. Edits nothing."""
    words = _bundled_words() if dictionary is None else dictionary
    masked, _ = protect_regions(text)
    out = []
    for core in dict.fromkeys(re.findall(r"(?<![\w\u200c])[ء-غف-يپچژکگی]{3,}(?![\w\u200c])", masked)):
        if core in words or core.translate(_HAMZA_TO_PLAIN) in words:
            continue
        # Smaller distance first, then a collapsed double letter (متتن → متن),
        # then the more frequent word.
        collapsed = re.sub(r"(.)\1+", r"\1", core)
        best = min(
            ((d, w != collapsed, _DICT_RANK.get(w, float("inf")), w)
             for w in words if abs(len(w) - len(core)) <= max_distance
             for d in (_levenshtein(core, w, max_distance=max_distance + 1),) if d <= max_distance),
            default=None)
        if best:
            out.append((core, best[-1]))
    return out


def _levenshtein(a: str, b: str, max_distance: int = 2) -> int:
    """Levenshtein distance with early termination."""
    if abs(len(a) - len(b)) > max_distance:
        return max_distance + 1
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        best = i
        for j, cb in enumerate(b, 1):
            ins = curr[j - 1] + 1
            dele = prev[j] + 1
            sub = prev[j - 1] + (0 if ca == cb else 1)
            curr.append(min(ins, dele, sub))
            best = min(best, curr[-1])
        if best > max_distance:
            return max_distance + 1
        prev = curr
    return prev[-1]


# ---------------------------------------------------------------------------
# Pipelines
# ---------------------------------------------------------------------------

# davat-style: aggressive cleaning (removes content)
PERSIAN_STEPS = [
    remove_links,
    remove_mentions,
    remove_hashtags,
    remove_emojis,
    normalize_persian,
    fix_multiple_punctuations,
    partial(strip_characters, keep="fa"),
    remove_extra_spaces,
]

# Minimal: only structural cleanup
MINIMAL_STEPS = [
    remove_links,
    remove_emojis,
    remove_extra_spaces,
]

# paknevis-style: conservative editorial pass (preserves content)
EDITOR_STEPS = [
    fix_arabic_chars,
    convert_digits,            # default to=fa
    fix_persian_punctuation,
    fix_zwnj_verbs,
    fix_zwnj_suffixes,
    fix_zwnj_possessives,
    fix_zwnj_compound_verbs,
    fix_punctuation_spacing,
    fix_ezafe,
    fix_ellipsis,
    fix_repeated_punctuation,
    remove_extra_spaces,
]


def edit_persian(text: str, do_spellcheck: bool = False,
                 protect_code: bool = True) -> str:
    """Paknevis-style editorial pass. Conservative — preserves all content
    (links, mentions, hashtags, emojis all stay) but fixes typography:
    ZWNJ placement, Arabic→Persian chars, digits, punctuation, ezafe,
    ellipsis, repeated marks, extra spaces.

    With `protect_code=True` (the default), fenced code blocks, inline code
    and table rows are lifted out before processing and restored afterwards.
    Persian typography rules are right for prose and wrong for code: they turn
    "quotes" into «quotes», ASCII digits into Persian ones, and collapse the
    spacing that a table's columns depend on. Set it False only when you
    genuinely want those rules applied to everything.

    If `do_spellcheck=True`, also fixes the curated misspellings at the end.
    """
    tokens: Sequence[str] = ()
    if protect_code:
        text, tokens = protect_regions(text)
    for step in EDITOR_STEPS:
        text = step(text)
    if do_spellcheck:
        text = spellcheck(text)
    if protect_code:
        text = restore_regions(text, tokens)
    return text


# ---------------------------------------------------------------------------
# Bidi: paragraph direction for mixed Persian–English plain text
# ---------------------------------------------------------------------------

RLM = "‏"  # RIGHT-TO-LEFT MARK: a strong RTL character with no glyph

# Markdown structure that may precede a line's first word.
_LINE_PREFIX = re.compile(r"^([ \t]*(?:>[ \t]*)*(?:#{1,6}[ \t]+|[-*+][ \t]+|\d+[.)][ \t]+)?)")


def _strong_dir(ch: str) -> Optional[str]:
    b = unicodedata.bidirectional(ch)
    if b == "L":
        return "L"
    if b in ("R", "AL"):
        return "R"
    return None


def first_strong(s: str) -> Optional[str]:
    """Direction of the first strongly-directional character: 'L', 'R' or None."""
    for ch in s:
        d = _strong_dir(ch)
        if d:
            return d
    return None


def is_rtl_dominant(s: str) -> bool:
    """More right-to-left letters than left-to-right ones."""
    r = sum(1 for ch in s if _strong_dir(ch) == "R")
    l = sum(1 for ch in s if _strong_dir(ch) == "L")
    return r > l


def needs_rlm(segment: str) -> bool:
    """A Persian segment whose first strong letter is Latin.

    Chat apps, GitHub, Telegram, most editors and Markdown previews choose each
    paragraph's direction from its FIRST strong character. «React یک کتابخانه
    است.» therefore renders as a left-to-right paragraph: left-aligned, the
    final period on the wrong side, word order scrambled.
    """
    segment = _HTML_TAG.sub("", segment)  # tags are not visible text
    if first_strong(segment) != "L" or segment.lstrip().startswith(RLM):
        return False
    if is_rtl_dominant(segment):
        return True
    # «Kubernetes چیست؟»: one long Latin name outweighs the Persian letters, but
    # the Persian punctuation and word count show whose sentence it is.
    fa_words = len(re.findall(r"[\u0621-\u06d3\u200c]+", segment))
    return (fa_words >= len(re.findall(r"[A-Za-z]+", segment)) > 0
            and bool(re.search(r"[؟،؛][ \t]*$", segment)))


# Tokens with no Persian letters: a code span, or a word ending in a Latin
# letter or an ASCII digit.
_LTR_TOKEN = r"(?:`[^`\n]+`|[^\s`،؛؟«»()\u0600-\u06ff→⇒\u2066-\u2069]*[A-Za-z0-9%])"
_ARROW_CHAIN = re.compile(_LTR_TOKEN + r"(?:[ \t]*[→⇒][ \t]*" + _LTR_TOKEN + r")+")
_ARROW_KEEP = re.compile(r"\u2066[^\u2069\n]*\u2069|`[^`\n]+`|(?:کلید|فلش|پیکان|دکمهٔ?|علامت)[ \t]+[→⇒]")
_ARROW_FLIP = {"→": "←", "⇒": "⇐"}


def fix_arrows(text: str) -> str:
    """Make arrows in right-to-left lines point along the reading direction.

    «مقدمه → روش» is laid out from right to left while the arrow keeps pointing
    right, so it reads backwards: it becomes «مقدمه ← روش». In «1.9 → 1.10» the
    two numbers swap sides; the whole run is wrapped in U+2066…U+2069 instead.
    A run that starts with a Latin name (React → Vue) already displays in order.
    Fenced code, code spans and English lines are untouched. Idempotent.
    """
    fenced = fenced_lines(text)
    out = []
    for i, line in enumerate(text.split("\n")):
        if i in fenced or not ("→" in line or "⇒" in line):
            out.append(line)
            continue
        rtl = first_strong(_HTML_TAG.sub("", line)) == "R"
        kept: List[str] = []

        def _keep(s: str) -> str:
            kept.append(s)
            return _placeholder(len(kept) - 1, s)

        def _chain(m):
            starts_latin = re.match(r"`?[^A-Za-z0-9]*[A-Za-z]", m[0])
            return _keep(m[0] if starts_latin or not rtl else "\u2066" + m[0] + "\u2069")

        line = re.sub(r"\u2066[^\u2069\n]*\u2069", lambda m: _keep(m[0]), line)
        line = _ARROW_CHAIN.sub(_chain, line)
        line = _ARROW_KEEP.sub(lambda m: _keep(m[0]), line)
        for m in reversed(list(re.finditer(r"[→⇒]", line))):
            before = re.search(r"\S*[ \t]*$", line[:m.start()])[0]
            after = re.match(r"[ \t]*\S*", line[m.end():])[0]
            persian = [bool(re.search(r"[\u0600-\u06ff]", s)) for s in (before, after)]
            if rtl or all(persian):
                line = line[:m.start()] + _ARROW_FLIP[m[0]] + line[m.end():]
        out.append(restore_regions(line, kept))
    return "\n".join(out)


def fenced_lines(text: str) -> set:
    """Zero-based numbers of the lines that belong to fenced code blocks."""
    out: set = set()
    for m in _FENCED_CODE.finditer(text):
        first = text.count("\n", 0, m.start())
        out.update(range(first, first + m.group(0).count("\n") + 1))
    return out


def fix_bidi(text: str) -> str:
    """Prefix RLM to Persian lines (and table cells) that begin with Latin.

    OPT-IN, for text that will be pasted or displayed as plain text or Markdown
    (chat, Telegram, GitHub, notes, email bodies). The better fix is always to
    rewrite the sentence so it starts with a Persian word — «کتابخانه‌ی React
    …» instead of «React …» — and this function is the fallback for lines that
    must start with a name or code identifier.

    Never use it on code, file names, data files, or HTML/DOCX (those carry
    direction in markup: dir="rtl", <w:bidi/>). The mark is invisible on
    purpose, which is also why it is kept out of the default --edit pipeline:
    invisible characters break search and copy-paste into code, so they must be
    something you ask for. This is display direction, not concealment — the
    output reads the same, it just renders the right way round.

    Idempotent; fenced code blocks are left untouched.
    """
    out: List[str] = []
    fenced = fenced_lines(text)
    for i, line in enumerate(text.split("\n")):
        stripped = line.lstrip()
        if i in fenced or not stripped:
            out.append(line)
            continue
        if stripped.startswith("|"):
            cells = re.split(r"(?<!\\)\|", line)  # «\\|» is a pipe inside a cell
            fixed = []
            for cell in cells:
                if needs_rlm(cell):
                    lead = len(cell) - len(cell.lstrip(" \t"))
                    cell = cell[:lead] + RLM + cell[lead:]
                fixed.append(cell)
            out.append("|".join(fixed))
            continue
        prefix = _LINE_PREFIX.match(line).group(1)
        body = line[len(prefix):]
        if needs_rlm(body):
            line = prefix + RLM + body
        out.append(line)
    return "\n".join(out)


def clean(
    text: str,
    steps: Optional[Sequence[Callable[[str], str]]] = None,
) -> str:
    """Apply a pipeline of cleanup functions in order.

    If `steps` is None, uses PERSIAN_STEPS (the davat default).
    """
    if steps is None:
        steps = PERSIAN_STEPS
    for step in steps:
        text = step(text)
    return text


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

_FN_REGISTRY = {
    "convert_digits": convert_digits,
    "remove_links": remove_links,
    "remove_mentions": remove_mentions,
    "remove_hashtags": remove_hashtags,
    "remove_emojis": remove_emojis,
    "remove_markdown": remove_markdown,
    "remove_punctuations": remove_punctuations,
    "fix_multiple_punctuations": fix_multiple_punctuations,
    "remove_ellipsis": remove_ellipsis,
    "strip_characters": strip_characters,
    "remove_extra_spaces": remove_extra_spaces,
    "normalize_persian": normalize_persian,
    "fix_arabic_chars": fix_arabic_chars,
    "fix_persian_punctuation": fix_persian_punctuation,
    "fix_punctuation_spacing": fix_punctuation_spacing,
    "fix_ezafe": fix_ezafe,
    "fix_ellipsis": fix_ellipsis,
    "fix_repeated_punctuation": fix_repeated_punctuation,
    "fix_zwnj_verbs": fix_zwnj_verbs,
    "fix_zwnj_suffixes": fix_zwnj_suffixes,
    "fix_zwnj_possessives": fix_zwnj_possessives,
    "fix_zwnj_compound_verbs": fix_zwnj_compound_verbs,
    "edit_persian": edit_persian,
    "fix_bidi": fix_bidi,
    "fix_arrows": fix_arrows,
    "spellcheck": spellcheck,
    "clean": clean,
}

_PRESETS = {
    "persian": PERSIAN_STEPS,
    "minimal": MINIMAL_STEPS,
    "editor": EDITOR_STEPS,
}


def _parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="persian_cleanup",
        description="Persian text cleanup, normalization, and editorial toolkit "
                    "(merges paknevis + davat).",
    )
    p.add_argument("text", nargs="?", help="Input text. If omitted, read from --in or stdin.")
    p.add_argument("--in", dest="in_path", help="Read input from this file.")
    p.add_argument("--out", dest="out_path", help="Write output to this file (default: stdout).")
    p.add_argument(
        "--edit", action="store_true",
        help="Paknevis-style editorial pass (conservative, preserves content).",
    )
    p.add_argument(
        "--bidi", action="store_true",
        help="Opt-in: prefix an invisible RLM (U+200F) to Persian lines and table "
             "cells that start with a Latin word, so chat apps, GitHub and Telegram "
             "render them right-to-left. For plain-text/Markdown output only. "
             "Combine with --edit, or use alone.",
    )
    p.add_argument(
        "--normalize", action="store_true",
        help="Run normalize_persian() (davat-style comprehensive normalization).",
    )
    p.add_argument(
        "--spellcheck", action="store_true",
        help="Also fix common misspellings and list other suspect words on stderr "
             "(with --edit or --normalize).",
    )
    p.add_argument(
        "--fn", help="Run a single function by name. Use --list to see all.",
    )
    p.add_argument(
        "--to", default="fa", choices=("fa", "en", "ar"),
        help="For convert_digits: target script (default: fa).",
    )
    p.add_argument(
        "--keep", default="fa",
        help="For strip_characters: comma-separated scripts (e.g. 'fa,en').",
    )
    p.add_argument(
        "--keep-hashtag-text", action="store_true", default=True,
        help="For remove_hashtags: keep the hashtag body text (default).",
    )
    p.add_argument(
        "--drop-hashtag-text", dest="keep_hashtag_text", action="store_false",
        help="For remove_hashtags: drop the whole hashtag.",
    )
    p.add_argument(
        "--use-dictionary", action="store_true",
        help="For normalize_persian: enable dictionary-aware collapse.",
    )
    p.add_argument(
        "--steps",
        help="Comma-separated pipeline of function names (e.g. 'remove_links,remove_emojis').",
    )
    p.add_argument(
        "--preset", choices=tuple(_PRESETS.keys()),
        help="Use a preset pipeline.",
    )
    p.add_argument("--json", action="store_true", help="Output JSON with input/output/steps.")
    p.add_argument("--list", action="store_true", help="List all available functions and exit.")
    p.add_argument("--version", action="version", version=f"persian_cleanup {__version__}")
    return p.parse_args(argv)


def _read_input(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.in_path:
        with open(args.in_path, "r", encoding="utf-8") as fh:
            return fh.read()
    # Read from stdin if it's not a TTY (piped input)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    sys.stderr.write("error: no input provided. Pass text as arg, --in FILE, or pipe via stdin.\n")
    sys.exit(2)


def _write_output(args: argparse.Namespace, text: str) -> None:
    if args.out_path:
        with open(args.out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")


def main(argv: Optional[Sequence[str]] = None) -> int:
    # Windows consoles and pipes often default to cp1252, which has no Persian.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = _parse_args(argv)

    if args.list:
        for name in sorted(_FN_REGISTRY):
            print(name)
        print()
        print("Presets: " + ", ".join(_PRESETS))
        return 0

    text = _read_input(args)
    applied = []

    if args.fn:
        if args.fn not in _FN_REGISTRY:
            sys.stderr.write(f"error: unknown function {args.fn!r}. Use --list.\n")
            return 2
        fn = _FN_REGISTRY[args.fn]
        # Bind extra args for specific functions
        if args.fn == "convert_digits":
            out = fn(text, to=args.to)
        elif args.fn == "strip_characters":
            keep = [k.strip() for k in args.keep.split(",")]
            out = fn(text, keep=keep)
        elif args.fn == "remove_hashtags":
            out = fn(text, keep_text=args.keep_hashtag_text)
        elif args.fn == "normalize_persian":
            out = fn(text, use_dictionary=args.use_dictionary)
        else:
            out = fn(text)
        applied = [args.fn]
    elif args.preset:
        out = clean(text, steps=_PRESETS[args.preset])
        applied = [args.preset]
    elif args.steps:
        names = [s.strip() for s in args.steps.split(",") if s.strip()]
        steps = []
        for n in names:
            if n not in _FN_REGISTRY:
                sys.stderr.write(f"error: unknown function {n!r}. Use --list.\n")
                return 2
            steps.append(_FN_REGISTRY[n])
        out = clean(text, steps=steps)
        applied = names
    elif args.edit:
        out = edit_persian(text, do_spellcheck=args.spellcheck)
        applied = ["edit_persian"] + (["spellcheck"] if args.spellcheck else [])
    elif args.bidi:
        out = fix_bidi(text)
        applied = ["fix_bidi"]
    elif args.normalize:
        out = normalize_persian(text, use_dictionary=args.use_dictionary)
        if args.spellcheck:
            out = spellcheck(out)
        applied = ["normalize_persian"] + (["spellcheck"] if args.spellcheck else [])
    else:
        # Default: davat-style aggressive clean
        out = clean(text)
        applied = ["PERSIAN_STEPS"]

    if args.bidi and "fix_bidi" not in applied:
        out = fix_bidi(out)
        applied.append("fix_bidi")

    suggestions = spellcheck_suggestions(out) if args.spellcheck else []
    if args.json:
        payload = {
            "input": text,
            "output": out,
            "steps_applied": applied,
        }
        if args.spellcheck:
            payload["spelling_suggestions"] = suggestions
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    else:
        _write_output(args, out)
        for word, suggestion in suggestions:
            sys.stderr.write(f"spelling: «{word}» → «{suggestion}»? (not applied)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
