# Localization: app strings, i18n files and subtitles

> Adapted from [persian-skill](https://github.com/Mojtaba-Alehosseini/persian-skill) by Mojtaba Alehosseini (MIT; see `THIRD_PARTY_NOTICES.md`).

## 1. Translate the text, keep everything else

Keep exactly: keys; placeholders (`{name}`, `{0}`, `%s`, `%d`, `%1$s`, `{{count}}`, `${var}`); HTML
and XML tags and their attributes; escapes (`\n`, `\"`); ICU syntax
(`{count, plural, one {…} other {…}}`). Translate only the human-readable text, and keep the file
valid: JSON quotes and commas, PO `msgid` untouched with `msgstr` translated.

## 2. Placeholders in right-to-left strings

A placeholder that will hold Latin text or a number can jump to the wrong side of a Persian
sentence. Where the platform supports it (Android, iOS, modern browsers), wrap it in First Strong
Isolate U+2068 and Pop Directional Isolate U+2069: `⁨{name}⁩`. Otherwise avoid putting a
placeholder at the very start or end of the string.

## 3. Plurals and numbers

- Persian plural categories (CLDR) are `one` and `other`.
- A noun after a number stays singular: «{count} فایل», not «{count} فایل‌ها», so both forms are
  often the same.
- Digits follow the app's locale setting: do not hard-code Persian digits into placeholder values.

## 4. Interface words

Use the established words and keep them consistent across the app: «ذخیره»، «لغو»، «حذف»،
«ویرایش»، «تنظیمات»، «ورود»، «خروج»، «ثبت‌نام»، «جست‌وجو»، «ارسال»، «بازگشت»، «بعدی»، «قبلی»، «تأیید».
Buttons are short. Address the user with «شما» unless the brand voice says otherwise.

## 5. Length

Persian strings are usually about as long as English ones. Respect length limits by rephrasing,
never by dropping letters or نیم‌فاصله.

## 6. Subtitles

Keep the numbering and the timing exactly. At most two lines of about 42 characters each. Dialogue
in spoken register. Each line starts with a Persian word, and Persian punctuation ends it.

## 7. Checking

- Every string keeps the same placeholders, by name and count.
- No string left untranslated; no Latin «, ; ?» in Persian strings.
- Never run the cleanup scripts on a whole `.json`, `.po`, `.srt` or `.xliff` file: they would
  touch keys and placeholders. Extract the text values, clean them, then put them back.
