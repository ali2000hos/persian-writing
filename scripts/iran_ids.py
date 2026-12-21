#!/usr/bin/env python3
"""
iran_ids.py — validate and format Iranian identifiers (stdlib only).

Models reach for US shapes (SSN, ZIP, (555) phones). These are the Iranian ones:

  national ID (کد ملی)      10 digits, mod-11 check digit, not all the same digit
  mobile (موبایل)           09 + 9 digits; +98 / 0098 accepted
  landline (تلفن ثابت)      0 + 2-digit area code + 8 digits
  IBAN / Sheba (شبا)        IR + 24 digits, ISO 13616 mod-97 == 1
  bank card (شماره کارت)    16 digits, Luhn
  postal code (کد پستی)     10 digits (a dash after the 5th is accepted)

Every check first normalizes Persian ۰-۹ and Arabic-Indic ٠-٩ digits to ASCII and
drops spaces, dashes, underscores and ZWNJ, so «۰۹۱۲ ۳۴۵ ۶۷۸۹» validates.
Reference and UI copy: references/iran-forms.md.

Usage:
  python3 iran_ids.py national-id ۰۰۸۴۵۷۵۹۴۸
  python3 iran_ids.py sheba IR820540102680020817909002
  python3 iran_ids.py card 6037991234567893 --format
  python3 iran_ids.py mobile "+98 912 345 6789" --format
Exit code 0 = valid, 1 = invalid.
"""
import argparse
import re
import sys

_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
_STRIP = re.compile(r'[\s\u200c_\-]')
_FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def normalize(value):
    """Persian/Arabic digits → ASCII; drop spaces, ZWNJ, dashes, underscores."""
    return _STRIP.sub('', str(value).translate(_DIGITS))


def to_persian_digits(value):
    return str(value).translate(_FA)


def is_national_id(value):
    s = normalize(value)
    if not re.fullmatch(r'\d{10}', s) or len(set(s)) == 1:
        return False
    r = sum(int(d) * (10 - i) for i, d in enumerate(s[:9])) % 11
    return int(s[9]) == (r if r < 2 else 11 - r)


def mobile_local(value):
    """Return the 11-digit local form (09xxxxxxxxx) or None."""
    s = normalize(value)
    m = re.fullmatch(r'(?:\+98|0098|98|0)?(9\d{9})', s)
    return '0' + m.group(1) if m else None


def is_mobile(value):
    return mobile_local(value) is not None


def is_landline(value):
    return re.fullmatch(r'0[1-8]\d{9}', normalize(value)) is not None


def sheba_digits(value):
    """Return the 24 digits after IR, or None if the shape is wrong."""
    s = normalize(value).upper()
    if s.startswith('IR'):
        s = s[2:]
    return s if re.fullmatch(r'\d{24}', s) else None


def is_sheba(value):
    s = sheba_digits(value)
    if s is None:
        return False
    rearranged = s[2:] + '1827' + s[:2]      # BBAN + "IR" (I=18, R=27) + check digits
    return int(rearranged) % 97 == 1


def is_card(value):
    s = normalize(value)
    if not re.fullmatch(r'\d{16}', s):
        return False
    total = 0
    for i, ch in enumerate(s):
        d = int(ch)
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def is_postal_code(value):
    return re.fullmatch(r'\d{10}', normalize(value)) is not None


def fmt(kind, value):
    """Display form with Persian digits (the stored value stays ASCII)."""
    if kind == 'mobile':
        s = mobile_local(value)
        return to_persian_digits(f'{s[:4]} {s[4:7]} {s[7:]}') if s else None
    s = normalize(value)
    if kind == 'card':
        return to_persian_digits(' '.join(s[i:i + 4] for i in range(0, 16, 4)))
    if kind == 'sheba':
        d = 'IR' + sheba_digits(value)
        return 'IR' + to_persian_digits(' '.join(
            [d[2:4]] + [d[i:i + 4] for i in range(4, 26, 4)]))
    if kind == 'postal-code':
        return to_persian_digits(f'{s[:5]}-{s[5:]}')
    return to_persian_digits(s)


CHECKS = {
    'national-id': is_national_id,
    'mobile': is_mobile,
    'landline': is_landline,
    'sheba': is_sheba,
    'card': is_card,
    'postal-code': is_postal_code,
}


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description='Validate Iranian identifiers.')
    ap.add_argument('kind', choices=sorted(CHECKS))
    ap.add_argument('value')
    ap.add_argument('--format', action='store_true', help='also print the display form')
    args = ap.parse_args()
    ok = CHECKS[args.kind](args.value)
    print('valid' if ok else 'invalid')
    if ok and args.format:
        print(fmt(args.kind, args.value))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
