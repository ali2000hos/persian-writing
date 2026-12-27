#!/usr/bin/env python3
"""compare_docx.py — did the text change between two versions? (stdlib only)

Use it after layout work on an approved text: moving a report into a template, restyling, or
converting must not change a word. Compares paragraphs, table cells and footnotes in order;
ignores fonts, styles, spacing, invisible direction marks and the contents list.

Usage:  python3 compare_docx.py approved.docx final.docx
        python3 compare_docx.py approved.txt  final.docx     # text file: one paragraph per line
Exit code 0 = same text, 1 = differences (printed), 2 = a file could not be read.
"""
import difflib
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
FALLBACK = '{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback'
MARKS = re.compile('[\u200e\u200f\u061c\u202a-\u202e\u2066-\u2069]')
SKIP = {W + 'del', W + 'moveFrom', W + 'pPr', W + 'rPr', FALLBACK}


def clean(text):
    return ' '.join(MARKS.sub('', unicodedata.normalize('NFC', text)).split())


def paragraphs(root, toc_titles=('فهرست مطالب', 'فهرست')):
    """Visible paragraphs in reading order, without the contents list and its title."""
    out, fields = [], []        # fields: instruction text of each open complex field

    def in_toc():
        return any(f.strip().upper().startswith('TOC') for f in fields)

    def visit(node, buf):
        tag = node.tag
        if tag in SKIP:
            return
        if tag == W + 'p':
            inner, had_toc = [], in_toc()
            for child in node:
                visit(child, inner)
            text = clean(''.join(x for x in inner if x is not None))
            if None in inner and not had_toc and out and out[-1] in toc_titles:
                out.pop()       # the title line just before a contents list
            if text:
                out.append(text)
            return
        if tag == W + 'fldSimple' and node.get(W + 'instr', '').strip().upper().startswith('TOC'):
            buf.append(None)
            return
        if tag == W + 'fldChar':
            kind = node.get(W + 'fldCharType')
            if kind == 'begin':
                fields.append('')
            elif kind == 'end' and fields:
                fields.pop()
            return
        if tag == W + 'instrText':
            if fields:
                fields[-1] += node.text or ''
                if in_toc():
                    buf.append(None)
            return
        if tag == W + 't':
            if not in_toc():
                buf.append(node.text or '')
            return
        if tag in (W + 'tab', W + 'br', W + 'cr'):
            if not in_toc():
                buf.append(' ')
            return
        for child in node:
            visit(child, buf)

    visit(root, [])
    return out


def read(path):
    if not path.lower().endswith(('.docx', '.docm', '.dotx')):
        with open(path, encoding='utf-8-sig') as fh:
            return [t for t in map(clean, fh) if t]
    with zipfile.ZipFile(path) as z:
        out = paragraphs(ET.fromstring(z.read('word/document.xml')))
        for name, label in (('word/footnotes.xml', 'پانویس'), ('word/endnotes.xml', 'پی‌نوشت')):
            if name in z.namelist():
                out += ['[%s] %s' % (label, t) for t in paragraphs(ET.fromstring(z.read(name)))]
    return out


def differences(a, b):
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            out.append((i1 + 1, a[i1:i2], b[j1:j2]))
    return out


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    try:
        a, b = read(sys.argv[1]), read(sys.argv[2])
    except (OSError, KeyError, UnicodeDecodeError, zipfile.BadZipFile, ET.ParseError) as exc:
        print('ERROR  cannot read: %s' % exc)
        return 2
    diffs = differences(a, b)
    for where, old, new in diffs:
        print('paragraph %d' % where)
        for t in old:
            print('  - ' + t)
        for t in new:
            print('  + ' + t)
    print('%d difference(s)' % len(diffs) if diffs else 'OK — same text (%d paragraphs)' % len(a))
    return 1 if diffs else 0


if __name__ == '__main__':
    sys.exit(main())
