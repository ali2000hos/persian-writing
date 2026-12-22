# مستندنویسی فارسی خنثی و خوانا

Read this for any document whose job is to inform or instruct: technical docs,
user guides, README, help center, release notes, UI strings, error messages,
internal wiki, onboarding, policies. These texts are read to *do* something,
so the reader should finish the task without noticing the prose.

"Neutral Persian" here means: the standard written language (فارسی معیار) that
any educated reader in Iran, Afghanistan or Tajikistan-adjacent diaspora reads
without friction. No کتابی/اداری inflation, no محاوره, no regional slang, no
brand cheerleading.

Sources distilled: Microsoft Persian (fa-IR) Localization Style Guide, Persian
Academy دستور خط فارسی, CLDR Persian guidance, Persian-HIG, W3C alreq. Where
they disagree this file says so.

## 1. Register: رسمیِ ساده (plain formal)

| Layer | Rule |
|---|---|
| Verbs | full written forms: می‌شود، می‌توانید، است. Never میشه/می‌تونید <!-- fa-lint-ignore --> |
| Copula | «است/هست»، never «می‌باشد» |
| Address | second person plural, carried by the verb. «فایل را ذخیره کنید»، not «شما باید فایل را ذخیره کنید» |
| Imperative | polite plural imperative (کنید، بزنید، انتخاب کنید). In UI buttons use the bare infinitive/noun: «ذخیره»، «لغو»، «ادامه» |
| «لطفاً» | at most once per message, only where you ask the reader to redo something. Never on every step |
| «ما» | only for what the product/team actually does («پس از اتصال، Windows را برای شما فعال می‌کنیم»). Never «ما مفتخریم…» |
| Third person «کاربر» | avoid when speaking *to* the reader. Fine in specs written *about* users |

## 2. Plain words over classic words

The single biggest gain. Each row: same meaning, the right column reads human.

<!-- fa-lint-ignore-start -->

| کلاسیک/اداری | ساده |
|---|---|
| مورد استفاده قرار دادن | استفاده کردن |
| می‌باشد | است |
| ذیل / در ذیل | زیر / در ادامه |
| اطمینان حاصل کنید | مطمئن شوید / بررسی کنید |
| اقدام به ... نمایید | ... کنید |
| جهت | برای |
| در راستای | برای |
| به منظور | برای |
| علی‌رغم | با اینکه / با وجود |
| فلذا / لذا | بنابراین / پس |
| مبادرت ورزیدن | کردن |
| حائز اهمیت است | مهم است |
| به عمل آوردن | انجام دادن / کردن |
| از طریق | با |
| صورت پذیرفت | انجام شد |
| در حال حاضر | اکنون / حالا |
| نسبت به ... اقدام کنید | ... را ... کنید |
| مذکور / فوق‌الذکر | این / همین |

<!-- fa-lint-ignore-end -->

Light verbs: prefer one real verb over «اسم + کردن/نمودن» chains. «نمودن» →
always «کردن».

## 3. Sentence and paragraph shape

- One idea, ideally one verb, per sentence. Aim 8–20 words; vary length.
- Put the verb's object close to the verb; long قیدها go first or into a
  separate sentence.
- Paragraphs of 2–4 sentences. Lists for steps, tables for comparisons.
- Steps: numbered, each starts with the action verb's object or the condition,
  ends with the verb: «۳. در بخش تنظیمات، گزینه‌ی «پشتیبان‌گیری» را روشن کنید.»
- Condition before action: «اگر خطا دیدید، برنامه را دوباره باز کنید.»
- Drop needless possessives (an English habit): «دستگاه شما برای راه‌اندازی
  حساب شما…» → «دستگاه برای راه‌اندازی حساب…». (Microsoft guide §4.1.3)
- Answer first. The first paragraph says what the page lets the reader do.

## 4. Document skeleton

```
# عنوان: کار یا موضوع، نه شعار  (نصب افزونه روی وردپرس)
یک پاراگراف: این صفحه چه کاری را ممکن می‌کند و برای چه کسی است.
## پیش‌نیازها
## مراحل
## بررسی نتیجه   (چطور بفهمید درست انجام شده)
## رفع مشکل      (خطاهای رایج ← علت ← راه حل)
## گام بعدی
```

Headings are noun phrases or questions, never full sentences with «است».
Don't number headings unless the doc is a spec or a legal text.

## 5. UI strings and error messages

- In docs, names of buttons, menus, fields and sections go inside «»:
  روی «ذخیره» بزنید. بخش «تنظیمات» را باز کنید. Code and paths use `code`.
- Buttons: one or two words, infinitive-less noun/verb stem: ذخیره، حذف، ادامه،
  بازگشت، تأیید. Same term for the same action everywhere.
- Error = what happened + what to do, short, no blame, no technical dump:
  - ❌ «خطای غیرمنتظره‌ای رخ داده است. لطفاً با مدیر سیستم تماس حاصل فرمایید.»
  - ✅ «رمز عبور درست نیست. دوباره امتحان کنید.»
- Use input-neutral verbs: «انتخاب کنید» rather than «کلیک کنید» (accessibility).
- Warn before irreversible actions and say what is lost.
- Don't call features «جادوگر/حرفه‌ای»; say what they do: «راهنمای نصب»، «راه‌اندازی گام‌به‌گام». (Persian-HIG)
- Placeholders: Persian word order is noun-first: «دستگاه‌های سازگار با NFC»،
  not «NFC سازگار دستگاه‌ها».

## 6. Numbers, units, dates

- Number + noun is **always singular**: «۵ فایل»، «{0} دقیقه»، never «۵ فایل‌ها».
  This is the most common localization bug. (Microsoft §4.1.1)
- Units: inside prose write them out: «۶۴ مگابایت»، «۳ کیلومتر». In tables or
  standalone values Latin symbols are acceptable (64 MB). Units stay singular.
- Space between number and unit.
- Decimal separator «٫» (U+066B), thousands «٬» (U+066C) in Persian digits.
  (CLDR) The common alternatives (/ for decimals, no separator) are wrong in
  formal docs.
- Dates: «۱۲ ژانویه»، «ژانویه‌ی ۲۰۲۶»، «۲۸ آذر ۱۴۰۵». Name the calendar when it
  could be ambiguous; suffixes ش / ق / م. (CLDR, Persian-HIG)
- Week starts Saturday; don't assume Sunday-based examples.

## 7. Terminology and English terms

1. Prefer the Academy equivalent when it is in real use: رایانه، پیامک،
   رایانامه is *not* in common use (use ایمیل), بارگیری/دانلود both OK; pick
   one per document and list it in a glossary at the end of long docs.
2. A term with no settled Persian form: keep the English in Latin script,
   lead with a Persian noun (orthography.md §9): «ابزار Docker».
3. Acronyms: first mention expanded in Persian + Latin acronym:
   «سامانه‌ی نام دامنه (DNS)», then «DNS» alone.
4. Never transliterate code, commands, file names, keys, or API names.
5. Product and brand names: exactly as the owner writes them, not translated.
6. Keyboard keys: Latin key names (Ctrl+S), in `code` style.

Disagreement: Microsoft prefers translated everyday terms (رایانه over کامپیوتر);
most Iranian tech communities write کامپیوتر. For consumer docs follow the
audience; for government/education follow the Academy. Consistency beats either.

## 8. Inclusive, neutral language

- Persian pronouns are genderless; keep it that way. Prefer افراد، همه،
  همکاران over «آقایان و خانم‌ها» or «مردان».
- People-first: «افراد دارای معلولیت» / «توان‌یاب»، never «معلولان» as a label;
  «فرد بدون معلولیت»، not «فرد سالم/عادی».
- «اصلی/فرعی» not «ارباب/برده»; «متخصص» not «گورو».
- Avoid politically disputed place names in examples; mix cities with cities.
- No slang, no idioms that depend on one city or generation.

## 9. Accessibility of text

- Spell out «و» instead of «&», «به‌علاوه» instead of «+» in prose.
- Don't rely on color or position («دکمه‌ی سبز سمت راست») alone.
- Alt text in Persian, describing purpose, not appearance.

## 10. Final checklist

- [ ] First paragraph says what the reader can do.
- [ ] No row from the left column of §2 survived.
- [ ] Verb carries «شما»; «ما» only for real actions.
- [ ] Number + noun singular; units consistent.
- [ ] Each term used one way throughout (glossary if > 10 terms).
- [ ] No line starts with a Latin word.
- [ ] `persian_cleanup.py --edit` then `fa_lint.py --check` pass.
- [ ] Read one step aloud: could someone follow it without rereading?
