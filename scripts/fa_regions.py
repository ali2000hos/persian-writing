#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fa_regions.py - protect machine-readable regions before editing Persian text.

One implementation, shared by ``persian_cleanup.py`` (edit/fix) and
``fa_lint.py`` (report): code, URLs, identifiers and placeholders are lifted
out of the text as opaque tokens, the prose between them is processed, and the
tokens are put back byte-identical. A fixer and a checker that disagree about
what counts as "code" are how a linter turns a broken link into a clean bill
of health.

What is protected
-----------------
* Markdown structure: fenced code (any fence length, ``~~~``, blockquote and
  list indentation, unclosed fence to EOF), indented code that looks like code,
  front matter at the start of the file, table rows (optionally), HTML comments
  and tags, reference definitions.
* Inline code spans (any backtick run), LaTeX math, HTML entities, escapes.
* Link and image destinations, URLs, e-mail addresses, IBANs (spaced or not),
  international and Iranian phone numbers, IPv4/IPv6 endpoints, DOIs, English
  citations, file names, versions, snake_case identifiers, hashtags, mentions,
  paths, hardware model tokens, SRT timing lines.
* Placeholders of every common kind: printf (``%1$02d``, ``%.2f``), ICU/brace
  messages (``{count, plural, ...}``), template tags (``{% ... %}``),
  ``${var}``, ``{{count}}`` and escaped sequences (``\\n``, ``\\u200c``).
* Optionally, quoted spans (``«...»``, ``“...”``, ``"..."``): the skill's rule
  is that quotations are never edited.

Placeholders use private-use codepoints and Latin letters only, and keep the
newlines of the region they replace, so line numbers stay aligned for
line-based reporting and ``<!-- fa-lint-ignore -->`` directives.

Python 3.8+, standard library only.
"""
import re

# Private-use sentinels: no digit (convert_digits would rewrite it) and no
# Persian or ASCII punctuation (the other rules would rewrite those).
PROTECT_OPEN = "\ue000"
PROTECT_CLOSE = "\ue001"

# ---------------------------------------------------------------------------
# Markdown structure
# ---------------------------------------------------------------------------

_FENCE_LINE = re.compile(
    r"^(?P<prefix>(?:[ \t]*>[ \t]?)*[ \t]{0,3})"
    r"(?P<fence>`{3,}|~{3,})(?P<rest>.*)$"
)
_FRONT_MATTER = re.compile(r"^\ufeff?---[ \t]*$")
_FRONT_MATTER_END = re.compile(r"^(?:---|\.\.\.)[ \t]*$")
_TABLE_ROW = re.compile(r"^[ \t]*\|.*$", re.MULTILINE)
# Markdown ordered-list markers must stay Latin: a Persian «۱.» is not a list.
_LIST_MARKER = re.compile(r"^[ \t]{0,3}\d+[.)][ \t]")
_REF_DEFINITION = re.compile(r"^[ \t]{0,3}\[[^\]\n]+\]:[ \t]*\S.*$", re.MULTILINE)
_HTML_COMMENT = re.compile(r"<!--[\s\S]*?-->")
_HTML_TAG = re.compile(r"</?[A-Za-z][^>\n]*>")

# ---------------------------------------------------------------------------
# Code and math
# ---------------------------------------------------------------------------

_INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)([\s\S]*?)(?<!`)\1(?!`)")
_ESCAPE = re.compile(r"\\(?:[\\`*_{}\[\]()#+\-.!|<>~$%&]|[ntr])")
_ESCAPED_UNICODE = re.compile(r"\\(?:u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})")
_MATH_BLOCK = re.compile(r"\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]")
_MATH_INLINE_PAREN = re.compile(r"\\\([^\n]+?\\\)")
# Inline $...$ follows Pandoc tex_math_dollars: no space right after the
# opening or right before the closing $, and no digit right after the closing
# one, so "$100 and $200" stays currency.
_MATH_INLINE_DOLLAR = re.compile(
    r"(?<![\\$])\$(?![ \t\n$])(?:\\text\{[^}\n]*\}|\\.|[^$\n\u0600-\u06ff])+?"
    r"(?<![ \t\n\\$])\$(?![0-9$])"
)

# ---------------------------------------------------------------------------
# Technical tokens
# ---------------------------------------------------------------------------

_URL = re.compile(r"https?://[^\s)\]}>\"'\u060c\u061b\u061f]+|www\.[^\s)\]}>\"'\u060c\u061b\u061f]+")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_IBAN_SPACED = re.compile(r"\bIR\d{2}(?:[ ]?\d{2,4}){5,8}\b")
_IBAN_COMPACT = re.compile(r"\b[A-Z]{2}\d{2}[A-Za-z0-9]{12,30}\b")
_PHONE = re.compile(
    r"(?<!\w)(?:"
    r"0098[ .-]?\d{2,3}[ .-]?\d{3}[ .-]?\d{4}"       # 0098 912 345 6789
    r"|\+98[ .-]?\d{2,3}[ .-]?\d{3}[ .-]?\d{4}"      # +98 912 345 6789
    r"|09\d{2}[ .-]?\d{3}[ .-]?\d{4}"                # 0912 345 6789
    r"|0\d{2,3}[ .-]\d{3,4}[ .-]\d{4}"               # 021 1234 5678
    r"|\+\d{1,3}(?:[ .-]?\(?\d{1,4}\)?){2,4}"        # international
    r")\b"
)
_IPV4 = re.compile(r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?::[0-9]{1,5})?\b")
_IPV6 = re.compile(r"\[[0-9A-Fa-f:]+\](?::\d+)?|\b(?:[0-9A-Fa-f]{1,4}:){2,7}[0-9A-Fa-f]{0,4}\b")
_DOI = re.compile(r"\b(?:doi:\s*)?10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
_CITATION = re.compile(r"\([A-Za-z][^)\n]*\d{4}[^)\n]*\)")
_SRT_TIMING = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3}\s+-->\s+.*$", re.MULTILINE)
_TIME_WITH_MS = re.compile(r"\b\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}\b")
_PATH_ABS = re.compile(r"(?<=[\s(«\"'\[=])(?:\.{1,2}/|~/|/)[^\s،؛؟»«)\]]+")
_PATH_REL = re.compile(r"\b(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+")
_HASHTAG_MENTION = re.compile(r"(?<!\w)[@#][^\s#@،؛؟»«]+")
_SNAKE_IDENT = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b")
_MODEL_TOKEN = re.compile(r"\b[A-Za-z0-9]+-[A-Za-z0-9-]*\d+[A-Za-z0-9-]*\b")
_LETTER_DIGITS = re.compile(r"\b[A-Za-z\u0370-\u03ff\u1f00-\u1fff]+[0-9]+[A-Za-z0-9]*\b")
_DIGITS_LETTERS = re.compile(r"\b\d+[A-Z]{1,3}\b")
_FILE_NAME = re.compile(
    r"\b[A-Za-z0-9_.-]+\.(?:py|js|mjs|cjs|ts|tsx|jsx|json|jsonl|md|mdx|txt|ya?ml|xml|"
    r"html?|css|scss|sass|less|sh|bash|zsh|fish|ps1|pdf|docx?|pptx?|xlsx?|odt|ods|odp|"
    r"csv|tsv|png|jpe?g|gif|svg|webp|avif|ico|mp[34]|webm|wav|ogg|flac|zip|gz|tgz|"
    r"tar|rar|7z|toml|ini|cfg|conf|log|lock|sql|db|sqlite|ipynb|rs|go|java|kt|kts|"
    r"swift|php|rb|pl|lua|nix|dart|vue|svelte|astro|tex|bib|po|pot|xliff|srt|vtt|properties)\b",
    re.IGNORECASE,
)
_VERSION_FULL = re.compile(r"\b\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)*\b")
_VERSION_SUFFIXED = re.compile(r"\b\d+\.\d+[-+][A-Za-z0-9.-]+\b")
_VERSION_V = re.compile(r"\b[vV]\d+(?:\.\d+)+(?:[-+][a-zA-Z0-9_.-]*)*\b")
_VERSION_NAMED = re.compile(r"\b[A-Za-z][A-Za-z0-9_.-]*[ \t:=]+\d+(?:\.\d+)+(?:[-+][a-zA-Z0-9_.-]*)*\b")
_UNIT = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:mm|cm|km|kg|mg|µg|ml|mL|L|kbps|Mbps|Gbps|kHz|MHz|GHz|"
    r"ms|s|min|h|MiB|GiB|MB|GB|TB|KB|kW|kWh|mA|mV|kV|°C|°F|px|pt|em|rem)\b"
)
_HTTP_STATUS = re.compile(r"\bHTTP\s+\d{3}\b")

# ---------------------------------------------------------------------------
# Placeholders and markup tokens
# ---------------------------------------------------------------------------

_PRINTF = re.compile(
    r"%(?:[1-9]\d*\$)?[-+#0 ']*\d*(?:\.\d+)?[sdif@xXoegb%]"
    r"|%(?:[1-9]\d*\$)"
    r"|%[1-9]\d*(?![0-9A-Za-z])"
    r"|%\([A-Za-z_][A-Za-z0-9_]*\)[-+#0 ']*\d*(?:\.\d+)?[sdif@xXoegb]"
)
# One level of nested braces: covers {0}, {{count}}, {count, plural, =0 {…}}
_BRACE_MESSAGE = re.compile(r"\{(?:[^{}]|\{[^{}]*\})*\}")
_TEMPLATE_TAG = re.compile(r"\{%[\s\S]*?%\}|\{#[\s\S]*?#\}")
_ENTITY = re.compile(r"&(?:[A-Za-z][A-Za-z0-9]*|#\d+|#[xX][0-9A-Fa-f]+);")

# Directional isolates already wrapping a fragment: keep the marks paired and
# the fragment intact.
_ISOLATE = re.compile(r"[\u2066\u2068][\s\S]*?\u2069")

# Quoted spans (edit profile only): quotations are never edited.
_QUOTED = (
    re.compile(r"«[^»\n]*»"),
    re.compile(r"“[^”\n]*”"),
    re.compile(r'"[^"\n]*"'),
)

# ---------------------------------------------------------------------------
# Masker
# ---------------------------------------------------------------------------


def _encode_index(i):
    """Index -> letters only (no digits, which convert_digits would rewrite)."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def _placeholder(i, original):
    """Token for region i, carrying the region's newlines (line alignment)."""
    return "%s%s%s%s" % (
        PROTECT_OPEN, _encode_index(i), chr(10) * original.count(chr(10)), PROTECT_CLOSE
    )


class RegionMasker:
    """Collects protected regions; pass one masker across several passes.

    Two passes with two maskers would both name their first token
    «\\ue000A\\ue001», and restoring one would replace the other.
    """

    def __init__(self):
        self.tokens = []

    def stash(self, original):
        self.tokens.append(original)
        return _placeholder(len(self.tokens) - 1, original)

    def sub(self, pattern, text):
        return pattern.sub(lambda m: self.stash(m.group(0)), text)


_Masker = RegionMasker  # internal alias


def restore_regions(text, tokens):
    """Put protected regions back exactly as they were."""
    # Later matches can contain earlier placeholders (code inside math, a URL
    # inside a link destination): restore in reverse so the outer token comes
    # back first and the inner placeholders are still addressable.
    for i in reversed(range(len(tokens))):
        text = text.replace(_placeholder(i, tokens[i]), tokens[i])
    return text


# ---------------------------------------------------------------------------
# Profiles
# ---------------------------------------------------------------------------

# Patterns applied in this order to the text between Markdown structure.
_INLINE_ORDER = (
    _ESCAPED_UNICODE,
    _ESCAPE,
    _MATH_BLOCK,
    _MATH_INLINE_PAREN,
    _MATH_INLINE_DOLLAR,
    _SRT_TIMING,
    _URL,
    _EMAIL,
    _IBAN_SPACED,
    _IBAN_COMPACT,
    _PHONE,
    _IPV6,
    _IPV4,
    _DOI,
    _CITATION,
    _TIME_WITH_MS,
    _PATH_ABS,
    _PATH_REL,
    # Versions before the generic letter+digit tokens: otherwise "v1" matches
    # first and the ".28.2" tail is converted to Persian digits. v-prefixed
    # versions come before the bare "X.Y-suffix" form, which would otherwise
    # match the middle of "v1.2.3-beta.1+build.42".
    _VERSION_V,
    _VERSION_FULL,
    _VERSION_NAMED,
    _VERSION_SUFFIXED,
    _FILE_NAME,
    _HASHTAG_MENTION,
    _SNAKE_IDENT,
    _MODEL_TOKEN,
    _LETTER_DIGITS,
    _DIGITS_LETTERS,
    _UNIT,
    _HTTP_STATUS,
    _PRINTF,
    _TEMPLATE_TAG,
    _BRACE_MESSAGE,
    _ENTITY,
    _ISOLATE,
    _HTML_TAG,
)


def _looks_like_code(line):
    """An indented line is code, not a nested list item, when it looks like code."""
    body = line.strip()
    if not body:
        return False
    if re.match(r"(?:#|//|/\*|\*|<!--|--|\$ |>>> |PS> |C:\\|~/|\w+@\w+:)", body):
        return True
    if re.search(r"[(){}\[\];=<>|&]|``|--\w|\w\(\w", body):
        return True
    # An ASCII-heavy line with digits or quotes is code far more often than prose.
    ascii_letters = len(re.findall(r"[A-Za-z]", body))
    persian = len(re.findall(r"[\u0600-\u06ff]", body))
    return ascii_letters > persian and bool(re.search(r"[0-9\"']", body))


def _protect_link_destinations(text, masker):
    """Mask the destination of [text](dest) / ![alt](dest), balanced parens kept."""
    out, pos = [], 0
    for m in re.finditer(r"!?\[[^\]\n]*\]\(", text):
        if m.start() < pos:
            continue
        start, depth, i = m.end(), 1, m.end()
        while i < len(text) and depth:
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
            i += 1
        if depth:
            continue
        out.append(text[pos:start])
        out.append(masker.stash(text[start:i - 1]))
        out.append(")")
        pos = i
    out.append(text[pos:])
    return "".join(out)


def _protect_structure(text, masker, table_rows):
    """Line-aware pass over fences, front matter, table rows and indented code."""
    lines = text.splitlines(keepends=True)
    out = []
    fence = None
    in_front_matter = False
    previous_blank = True
    for n, line in enumerate(lines):
        stripped = line.rstrip("\r\n")
        if in_front_matter:
            out.append(masker.stash(line))
            if _FRONT_MATTER_END.match(stripped):
                in_front_matter = False
            continue
        if n == 0 and _FRONT_MATTER.match(stripped):
            in_front_matter = True
            out.append(masker.stash(line))
            continue
        m = _FENCE_LINE.match(stripped)
        if fence is not None:
            out.append(masker.stash(line))
            if m and m.group("fence")[0] == fence[0] and len(m.group("fence")) >= len(fence) \
                    and not m.group("rest").strip():
                fence = None
            continue
        if m:
            fence = m.group("fence")
            out.append(masker.stash(line))
            previous_blank = False
            continue
        if table_rows and stripped.lstrip().startswith("|"):
            out.append(masker.stash(line))
            previous_blank = False
            continue
        marker = _LIST_MARKER.match(line)
        if marker:
            out.append(masker.stash(marker.group(0)) + line[marker.end():])
            previous_blank = False
            continue
        indented = line.startswith(("    ", "\t"))
        if indented and previous_blank and _looks_like_code(line):
            out.append(masker.stash(line))
            previous_blank = False
            continue
        out.append(line)
        previous_blank = not stripped.strip()
    return "".join(out)


def protect_regions(text, table_rows=True, quotes=False, masker=None):
    """Return (masked_text, tokens); restore with restore_regions().

    table_rows: mask every Markdown table row (edit profile). Pass False when
        the caller needs to inspect the cells' prose (lint profile).
    quotes: also mask quoted spans, because quotations are never edited.
    masker: continue an earlier masking pass instead of starting a new one.
    """
    masker = masker or RegionMasker()
    text = _protect_structure(text, masker, table_rows)
    text = masker.sub(_HTML_COMMENT, text)
    text = masker.sub(_REF_DEFINITION, text)
    text = masker.sub(_INLINE_CODE, text)
    text = _protect_link_destinations(text, masker)
    for pattern in _INLINE_ORDER:
        text = masker.sub(pattern, text)
    if quotes:
        for pattern in _QUOTED:
            text = masker.sub(pattern, text)
    return text, masker.tokens


# ---------------------------------------------------------------------------
# Machine-token helper for the linter
# ---------------------------------------------------------------------------

_PLACEHOLDER_ANY = re.compile(
    r"%(?:[1-9]\d*\$)?[-+#0 ']*\d*(?:\.\d+)?[sdif@xXoegb%]"
    r"|%(?:[1-9]\d*\$)"
    r"|\{[^{}]*\}"
)


def split_table_cells(line):
    """Split a Markdown table row on «|», respecting escapes and code spans.

    A naive ``line.split('|')`` cuts ``\\|`` and backticked content apart, and
    callers that then edit each "cell" insert marks inside code.
    """
    cells, buf, i, ticks = [], [], 0, 0
    while i < len(line):
        ch = line[i]
        if ch == "\\" and i + 1 < len(line):
            buf.append(line[i:i + 2])
            i += 2
            continue
        if ch == "`":
            run = len(re.match(r"`+", line[i:]).group(0))
            if ticks == 0:
                ticks = run
            elif ticks == run:
                ticks = 0
            buf.append("`" * run)
            i += run
            continue
        if ch == "|" and ticks == 0:
            cells.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return cells


def is_machine_token(token):
    """A whitespace-free token that carries machine data, not Persian prose.

    Used by the linter to decide whether an ASCII digit inside a token is a
    number it should report (۱۲ کتاب) or part of a placeholder, version, path,
    URL or identifier (``%1$02d``, ``/api/v2``, ``report_123.txt``).
    """
    if not token:
        return False
    if _PLACEHOLDER_ANY.search(token) or re.search(r"U\+[0-9A-Fa-f]{4,6}", token):
        return True
    if "§" in token:
        return True
    if re.search(r"https?://|www\.|@|[/\\]|\.[a-z]{2,}|`|_|\$|%|\{|\}", token, re.IGNORECASE):
        return True
    # A hyphen marks a machine token only with Latin letters in it
    # («v1.2.3-beta», «gpt-4o»); «12-13» is still a number to flag.
    if "-" in token and re.search(r"[A-Za-z]", token):
        return True
    # Three-part numbers are versions (1.2.3); «2.5» is a decimal and is
    # flagged as Latin digits in Persian prose, matching the editor.
    return bool(re.fullmatch(r"\+?\d+(?:\.\d+){2,}[.,;،]?", token))


__all__ = [
    "PROTECT_OPEN", "PROTECT_CLOSE", "RegionMasker", "protect_regions",
    "restore_regions", "is_machine_token", "split_table_cells",
]
