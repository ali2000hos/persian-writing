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
- Ordered-list markers in the UI are not placeholders: in CSS use `list-style-type: persian`
  (Persian digits ۴۵۶), never `arabic-indic` (Arabic-Indic ٤٥٦); in Markdown/text use Latin <!-- fa-lint-ignore -->
  `1.` so the line still parses as a list.
- A placeholder may be reordered by a translator, but its name, count and type must not change.
  The cleanup scripts treat `{0}`, `%1$s`, `%(name)03d`, `{{count}}`, ICU blocks and `${var}`
  as protected tokens, so `--edit` never converts the digits inside them.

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

## 8. Interface microcopy: buttons, dialogs, states

Short strings make every wrong word loud. The two usual faults are a literal
translation («ارسال نمایید» for *Submit*) and a register clash inside one screen
(«ذخیره شد» next to «پروفایلت آماده‌ست»). Pick one register for the product
(formal-but-human for banking, B2B, government and health; light colloquial for
consumer apps) and hold it everywhere.

<!-- fa-lint-ignore-start -->

| English | Persian | When |
|---|---|---|
| Sign in / Log in | ورود | not «لاگین» |
| Sign up | ثبت‌نام | |
| Log out | خروج | |
| Submit | ثبت (a form that saves) / ارسال (a message) | never «ارسال نمایید» |
| Cancel | انصراف (leave a dialog) / لغو (cancel an order or booking) | |
| Retry | تلاش دوباره | |
| Search | جست‌وجو | |
| Account | حساب کاربری | |
| Notifications | اعلان‌ها | |
| Cart / Checkout | سبد خرید / تکمیل خرید | |
| Verification code / Resend | کد تأیید / ارسال دوباره‌ی کد | |
| Loading… | در حال بارگذاری… | |
| OK | تأیید (formal) / باشه (light) | |
| Yes / No on buttons | avoid: name the action | |

<!-- fa-lint-ignore-end -->

- **Buttons** name the result, not the gesture: «ذخیره»، «پرداخت»، not «کلیک
  کنید». A destructive button names its object: «حذف سفارش».
- **Confirm dialogs** ask the real question and answer it with actions: title
  «سفارش حذف شود؟», buttons «حذف» / «انصراف», plus one line of consequence
  if it matters: «این کار برگشت‌پذیر نیست.»
- **States:**

| State | Pattern | Example |
|---|---|---|
| Empty | what belongs here + the next step | «هنوز سفارشی ثبت نکرده‌اید. از فروشگاه شروع کنید.» |
| Loading | «در حال …» | «در حال ارسال…» |
| Success | short past tense | «ذخیره شد» |
| Failure | what failed + what to do | «اتصال برقرار نشد. دوباره تلاش کنید.» |
| Not found | plain + a way out | «این صفحه پیدا نشد. به صفحه‌ی اصلی برگردید.» |

- Never «مشکلی پیش آمد» alone, never «Oops», no «کاربر گرامی», «لطفاً» at
  most once per screen, no exclamation mark on an error.
- Numbers, money and dates inside strings follow `locale.md`; identifier
  fields and their error messages follow `iran-forms.md`.
