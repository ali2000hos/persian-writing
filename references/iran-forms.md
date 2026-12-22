# Iranian forms: identifiers, validation and field copy

Read this when a form, signup, checkout, KYC flow, spreadsheet or document asks
for an Iranian identifier. Models default to American shapes (9-digit SSN,
5-digit ZIP, `(555) 123-4567`); none of them exist here. The checks below are
implemented in `scripts/iran_ids.py` (stdlib only):

```bash
python3 scripts/iran_ids.py national-id ۰۰۸۴۵۷۵۹۴۸
python3 scripts/iran_ids.py sheba IR062960000000100324200001 --format
python3 scripts/iran_ids.py card "6037 9912 3456 7893"
```

## 1. Normalize before every check

People type on Persian and Arabic keyboards and paste with spaces. Convert ۰-۹
<!-- fa-lint-ignore-next-line -->
and ٠-٩ to ASCII, drop spaces, dashes, underscores and ZWNJ, then validate.
Show the value back with Persian digits; store and submit the ASCII string.
Never reject «۰۹۱۲…» because it isn't ASCII. Keep identifiers as strings:
leading zeros matter.

## 2. The identifiers

| Field | Shape | Check | Notes |
|---|---|---|---|
| کد ملی (national ID) | 10 digits | weights 10…2 on the first nine digits, `r = sum % 11`; the 10th digit is `r` if `r < 2`, else `11 - r`. Reject ten identical digits | Companies have an 11-digit «شناسه ملی» with a different rule: don't validate it as a personal ID |
| شماره موبایل | `09` + 9 digits; `+98…` and `0098…` accepted | shape only | Store one form consistently (local or E.164). The operator from the prefix is a label hint, never a reason to reject: new ranges appear |
| تلفن ثابت | `0` + 2-digit area code + 8 digits (Tehran `021`) | shape only | Don't apply the mobile rule |
| شماره شبا (IBAN) | `IR` + 24 digits (26 characters); accept it without `IR` | ISO 13616 mod-97: move the first four characters to the end, `I`→18, `R`→27, the number mod 97 must be 1 | The 3 digits after the check digits identify the bank: map them from a table for a label, show nothing when unknown |
| شماره کارت | 16 digits | Luhn | The first 6 digits (BIN) identify the issuing bank, for a label or logo only. Never store full card numbers; show the last four |
| کد پستی | 10 digits, often «۱۲۳۴۵-۶۷۸۹۰» | length and digits only | Don't invent structural rules |
| پلاک خودرو | «۱۲ ب ۳۴۵ ایران ۱۱»: 2 digits, a Persian letter, 3 digits, 2-digit region code | letter from a fixed list (a select, not free text) | Motorcycle and special plates differ: ask |

## 3. Field layout and direction

- Label above the field in Persian; the placeholder is an example, not the
  label: label «شماره موبایل», placeholder «مثلاً ۰۹۱۲۳۴۵۶۷۸۹».
- Phone, OTP, Sheba, card, email, URL and code fields are left-to-right inside
  the right-to-left page: set `dir="ltr"` on the input, not on the form.
  Numeric fields get `inputMode="numeric"` (`tel` for phones) and the right
  `autoComplete` (`tel`, `one-time-code`, `cc-number`).
- Display groups: mobile «۰۹۱۲ ۳۴۵ ۶۷۸۹», card in fours, Sheba «IR۰۶ ۲۹۶۰ …»,
  landline «۰۲۱-۱۲۳۴۵۶۷۸» (`iran_ids.py --format`). Inside a Persian sentence a number with a
  hyphen or spaces shows its groups in reverse order: isolate it (`<bdi dir="ltr">` in HTML,
  U+200E marks in Word; `locale.md` §4).
- Address order: استان ← شهر ← خیابان / محله ← پلاک (building number) ← واحد
  ← کد پستی. Province and city from a list, not free text.
- Mark optional fields «(اختیاری)» instead of starring every required one.

## 4. Error messages

Say what to change, under the field, after blur or submit (not on the first
keystroke). No «خطا!», no «مقدار نامعتبر است», no exclamation marks.

| Field | Message |
|---|---|
| کد ملی | «کد ملی باید ۱۰ رقم باشد.» / «این کد ملی معتبر نیست.» |
| موبایل | «شماره موبایل باید ۱۱ رقم باشد و با ۰۹ شروع شود.» |
| شبا | «شماره شبا بعد از IR، ۲۴ رقم دارد.» / «این شماره شبا معتبر نیست.» |
| کارت | «شماره کارت باید ۱۶ رقم باشد.» / «این شماره کارت معتبر نیست.» |
| کد پستی | «کد پستی باید ۱۰ رقم باشد.» |

UI wording in general: `localization.md` §8. Payment and OTP texts:
`market-copy.md` §3.
