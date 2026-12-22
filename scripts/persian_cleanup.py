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
from functools import partial
from typing import Callable, Iterable, List, Optional, Sequence, Union

# One protection layer shared with fa_lint.py: a fixer and a checker that
# disagree about what counts as "code" is how a broken link passes review.
try:
    from scripts.fa_regions import (
        PROTECT_OPEN, PROTECT_CLOSE, RegionMasker, protect_regions, restore_regions,
        is_machine_token, split_table_cells,
    )
except ImportError:
    try:
        from fa_regions import (
            PROTECT_OPEN, PROTECT_CLOSE, RegionMasker, protect_regions, restore_regions,
            is_machine_token, split_table_cells,
        )
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fa_regions import (
            PROTECT_OPEN, PROTECT_CLOSE, RegionMasker, protect_regions, restore_regions,
            is_machine_token, split_table_cells,
        )

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

__version__ = "1.12.0"  # keep in sync with SKILL.md and .claude-plugin/plugin.json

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

# Preverb particles that join the verb stem with ZWNJ removal (compound verbs).
# 'در', 'بر', 'بی' are excluded because they are common prepositions/adjectives
# (e.g. 'بی داشتن', 'در گفتن', 'بر داشتن') whose automatic joining corrupts prose.
_COMPOUND_PREFIXES = ("فرا", "باز", "فرورد", "وا")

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
_ELLIPSIS_DOTS = re.compile(r"(?:\.\s*){2,}\.")        # ... or . . .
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
# The masking itself lives in fa_regions.py, imported above: the fixer and the
# linter must agree on exactly what counts as code, a URL, a placeholder or a
# quotation, or one will "fix" what the other could not even see.

# Collapsed-letter pattern: عااااللللیییی → عالی (3+ repeats → 1)
_REPEATED_LETTER = re.compile(r"(.)\1{2,}")
_REPEATED_LETTER_DICT = re.compile(r"(.)\1+")

# Common Persian misspellings → correct form (curated subset for spellcheck)
# This is NOT a full dictionary — it covers frequent mistakes.
_COMMON_MISSPELLINGS = {
    "بهشتی": "بهشتی",
    "لطفا": "لطفاً",
    "ممنون": "ممنون",
    "متشکرم": "متشکرم",
    "انشاالله": "ان‌شاءالله",
    "انشاءالله": "ان‌شاءالله",
    "ان شا الله": "ان‌شاءالله",
    "بهرحال": "به‌هرحال",
    "به هر حال": "به‌هرحال",
    "میتوان": "می‌توان",
    "می‌توانم": "می‌توانم",
    "چطور": "چطور",
    "کی": "کی",
    "که": "که",
    "است": "است",
    "هست": "هست",
    "بود": "بود",
    "شد": "شد",
    "داد": "داد",
    "خواست": "خواست",
    "رفت": "رفت",
    "آمد": "آمد",
    "دید": "دید",
    "گفت": "گفت",
    "کرد": "کرد",
    "داد": "داد",
    "زد": "زد",
    "خورد": "خورد",
    "نوشت": "نوشت",
    "دانست": "دانست",
    "شناخت": "شناخت",
    "فهمید": "فهمید",
    "بخشود": "بخشود",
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
    # Never rewrite a digit that belongs to code, a URL, a version, a path or a
    # placeholder: the mask knows them all, and a second mask call on already
    # masked text is harmless.
    masked, tokens = protect_regions(text, table_rows=False)
    if to == "fa":
        out = _translate_outside_codepoints(masked, {**_EN_TO_FA, **_AR_TO_FA})
        # «.» between Persian digits is wrong in Persian text: use «٫» U+066B.
        out = re.sub(r"(?<=[۰-۹])\.(?=[۰-۹])", "\u066b", out)
    elif to == "en":
        en_map = {**_FA_TO_EN, **{ord(a): e for a, e in zip(AR_DIGITS, EN_DIGITS)}}
        out = _translate_outside_codepoints(masked, en_map)
    elif to == "ar":
        ar_map = {**{ord(e): a for e, a in zip(EN_DIGITS, AR_DIGITS)},
                  **{ord(f): a for f, a in zip(FA_DIGITS, AR_DIGITS)}}
        out = _translate_outside_codepoints(masked, ar_map)
    else:
        raise ValueError(f"to must be 'fa', 'en', or 'ar', got {to!r}")
    return restore_regions(out, tokens)


def fix_digits_in_context(text: str) -> str:
    """convert_digits on Persian lines only: an English sentence keeps 3, not ۳."""
    lines = []
    for line in text.split("\n"):
        if re.search(r"[\u0600-\u06ff]", line):
            line = convert_digits(line)
            line = re.sub(r"(?<=[۰-۹])%", "\u066a", line)
        lines.append(line)
    return "\n".join(lines)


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
        body = line[len(indent):]
        # Two trailing spaces are a Markdown hard line break: keep exactly two
        # (and take them out of the way before collapsing inner runs).
        m_trail = re.search(r"[ \t]+$", body)
        trailing = m_trail.group(0) if m_trail else ""
        body = _ACCIDENTAL_SPACE.sub(" ", body[:len(body) - len(trailing)] if trailing else body)
        body = body + ("  " if body and trailing.startswith("  ") else "")
        lines.append(indent + body if body else "")
    text = "\n".join(lines)
    # Trim surrounding blank space, but keep one trailing newline if the input
    # had one: files normally end with a newline, and dropping it shows up as a
    # spurious diff in every version-controlled document the tool touches.
    ends_with_newline = text.endswith("\n")
    text = text.strip()
    if ends_with_newline:
        text += "\n"
    return text


# ---------------------------------------------------------------------------
# paknevis-style editorial fixes (typographic, conservative, idempotent)
# ---------------------------------------------------------------------------

def fix_arabic_chars(text: str) -> str:
    """Map Arabic ي/ك/ة/ؤ/إ/أ to their Persian equivalents."""
    return text.translate(_ARABIC_TO_PERSIAN)


_PERSIAN_LETTER = re.compile(r"[\u0600-\u06ff]")
_LATIN_LETTER = re.compile(r"[A-Za-z\u00c0-\u024f]")

# Marks that carry no language of their own while scanning back for the
# nearest strong letter.
_NEUTRAL_BEFORE = set(" \t\n\r\u200c\u200e\u200f.,;:!?-–—_/\\()[]{}<>«»\"'…،؛؟٪٬٫")


def _language_before(text: str, index: int) -> Optional[str]:
    """Language of the nearest strong letter to the left: 'fa', 'latin' or None."""
    j = index - 1
    while j >= 0:
        ch = text[j]
        if ch in _NEUTRAL_BEFORE or ch.isdigit():
            j -= 1
            continue
        if _PERSIAN_LETTER.match(ch):
            return "fa"
        if _LATIN_LETTER.match(ch):
            return "latin"
        return None
    return None


def normalize_quote_marks(text: str) -> str:
    """Straight quotes around Persian text become «»; English quoting stays.

    A Persian document quotes English too («git status»), and rewriting the
    English quotation marks makes the quoted text wrong.
    """
    def _double(m):
        inner = m.group(1)
        return "«" + inner + "»" if _PERSIAN_LETTER.search(inner) else m.group(0)

    text = re.sub(r'"([^"\n]*)"', _double, text)

    def _single(m):
        lead, inner = m.group(1), m.group(2)
        if not _PERSIAN_LETTER.search(inner):
            return m.group(0)
        return lead + "«" + inner + "»"

    return re.sub(r"(^|\s)'([^'\n]+)'", _single, text)


def fix_persian_punctuation(text: str) -> str:
    """Convert English punctuation to Persian where the context is Persian:
    ? → ؟, ; → ؛, , → ،, and "..." → «...» (paired guillemets).
    A comma between digit groups becomes the Persian thousands separator (٬).

    English keeps its punctuation: only a mark whose nearest strong letter to
    the left is Persian is converted («Count 3, stop?» is untouched).
    """
    # Comma between digit groups → Persian thousands separator (٬ U+066C)
    text = re.sub(r"(?<=[0-9۰-۹]),(?=[0-9۰-۹]{3}\b)", "\u066c", text)
    text = normalize_quote_marks(text)
    marks = {"?": "؟", ";": "؛", ",": "،"}

    def _convert(m):
        ch = m.group(0)
        return marks[ch] if _language_before(text, m.start()) == "fa" else ch

    return re.sub(r"[,;?]", _convert, text)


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


_WORDS_CACHE: Optional[set] = None

# Function words: a suffix after one of these is almost never an enclitic
# («یک مان دارم» is not «یک‌مان»).
_STOPWORDS = {
    "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه", "ده",
    "من", "تو", "او", "ما", "شما", "آنها", "آن‌ها", "این", "آن", "اینها",
    "هم", "به", "که", "چه", "نه", "در", "از", "با", "را", "و", "یا", "تا", "بر",
    "برای", "اگر", "اما", "همان", "چنین", "هر", "همه", "هیچ", "چند", "خود",
    "خیلی", "بسیار", "فقط", "همچنین", "دیگر", "عدد", "نسخه", "صفحه", "خط", "بند",
}


def _words() -> set:
    """The bundled word list, loaded once; empty when unavailable."""
    global _WORDS_CACHE
    if _WORDS_CACHE is None:
        _WORDS_CACHE = load_dictionary()
    return _WORDS_CACHE


def _join_is_a_word(stem: str, suffix: str) -> bool:
    """True when «stem + ZWNJ + suffix» is a known word.

    Conservative by design: with no dictionary available we keep the old
    behaviour, but with one we only join forms that exist, so «می شود» joins
    while «می میلادی» and «لباس تر» stay as written.
    """
    words = _words()
    if not words:
        return stem not in _STOPWORDS
    return stem + ZWNJ + suffix in words


def _suffix_host_ok(word: str) -> bool:
    """A word that can plausibly carry an enclitic or plural suffix."""
    return bool(word) and word not in _STOPWORDS and not re.fullmatch(r"[0-9۰-۹]+", word)


def fix_zwnj_verbs(text: str) -> str:
    """Insert ZWNJ between verb prefix and verb stem.
    'می روم' → 'می‌روم', 'نمی شود' → 'نمی‌شود'.

    Only when the joined form is a real word: «ماه می میلادی» keeps its space.
    """
    def _join(m):
        prefix, stem = m.group(1), m.group(2)
        joined = prefix + ZWNJ + stem
        words = _words()
        if words and joined not in words:
            return m.group(0)
        return joined

    return re.sub(r"\b(ن?می)[ \t]+([ء-ی]{2,})", _join, text)


# Preverb + stem pairs that are genuinely one lexical verb. A space between
# «باز» and «شد» (the door opened), «در» and «باز کرد», or «باز» and «کرد» is
# ordinary syntax, not a broken compound; joining it changes the meaning.
_COMPOUND_VERB_PAIRS = {
    ("فرا", "گرفتن"), ("فرا", "گرفت"), ("فرا", "گرفته"),
    ("باز", "گشتن"), ("باز", "گشت"), ("باز", "گشتم"),
    ("وا", "گذاشتن"), ("وا", "گذاشت"),
    ("در", "یافتن"), ("در", "یافت"),
}


def fix_zwnj_compound_verbs(text: str) -> str:
    """Remove the space inside compound verbs formed from preverb + verb stem.
    'فرا گرفتن' → 'فراگرفتن', 'باز گشتن' → 'بازگشتن'.
    """
    pattern = re.compile(
        r"\b(" + "|".join(_COMPOUND_PREFIXES) + r")[ \t]+([ء-ی]{2,})\b"
    )

    def _join(m):
        pair = (m.group(1), m.group(2))
        return m.group(1) + m.group(2) if pair in _COMPOUND_VERB_PAIRS else m.group(0)

    return pattern.sub(_join, text)


_LEXICAL_COMPARATIVES = {"بهتر", "بیشتر", "کمتر", "پیشتر", "بدتر", "مهتر", "کهتر"}

# «تر» as an independent adjective (wet / fresh) in these hendiadys pairs:
# تر و تمیز، تر و تازه، تر و خشک … Only these may be un-joined.
_TAR_IDIOMS = {
    "تمیز", "تازه", "فرز", "خشک", "خالی", "چابک", "کثیف", "مرتب", "شاداب",
    "ترد", "باریک", "برشته", "نرم", "براق", "شیرین", "خنک", "مرطوب",
}
_COORD_COMP_AHEAD = re.compile(r"^\s+و\s+([ء-یء-۾]+)(?:\s+تر\b|\u200cتر\b)")


def _is_coord_comparative(tail: str) -> bool:
    """Check if ' و Y' represents a coordinated comparative (e.g. ' و پیچیده‌تر', ' و بهتر')."""
    if _COORD_COMP_AHEAD.match(tail):
        return True
    m_lex = re.match(r"^\s+و\s+([ء-یء-۾]+)\b", tail)
    return bool(m_lex and m_lex.group(1) in _LEXICAL_COMPARATIVES)


def fix_zwnj_suffixes(text: str) -> str:
    """Insert ZWNJ before comparative/superlative/plural suffixes.
    'کثیف تر' → 'کثیف‌تر', 'کتاب ها' → 'کتاب‌ها', 'خوب ترین' → 'خوب‌ترین'.

    Rule-based 'تر':
    - Coordinated comparatives ('سخت تر و پیچیده تر', 'قوی تر و شجاع تر', 'بزرگ تر و بهتر'):
      both 'تر' elements are comparative suffixes and receive ZWNJ.
    - Coordinated non-comparative compounds ('تر و تمیز', 'تر و تازه', 'تر و فرز', 'تر و خشک'):
      'تَر' is an independent adjective in a hendiadys compound; it stays detached.
      Also un-joins any mistakenly attached 'X‌تر و Y' (e.g. 'سایت‌تر و تمیز' → 'سایت تر و تمیز').
    """
    # 1. plural suffixes: ها, های, هایی (never after a function word)
    text = re.sub(
        r"([ء-یء-۾]+)[ \t]+(ها(?:ی|یی)?)\b",
        lambda m: (m.group(1) + ZWNJ + m.group(2)) if _suffix_host_ok(m.group(1)) else m.group(0),
        text,
    )
    # 2. superlative suffix 'ترین' (always a suffix, never independent)
    text = re.sub(
        r"([ء-یء-۾]{2,})[ \t]+(ترین)\b",
        lambda m: (m.group(1) + ZWNJ + m.group(2)) if _suffix_host_ok(m.group(1)) else m.group(0),
        text,
    )

    # 3. un-join mistakenly attached 'تر' ONLY in the «تر و تمیز» idiom family:
    # «ارزان‌تر و مطمئن» is a comparative followed by another adjective and
    # must stay joined.
    def _unjoin_if_idiom(m):
        w, tail = m.group(1), m.group(2)
        if tail not in _TAR_IDIOMS:
            return m.group(0)
        return f"{w} تر و {tail}"

    text = re.sub(r"([ء-یء-۾]+)" + ZWNJ + r"تر[ \t]+و[ \t]+([ء-یء-۾]+)", _unjoin_if_idiom, text)

    # 4. comparative suffix 'تر': join only when the joined form is a word
    def _join_tar(m):
        w = m.group(1)
        tail = text[m.end():m.end() + 40]
        if tail.startswith(" و "):
            if _is_coord_comparative(tail):
                return w + ZWNJ + "تر"
            return m.group(0)  # Keep detached: تر و تمیز
        return w + ZWNJ + "تر" if _join_is_a_word(w, "تر") else m.group(0)

    text = re.sub(r"([ء-یء-۾]{2,})[ \t]+تر\b", _join_tar, text)
    return text


def fix_zwnj_possessives(text: str) -> str:
    """Insert ZWNJ before possessive enclitics.
    'خانه ام' → 'خانه‌ام', 'کتابت' (no space — already joined correctly).

    The host must be a content word: «من یک مان دارم» is not «یک‌مان».
    """
    pattern = re.compile(
        r"([ء-یء-۾][ء-یء-۾]*?)[ \t]+(" + "|".join(_POSSESSIVES) + r")\b"
    )
    return pattern.sub(
        lambda m: (m.group(1) + ZWNJ + m.group(2)) if _suffix_host_ok(m.group(1)) else m.group(0),
        text,
    )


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
        c_4to2 = re.sub(r"(.)\1{3,}", r"\1\1", core)         # 4+ → 2
        c_3to2 = re.sub(r"(.)\1{2,}", r"\1\1", core)         # 3+ → 2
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

_LENGTH_INDEX = {}


def _length_index(dictionary):
    """Dictionary words bucketed by length, built once per dictionary object."""
    entry = _LENGTH_INDEX.get(id(dictionary))
    if entry is None or entry[0] is not dictionary:
        buckets = {}
        for w in dictionary:
            buckets.setdefault(len(w), []).append(w)
        entry = (dictionary, buckets)
        _LENGTH_INDEX.clear()
        _LENGTH_INDEX[id(dictionary)] = entry
    return entry[1]


def spellcheck_suggestions(
    text: str,
    dictionary: Optional[set] = None,
    max_distance: int = 1,
) -> List[tuple]:
    """Words that look misspelled, as (word, suggestion). Never edits text.

    Only pure Persian-letter words are considered: code, placeholders, URLs,
    numbers and Latin fragments are skipped. The caller decides what to apply.
    """
    if dictionary is None:
        dictionary = load_dictionary()
    if not dictionary:
        return []
    masked, _ = protect_regions(text, table_rows=False)
    buckets = _length_index(dictionary)
    out = []
    for tok in masked.split(" "):
        m = re.match(r"^(\W*)(\S+?)(\W*)$", tok)
        if not m:
            continue
        core = m.group(2)
        if not core or core in dictionary or ZWNJ in core or len(core) < 3:
            continue
        if re.search(r"[^\u0600-\u06ff]", core):
            continue
        best, best_key = None, (max_distance + 1, 1, float("inf"))
        collapsed = re.sub(r"(.)\1+", r"\1", core)
        for length in range(max(1, len(core) - max_distance), len(core) + max_distance + 1):
            for w in buckets.get(length, ()):
                d = _levenshtein(core, w, max_distance=max_distance + 1)
                if d <= max_distance:
                    key = (d, 0 if (w == collapsed and w != core) else 1,
                           _DICT_RANK.get(w, float("inf")))
                    if key < best_key:
                        best_key, best = key, w
        if best is not None:
            out.append((core, best))
    return out


def spellcheck(
    text: str,
    dictionary: Optional[set] = None,
    max_distance: int = 1,
) -> str:
    """Apply only the curated, unambiguous misspellings; never guesses.

    Replacing every out-of-dictionary word with its nearest neighbour turned
    «مؤلف» into «مکلف», «رأی» into «روی» and «5» into «و». Automatic
    replacement is now limited to the table below; everything else is a
    suggestion from spellcheck_suggestions() for a human to accept.
    """
    masked, tokens = protect_regions(text, table_rows=False)
    for wrong, right in _COMMON_MISSPELLINGS.items():
        if wrong == right:
            continue
        masked = re.sub(
            r"(?<![\w\u200c])" + re.escape(wrong) + r"(?![\w\u200c])", right, masked
        )
    return restore_regions(masked, tokens)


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
    fix_digits_in_context,     # convert_digits, Persian lines only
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

    If `do_spellcheck=True`, also runs the spell-checker at the end.
    """
    tokens: Sequence[str] = ()
    if protect_code:
        # Two passes: freeze code and machine tokens first, normalise quote
        # marks only in the prose that is left, then freeze the quotations
        # too (the skill's rule is that quotations are never edited). One
        # masker keeps the two passes' token names from colliding.
        masker = RegionMasker()
        text, _ = protect_regions(text, table_rows=True, quotes=False, masker=masker)
        text = normalize_quote_marks(text)
        text, _ = protect_regions(text, table_rows=False, quotes=True, masker=masker)
        tokens = masker.tokens
    else:
        text = normalize_quote_marks(text)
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
_LINE_PREFIX = re.compile(
    r"^([ \t]*(?:>[ \t]*)*(?:#{1,6}[ \t]+|[-*+][ \t]+\[[ xX]\][ \t]+|[-*+][ \t]+|\d+[.)][ \t]+)?)"
)
_FENCE_PREFIX = re.compile(r"^(?:[ \t]*>[ \t]?)*[ \t]*(`{3,}|~{3,})")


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
    """A Persian-bearing segment whose first strong letter is Latin.

    Chat apps, GitHub, Telegram, most editors and Markdown previews choose each
    paragraph's direction from its FIRST strong character. «React یک کتابخانه
    است.» therefore renders as a left-to-right paragraph: left-aligned, the
    final period on the wrong side, word order scrambled.

    The test is a Persian share of at least a quarter of the letters AND at
    least as many Persian words as Latin words: «Kubernetes چیست؟» is a
    Persian line (one Latin product name, one Persian word), while an English
    sentence that quotes Persian — even several examples — stays English
    because its Latin words outnumber the Persian ones.
    """
    # Protected regions and inline code/URLs are opaque machine text, not a
    # Latin opening word (this also covers callers that pass unmasked text).
    segment = re.sub(PROTECT_OPEN + r"[A-Z\n]*" + PROTECT_CLOSE, " ", segment)
    segment = re.sub(r"`[^`\n]*`|https?://\S+|www\.\S+", " ", segment)
    # A quotation is a citation inside the author's sentence, not the
    # sentence's own language: an English guide quoting «کتابخانه‌ی React»
    # is still an English line and renders correctly as one.
    segment = re.sub(r"«[^»\n]*»|\"[^\"\n]*\"|“[^”\n]*”", " ", segment)
    if segment.lstrip().startswith(RLM) or first_strong(segment) != "L":
        return False
    fa = len(re.findall(r"[\u0600-\u06ff]", segment))
    latin = len(re.findall(r"[A-Za-z\u00c0-\u024f]", segment))
    if not (fa >= 3 and fa * 4 >= fa + latin):
        return False
    fa_words = len(re.findall(r"[\u0600-\u06ff\u200c]+", segment))
    latin_words = len(re.findall(r"[A-Za-z\u00c0-\u024f]+", segment))
    # An English line that lists Persian terms in parentheses (a bilingual
    # heading or a table row) stays English; a Persian sentence has either
    # more Persian letters or its own punctuation (؟ ، ؛).
    has_fa_punct = bool(re.search(r"[؟،؛]", segment))
    return fa_words >= latin_words and (fa > latin or has_fa_punct)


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
    fence = None
    for line in text.split("\n"):
        stripped = line.lstrip()
        m_fence = _FENCE_PREFIX.match(line)
        if fence is not None:
            out.append(line)
            if m_fence and m_fence.group(1)[0] == fence[0] and len(m_fence.group(1)) >= len(fence):
                fence = None
            continue
        if m_fence:
            fence = m_fence.group(1)
            out.append(line)
            continue
        if not stripped:
            out.append(line)
            continue
        if stripped.startswith("|"):
            # Split respecting escaped pipes and code spans: a naive '|'.split
            # puts the RLM inside `code\|more` and corrupts the code.
            fixed = []
            for cell in split_table_cells(line):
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
        help="Also run spell-checker (only meaningful with --edit or --normalize).",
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
        # Write beside the target and replace atomically: a crash mid-write
        # must never truncate the document the user asked to edit.
        tmp = args.out_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, args.out_path)
    else:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")


def main(argv: Optional[Sequence[str]] = None) -> int:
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
        # The editor preset is the editorial pass, so it gets the same code and
        # quotation protection as --edit; the NLP presets stay raw by design.
        if args.preset == "editor":
            out = edit_persian(text, do_spellcheck=args.spellcheck)
        else:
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
            "spellcheck_suggestions": suggestions,
        }
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    else:
        for word, suggestion in suggestions[:20]:
            sys.stderr.write("spellcheck: «%s» → «%s»؟ (not applied)\n" % (word, suggestion))
        _write_output(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
