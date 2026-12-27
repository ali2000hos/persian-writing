#!/usr/bin/env python3
"""
verify_docx.py — check a .docx for Persian/RTL correctness BEFORE converting to PDF.

Catches the failures that are invisible in source code and only show up when
someone opens the file: dropped section bidi, Latin list numbering, missing
complex-script fonts, Arabic characters, unstyled headings.

Usage:
  python3 verify_docx.py file.docx [--expect-font Vazirmatn] [--fix]

  --fix   repair what is safely repairable (inserts or relocates <w:bidi/>
          into the ECMA-376 position in every <w:sectPr>), then re-check.

Exit code: 0 clean (warnings allowed), 1 if errors found.
"""
import argparse, posixpath, re, shutil, sys, zipfile
import xml.etree.ElementTree as ET
import xml.parsers.expat as expat

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W15 = 'http://schemas.microsoft.com/office/word/2012/wordml'

# ECMA-376 CT_SectPr child sequence around <w:bidi> (maxOccurs="1").
# Verified against Open XML SDK (wordprocessingml_2006_main) and LibreOffice
# docxattributeoutput.cxx.
_SECTPR_BEFORE_BIDI = frozenset((W, tag) for tag in (
    'headerReference', 'footerReference', 'footnotePr', 'endnotePr',
    'type', 'pgSz', 'pgMar', 'paperSrc', 'pgBorders', 'lnNumType',
    'pgNumType', 'cols', 'formProt', 'vAlign', 'noEndnote', 'titlePg',
    'textDirection',
))
_SECTPR_AFTER_BIDI = frozenset((
    (W, 'rtlGutter'),
    (W, 'docGrid'),
    (W, 'printerSettings'),
    (W15, 'footnoteColumns'),
    (W, 'sectPrChange'),
))
_ONOFF_FALSE = frozenset(('0', 'false', 'off'))


def read_parts(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def write_parts(path, items):
    """Rewrite the package. Two rules keep Word happy:
    [Content_Types].xml must be the first entry, and nothing else may be
    reordered or dropped. Writes to a temp file and only replaces the original
    after the result opens cleanly, so a failed repair can't destroy the input.
    """
    tmp = path + '.tmp'
    names = list(items)
    names.sort(key=lambda n: n != '[Content_Types].xml')   # Content_Types first
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as out:
        for n in names:
            out.writestr(n, items[n])
    # sanity-gate the rewrite before it replaces anything
    with zipfile.ZipFile(tmp) as check:
        if check.testzip() is not None:
            raise IOError('rewritten package failed CRC check; original left untouched')
        if check.namelist()[0] != '[Content_Types].xml':
            raise IOError('[Content_Types].xml is not the first entry; aborting')
        if len(check.namelist()) != len(names):
            raise IOError('part count changed during rewrite; aborting')
    shutil.move(tmp, path)


def _find_tag_end(data, start):
    """Return byte index immediately after the closing '>' of the XML tag at start."""
    quote = 0
    for i in range(start + 1, len(data)):
        b = data[i]
        if quote:
            if b == quote:
                quote = 0
        elif b in (34, 39):  # " or '
            quote = b
        elif b == 62:  # >
            return i + 1
    raise ValueError(f'unterminated XML tag at byte {start}')


def _split_qname(name):
    """Split an expat namespace_prefixes=True name into (uri, local, prefix)."""
    parts = name.split(' ')
    if len(parts) == 3:
        return parts[0], parts[1], parts[2]
    if len(parts) == 2:
        return parts[0], parts[1], ''
    return '', parts[0], ''


def _inspect_sectprs(xml_bytes):
    """Inspect active <w:sectPr> elements in word/document.xml using expat.

    Skips historical <w:sectPr> snapshots nested inside <w:sectPrChange>.
    Returns a list of dicts describing each active section's byte spans,
    direct children, and <w:bidi> status ('ok', 'missing', 'disabled',
    'duplicate', or 'misplaced').
    """
    parser = expat.ParserCreate(namespace_separator=' ')
    parser.namespace_prefixes = True
    stack = []
    sectprs = []

    def start_element(name, attrs):
        s = parser.CurrentByteIndex
        e = _find_tag_end(xml_bytes, s)
        self_closing = (e - s >= 2 and xml_bytes[e - 2:e] == b'/>')
        uri, local, prefix = _split_qname(name)
        in_change = any(
            frame['uri'] == W and frame['local'] == 'sectPrChange'
            for frame in stack
        )

        rec = None
        child = None
        if (uri, local) == (W, 'sectPr') and not in_change:
            rec = {
                'open_start': s,
                'open_end': e,
                'close_start': None,
                'self_closing': self_closing,
                'prefix': prefix,
                'children': [],
            }
        elif stack and stack[-1]['sectpr'] is not None:
            val = None
            for k, v in attrs.items():
                if _split_qname(k)[:2] == (W, 'val'):
                    val = v
                    break
            child = {
                'uri': uri,
                'local': local,
                'start': s,
                'end': e,
                'val': val,
            }
            stack[-1]['sectpr']['children'].append(child)

        stack.append({
            'uri': uri,
            'local': local,
            'self_closing': self_closing,
            'sectpr': rec,
            'child': child,
        })

    def end_element(name):
        frame = stack.pop()
        if not frame['self_closing']:
            end_s = parser.CurrentByteIndex
            end_e = _find_tag_end(xml_bytes, end_s)
            if frame['sectpr'] is not None:
                frame['sectpr']['close_start'] = end_s
            if frame['child'] is not None:
                frame['child']['end'] = end_e

        rec = frame['sectpr']
        if rec is not None:
            children = rec['children']
            bidis = [
                (i, c) for i, c in enumerate(children)
                if (c['uri'], c['local']) == (W, 'bidi')
            ]
            if len(bidis) == 0:
                status = 'missing'
            elif len(bidis) > 1:
                status = 'duplicate'
            else:
                idx, bidi = bidis[0]
                if bidi['val'] is not None and bidi['val'].strip().lower() in _ONOFF_FALSE:
                    status = 'disabled'
                elif (
                    any((c['uri'], c['local']) in _SECTPR_BEFORE_BIDI for c in children[idx + 1:])
                    or any((c['uri'], c['local']) in _SECTPR_AFTER_BIDI for c in children[:idx])
                ):
                    status = 'misplaced'
                else:
                    status = 'ok'
            rec['status'] = status
            sectprs.append(rec)

    parser.StartElementHandler = start_element
    parser.EndElementHandler = end_element
    parser.Parse(xml_bytes, True)
    return sectprs


def force_section_bidi(items):
    """Insert, enable, deduplicate, or relocate <w:bidi/> into the ECMA-376
    CT_SectPr position (after w:textDirection, before w:rtlGutter / w:docGrid /
    w:printerSettings / w15:footnoteColumns / w:sectPrChange) in every active
    <w:sectPr>. Splices only the <w:bidi> bytes so unrelated XML stays
    byte-for-byte intact. Returns count of sections repaired.
    """
    data = items['word/document.xml']
    sects = _inspect_sectprs(data)
    edits = []
    fixed = 0

    for sec in sects:
        if sec['status'] == 'ok':
            continue
        fixed += 1
        pfx = sec['prefix']
        bidi_bytes = (f'<{pfx}:bidi/>' if pfx else '<bidi/>').encode('utf-8')
        if sec['self_closing']:
            sect_name = (f'{pfx}:sectPr' if pfx else 'sectPr').encode('utf-8')
            edits.append((
                sec['open_end'] - 2,
                sec['open_end'],
                b'>' + bidi_bytes + b'</' + sect_name + b'>',
            ))
        else:
            for c in sec['children']:
                if (c['uri'], c['local']) == (W, 'bidi'):
                    edits.append((c['start'], c['end'], b''))
            insert_pos = sec['close_start']
            for c in sec['children']:
                if (c['uri'], c['local']) in _SECTPR_AFTER_BIDI:
                    insert_pos = c['start']
                    break
            edits.append((insert_pos, insert_pos, bidi_bytes))

    if fixed:
        out = bytearray(data)
        for start, end, repl in sorted(edits, key=lambda e: (e[0], e[1]), reverse=True):
            out[start:end] = repl
        items['word/document.xml'] = bytes(out)
    return fixed


# Parts python-docx inherits from its bundled Word-for-Mac-2011 template.
# They are dead weight in a generated document and are the exact artifacts
# blamed when Word reports "the file is corrupt".
_MAC_ARTIFACTS = ('word/stylesWithEffects.xml', 'docProps/thumbnail.jpeg')


def sanitize_package(items):
    """Remove Mac-template artifacts and their references. Returns list of actions.

    Order matters: drop the parts, then strip every reference to them from
    [Content_Types].xml and the .rels files, or the result has dangling
    relationships — which is worse than the artifacts were.
    """
    actions = []
    removed = [p for p in _MAC_ARTIFACTS if p in items]
    for p in removed:
        del items[p]
        actions.append(f'removed {p}')

    def _serialize(root):
        # Keep the package's default namespace instead of ns0: prefixes.
        ns = root.tag[1:].split('}')[0] if root.tag.startswith('{') else ''
        if ns:
            ET.register_namespace('', ns)
        return (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                + ET.tostring(root, encoding='utf-8'))

    def _local(tag):
        return tag.rsplit('}', 1)[-1]

    def _attr(el, local):
        for k, v in el.attrib.items():
            if _local(k) == local:
                return v
        return None

    if removed and '[Content_Types].xml' in items:
        try:
            root = ET.fromstring(items['[Content_Types].xml'])
        except ET.ParseError:
            root = None
        if root is not None:
            before = ET.tostring(root, encoding='utf-8')
            for el in list(root):
                local = _local(el.tag)
                if local == 'Override' and _attr(el, 'PartName') in ('/' + p for p in removed):
                    root.remove(el)
                elif (local == 'Default' and _attr(el, 'Extension') == 'jpeg'
                      and 'docProps/thumbnail.jpeg' in removed
                      and not any(n.lower().endswith(('.jpeg', '.jpg')) for n in items)):
                    root.remove(el)
            if ET.tostring(root, encoding='utf-8') != before:
                items['[Content_Types].xml'] = _serialize(root)
                actions.append('cleaned [Content_Types].xml')

    for name in list(items):
        if not name.endswith('.rels'):
            continue
        try:
            root = ET.fromstring(items[name])
        except ET.ParseError:
            continue
        changed = False
        base = name[:name.rfind('_rels/')]
        for el in list(root):
            if _local(el.tag) != 'Relationship' or (_attr(el, 'TargetMode') or '').lower() == 'external':
                continue
            # Compare the resolved part, not the file name: a user's own
            # word/media/thumbnail.jpeg must keep its relationship.
            target = (_attr(el, 'Target') or '').replace('\\', '/')
            target = target.lstrip('/') if target.startswith('/') else posixpath.normpath(base + target)
            if target in removed:
                root.remove(el)
                changed = True
        if changed:
            items[name] = _serialize(root)
            actions.append(f'cleaned {name}')

    # Normalise the python-docx single-quoted XML declaration to the Office form.
    normalised = False
    for name in list(items):
        if name.endswith(('.xml', '.rels')):
            data = items[name]
            if data[:20].startswith(b"<?xml version='1.0'"):
                updated = data.replace(
                    b"<?xml version='1.0' encoding='UTF-8' standalone='yes'?>",
                    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                    1,
                )
                if updated != data:
                    items[name] = updated
                    normalised = True
    if normalised:
        actions.append('normalised XML declarations to double quotes')
    return actions


def check_integrity(path):
    """Structural validity of the OOXML package itself — the difference between
    'Word opens it' and 'Word says the file is corrupt'. Run this before the
    Persian/RTL checks: a file Word refuses to open can't be RTL-wrong yet."""
    errors, warnings = [], []
    with open(path, 'rb') as fh:
        if fh.read(4) != b'PK\x03\x04':
            return ([f'{path} is not a ZIP container — not a valid OOXML file'], [])
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile as e:
        return ([f'unreadable ZIP: {e}'], [])
    names = z.namelist()
    if z.testzip() is not None:
        errors.append(f'CRC failure in part: {z.testzip()}')
    if not names or names[0] != '[Content_Types].xml':
        errors.append('[Content_Types].xml is not the first ZIP entry — '
                      'Word may refuse the package as non-compliant')
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        errors.append(f'duplicate parts (only the first wins): {", ".join(sorted(dupes))}')

    import xml.dom.minidom as minidom
    for n in names:
        if n.endswith(('.xml', '.rels')):
            data = z.read(n)
            try:
                minidom.parseString(data)
            except Exception as e:
                errors.append(f'malformed XML in {n}: {str(e)[:80]}')
                continue
            ctrl = {b for b in data if b < 0x20 and b not in (9, 10, 13)}
            if ctrl:
                errors.append(f'{n} contains control characters '
                              f'({", ".join(hex(c) for c in sorted(ctrl))}) — Word rejects these')
            if b'\xef\xbf\xbd' in data:
                warnings.append(f'{n} contains U+FFFD replacement chars — encoding was corrupted '
                                f'somewhere upstream; Persian text may be damaged')

    # every relationship Target must resolve to a real part. Parse the XML so
    # single-quoted attributes, any namespace prefix and TargetMode="External"
    # are all handled; a regex over bytes misses all three.
    for n in names:
        if not n.endswith('.rels'):
            continue
        try:
            rel_root = ET.fromstring(z.read(n))
        except ET.ParseError:
            errors.append(f'malformed relationships part: {n}')
            continue
        base = n[:n.rfind('_rels/')]
        for el in rel_root:
            if el.tag.rsplit('}', 1)[-1] != 'Relationship':
                continue
            attrs = {k.rsplit('}', 1)[-1]: v for k, v in el.attrib.items()}
            if attrs.get('TargetMode', '').lower() == 'external':
                continue
            t = attrs.get('Target', '')
            if not t or t.startswith(('http://', 'https://', 'mailto:', '#', 'file:')):
                continue
            cand = posixpath.normpath(posixpath.join(base, t)).lstrip('/')
            if cand not in names and t.lstrip('/') not in names:
                errors.append(f'dangling relationship in {n}: Target="{t}" does not exist')

    # every part must have a declared content type
    if '[Content_Types].xml' in names:
        ct = z.read('[Content_Types].xml').decode('utf-8', 'ignore')
        exts = {e.lower() for e in re.findall(r'Extension="([^"]+)"', ct)}
        overrides = set(re.findall(r'PartName="([^"]+)"', ct))
        for n in names:
            if n.endswith('/') or n == '[Content_Types].xml':
                continue
            ext = n.rsplit('.', 1)[-1].lower() if '.' in n else ''
            if ext not in exts and '/' + n not in overrides:
                errors.append(f'no content type declared for part: {n}')

    # generator artifacts that make Word (especially on Windows) complain
    for stray in ('word/stylesWithEffects.xml', 'docProps/thumbnail.jpeg'):
        if stray in names:
            warnings.append(f'stray part {stray} (Word-for-Mac artifact) — safe to remove; '
                            f'a LibreOffice round-trip drops it')
    if 'word/document.xml' in names:
        body = z.read('word/document.xml')
        # A declared-but-unused namespace is harmless; only flag prefixes in actual use.
        for pfx in (b'mo', b'mv'):
            if b'xmlns:' + pfx + b'=' in body[:400] and (b'<' + pfx + b':') in body:
                warnings.append(f'Mac-only namespace {pfx.decode()}: is used in document.xml — '
                                f'round-trip through LibreOffice to normalise')
    return errors, warnings


def check(path, expect_fonts):
    items = read_parts(path)
    doc = items['word/document.xml'].decode('utf-8')
    errors, warnings, notes = [], [], []

    # 1. section bidi, in the schema-correct ECMA-376 CT_SectPr position
    sects = _inspect_sectprs(items['word/document.xml'])
    notes.append(f'sections: {len(sects)}')
    missing_disabled = [s for s in sects if s['status'] in ('missing', 'disabled')]
    duplicates = [s for s in sects if s['status'] == 'duplicate']
    misplaced = [s for s in sects if s['status'] == 'misplaced']
    if missing_disabled:
        errors.append(
            f'{len(missing_disabled)}/{len(sects)} <w:sectPr> missing enabled <w:bidi/> '
            f'— base direction is LTR; tables without bidiVisual will reverse. '
            f'Re-run with --fix'
        )
    if duplicates:
        errors.append(
            f'{len(duplicates)}/{len(sects)} <w:sectPr> contains duplicate <w:bidi/> '
            f'(ECMA-376 allows at most one). Re-run with --fix'
        )
    if misplaced:
        errors.append(
            f'{len(misplaced)}/{len(sects)} <w:sectPr> has <w:bidi/> out of ECMA-376 '
            f'CT_SectPr order (must follow w:textDirection and precede w:rtlGutter / '
            f'w:docGrid). Re-run with --fix'
        )

    # 2. paragraph-level bidi coverage
    import xml.etree.ElementTree as ET
    root = ET.fromstring(items['word/document.xml'])
    p_tag = f'{{{W}}}p'
    ppr_tag = f'{{{W}}}pPr'
    bidi_tag = f'{{{W}}}bidi'
    val_attr = f'{{{W}}}val'
    n_par = 0
    n_bidi = 0
    for p in root.iter(p_tag):
        n_par += 1
        ppr = p.find(ppr_tag)
        if ppr is not None:
            bidi = ppr.find(bidi_tag)
            if bidi is not None and bidi.attrib.get(val_attr, '1').strip().lower() not in ('0', 'false', 'off'):
                n_bidi += 1
    def _enabled(el):
        if el is None:
            return False
        v = el.get(val_attr)
        return v is None or v.strip().lower() not in ('0', 'false', 'off', 'none')

    rtl_tag = f'{{{W}}}rtl'
    n_rtl = sum(1 for el in root.iter(rtl_tag) if _enabled(el))
    styles = items.get('word/styles.xml', b'').decode('utf-8', 'ignore')
    styles_root = None
    try:
        styles_root = ET.fromstring(items['word/styles.xml']) if 'word/styles.xml' in items else None
    except ET.ParseError:
        styles_root = None
    styles_rtl = sum(1 for el in styles_root.iter(rtl_tag) if _enabled(el)) if styles_root is not None else 0
    styles_bidi = sum(1 for el in styles_root.iter(bidi_tag) if _enabled(el)) if styles_root is not None else 0
    notes.append(f'paragraphs: {n_par} | w:bidi: {n_bidi} | w:rtl runs: {n_rtl}')
    if n_par and n_bidi < n_par * 0.5:
        warnings.append(f'only {n_bidi} of ~{n_par} paragraphs carry <w:bidi> — '
                        f'unflagged paragraphs inherit section direction')
    if n_rtl == 0:
        if styles_rtl or styles_bidi:
            notes.append('runs inherit <w:rtl/> from styles.xml')
        else:
            errors.append('no <w:rtl/> runs (or all are switched off) in document.xml or styles.xml — Persian text will not shape as complex script')

    n_off = sum(
        1 for r in root.iter(f'{{{W}}}r')
        if r.find(f'{{{W}}}rPr/{rtl_tag}') is not None and not _enabled(r.find(f'{{{W}}}rPr/{rtl_tag}'))
        and re.search(r'[\u0600-\u06ff]', ''.join(t.text or '' for t in r.iter(f'{{{W}}}t'))))
    if n_off:
        errors.append(f'{n_off} Persian run(s) switch right-to-left off (<w:rtl w:val="0"/>)')

    # 3. RIGHT alignment on bidi paragraphs (the classic trap), via ET so
    # single-quoted attributes and alternate prefixes are seen.
    n_right = sum(
        1 for el in root.iter(f'{{{W}}}jc')
        if (el.get(val_attr) or '').strip().lower() in ('right', 'end')
    )
    if n_right:
        warnings.append(f'{n_right} paragraph(s) use jc=right/end — in RTL this means the '
                        f'VISUAL LEFT. Use w:val="start"')

    # 4. complex-script font on runs or styles (ET: prefix-independent)
    cs_attr = f'{{{W}}}cs'
    cs = [el.get(cs_attr) for el in root.iter(f'{{{W}}}rFonts') if el.get(cs_attr)]
    styles_cs = []
    if styles_root is not None:
        styles_cs = [el.get(cs_attr) for el in styles_root.iter(f'{{{W}}}rFonts') if el.get(cs_attr)]
    all_cs = cs or styles_cs
    if not all_cs:
        errors.append('no w:cs (complex-script) font set in runs or styles.xml — Word/LibreOffice will pick '
                      'its own font for Persian')
    else:
        if not cs and styles_cs:
            notes.append(f'w:cs font inherited from styles.xml ({", ".join(sorted(set(styles_cs)))})')
        if expect_fonts:
            wrong = {f for f in all_cs if not any(e.lower() in f.lower() for e in expect_fonts)}
            if wrong:
                warnings.append(f'unexpected complex-script font(s): {", ".join(sorted(wrong))}')
    if '<w:szCs' not in doc and '<w:szCs' not in styles:
        warnings.append('no <w:szCs> in document.xml or styles.xml — complex-script text may ignore your font sizes')

    # 5. built-in list numbering (renders Latin digits, wrong side, OpenSymbol bullets)
    if any(True for _ in root.iter(f'{{{W}}}numPr')):
        errors.append('document uses built-in list numbering (<w:numPr>) — numbering.xml '
                      'carries no bidi: renders Latin "1." on the wrong side and pulls in '
                      'a fallback bullet font. Write markers as runs («۱.  », «•  »)')

    # 6. Arabic characters / Latin digits in body text (ET: prefix-independent)
    body = ' '.join(t.text or '' for t in root.iter(f'{{{W}}}t'))
    ar = sorted(set(re.findall(r'[يكة٠-٩]', body)))
    if ar:
        errors.append(f'Arabic characters in text: {" ".join(ar)} — use ی ک ه and Persian digits')
    if re.search(r'[؀-ۿ]', body):
        # ASCII 0-9 only; Persian ۰-۹ are fine. Skip versions/URLs/emails.
        latin = [d for d in re.findall(r'(?<![\w./@-])[0-9][0-9,]*(?![\w./@-])', body)
                 if not re.fullmatch(r'[0-9]+(\.[0-9]+)+', d)]
        if latin:
            warnings.append(f'Latin digits in Persian text: {", ".join(latin[:5])} — '
                            f'use ۰-۹ (keep Latin in URLs/versions/codes)')

    # 7. heading styles: Persian font + no inherited color
    styles = items.get('word/styles.xml', b'').decode('utf-8', 'ignore')
    if styles:
        # Only judge styles the document actually uses — an unused Heading 9 is noise.
        used = set(re.findall(r'<w:pStyle w:val="([^"]+)"', doc))
        nofont, colored = [], []
        for m in re.finditer(r'<w:style [^>]*w:styleId="(Heading\d)"[^>]*>(.*?)</w:style>',
                             styles, re.S):
            sid, blk = m.groups()
            if sid not in used:
                continue
            if 'w:cs=' not in blk:
                nofont.append(sid)
            col = re.search(r'<w:color w:val="([0-9A-Fa-f]{6})"', blk)
            if col and col.group(1).lower() not in ('000000', 'auto'):
                colored.append(f'{sid} #{col.group(1)}')
        if nofont:
            warnings.append(f'heading style(s) with no complex-script font: '
                            f'{", ".join(nofont)} — Persian headings fall back to a Latin face')
        if colored:
            warnings.append(f'heading style(s) carrying a template color: {", ".join(colored)} '
                            f'— an accent nobody asked for; set black or your brief\'s color')

    # 8. headers/footers must be RTL too (separate parts)
    for name in items:
        if re.match(r'word/(header|footer)\d*\.xml', name):
            try:
                part_root = ET.fromstring(items[name])
            except ET.ParseError:
                continue
            part_text = ''.join(t.text or '' for t in part_root.iter(f'{{{W}}}t'))
            has_bidi = any(_enabled(el) for el in part_root.iter(bidi_tag))
            if re.search(r'[\u0600-\u06ff]', part_text) and not has_bidi:
                warnings.append(f'{name} has Persian text but no enabled <w:bidi> — '
                                f'headers/footers inherit nothing from the body')

    # 9. equations: native OMML (<m:oMath>) vs leaked raw LaTeX ($...$, \frac{...})
    n_math = len(re.findall(r'<m:oMath\b', doc))
    if n_math:
        notes.append(f'math zones (<m:oMath>): {n_math}')
    raw_latex = re.findall(
        r'\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\\\([^\n]+?\\\)'
        r'|(?<![\\$])\$(?![ \t\n$])(?:\\text\{[^}\n]*\}|\\.|[^$\n\u0600-\u06ff])+?(?<![ \t\n\\$])\$(?![0-9$])'
        r'|\\(?:frac|dfrac|tfrac|sqrt|sum|int|prod|lim|begin)\s*[\[{_]',
        body,
    )
    if raw_latex:
        sample = raw_latex[0][:40].replace('\n', ' ')
        warnings.append(f'raw LaTeX math in text runs ({sample!r}) — Word renders this '
                        f'as literal text, not an equation; convert to <m:oMath> via '
                        f'scripts/latex_to_omml.py')
    styles_has_bidi = bool(styles_bidi)
    rtl_disp_math = 0
    for p_xml in re.findall(r'<w:p\b[^>]*>.*?</w:p>', doc, re.S):
        if '<m:oMathPara' not in p_xml:
            continue
        ppr_m = re.search(r'<w:pPr\b[^>]*>(.*?)</w:pPr>', p_xml, re.S)
        ppr = ppr_m.group(1) if ppr_m else ''
        explicit_ltr = bool(re.search(r'<w:bidi\s+w:val="(?:0|false)"', ppr))
        explicit_rtl = bool(re.search(r'<w:bidi(?:\s*/>|\s+w:val="(?:1|true)")', ppr))
        if explicit_rtl or (styles_has_bidi and not explicit_ltr):
            rtl_disp_math += 1
    if rtl_disp_math:
        warnings.append(f'{rtl_disp_math} display equation paragraph(s) (<m:oMathPara>) '
                        f'inherit or set RTL direction — set <w:bidi w:val="0"/> on the '
                        f'equation paragraph so math stays left-to-right')

    # 10. per-element checks:
    #     Persian tables without bidiVisual, bold/italic without their complex-script
    #     twins, Persian text without w:lang fa-IR, Latin-only complex-script fonts,
    #     mostly-Latin paragraphs forced RTL, footnotes/endnotes without bidi.
    w_ = f'{{{W}}}'
    fa_word = re.compile('[\u0620-\u064a\u066e-\u06d3\u06d5\u06fa-\u06ff]+')
    lat_word = re.compile('[A-Za-z\u00c0-\u024f]+')

    def _text(el):
        return ''.join(t.text or '' for t in el.iter(w_ + 't'))

    def _on(el):
        return el is not None and el.get(w_ + 'val', 'true').lower() not in ('0', 'false', 'off', 'none')

    try:
        root = ET.fromstring(items['word/document.xml'])
    except ET.ParseError:
        root = None
    if root is not None:
        n_tbl = sum(1 for t in root.iter(w_ + 'tbl')
                    if fa_word.search(_text(t))
                    and not _on(t.find(f'{w_}tblPr/{w_}bidiVisual')))
        if n_tbl:
            warnings.append(f'{n_tbl} table(s) with Persian text lack <w:bidiVisual/> — '
                            f'the first column sits on the left')
        twins = {'b': 'bCs', 'i': 'iCs'}
        missing = set()
        for rpr in root.iter(w_ + 'rPr'):
            for a, b in twins.items():
                if _on(rpr.find(w_ + a)) and rpr.find(w_ + b) is None:
                    missing.add(f'w:{a} without w:{b}')
        if missing:
            warnings.append(f'{", ".join(sorted(missing))} on some runs — Persian text ignores '
                            f'the Latin-only bold/italic')
        n_latin_rtl = 0
        for para in root.iter(w_ + 'p'):
            t = _text(para)
            n_fa, n_lat = len(fa_word.findall(t)), len(lat_word.findall(t))
            if n_lat >= 3 and n_lat > 2 * n_fa and _on(para.find(f'{w_}pPr/{w_}bidi')):
                n_latin_rtl += 1
        if n_latin_rtl:
            warnings.append(f'{n_latin_rtl} mostly-Latin paragraph(s) set right-to-left — '
                            f'punctuation lands on the wrong side; use <w:bidi w:val="0"/>')
        hyphen_date = re.compile('[\u0620-\u064a\u066e-\u06d3][^0-9\u06f0-\u06f9A-Za-z\u200e\u2066]*'
                                 '[0-9\u06f0-\u06f9]{4}-[0-9\u06f0-\u06f9]{1,2}-[0-9\u06f0-\u06f9]{1,2}')
        n_dates = sum(1 for para in root.iter(w_ + 'p') if hyphen_date.search(_text(para)))
        if n_dates:
            warnings.append(f'{n_dates} paragraph(s) with a hyphenated date after Persian text — it shows '
                            f'backwards (29-09-1405); use slashes or docx_rtl.keep_order()')
    if re.search(r'<w:t[^>]*>[^<]*[\u0600-\u06ff]', doc + styles) is not None:
        langs = set(re.findall(r'<w:lang\b[^>]*\bw:bidi="([^"]+)"', doc + styles))
        if not langs:
            notes.append('no w:lang w:bidi on Persian text — consider w:bidi="fa-IR" in the styles '
                         '(spell-check and digit shaping)')
        elif not any(l.lower().startswith('fa') for l in langs):
            warnings.append(f'Persian text is tagged w:lang w:bidi="{sorted(langs)[0]}", not fa-IR')
    latin_only = {'calibri', 'calibri light', 'cambria', 'aptos', 'georgia', 'verdana', 'helvetica',
                  'roboto', 'carlito', 'caladea', 'liberation sans', 'liberation serif', 'consolas'}
    bad_cs = {f for f in (cs + styles_cs) if f.lower() in latin_only}
    if bad_cs:
        warnings.append(f'complex-script font(s) with no Persian letters: {", ".join(sorted(bad_cs))} — '
                        f'Word substitutes another font')
    for name in ('word/footnotes.xml', 'word/endnotes.xml'):
        if name not in items:
            continue
        try:
            part_root = ET.fromstring(items[name])
        except ET.ParseError:
            continue
        part_text = ''.join(t.text or '' for t in part_root.iter(f'{{{W}}}t'))
        if re.search(r'[\u0600-\u06ff]', part_text) and not any(
                _enabled(el) for el in part_root.iter(bidi_tag)):
            warnings.append(f'{name} has Persian text but no enabled <w:bidi>')

    return errors, warnings, notes


def main():
    # Windows consoles and pipes often default to cp1252, which has no Persian.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument('docx')
    ap.add_argument('--expect-font', action='append', default=[])
    ap.add_argument('--fix', action='store_true',
                    help='insert or relocate <w:bidi/> into the ECMA-376 position in every <w:sectPr>, then re-check')
    ap.add_argument('--sanitize', action='store_true',
                    help='also strip python-docx Mac-template artifacts '
                         '(stylesWithEffects, thumbnail, Mac namespaces)')
    args = ap.parse_args()

    # Structural validity first — an unopenable file has no RTL properties to judge.
    ierr, iwarn = check_integrity(args.docx)
    for w in iwarn:
        print(f'WARN   {w}')
    if ierr:
        for e in ierr:
            print(f'ERROR  {e}')
        print('\nPackage is structurally invalid; Word will likely refuse it. '
              'Repair first (a LibreOffice round-trip fixes most cases):\n'
              f'  soffice --headless --convert-to docx --outdir <other_dir> {args.docx}\n'
              'then re-run this check on the converted file.')
        sys.exit(1)

    if args.fix or args.sanitize:
        items = read_parts(args.docx)
        actions = []
        if args.fix:
            n = force_section_bidi(items)
            actions.append(f'fixed <w:bidi/> in {n} <w:sectPr>' if n
                           else 'section bidi already valid')
        if args.sanitize:
            actions += sanitize_package(items) or ['no Mac-template artifacts found']
        if any(not a.startswith(('section bidi already', 'no Mac-template')) for a in actions):
            write_parts(args.docx, items)
        for a in actions:
            print(f'FIXED  {a}')
        post, _ = check_integrity(args.docx)   # never hand back a broken file
        if post:
            for e in post:
                print(f'ERROR  after repair: {e}')
            sys.exit(1)

    errors, warnings, notes = check(args.docx, args.expect_font)
    for n in notes:
        print(f'       {n}')
    for w in warnings:
        print(f'WARN   {w}')
    for e in errors:
        print(f'ERROR  {e}')
    if not errors and not warnings:
        print('OK — all RTL checks passed')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
