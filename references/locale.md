# Locale: dates, numbers, currency and politeness

Read this when the text contains a date, price, quantity, percentage, phone
number, or any signal about which Persian-speaking audience it serves.

## 1. Which Persian?

- **fa-IR** (Iran) is the default for everything in this skill.
- **fa-AF** (Dari, Afghanistan) and **Tajik** (Cyrillic script) differ in
  vocabulary, spelling habits and calendar names. Do not mix them in. If the
  audience is Afghan, say so in one line and ask whether to adapt; otherwise
  write fa-IR and do not claim the text suits Dari readers.
- A user's own spelling or word choice for their audience wins.

## 2. Digits and separators

| Item | Persian text rule |
|---|---|
| Digits | ۰۱۲۳۴۵۶۷۸۹ (U+06F0–U+06F9). Never Arabic-Indic ٠١٢٣٤٥٦٧٨٩. |
| Thousands separator | «٬» (U+066C) in typeset documents; many Iranian sites use «,» between Persian digits and readers accept it. Pick one per document. |
| Decimal separator | «٫» (U+066B). Never «.» between Persian digits. |
| Percent | «٪» after the number, no space: ۵۰٪. Spelled out in prose: «پنجاه درصد». |
| Ranges | «۱۰ تا ۲۰», not «۱۰–۲۰» (no en dash in prose). |
| Ordinals | «اول، دوم»; with digits «۳م» is rare, write «سوم». |
| Number + noun | Noun stays singular: «۵ کتاب», «سه روز». |
| Phone numbers | Digits stay in one block, no ZWNJ: ۰۹۱۲ ۳۴۵ ۶۷۸۹. Wrap in a direction-neutral way in mixed lines (`orthography.md` §9). |
| Code, URLs, emails, versions | Latin digits, always. |

## 3. Currency

- Iranian prices are written in **تومان** (the everyday unit) or **ریال**
  (official, banking, contracts). 1 تومان = 10 ریال. State the unit every
  time; a bare number is ambiguous.
- Never convert or guess an exchange rate. Use the figure the user gave.
- Large amounts: «۸۵ میلیون تومان», not «۸۵۰۰۰۰۰۰ تومان», in prose.
  Put the full figure with separators only in tables and invoices.
- Prices in a range: «از ۱۰ تا ۱۵ میلیون تومان». Never invent a price.

## 4. Dates

- Iran uses the **Solar Hijri (شمسی/جلالی)** calendar. The year in
  December 2026 is ۱۴۰۵. Never present a Gregorian year as the Iranian year.
- Month names: فروردین، اردیبهشت، خرداد، تیر، مرداد، شهریور، مهر، آبان،
  آذر، دی، بهمن، اسفند.
- **Never join a date with hyphens in Persian text.** After a Persian letter, «۱۴۰۵-۰۹-۲۹» is laid
  out backwards (۲۹-۰۹-۱۴۰۵) wherever the Unicode bidi rules apply (browsers, chat, LibreOffice,
  Word); use the slash. Where the hyphen is fixed (a phone number such as ۰۲۱-۱۲۳۴۵۶۷۸, a postal
  code), wrap the number in U+200E marks, or `<bdi dir="ltr">` in HTML
  (`docx_rtl.py keep_order()` in Word).
- Written form in prose: «۲۹ آذر ۱۴۰۵». Numeric form: «۱۴۰۵/۰۹/۲۹»
  (year/month/day order; keep the string in one piece, and check it in the
  rendered output because mixed-direction numbers can reorder).
- When the reader may use Gregorian (international, tech, finance), give
  both once: «۲۹ آذر ۱۴۰۵ (۲۰ دسامبر ۲۰۲۶)».
- Do not convert a date yourself when exactness matters (contracts, legal
  deadlines, birth dates). Ask for the date in the form the user will submit,
  or state that the conversion needs checking.
- Weekday: the week starts on شنبه. «پنجشنبه» and «جمعه» are the weekend in
  Iran (Friday is the official day off; Thursday is a half or full holiday
  in many workplaces). Do not assume a Saturday–Sunday weekend.
- Time: 24-hour «۱۴:۳۰» in documents; spoken «دو و نیم بعدازظهر» in
  colloquial text.

## 4.5 Dates in software: storage, time zone, pickers

- **Time zone:** Iran is UTC+03:30 all year; daylight saving time was
  abolished, so never apply a summer offset. IANA zone `Asia/Tehran`. The
  half-hour offset breaks "add 3 hours" shortcuts: always convert through the
  zone.
- **Storage:** keep instants as Gregorian ISO 8601 / Unix time in UTC in the
  database and API, and convert to Jalali only where a person reads it. A
  Jalali date that must travel (a filter, a form value) goes as `1405-09-29`
  with Latin digits and is validated by converting it back.
- **Conversion:** Jalali leap years do not follow `year % 4`; use a tested
  converter, never leap logic from memory. In JavaScript,
  `new Intl.DateTimeFormat("fa-IR-u-ca-persian", {dateStyle: "long", timeZone: "Asia/Tehran"})`
  formats «۲۹ آذر ۱۴۰۵» for display (add `-nu-latn` for Latin digits), but
  gives no year/month/day numbers for arithmetic, grids or validation; use a
  converter library for those. In Python, a library such as `jdatetime`.
- **Month lengths:** months 1–6 have 31 days, 7–11 have 30, اسفند has 29
  (30 in a leap year). The year starts at Nowruz, 20 or 21 March.
- **Date pickers and weekly views** start on شنبه; the previous-month arrow
  points right and the next-month arrow points left. Accept typed dates in
  Persian or Latin digits with `/` or `-`.
- **Reports:** group by Jalali month; quarters are بهار، تابستان، پاییز،
  زمستان; most companies' fiscal year is the Jalali year (ask before assuming
  otherwise).
- **Holidays:** a few are fixed in the Jalali calendar (1–4 and 12–13
  فروردین, 14–15 خرداد, 22 بهمن, 29 اسفند), but most are religious and follow
  the lunar calendar, moving about 11 days earlier each year, and depend on
  moon sighting. Never hard-code a holiday list from memory: load it from an
  official calendar the user provides, and mark computed lunar dates as
  approximate («تقریبی»).
- **Relative time:** «۲ ساعت پیش»، «دیروز»، «۳ روز دیگر».

## 5. Units

Metric. In a translation keep the source unit and add the metric value in parentheses at first mention (`translation.md`, workflow); elsewhere convert only on request and show both.
Spacing: number, normal space, unit: «۱۰ کیلومتر». For degrees and percent
no space.

## 6. Politeness (تعارف) and address

- Choose the address form before writing: **تو** (close, colloquial),
  **شما** (default for readers you do not know). Never slide between them
  inside one text.
- In a letter or email to a third party, the courtesy formula belongs in
  the opening and the closing only. Do not stack «با سلام و احترام» with
  extra pleasantries.
- Do not translate English friendliness literally: «We're thrilled to
  announce» → a plain statement of the news. Honorific inflation reads as
  insincere.
- «ارادتمند / قربان / خدمت‌تان» are formulas of a style, not facts. Use them
  only when the register (formal, a respectful letter) calls for them and
  the user did not choose another style.

## 7. Quick checks before delivering

1. Every number in Persian prose is in Persian digits, with the unit named.
2. Dates use the Solar Hijri year unless the user asked otherwise.
3. No Gregorian year appears next to an Iranian month name.
4. One address form (تو or شما) from start to finish.
5. No invented price, rate, or deadline.
