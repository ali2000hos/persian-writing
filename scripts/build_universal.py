#!/usr/bin/env python3
"""
build_universal.py — compile the persian-writing skill into ONE self-contained
Markdown file for chat-only AIs (ChatGPT, Gemini, any LLM without file access).

Output: universal/persian-writing-universal.md
Run after ANY edit to SKILL.md or references/.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'universal' / 'persian-writing-universal.md'

# Order matters: always-apply layers first, then genres, then formats.
PARTS = [
    ('writing-style.md',    'Writing style: registers & de-AI-ing'),
    ('orthography.md',      'Orthography (نگارش و رسم‌الخط)'),
    ('styles.md',           'Named styles: خودمونی / معمولی / رسمی'),
    ('imla-academy.md',     'Spelling: Academy rules (املا)'),
    ('chat-answers.md',     'Answering in Persian'),
    ('translation.md',      'Translation: English → Persian'),
    ('translation-fa-en.md', 'Translation: Persian → English'),
    ('lexicon.md',          'Lexicon: idioms, terms, hedges'),
    ('localization.md',     'Localization: app strings & subtitles'),
    ('neutral-documentation.md', 'Plain documentation, UI strings, errors'),
    ('locale.md',           'Locale: dates, numbers, currency, politeness'),
    ('market-copy.md',      'Iranian market copy: claims & microcopy'),
    ('iran-forms.md',       'Iranian forms: identifiers & validation'),
    ('content-structures.md', 'Content craft: POV, structure, honesty'),
    ('academic.md',         'Academic writing (نگارش علمی)'),
    ('social-channels.md',  'Social channels: Telegram & Instagram'),
    ('seo-copywriting.md',  'SEO writing & copywriting'),
    ('fonts.md',            'Fonts'),
    ('docx-pdf.md',         'Word/DOCX + PDF'),
    ('pptx.md',             'PowerPoint'),
    ('html-css.md',         'HTML / CSS / email'),
    ('format-skills-fa.md', 'Images, reportlab PDFs, Excel'),
]

HEADER = """\
# Persian Writing — universal single-file edition
# نگارش فارسی حرفه‌ای برای هر هوش مصنوعی

This is the complete persian-writing skill compiled into one file, for AI
systems without file access. Give it to the AI as a system prompt, project
knowledge, or an attached document, with an instruction like:

> Follow the persian-writing guide for every task that involves Persian
> (Farsi) text or documents.

Two adaptations for this edition:

1. **Scripts become checklists.** The full package ships Python scripts
   (`persian_cleanup.py`, `fa_lint.py`, `verify_pdf.py`, `lookup.py`). Where the text says
   to run them, an AI without code execution applies the same rules manually —
   they are all stated in prose in the Orthography and Writing-style parts.
   An AI WITH code execution should get the full package instead.
2. **Fonts can't be bundled in a text file.** Get Vazirmatn and Lalezar from
   Google Fonts or github.com/rastikerdar/vazirmatn; everything here refers
   to them by name.

The single most important rule, before any writing: detect the register
(رسمی / اداری / محاوره / علمی) using the procedure in Part 1 — classify the
DELIVERABLE, not the tone of the request, and when the text goes to a third
party and signals conflict, ask one short question instead of guessing.

---
"""


def strip_frontmatter(text: str) -> str:
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end != -1:
            return text[end + 4:].lstrip('\n')
    return text


def drop_files_section(text: str) -> str:
    """Remove the '## Files' tree from SKILL.md (paths are meaningless here)."""
    return re.sub(r'\n## Files\n.*?(?=\n## |\Z)', '\n', text, flags=re.S)


_SCRIPT_RE = re.compile(
    r'`?scripts/(persian_cleanup|fa_lint|verify_docx|verify_pdf|latex_to_omml|lookup|docx_rtl|'
    r'iran_ids|install_fonts|download_fonts|build_universal)\.(py|sh)`?'
)
_SCRIPT_NOTE = (r'the \1 script (full package; chat-only AIs apply the equivalent rules manually)')
_FENCE_RE = re.compile(r'^[ \t]*(?:>[ \t]*)*(`{3,}|~{3,})')


def _rewrite_prose(text: str) -> str:
    for fname, title in PARTS:
        text = text.replace(f'`references/{fname}`', f'the «{title}» part below')
        text = text.replace(f'references/{fname}', f'the «{title}» part below')
        text = text.replace(f'`{fname}`', f'the «{title}» part')
    text = text.replace('`references/cleanup/paknevis-rules.md` + `usage-patterns.md`',
                        'the Orthography part (script docs ship with the full package)')
    text = _SCRIPT_RE.sub(_SCRIPT_NOTE, text)
    return text


def rewire_paths(text: str) -> str:
    """Point file references at the parts of this document instead.

    Fenced code blocks are command examples: rewriting a path inside them
    produced lines like «python3 the persian_cleanup script (full package;
    chat-only AIs apply the equivalent rules manually) --edit». Inline code is
    rewritten only when the span is a bare path, never a command with flags.
    """
    out = []
    fence = None
    inline_re = re.compile(r'(`[^`\n]+`)')
    for line in text.split('\n'):
        m_fence = _FENCE_RE.match(line)
        if fence is not None:
            out.append(line)
            if m_fence and m_fence.group(1)[0] == fence[0] and len(m_fence.group(1)) >= len(fence):
                fence = None
            continue
        if m_fence:
            fence = m_fence.group(1)
            out.append(line)
            continue
        pieces = inline_re.split(line)
        for i in range(0, len(pieces), 2):
            pieces[i] = _rewrite_prose(pieces[i])
        for i in range(1, len(pieces), 2):
            span = pieces[i]
            inner = span[1:-1]
            if inner and not re.search(r'\s', inner):
                pieces[i] = '`' + _rewrite_prose(inner) + '`'
        out.append(''.join(pieces))
    return '\n'.join(out)


def main():
    OUT.parent.mkdir(exist_ok=True)
    chunks = [HEADER]

    skill = strip_frontmatter((ROOT / 'SKILL.md').read_text(encoding='utf-8'))
    skill = rewire_paths(drop_files_section(skill))
    chunks.append('# PART 0 — Core rules and routing\n\n' + skill.strip() + '\n')

    for i, (fname, title) in enumerate(PARTS, 1):
        body = strip_frontmatter((ROOT / 'references' / fname).read_text(encoding='utf-8'))
        body = rewire_paths(body)
        heading = f'# PART {i} — {title}'
        if re.match(r'[A-Za-z]', title) and re.search(r'[\u0600-\u06ff]', title):
            # English section title carrying Persian register names: a guide
            # heading, not Persian prose. Mark it so the bundled linter's
            # bidi-start check stays clean on the generated edition.
            heading = '<!-- fa-lint-ignore-next-line -->\n' + heading
        chunks.append(f'\n\n---\n\n{heading}\n\n' + body.strip() + '\n')

    OUT.write_text('\n'.join(chunks), encoding='utf-8')
    n_lines = OUT.read_text(encoding='utf-8').count('\n')
    print(f'wrote {OUT} ({n_lines} lines, {OUT.stat().st_size/1024:.0f} KB)')


if __name__ == '__main__':
    main()
