<!-- fa-lint-ignore-next-line -->
# Three named styles: خودمونی، معمولی، رسمی

Users often name the style they want («خودمونی بنویس»، «رسمی‌ترش کن»). This
file defines three named styles so a named style always means the same thing.
They are a vocabulary for the registers in `writing-style.md` Part 1, not a
new default: when no style is named, register detection decides.

| Named style | Register in writing-style.md |
|---|---|
| خودمونی | Colloquial written (محاوره‌نویسی) |
| معمولی | Formal-but-human / semi-formal |
| رسمی | Formal-اداری; academic = رسمی + `academic.md` |

## How to pick a style

1. The user names a style («رسمی بنویس»، «معمولی»، «formal», «casual») → use it.
2. The user named a style earlier in the conversation → keep it until they
   change it.
3. Otherwise → the detection procedure in `writing-style.md` Part 1.
4. If the user asks for خودمونی but the text is plainly official and goes to
   a third party (نامه اداری، قرارداد، مقاله‌ی علمی، پایان‌نامه، فاکتور), ask <!-- fa-lint-ignore -->
   once, in one short line: «این متن رسمیه؛ با سبک رسمی بنویسم یا خودمونی؟».

Hold one style for the whole text. Mixing «را» and «رو», or «می‌شود» and
«میشه», inside one text is the most visible mistake.

`fa_lint.py --check --style khodemooni|mamooli|rasmi` checks the را/رو and
verb forms against a named style.

Orthography rules (ZWNJ, ی/ک, Persian digits, «گیومه»، هکسره) apply to all
three styles. In every style, anything important goes inside «گیومه»
(orthography.md §4.1). Colloquial spelling is still spelling: «می‌خوام» needs its ZWNJ.

## At a glance

<!-- fa-lint-ignore-start -->

| | خودمونی | معمولی | رسمی |
|---|---|---|---|
| Model | پیام به دوست، پست اینستاگرام، چت | روزنامه، وبلاگ، خبر، مقاله‌ی عمومی | نامه‌ی اداری، گزارش رسمی، قرارداد، اطلاعیه |
| را | رو / و (کتابو) | را | را |
| Verbs | میشه، می‌خوام، می‌تونی، نمی‌دونم، بریم | می‌شود، می‌خواهم، می‌توانید | می‌شود، خواهشمند است، ارسال می‌گردد (sparingly) |
| است | ـه / هست: «خوبه»، «اینجاست» | است | است (never می‌باشد in modern formal) |
| Address | تو or شما (match the user; default شما-ی گرم: «می‌تونید») | شما, verb-carried | جناب‌عالی/حضرت‌عالی only in letters; otherwise شما |
| Particles | دیگه، که، مگه، آخه، خب، اصلاً | rare | none |
| Words | everyday: الان، کلی، باحال، راحت، یه | standard: اکنون/حالا، بسیار، یک | precise: در حال حاضر (sparingly)، به استحضار می‌رساند (letters only) |
| Sentences | short, can drop subject/verb | medium, varied | complete, medium-long, but no padding |
| Emoji | allowed if the channel fits; max one or two | no | no |

<!-- fa-lint-ignore-end -->

## خودمونی

Natural written colloquial Persian, as Iranians text each other. Relaxed and
warm, never vulgar or full of slang.

<!-- fa-lint-ignore-start -->

- Object marker: «رو» after consonants, «و» joined after a consonant where it
  reads naturally: «کتاب رو خوندم» / «کتابو خوندم». After a vowel always «رو»:
  «خونه رو».
- Spoken verb stems: خوندن، رفتن ← میرم/می‌رم، گفتن ← میگم/می‌گم، دادن ← میدم،
  توانستن ← می‌تونم، دانستن ← می‌دونم، آمدن ← میام، شدن ← میشه، گذاشتن ← میذارم.
  Pick one spelling of «می» (attached or ZWNJ) and keep it; the skill's default
  is ZWNJ (می‌رم) except in the very common short forms میشه، میاد، میگه.
- «است» → «ـه» after consonants («خوبه»، «سخته»)، «ـست» after vowels
  («اینجاست»)، «هست» for emphasis. Watch هکسره: «کتابِ من»، not «کتابه من».
- Plurals: «ـا» is OK in خودمونی: «بچه‌ها»، «کتابا». Keep «ها» after silent ه.
- Pronoun forms: «بهش»، «ازش»، «باهاش»، «براتون»، «واسه» (sparingly).
- Common shortenings: «یه»، «اون/این»، «چی»، «کی»، «چجوری»، «الان».
- Avoid: rude slang, city-specific slang, finglish, excessive «خیلی خیلی»،
  more than one «!» per message, forced jokes.

**Example:**
«سلام! فایل رو برات فرستادم. یه نگاه بنداز و اگه جاییش مشکل داشت بگو تا درستش کنم.»

<!-- fa-lint-ignore-end -->

## معمولی

Standard written Persian (فارسی معیار) as in newspapers, blogs and
general-audience articles: neutral, clear, no slang and no bureaucratic
inflation. This is the style of `neutral-documentation.md` and the
"formal-but-human" register in `writing-style.md`.

- Full written forms: «را»، «است»، «می‌شود»، «می‌خواهم».
- Plain words over اداری words (see neutral-documentation.md §2).
- Sentences of medium length, varied; one idea each.
- No particles like دیگه/مگه, no emoji.

**Example:**
«فایل را برایتان فرستادم. لطفاً آن را بررسی کنید و اگر جایی مشکل داشت، خبر بدهید تا اصلاحش کنم.»

## رسمی

For official letters, reports to organizations, contracts, announcements.
Respectful and precise, still free of AI tells and empty ceremony. Follow the
نامه اداری conventions in `writing-style.md` for letters.

<!-- fa-lint-ignore-start -->

- Full written forms, complete sentences, third-person or شما.
- Courtesy formulas only where letters require them: «با سلام و احترام؛»،
  «خواهشمند است…»، «پیشاپیش از همکاری شما سپاسگزارم.»
- Passive and «گردیدن» allowed in moderation (one or two per letter).
- Still banned: «می‌باشد» chains, «لازم به ذکر است»، «در راستای»، «از اهمیت
  ویژه‌ای برخوردار است»، triads.
- Dates, numbers and reference codes exact; Persian digits.

**Example:**
«با سلام و احترام؛
فایل درخواستی به پیوست ارسال می‌شود. خواهشمند است پس از بررسی، نظر خود را اعلام فرمایید تا اصلاحات لازم انجام شود.
با سپاس»

<!-- fa-lint-ignore-end -->

## Switching mid-conversation

When the user asks for a different style («رسمی‌ترش کن»، «خودمونی‌تر»)
rewrite the whole text in the new style, not just a few words. Convert every
«رو» ↔ «را»، verb form, and particle consistently, then rerun `fa_lint.py`.
