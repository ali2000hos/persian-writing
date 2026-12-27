#!/usr/bin/env python3
"""
verify_pdf.py — post-generation checks for Persian PDFs.

Usage:
  python3 verify_pdf.py output.pdf --expect-font Vazirmatn [--expect-font Lalezar]
          [--min-lines 3] [--allow-empty-pages 1,5] [--source TEXT_FILE] [--png OUT.png]

  --source  the text you put into the document (UTF-8, one paragraph or table cell
            per line): the sure test of letter order — pass it whenever you have it.
  --png     render page 1 to OUT.png (needs pdftoppm) and look at it.

Checks:
  1. page count
  2. near-empty pages (< --min-lines content lines) → orphan breaks / blank pages
     (full-bleed image/divider pages naturally trip this — verify visually or allowlist)
  3. template leaks: undefined / NaN / null in extracted text
  4. Arabic ي ك ة or Arabic-Indic digits in text (should be Persian forms)
  5. em dashes in text (AI tell / wrong punctuation for Persian)
  6. fonts: every embedded font matches --expect-font; DejaVu/Liberation/Noto = fallback
  7. letter order: Persian unshaped or reversed (the reportlab-without-shaping bug),
     against --source when given, else by common words read backwards
  8. text layer: missing, U+FFFD, presentation forms (hand-shaped text), template
     leaks ({{ }}, {% %}, ${, [object Object]), --source lines missing from the PDF

Exit code: 0 clean (warnings allowed), 1 on errors.
"""
import argparse, re, shutil, subprocess, sys

def extract_pages(pdf):
    """Return list of page texts. Prefer pdftotext, fall back to pypdf/fitz."""
    if shutil.which('pdftotext'):
        # Ask for UTF-8 and decode it as such: with the locale encoding (cp1252
        # on many Windows machines) every Persian letter is lost.
        r = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', pdf, '-'],
                           capture_output=True, encoding='utf-8', errors='replace')
        if r.returncode == 0:
            return r.stdout.split('\x0c')[:-1] or r.stdout.split('\x0c')
    try:
        import fitz
        return [p.get_text() for p in fitz.open(pdf)]
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        return [(p.extract_text() or '') for p in PdfReader(pdf).pages]
    except ImportError:
        sys.exit('need pdftotext, pymupdf, or pypdf')

def font_report(pdf, expected):
    """Return (errors, warnings) about embedded fonts."""
    errs, warns, rows = [], [], []
    if shutil.which('pdffonts'):
        r = subprocess.run(['pdffonts', pdf], capture_output=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            warns.append('pdffonts failed: ' + ((r.stderr or '').strip().splitlines() or ['unknown error'])[-1])
            return errs, warns
        for line in r.stdout.splitlines()[2:]:
            if line.strip():
                rows.append(line)
        for line in rows:
            # name, type, encoding, then «emb sub uni object-ID». Names can hold
            # spaces and overflow their column, so read from both ends.
            tail = re.search(r'\s(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$', line)
            emb = bool(tail) and tail.group(1) == 'yes'
            name = re.split(r'\s+(?:CID )?(?:Type \d|TrueType|unknown)', line)[0].strip()
            if not emb:
                errs.append(f'font not embedded: {name}')
            base = name.split('+')[-1].lower()
            if any(f in base for f in ('dejavu', 'liberation', 'nimbus', 'opensymbol',
                                       'notosans', 'freesans', 'geeza', 'arialunicode')):
                errs.append(f'fallback font in PDF: {name} — a glyph was not found in your Persian '
                            f'font (often a built-in list bullet or an unverified symbol). '
                            f'See docx-pdf.md §6.1 and §1.4')
            elif expected and not any(e.lower() in base for e in expected):
                warns.append(f'unexpected font: {name}')
    else:
        try:
            import fitz
            doc = fitz.open(pdf)
            seen = set()
            for p in doc:
                for f in p.get_fonts(full=True):
                    seen.add((f[3], f[1]))
            for name, _ in seen:
                base = name.split('+')[-1].lower()
                if any(x in base for x in ('dejavu', 'liberation', 'nimbus')):
                    errs.append(f'fallback font in PDF: {name}')
                elif expected and not any(e.lower() in base for e in expected):
                    warns.append(f'unexpected font: {name}')
        except ImportError:
            warns.append('pdffonts/pymupdf unavailable — font check skipped')
    return errs, warns


# --- letter-order / source comparison -----------------------------------------
import os, unicodedata

BIDI_CONTROLS = re.compile("[\u200e\u200f\u061c\u202a-\u202e\u2066-\u2069]")
PRESENTATION = re.compile("[\ufb50-\ufdff\ufe70-\ufefe]")
FOLD = {"\u064a": "\u06cc", "\u0649": "\u06cc", "\u0643": "\u06a9", "\u0629": "\u0647", "\u06d5": "\u0647", "\u06be": "\u0647", "\u06c3": "\u0647", "\u0671": "\u0627"}
# Frequent Persian words whose reversal is not a common word (for the check without --source).
COMMON = {"است", "این", "برای", "که", "را", "از", "به", "با", "های", "شد", "شده", "باید", "خود",
          "کند", "می", "تا", "نیز", "دیگر", "اگر", "چه", "ایران", "هستند", "ترین", "کنند", "بودند"}
LAMALEF = ("لا", "ال")



def basic(s):
    """Letters and digits only: no marks, ZWNJ, bidi controls, spaces or punctuation; Arabic forms folded."""
    out = []
    for ch in unicodedata.normalize("NFKD", s):
        ch = FOLD.get(ch, ch)
        cat = unicodedata.category(ch)
        if cat[0] == "L" and ch != "ـ":
            out.append(ch.lower())
        elif cat == "Nd":
            out.append(str(unicodedata.digit(ch)))
    return "".join(out)


def fa_only(s):
    return "".join(ch for ch in s if unicodedata.bidirectional(ch) == "AL" and unicodedata.category(ch)[0] == "L")


def variants(s):
    # Some PDF writers (LibreOffice) map the lam-alef ligature back as «ال», so accept both.
    return {s, s.replace(*LAMALEF)}


def trigrams(s):
    return {s[i:i + 3] for i in range(len(s) - 2)}


def cover(key, grams):
    g = trigrams(key)
    return len(g & grams) / len(g) if g else 0.0


def direction(key, streams, grams, min_exact=5, min_fuzzy=8):
    """'fwd', 'rev' or None for one key (Arabic letters only) against the other side's text."""
    if len(key) < min_exact:
        return None
    fwd = any(v in s for v in variants(key) for s in streams)
    rev = any(v in s for v in variants(key[::-1]) for s in streams)
    if fwd != rev:
        return "fwd" if fwd else "rev"
    if fwd or len(key) < min_fuzzy:
        return None
    cf = max(cover(v, grams) for v in variants(key))
    cr = max(cover(v, grams) for v in variants(key[::-1]))
    if cr >= 0.6 and cr >= cf + 0.3:
        return "rev"
    if cf >= 0.5:
        return "fwd"
    return None


def short(s, n=45):
    s = " ".join(BIDI_CONTROLS.sub("", s).split())
    return s if len(s) <= n else s[:n] + "…"


def numbers(line):
    """Numbers of two or more digits in a line, digits folded to one script."""
    return [str(int(n)) if n.strip("0") else n for n in re.findall(r"[0-9۰-۹]{2,}", line)]


def compare_with_source(pdf_lines, src_lines):
    """Return (n_reversed, example, n_decided, missing_lines, n_source_lines_checked).

    A PDF line is reversed when its Arabic letters match the source only when read backwards; a
    source line is reversed when it is in the PDF text only backwards. Both are counted."""
    src_fa = "".join(fa_only(basic(s)) for s in src_lines)
    pdf_fa = "".join(fa_only(basic(p)) for p in pdf_lines)
    src_streams = list(variants(src_fa))
    src_grams = set().union(*(trigrams(s) for s in src_streams))
    pdf_grams = trigrams(pdf_fa) | trigrams(pdf_fa[::-1])
    pdf_rev, pdf_dec, example = 0, 0, None
    for line in pdf_lines:
        d = direction(fa_only(basic(line)), src_streams, src_grams)
        pdf_dec += d is not None
        if d == "rev":
            pdf_rev += 1
            example = example or line
    pdf_all = "".join(basic(p) for p in pdf_lines)
    all_grams = trigrams(pdf_all)
    pdf_numbers = {n for p in pdf_lines for n in numbers(p)}
    missing, checked, src_rev, src_dec = [], 0, 0, 0
    for line in src_lines:
        fa = fa_only(basic(line))
        d = direction(fa, [pdf_fa], trigrams(pdf_fa)) if fa else None
        src_dec += d is not None
        if d == "rev":
            src_rev += 1
            example = example or line
        key = basic(line)
        if len(key) < 4:
            continue
        checked += 1
        found = d is not None or any(v in pdf_all for v in variants(key)) or \
            max(cover(v, all_grams) for v in variants(key)) >= 0.5 or \
            bool(fa and max(cover(v, pdf_grams) for v in variants(fa)) >= 0.5)
        if found and d != "rev":
            # The fuzzy match accepts a line whose number changed (۱۰۰ → ۹۰۰).
            found = all(any(n in v for v in pdf_numbers) for n in numbers(line))
        if not found:
            missing.append(line)
    if pdf_rev >= src_rev:
        return pdf_rev, example, pdf_dec, missing, checked
    return src_rev, example, src_dec, missing, checked


def word_order_hint(text):
    """Count common Persian words read forwards and backwards (used without --source)."""
    words = [fa_only(basic(w)) for w in re.split(r"[\s\u200c]+", BIDI_CONTROLS.sub("", text))]
    fwd = sum(1 for w in words if w in COMMON)
    rev = [w for w in words if w and w not in COMMON and w[::-1] in COMMON]
    return fwd, rev


def render_png(path, out):
    if not shutil.which("pdftoppm"):
        return None, "cannot render page 1: pdftoppm (poppler-utils) not found"
    base = out[:-4] if out.lower().endswith(".png") else out
    r = subprocess.run(["pdftoppm", "-png", "-r", "100", "-f", "1", "-l", "1", "-singlefile", path, base],
                       capture_output=True, encoding='utf-8', errors='replace', timeout=180)
    if r.returncode != 0 or not os.path.exists(base + ".png"):
        return None, "cannot render page 1: " + ((r.stderr or "").strip().splitlines() or ["pdftoppm failed"])[-1]
    return base + ".png", None


def main():
    # Windows consoles and pipes often default to cp1252, which has no Persian.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('--expect-font', action='append', default=[])
    ap.add_argument('--min-lines', type=int, default=3)
    ap.add_argument('--allow-empty-pages', default='',
                    help='comma-separated page numbers exempt from the empty check')
    ap.add_argument('--source', help='UTF-8 text file with the text put into the document')
    ap.add_argument('--png', help='render page 1 to this PNG (needs pdftoppm)')
    args = ap.parse_args()
    allow_empty = {int(x) for x in args.allow_empty_pages.split(',') if x.strip()}

    pages = extract_pages(args.pdf)
    full = '\n'.join(pages)
    errors, warnings = [], []

    print(f'pages: {len(pages)}')

    for i, page in enumerate(pages, 1):
        lines = [l.strip() for l in page.split('\n') if l.strip()]
        content = [l for l in lines if not re.fullmatch(r'[\d۰-۹]+', l)]
        # A last page may be short, but not blank.
        if len(content) < (args.min_lines if i < len(pages) else 1) and i not in allow_empty:
            warnings.append(f'page {i}: only {len(content)} content lines — blank page or orphan? (visual/divider pages are OK — verify)')

    for m in re.finditer(r'\b(undefined|NaN)\b', full, re.I):
        errors.append(f'template leak: "{m.group(0)}" in text')

    if re.search(r'\bnull\b', full):
        warnings.append('"null" in text — a template leak unless the document is about code')

    arabic = re.findall(r'[يكة٠-٩]', full)
    if arabic:
        from collections import Counter
        errors.append('Arabic characters in text: ' +
                      ', '.join(f'{c}×{n}' for c, n in Counter(arabic).most_common()))

    # Count em-dashes and non-range en-dashes (skipping en-dashes between digits like ۱۲۰–۱۴۵)
    full_no_ranges = re.sub(r'[۰-۹0-9]\s*–\s*[۰-۹0-9]', '', full)
    n_dash = full_no_ranges.count('—') + full_no_ranges.count('–')
    if n_dash:
        warnings.append(f'{n_dash} em/en dash(es) in text — not Persian punctuation')

    # 7–8. text layer and letter order
    text = BIDI_CONTROLS.sub('', full)
    has_fa = bool(fa_only(basic(text)))
    source = open(args.source, encoding='utf-8').read() if args.source else None
    if not text.strip():
        (errors if source else warnings).append(
            'the PDF has no text layer (an image, or text turned into outlines): nothing to check or search')
    for rx, label in ((r'\{\{|\}\}', '{{ }}'), (r'\{%|%\}', '{% %}'), (r'\$\{', '${'),
                      (r'\[object Object\]', '[object Object]')):
        if re.search(rx, text):
            errors.append(f'template leak {label} in text')
    if '\ufffd' in text:
        errors.append('replacement character U+FFFD in text: some characters were lost')
    if PRESENTATION.search(text):
        warnings.append('the text layer uses Arabic presentation forms (hand-shaped, e.g. arabic_reshaper): '
                        'it can look right while search and copy-paste give broken text')
    order_msg = 'Persian text is unshaped or in left-to-right order'
    lines = [l for l in text.splitlines() if l.strip()]
    if source is not None:
        src_lines = [l for l in source.splitlines() if l.strip()]
        n_rev, example, n_dec, missing, checked = compare_with_source(lines, src_lines)
        if n_rev:
            errors.append(f'{order_msg}: {n_rev} of {max(n_dec, n_rev)} Persian lines read backwards against '
                          f'--source (e.g. «{short(example)}»); render with a shaping engine — see docx-pdf.md')
        if missing and len(missing) * 2 > checked:
            errors.append(f'{len(missing)} of {checked} source lines are not in the PDF text '
                          f'(e.g. «{short(missing[0])}»)')
        elif missing:
            warnings.append(f'{len(missing)} source line(s) not found in the PDF text, check them on the page: '
                            + '; '.join(f'«{short(m, 30)}»' for m in missing[:3]))
        if fa_only(basic(source)) and not has_fa:
            errors.append('the source has Persian text but the PDF text layer has none')
    elif has_fa:
        fwd, rev = word_order_hint(text)
        if len(rev) >= 3 and len(rev) > fwd:
            errors.append(f'{order_msg}: common words read backwards ('
                          + ', '.join(f'«{w}»' for w in sorted(set(rev))[:4])
                          + '); render with a shaping engine — see docx-pdf.md')
        else:
            print(f'note: letter order checked with common words only ({fwd + len(rev)} found); '
                  f'pass --source TEXT_FILE for a sure check')

    if args.png:
        image, problem = render_png(args.pdf, args.png)
        if problem:
            warnings.append(problem)
        else:
            print(f'rendered page 1: {image} — look at it before delivering')

    ferr, fwarn = font_report(args.pdf, args.expect_font)
    errors += ferr; warnings += fwarn

    for w in warnings: print(f'WARN  {w}')
    for e in errors:  print(f'ERROR {e}')
    if not errors and not warnings:
        print('OK — all checks passed')
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()
