#!/usr/bin/env python3
"""
fa_lint.py, LINT Persian text: report orthography and register issues.

Primary role is the --check report: it finds problems that need contextual
judgment (em dashes, attached میشود forms, fake tanvin, stacked !!) that
automated fixers skip. For automated FIXING prefer persian_cleanup.py --edit
(the bundled paknevis+davat toolkit); this script's --fix covers a smaller
safe subset plus tanvin restoration (لطفا → لطفاً).

Usage:
  python3 fa_lint.py --check file.txt [file2.md ...]   # report issues (default)
  python3 fa_lint.py --check --translationese file.txt # also flag translation-style patterns
  python3 fa_lint.py --check --json file.txt           # machine-readable report on stdout
  python3 fa_lint.py --fix file.txt                     # apply SAFE fixes in place
  python3 fa_lint.py --fix --aggressive file.txt        # also riskier fixes
  python3 fa_lint.py --fix --digits file.txt            # also convert digits
  cat text | python3 fa_lint.py --fix -                 # stdin → stdout

Safe fixes (--fix):
  * Arabic ي ك → Persian ی ک ; Arabic-Indic digits ٤٥٦ → Persian ۴۵۶
  * ZWNJ: «می / نمی + verb», plural « ها», enclitics «خانه ام → خانه‌ام»
  * Latin , ; ? between Persian text → ، ؛ ؟
  * Double spaces, space before punctuation

Aggressive fixes (--aggressive):
  * " تر/ترین" → ‌تر/‌ترین   (rare false positives: «تر و تازه»)
  * "quoted Persian" → «quoted Persian»

Report-only (never auto-fixed, need human/context judgment):
  * bidi-start: a Persian line opening with a Latin word (renders LTR),
  * em/en dashes, ة, tanvin-on-Persian words (گاهاً…), attached می (میشود),
    stacked !!, ASCII digits (unless --digits)

Exit code: 0 = clean, 1 = issues found (check) / unfixable issues remain (fix).
"""
import argparse, os, re, sys, unicodedata

try:
    from scripts.fa_regions import (
        protect_regions, restore_regions, is_machine_token, split_table_cells,
    )
    from scripts.persian_cleanup import (
        needs_rlm, is_rtl_dominant, _LINE_PREFIX, load_dictionary,
        fix_zwnj_verbs,
    )
except ImportError:
    try:
        from fa_regions import (
            protect_regions, restore_regions, is_machine_token, split_table_cells,
        )
        from persian_cleanup import (
            needs_rlm, is_rtl_dominant, _LINE_PREFIX, load_dictionary,
        fix_zwnj_verbs,
        )
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fa_regions import (
            protect_regions, restore_regions, is_machine_token, split_table_cells,
        )
        from persian_cleanup import (
            needs_rlm, is_rtl_dominant, _LINE_PREFIX, load_dictionary,
        fix_zwnj_verbs,
        )

PERSIAN = r'؀-ۿ‌'
FA_LETTER = r'[ء-غف-ئپچژکگیة]'
ZWNJ = '‌'

_LEXICAL_COMPARATIVES = {"بهتر", "بیشتر", "کمتر", "پیشتر", "بدتر", "مهتر", "کهتر"}
_COORD_COMP_AHEAD = re.compile(r"^\s+و\s+([ء-یء-۾]+)(?:\s+تر\b|\u200cتر\b)")

def _is_coord_comparative(tail: str) -> bool:
    if _COORD_COMP_AHEAD.match(tail):
        return True
    m_lex = re.match(r"^\s+و\s+([ء-یء-۾]+)\b", tail)
    return bool(m_lex and m_lex.group(1) in _LEXICAL_COMPARATIVES)

ISSUES = []
CURRENT_TOKENS = []
TRANSLATIONESE = False   # set by --translationese

# Translationese / fossil-register patterns (advisory, never auto-fixed)
TRANSLATIONESE_RULES = [
    (re.compile(r'مورد\s+(?:[آ-ی\u200c]+\s+)?قرار\s+(?:گرف|داد|می‌گ|می‌د|بگ|نگ)'),
     '«مورد … قرار گرفتن/دادن» → فعل ساده («استفاده شد»، «بررسی کردیم»)'),
    (re.compile(r'\bتوسط\b'),
     '«توسط» (passive agent) → active sentence or «به‌دست»/«از طرف»'),
    (re.compile(r'\bبر روی\b'), '«بر روی» → «روی»'),
    (re.compile(r'\bبه منظور\b'), '«به منظور» → «برای»'),
    (re.compile(r'\bدر خصوص\b'), '«در خصوص» → «درباره‌ی»'),
    (re.compile(r'\b[آ-ی]*نمود(?:ن|ه|ند|ید|یم)?\b'), '«نمود/نمودن» → «کرد/کردن»'),
    (re.compile(r'در پایان روز'), 'calque of "at the end of the day" → «آخرش» / «در نهایت»'),
]
TATWEEL_RE = re.compile(r'[آ-ی]\u0640+[آ-ی]')

def record(kind, line_no, snippet, suggestion):
    if CURRENT_TOKENS:
        snippet = restore_regions(snippet, CURRENT_TOKENS)
    ISSUES.append((kind, line_no, snippet.strip()[:80], suggestion))

# ---------- safe fixes ----------

ARABIC_MAP = {'ي': 'ی', 'ك': 'ک', 'ىٰ': 'ی', 'ى': 'ی',
              '٠': '۰', '١': '۱', '٢': '۲', '٣': '۳', '٤': '۴',
              '٥': '۵', '٦': '۶', '٧': '۷', '٨': '۸', '٩': '۹'}

ENCLITIC_BLACKLIST = {'به', 'که', 'چه', 'نه', 'سه', 'آنچه', 'اینکه', 'گه'}

# Arabic loans that REQUIRE tanvin (safe to fix when missing)
TANVIN_NEEDED = {'لطفا': 'لطفاً', 'حتما': 'حتماً', 'واقعا': 'واقعاً', 'اصلا': 'اصلاً',
                 'کاملا': 'کاملاً', 'مثلا': 'مثلاً', 'معمولا': 'معمولاً',
                 'تقریبا': 'تقریباً', 'دقیقا': 'دقیقاً', 'فعلا': 'فعلاً',
                 'قطعا': 'قطعاً', 'اتفاقا': 'اتفاقاً', 'احتمالا': 'احتمالاً',
                 'مخصوصا': 'مخصوصاً', 'اساسا': 'اساساً', 'عملا': 'عملاً'}
FA_B_L = r'(?<![؀-ۿ‌])'   # Persian-aware word boundaries
FA_B_R = r'(?![؀-ۿًٌٍَُِّ‌])'

# ---------- هکسره detection ----------
# Persian's most-mocked writing error: confusing the ezafe kasre (کتابِ من) with
# the colloquial clitic «ـه» that stands for «است» (این کتابه = این کتاب است).
# They sound identical, so writers swap them. Detection has to be contextual:
# «کتابه» ending a clause is correct; «کتابه من» is the error.

_HE_NOUNS = set("""خانه خونه نامه برنامه هفته پروژه مدرسه نقشه جمعه قهوه بچه شنبه دقیقه
ثانیه پنجره اندازه سفره کوچه میوه لحظه جمله مرحله نتیجه مقاله هزینه گزینه نمونه زمینه
دسته بسته پوشه شبکه حوزه دوره چهره سلیقه علاقه سابقه تجربه قطعه منطقه فاصله مجموعه
موسسه مسئله مساله وسیله هدیه اجاره اداره اشاره ستاره کناره ساده آماده ایده شماره
اجازه انگیزه اندیشه ترانه بهانه نشانه خاطره پرونده آینده گذشته رابطه ضابطه قاعده
مبادله معامله محاسبه مطالعه مراجعه مصاحبه مقایسه مناقصه مزایده""".split())

_PRON = r'(?:من|تو|ما|شما|او|اون|ایشون|اونا|اینا|خودم|خودت|خودش|این|آن)'

_DICT_RANK_FA: dict = {}


def _resolve_dictionary():
    """Locate the single bundled word list.

    Delegates to persian_cleanup so both scripts agree on where the dictionary
    lives; falls back to the repo layout if that module is not importable.
    """
    import os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        from persian_cleanup import resolve_dictionary_path
        return resolve_dictionary_path()
    except Exception:
        path = os.path.join(os.path.dirname(here), 'assets', 'persian_words.txt')
        return path if os.path.isfile(path) else None


def _load_ranks():
    """Load the bundled frequency-ordered word list (rank = line number)."""
    global _DICT_RANK_FA
    if _DICT_RANK_FA:
        return _DICT_RANK_FA
    path = _resolve_dictionary()
    if path:
        with open(path, encoding='utf-8') as fh:
            for i, line in enumerate(fh):
                w = line.strip()
                if w and w not in _DICT_RANK_FA:
                    _DICT_RANK_FA[w] = i
    return _DICT_RANK_FA


def find_hekasre(text):
    """Return [(matched_text, suggestion, tier)] for probable هکسره errors.

    Tier A (high confidence): «Xه» is not a word at all while «X» is, and it sits
    before another word, so the ه can only be a misplaced ezafe.
    Tier B (medium): «Xه» exists but is far rarer than «X», and a pronoun follows.
    Precision is favoured over recall: a lint that cries wolf gets ignored.
    """
    rank = _load_ranks()
    INF = 10 ** 9
    if not rank:
        return []
    r = lambda w: rank.get(w, INF)
    out = []
    for m in re.finditer(r'(?<![‌آ-ی])([آ-ی]{2,})ه\s+([آ-ی]{2,})', text):
        stem, nxt = m.group(1), m.group(2)
        whole = stem + 'ه'
        if whole.endswith('انه') or whole in _HE_NOUNS or r(stem) == INF:
            continue
        if r(whole) == INF:
            out.append((m.group(0), f'{stem}ِ {nxt}', 'A'))
    for m in re.finditer(r'(?<![‌آ-ی])([آ-ی]{2,})ه\s+(' + _PRON + r')(?![آ-ی])', text):
        stem, nxt = m.group(1), m.group(2)
        whole = stem + 'ه'
        if whole.endswith('انه') or whole in _HE_NOUNS or r(stem) == INF or r(whole) == INF:
            continue
        if r(whole) > r(stem) * 3 and r(whole) > 20000:
            out.append((m.group(0), f'{stem}ِ {nxt}', 'B'))
    return out

def fix_safe(text):
    # Arabic characters → Persian
    for a, p in ARABIC_MAP.items():
        text = text.replace(a, p)
    # می / نمی + following Persian word  →  ZWNJ, dictionary-gated so
    # «می میلادی» stays two words and only real verbs like «می شود» join.
    text = fix_zwnj_verbs(text)
    # plural ها / های / هایی after a Persian word (space → ZWNJ)
    text = re.sub(r'(' + FA_LETTER + r') (ها(?:ی|یی)?)(?![' + PERSIAN.strip('[]') + r'])',
                  r'\1' + ZWNJ + r'\2', text)
    # enclitics after final ه: خانه ام → خانه‌ام  (skip به/که/چه/نه/سه…)
    def _encl(m):
        w = m.group(1)
        return m.group(0) if w in ENCLITIC_BLACKLIST else w + ZWNJ + m.group(2)
    text = re.sub(r'\b(' + FA_LETTER + r'+ه) (ام|ات|اش|ای|اید|اند)\b', _encl, text)
    # Latin punctuation in Persian context
    text = re.sub(r'(?<=[' + PERSIAN + r'])\s*\?', '؟', text)
    text = re.sub(r'(?<=[' + PERSIAN + r'])\s*,\s*(?=[' + PERSIAN + r'])', '، ', text)
    text = re.sub(r'(?<=[' + PERSIAN + r'])\s*;\s*(?=[' + PERSIAN + r'])', '؛ ', text)
    # Spacing hygiene: no space before Persian punctuation, one after.
    # The space must belong to a WORD, not to Markdown structure: a bullet
    # «- ! ...», a table cell «| ؟ |» or an indent are separators, and gluing
    # the mark to them («-!») silently breaks the document's structure.
    text = re.sub(r'(?<=' + FA_LETTER + r')[ \t]+([،؛؟!])', r'\1', text)
    text = re.sub(r'([،؛])(?=' + FA_LETTER + r')', r'\1 ', text)
    # double spaces (not at line start = keep markdown indents)
    text = re.sub(r'(?<=\S)  +(?=\S)', ' ', text)
    # missing tanvin on common Arabic loans: لطفا → لطفاً
    for bare, correct in TANVIN_NEEDED.items():
        text = re.sub(FA_B_L + bare + FA_B_R, correct, text)
    return text

def fix_aggressive(text):
    # comparative/superlative: بزرگ تر → بزرگ‌تر
    text = re.sub(r'(' + FA_LETTER + r'{2,}) ترین\b', r'\1' + ZWNJ + 'ترین', text)

    def _join_tar(m):
        w = m.group(1)
        tail = text[m.end():m.end() + 40]
        if tail.startswith(" و "):
            if _is_coord_comparative(tail):
                return w + ZWNJ + "تر"
            return m.group(0)
        return w + ZWNJ + "تر"

    text = re.sub(r'(' + FA_LETTER + r'{2,})\s+تر\b', _join_tar, text)
    # straight quotes wrapping Persian → گیومه
    text = re.sub(r'"([^"\n]*' + FA_LETTER + r'[^"\n]*)"', r'«\1»', text)
    return text

_CODEPOINT = re.compile(r'U\+[0-9A-Fa-f]{4,6}(?:\.\.)?')

def _skip_token(tok):
    """Tokens whose digits must stay Latin, or that are codepoint notation.

    Unicode codepoint notation (U+06CC, U+200C, U+066A) is metalanguage, not
    prose: converting its digits would destroy the thing being named. It can
    appear glued to Markdown punctuation or inside a table cell, so match it
    anywhere in the token rather than as the whole token.
    """
    if is_machine_token(tok):
        return True
    return bool(_CODEPOINT.search(tok) or '§' in tok)

def fix_digits(text):
    """ASCII digits → Persian on Persian lines, skipping protected tokens."""
    def conv(tok):
        return tok.translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
    out_lines = []
    for line in text.split('\n'):
        has_fa = re.search(FA_LETTER, line)
        out_lines.append(' '.join(
            conv(t) if has_fa and re.search(r'[0-9]', t) and not _skip_token(t) else t
            for t in line.split(' ')))
    return '\n'.join(out_lines)

# ---------- report-only checks ----------

ATTACHED_MI = re.compile(r'\b(می(?:شود|شوند|شد|کند|کنند|کرد|گوید|گویند|گفت|باشد|باشند|'
                         r'تواند|توانند|توانید|خواهد|خواهند|خواهیم|رود|روند|آید|آیند|'
                         r'دهد|دهند|گیرد|گیرند|ماند|شویم|کنیم|رویم|بینید|بینیم|دانید|دانیم))\b')
TANVIN_FA = {'گاهاً': 'گاهی', 'گاها': 'گاهی', 'دوماً': 'دوم اینکه / ثانیاً',
             'سوماً': 'سوم اینکه / ثالثاً', 'ناچاراً': 'به‌ناچار', 'زباناً': 'به زبان',
             'تلفناً': 'تلفنی', 'خواهشاً': 'خواهش می‌کنم'}

IGNORE_LINE = '<!-- fa-lint-ignore -->'
IGNORE_NEXT = '<!-- fa-lint-ignore-next-line -->'
IGNORE_START = '<!-- fa-lint-ignore-start -->'
IGNORE_END = '<!-- fa-lint-ignore-end -->'

def _lint_ignored_lines(text):
    """Line numbers suppressed by an explicit fa-lint directive.

    Documentation has to show wrong forms in order to teach them: a table of
    «کتابه من ✗ → کتابِ من ✓» must contain the error. Without a way to say so,
    the skill can never pass its own linter, and a linter its own author
    ignores is a linter nobody runs.

    Two forms, because this skill's docs are largely Wrong/Right tables and
    marking every row one at a time buries the content in directives:

        <!-- fa-lint-ignore -->                  this line
        <!-- fa-lint-ignore-next-line -->     the next line
        <!-- fa-lint-ignore-start -->  …  <!-- fa-lint-ignore-end -->
    """
    lines = text.split('\n')
    ignored = set()
    in_block = False
    for i, line in enumerate(lines):
        if IGNORE_START in line:
            in_block = True
        elif IGNORE_END in line:
            in_block = False
        elif in_block:
            ignored.add(i + 1)
        elif IGNORE_LINE in line:
            ignored.add(i + 1)
        elif IGNORE_NEXT in line and i + 1 < len(lines):
            ignored.add(i + 2)
    return ignored

def _preserve_ignored(original, fixed):
    """Restore suppressed lines after a fix pass.

    Without this, `--fix` silently repairs the error examples it was told to
    leave alone: the row «| ی U+06CC | ي U+064A |» loses the Arabic ي that is
    the whole point of the row. Fixes still run over the full text, so no rule
    changes behaviour; only the marked lines are put back.
    """
    ignored = _lint_ignored_lines(original)
    if not ignored:
        return fixed
    old, new = original.split('\n'), fixed.split('\n')
    if len(old) != len(new):
        return fixed          # line count moved; mapping would be guesswork
    return '\n'.join(old[i - 1] if i in ignored else new[i - 1]
                     for i in range(1, len(new) + 1))

def _is_fa_word(word):
    """A word written in Persian script and not part of a Latin token."""
    return bool(word) and bool(re.search(FA_LETTER, word)) and not re.search(r'[A-Za-z]', word)

def _is_pure_fa_word(word):
    """A whitespace token that is a Persian word once light punctuation is trimmed."""
    core = word.strip('.,;:!?()[]{}«»"\'،؛؟…')
    return bool(core) and bool(re.fullmatch(r'[\u0600-\u06ff\u200c]+', core))

def _is_fa_dominant(line):
    """True when the line is Persian prose rather than English quoting Persian."""
    fa = len(re.findall(FA_LETTER, line))
    latin = len(re.findall(r'[A-Za-z]', line))
    return fa > latin

def _persian_prose_line(line):
    """Persian prose (not an English guide line that quotes Persian).

    Same rule as rtl_output.py: Persian is at least a quarter of the letters
    and there are at least as many Persian words as Latin words. An entry like
    «- out of the blue → «یک‌دفعه …»» is English prose and keeps its arrow.
    """
    fa = len(re.findall(r'[\u0600-\u06FF]', line))
    latin = len(re.findall(r'[A-Za-z\u00c0-\u024f]', line))
    if not (fa >= 3 and fa * 4 >= fa + latin):
        return False
    return len(re.findall(r'[\u0600-\u06FF\u200c]+', line)) >= len(re.findall(r'[A-Za-z\u00c0-\u024f]+', line))


def _arrow_is_backwards(line):
    from scripts.rtl_output import arrow_is_backwards
    return arrow_is_backwards(line)


def _neighbours(line, idx, length=1):
    """The whitespace-delimited words immediately left and right of a mark."""
    left = line[:idx].split()
    right = line[idx + length:].split()
    return (left[-1] if left else ''), (right[0] if right else '')

STYLE = 'auto'  # auto (default: no را/رو check) | khodemooni | mamooli | rasmi
RA_RE = re.compile(r'(?<![\u0600-\u06FF])را(?![\u0600-\u06FF])')
RO_RE = re.compile(r'(?<![\u0600-\u06FF])رو(?![\u0600-\u06FF])')


_WORD_CACHE = None
_ATTACHED_MI_GENERIC = re.compile(r'^(ن?می)([\u0600-\u06ff]{2,})$')


def _fa_words():
    global _WORD_CACHE
    if _WORD_CACHE is None:
        try:
            _WORD_CACHE = load_dictionary()
        except Exception:
            _WORD_CACHE = set()
    return _WORD_CACHE


def _attached_mi_words(line):
    """Words like «میشود» whose dictionary form is «می‌شود»."""
    words = _fa_words()
    out = []
    for tok in line.split():
        core = tok.strip('.,;:!?()[]{}«»"\'،؛؟…')
        m = _ATTACHED_MI_GENERIC.match(core)
        if not m:
            continue
        prefix, rest = m.groups()
        if words and prefix + ZWNJ + rest in words:
            out.append(core)
    return out


def check_remaining(text, ignored=None):
    # Directives live in HTML comments, which the protection mask hides, so
    # the caller passes the line numbers computed from the unmasked document.
    if ignored is None:
        ignored = _lint_ignored_lines(text)
    for i, line in enumerate(text.split('\n'), 1):
        if i in ignored:
            continue
        if not re.search(FA_LETTER, line):
            continue
        # Paragraph direction: renderers take it from the FIRST strong letter,
        # so a Persian line that opens with a Latin word displays left-to-right.
        # needs_rlm() is per-line and ignores placeholders, so an English guide
        # that quotes Persian (like this skill's own references) stays quiet
        # while a Persian paragraph led by a Latin term is still reported.
        if line.lstrip().startswith('|'):
            segments = split_table_cells(line)
        else:
            segments = [line[len(_LINE_PREFIX.match(line).group(1)):]]
        if any(needs_rlm(seg) for seg in segments):
            record('bidi-start', i, line,
                   'Persian line starts with a Latin word → renders LTR in chat/GitHub/'
                   'Telegram. Start with a Persian word («کتابخانه‌ی React…»), or '
                   'run persian_cleanup.py --bidi for plain-text output')
        fa_line = _is_fa_dominant(line)
        # Arrows in RTL prose: the reading direction is right-to-left, so a
        # rightwards arrow between two tokens points backwards visually
        # («1.9.1 → 1.10.0» shows «1.10.0 → 1.9.1»). Code spans and explicit
        # LRI…PDI isolates are skipped: inside them LTR order is intended.
        if _arrow_is_backwards(line):
            record('bidi-arrow', i, line,
                   'rightwards arrow in RTL prose points backwards («A → B» reads B → A); '
                   'use «←» or «از … به …», or isolate an LTR token sequence with '
                   'U+2066…U+2069 (rtl_output.py --fix)')
        # Invisible and bidi-control characters: a doubled ZWNJ, a zero-width
        # space, a BOM in the middle of a file or an explicit override mark
        # break words or silently flip direction, and none of them is visible
        # to the person editing the text.
        if ZWNJ + ZWNJ in line:
            record('doubled-zwnj', i, line, 'two ZWNJ in a row: one is enough')
        if '\u200b' in line:
            record('invisible-char', i, line,
                   'ZWSP U+200B: replace with ZWNJ (\u200c) or a space')
        if '\ufeff' in line and i > 1:
            record('invisible-char', i, line, 'BOM U+FEFF inside the file: remove it')
        bidi_ctrl = re.search(r'[\u202a-\u202e]', line)
        if not bidi_ctrl:
            # A balanced LRI…PDI pair around an LTR token sequence is the
            # documented way to keep paths/versions in order inside RTL text;
            # any other isolate (RLI/FSI, stray LRI or PDI) is a defect.
            stripped = re.sub(r'\u2066[^\u2066\u2069]*\u2069', '', line)
            bidi_ctrl = re.search(r'[\u2066-\u2069]', stripped)
        if bidi_ctrl:
            record('bidi-control', i, line,
                   f'bidi control U+{ord(bidi_ctrl.group(0)):04X}: remove it and fix '
                   f'word order / use ZWNJ or RLM instead')
        # ASCII «.» between Persian digits: Persian uses the decimal separator
        # «٫» (U+066B), and a dot renders the number as LTR Latin digits.
        if re.search(r'(?<=[۰-۹])\.(?=[۰-۹])', line):
            record('decimal-separator', i, line,
                   'Persian decimal separator is «٫» (U+066B), not «.»')
        # A Persian-digit ordered-list marker is not a Markdown list marker:
        # the renderer stops seeing the list.
        if re.match(r'^[ \t]*[۰-۹]+[.)][ \t]', line):
            record('persian-list-marker', i, line,
                   'ordered-list markers must stay Latin digits (1. 2. …)')
        # Attached می: «میشود» → «می‌شود». Dictionary-gated so only real words
        # are reported; the fixed list is the fallback when no dictionary exists.
        if STYLE != 'khodemooni' and fa_line:
            generic = _attached_mi_words(line)
            for word in generic:
                record('attached-mi', i, line,
                       f'{word}: formal register needs می{ZWNJ}{word[2:]}')
        # Dashes are flagged only INSIDE Persian prose. In a bilingual document
        # an em dash usually joins a term to its gloss («ZWNJ, نیم‌فاصله») or
        # sits in an English sentence that happens to quote one Persian word;
        # both are correct English typography. Requiring Persian on both sides
        # targets the actual fault without forcing the English prose to degrade.
        for ch, name in [('\u2014', 'em dash'), ('–', 'en dash')]:
            for m in re.finditer(re.escape(ch), line):
                left, right = _neighbours(line, m.start())
                if fa_line and _is_fa_word(left) and _is_fa_word(right):
                    record('dash', i, line, f'{name}: replace with «،»/«؛»/() or restructure')
                    break
        if fa_line and TATWEEL_RE.search(line):
            record('tatweel', i, line, 'کشیده (ـ) inside a word: remove it (fake bold/justify)')
        if TRANSLATIONESE:
            for rx, msg in TRANSLATIONESE_RULES:
                if rx.search(line):
                    record('translationese', i, line, msg)
        if fa_line and 'ة' in line:
            record('arabic-teh', i, line, 'ة: use ه/هٔ unless quoting Arabic')
        if STYLE in ('mamooli', 'rasmi'):
            if RO_RE.search(line):
                record('style', i, line, 'رو in معمولی/رسمی style → را (or check: رو = روی/face)')
        elif STYLE == 'khodemooni' and RA_RE.search(line):
            record('style', i, line, 'را in خودمونی style → رو (or pass --style mamooli/rasmi)')
        if STYLE != 'khodemooni' and fa_line and not _fa_words():
            for m in ATTACHED_MI.finditer(line):
                record('attached-mi', i, line,
                       f'{m.group(0)}: formal register needs می{ZWNJ}{m.group(0)[2:]}')
        scratch = line
        for bad in (sorted(TANVIN_FA, key=len, reverse=True) if fa_line else ()):
            if bad in scratch:
                record('fake-tanvin', i, line, f'{bad} → {TANVIN_FA[bad]}')
                scratch = scratch.replace(bad, '')
        for bare, correct in (TANVIN_NEEDED.items() if fa_line else ()):
            if re.search(FA_B_L + bare + FA_B_R, line):
                record('missing-tanvin', i, line, f'{bare} → {correct}')
        if fa_line and re.search(r'!{2,}', line):
            record('multi-bang', i, line, 'one ! maximum')
        for m in (re.finditer(r'\b(می‌گردد|می‌گردند|گردید(?:ه است)?|گردیدند)\b', line) if fa_line else ()):
            record('bureaucratic-verb', i, line,
                   f'{m.group(0)}: fossil register, use می‌شود/شد (unless گردیدن = چرخیدن)')
        for hit, fix, tier in (find_hekasre(line) if fa_line else ()):
            conf = 'likely' if tier == 'A' else 'possible'
            record('hekasre', i, line,
                   f'«{hit}» → «{fix}» ({conf} هکسره: ezafe kasre written as ـه)')
        # reverse هکسره: explicit kasre where the «است» clitic belongs
        for m in (re.finditer(r'([آ-ی]{2,})ِ\s*(?=[.!؟\n]|$)', line) if fa_line else ()):
            record('hekasre', i, line,
                   f'«{m.group(0).strip()}» ends a clause with a kasre, predicate «است» '
                   f'is written «{m.group(1)}ه» (خوبه), not with ـِ')
        # Latin punctuation counts as an error when a PERSIAN word carries it,
        # not when Persian merely follows an English clause that ended in a
        # comma. End of line still counts («چطوری?» is the classic case) but
        # only on a Persian line, or every English sentence that happens to
        # close on a quoted Persian word gets flagged.
        for m in re.finditer(r'[,;?]', line):
            # Directly attached to a Persian letter: «چطوری?», «کتاب,». A mark
            # after a closing quote/bracket in an English sentence that quotes
            # Persian terms is English punctuation, not a Persian fault.
            attached = m.start() > 0 and bool(re.match(FA_LETTER, line[m.start() - 1]))
            left, right = _neighbours(line, m.start())
            if attached and fa_line and (_is_fa_word(right) or right == ''):
                record('latin-punct', i, line, 'Latin ,;? in Persian context → ، ؛ ؟')
                break
        for a in (ARABIC_MAP if fa_line else ()):
            if a in line:
                record('arabic-char', i, line, f'{a} → {ARABIC_MAP[a]}')
        if fa_line and re.search(r'\b(ن?می) ' + FA_LETTER, line):
            record('zwnj-mi', i, line, 'می + space → می + ZWNJ (نیم‌فاصله)')
        if fa_line and re.search(r'(' + FA_LETTER + r') ها\b', line):
            record('zwnj-ha', i, line, 'plural ها: use ZWNJ (کتاب‌ها), ignore if emphasis particle')
        if fa_line and re.search(r'(' + FA_LETTER + r'{2,}) ترین\b', line):
            record('zwnj-tar', i, line, 'comparative ترین: use ZWNJ (بزرگ‌ترین)')
        for m in (re.finditer(r'(' + FA_LETTER + r'{2,})\s+تر\b', line) if fa_line else ()):
            tail = line[m.end():m.end() + 40]
            if tail.startswith(" و ") and not _is_coord_comparative(tail):
                continue
            record('zwnj-tar', i, line, 'comparative تر: use ZWNJ (بزرگ‌تر)')
            break
        if fa_line and any(re.search(FA_LETTER, q) for q in re.findall(r'"[^"\n]*"', line)):
            record('quotes', i, line, 'straight quotes around Persian → «گیومه»')
        # ASCII digits touching Persian words (not urls/emails/versions/code).
        # Markdown heading and list numbering is document structure, not prose:
        # «## 1. عنوان» is numbered by the renderer, and Persian digits there
        # break ordered-list parsing.
        digit_line = re.sub(r'^\s{0,3}#{1,6}\s+\d+(?:\.\d+)*[.)]?\s+', '', line)
        digit_line = re.sub(r'^\s*\d+[.)]\s+', '', digit_line)
        words = digit_line.split()
        for wi, tok in enumerate(words):
            if not (re.search(r'[0-9]', tok) and re.search(FA_LETTER, line)
                    and not _skip_token(tok)):
                continue
            # Only a number used in Persian syntax: adjacent to a Persian word
            # («عدد 12.5 است»). A Latin number in an English cell or gloss
            # («10 digits», «weights 10…2») in a bilingual guide is English.
            left = words[wi - 1] if wi > 0 else ''
            right = words[wi + 1] if wi + 1 < len(words) else ''
            if _is_pure_fa_word(left) or _is_pure_fa_word(right):
                record('latin-digits', i, line, f'{tok}: Persian digits in Persian prose (or --digits)')
                break

def rhythm_report(text):
    """Editorial hints about sentence rhythm, NOT an AI-detector score.

    Measured on real Persian samples: an AI-sounding page and its humanised
    rewrite scored CV 0.39 vs 0.65, so uniform sentence length is a genuine
    (if secondary) symptom of machine-flat prose. The decisive signal is always
    the lexical/rhetorical tells the linter already reports; treat rhythm as a
    prompt to reread, never as a verdict on authorship.
    """
    import statistics as stats
    fa_sents = [s.strip() for s in re.split(r'[.!?؟\n]+', re.sub(r'[#*>`]', ' ', text))
                if len(s.strip().split()) >= 2 and re.search(FA_LETTER, s)]
    lengths = [len(s.split()) for s in fa_sents]
    out = []
    if len(lengths) < 8:
        return [('too-short', f'{len(lengths)} sentences, rhythm needs ~8+ to mean anything')]
    mean = stats.mean(lengths)
    cv = stats.pstdev(lengths) / mean if mean else 0
    short = sum(1 for x in lengths if x < 8)
    long_ = sum(1 for x in lengths if x > 25)
    out.append(('measured', f'{len(lengths)} sentences | mean {mean:.1f} words | '
                            f'variation {cv:.2f} | range {min(lengths)}–{max(lengths)}'))
    if cv < 0.35:
        out.append(('uniform-rhythm',
                    f'variation {cv:.2f} is low, sentences sit in a narrow band, which is '
                    f'what makes prose feel machine-flat. Break one long sentence in two, '
                    f'or let one land short.'))
    if short == 0:
        out.append(('no-short-sentence',
                    'no sentence under 8 words. A short one after a long one is how Persian '
                    'prose breathes and where emphasis comes from.'))
    is_technical = bool(re.search(r'```', text) or len(re.findall(r'`[^`\n]+`', text)) >= 3)
    if long_ == 0 and mean < 20 and not is_technical:
        out.append(('no-long-sentence',
                    'every sentence is short-to-medium. One longer, flowing sentence adds '
                    'range, uniformity in either direction reads as generated.'))
    starts = [s.split()[0] for s in fa_sents if s.split()]
    if starts and len(set(starts)) < len(starts) * 0.6:
        rep = max(set(starts), key=starts.count)
        out.append(('repeated-openings',
                    f'sentences repeat their opening word ("{rep}" ×{starts.count(rep)}). '
                    f'Vary how sentences begin.'))
    paras = [p for p in text.split('\n\n') if len(p.split()) > 15]
    if len(paras) >= 4:
        plen = [len(p.split()) for p in paras]
        pcv = stats.pstdev(plen) / stats.mean(plen)
        if pcv < 0.2:
            out.append(('uniform-paragraphs',
                        f'paragraphs are all about the same size ({pcv:.2f} variation), '
                        f'real sections differ in weight because real ideas do.'))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+', help="files to process, or '-' for stdin")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='report only (default)')
    mode.add_argument('--fix', action='store_true', help='apply safe fixes in place')
    ap.add_argument('--aggressive', action='store_true', help='with --fix: riskier fixes too')
    ap.add_argument('--digits', action='store_true', help='with --fix: ASCII → Persian digits')
    ap.add_argument('--rhythm', action='store_true',
                    help='report sentence-rhythm hints (uniform length, missing short/long '
                         'sentences, repeated openings), editorial guidance, not a score')
    ap.add_argument('--style', choices=['auto', 'khodemooni', 'mamooli', 'rasmi'], default='auto',
                    help='named style to check را/رو and می consistency against: khodemooni '
                         '(colloquial), mamooli (standard written), rasmi (formal); default auto '
                         'checks neither را/رو nor colloquial verb forms')
    ap.add_argument('--translationese', action='store_true',
                    help='also report translation-style patterns (مورد…قرار، توسط، بر روی، نمود…)')
    ap.add_argument('--json', action='store_true',
                    help='print issues as JSON on stdout (machine-readable report)')
    args = ap.parse_args()
    global STYLE, TRANSLATIONESE
    STYLE = args.style
    TRANSLATIONESE = args.translationese

    exit_code = 0
    global CURRENT_TOKENS
    for path in args.files:
        ISSUES.clear()
        if path == '-':
            text = sys.stdin.read()
        else:
            with open(path, encoding='utf-8') as f:
                text = f.read()
        text = unicodedata.normalize('NFC', text)
        # Lint profile: table rows stay visible so their prose is checked;
        # code, URLs, placeholders and other machine regions are masked.
        ignored = _lint_ignored_lines(text)
        masked, tokens = protect_regions(text, table_rows=False)
        CURRENT_TOKENS = tokens

        if args.fix:
            original = text
            masked = fix_safe(masked)
            if args.aggressive:
                masked = fix_aggressive(masked)
            if args.digits:
                masked = fix_digits(masked)
            text = restore_regions(masked, tokens)
            text = _preserve_ignored(original, text)
            if path == '-':
                sys.stdout.write(text)
            else:
                # Atomic replace: a crash mid-write must never truncate the file.
                tmp = path + '.tmp'
                with open(tmp, 'w', encoding='utf-8') as f:
                    f.write(text)
                os.replace(tmp, path)
            re_masked, _ = protect_regions(text, table_rows=False)
            check_remaining(re_masked, _lint_ignored_lines(text))
            label = 'remaining (need manual/contextual fixes)'
        else:
            check_remaining(masked, ignored)
            # Also surface what --fix WOULD change, but blank out suppressed
            # lines first, or a deliberate error example keeps advertising a
            # fix that must never be applied to it.
            preview = '\n'.join('' if i in ignored else line
                                for i, line in enumerate(masked.split('\n'), 1))
            if fix_safe(preview) != preview:
                record('fixable', 0, '(multiple)', 'safe auto-fixes available: rerun with --fix')
            label = 'issues'

        header = f'== {path}: {len(ISSUES)} {label} =='
        print(header, file=sys.stderr)
        if args.rhythm:
            print('  -- rhythm (editorial hints, not an authorship score) --', file=sys.stderr)
            for kind, msg in rhythm_report(text):
                print(f'    [{kind}] {msg}', file=sys.stderr)
        by_kind = {}
        for kind, ln, snip, sug in ISSUES:
            by_kind.setdefault(kind, []).append((ln, snip, sug))
        for kind, items in sorted(by_kind.items()):
            print(f'  [{kind}] ×{len(items)}', file=sys.stderr)
            for ln, snip, sug in items[:5]:
                print(f'    L{ln}: {snip}\n        → {sug}', file=sys.stderr)
            if len(items) > 5:
                print(f'    … {len(items)-5} more', file=sys.stderr)
        if args.json:
            import json
            print(json.dumps({'file': path, 'issues': [
                {'kind': k, 'line': ln, 'text': sn, 'suggestion': sg}
                for k, ln, sn, sg in ISSUES]}, ensure_ascii=False))
        if ISSUES:
            exit_code = 1
    sys.exit(exit_code)

if __name__ == '__main__':
    main()
