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
