# املای فارسی: دستور خط فرهنگستان و غلط‌های رایج

`orthography.md` covers the mechanical layer (Unicode, ZWNJ, digits,
punctuation, bidi). This file adds the **املا** layer: the Persian Academy's
دستور خط فارسی (فرهنگستان زبان و ادب فارسی; new edition, 88 pp.) and the
spelling mistakes native readers notice. Where the Academy allows two forms,
pick one per document and keep it.

Practical spelling reference: «فرهنگ املایی خط فارسی» (صادقی و زندی‌مقدم),
recommended by CLDR alongside the Academy rules.

<!-- fa-lint-ignore-next-line -->
## 1. Joined or separate (پیوسته‌نویسی و جدانویسی)

<!-- fa-lint-ignore-start -->

| Item | Rule | Examples |
|---|---|---|
| می / همی | separate, with ZWNJ | می‌روم، نمی‌دانم |
| ب (prefix of verb) | joined | بروم، بنویس، بیندازد |
| به (preposition) | separate | به خانه، به من، به‌سوی (ZWNJ allowed) |
| به in adjectives/adverbs | joined | بهنجار، بخرد، بنام |
| بی | separate (ZWNJ) | بی‌کار، بی‌دقت. Lexicalized: بیهوده، بیزار |
| هم | separate (ZWNJ) in most compounds; lexicalized joined | هم‌کلاسی، هم‌زمان؛ همکار، همسر، همراه |
| ها (plural) | Academy: joined or ZWNJ both correct; ZWNJ required after ه، after Latin, and for clarity | کتاب‌ها/کتابها، خانه‌ها |
| تر / ترین | separate (ZWNJ); lexicalized joined | بزرگ‌تر؛ بهتر، کمتر، بیشتر |
| که / چه | separate | آن که، چنان که؛ lexicalized: آنچه، چنانچه، اینکه/این که both seen |
| را | always separate | کتاب را. Exception: مرا، ترا (تو را preferred) |
| enclitic است | after ا/و may join as ـست; otherwise separate | داناست، خسته است، خوب است |
| ای (indefinite/adjective) after ه | ZWNJ | خانه‌ای، حرفه‌ای |
| Arabic compounds | write as used | انشاءالله ← ان‌شاءالله، بنابراین، علی‌الخصوص |

<!-- fa-lint-ignore-end -->

## 2. Ezafe after silent ه: هٔ or ه‌ی

Academy: ezafe after silent ه is written with the small ی above (هٔ, U+0647 +
U+0654): «خانهٔ بزرگ». Also widely accepted: «خانه‌ی بزرگ». CLDR forbids the
precomposed ۀ (U+06C0). The bundled `--edit` emits هٔ; drop `fix_ezafe` to keep
ه‌ی. Choose one per document.

## 3. Hamza (همزه)

<!-- fa-lint-ignore-start -->

| Position | Rule | Examples |
|---|---|---|
| start | written as ا | اثر، امر |
| middle, sukun after fatha | on alef (أ) | تأثیر، مأمور، تألیف، رأس |
| middle, other cases | on ئ seat | مسئله، مسئول، رئیس، هیئت، لئیم |
| end after vowel | drop in Persian use | املا، انشا، اجزا (not املاء) |
| end after consonant | keep ء | جزء، سوء |
| with ezafe | اجزای بدن، سوءِ تفاهم |

<!-- fa-lint-ignore-end -->

## 4. Tanvin (تنوین)

Only on Arabic loanwords: لطفاً، واقعاً، اصلاً، حتماً. Never on Persian or
non-Arabic words:

<!-- fa-lint-ignore-start -->

| ❌ | ✅ |
|---|---|
| گاهاً | گاهی |
| ناچاراً | به‌ناچار |
| زباناً | زبانی / به زبان |
| دوماً، سوماً | دوم، سوم / ثانیاً، ثالثاً |
| تلفناً | تلفنی |
| جاناً | با جان |

<!-- fa-lint-ignore-end -->

## 5. Arabic letters in Persian words

<!-- fa-lint-ignore-start -->

- ة ← ه or ت: «علاقه»، «رحمت»، «دولت». Keep ة only in fixed Arabic phrases.
- ى (alef maqsura) at the end ← ا: «موسیقی»؛ «عیسی، موسی، مصطفی» keep the
  ی-shaped alef by convention (Academy allows).
- Never ي/ك (see orthography.md).

<!-- fa-lint-ignore-end -->

## 6. Common املا mistakes (homophones)

Persian has four letters for z (ز ذ ض ظ), three for s (س ث ص), two for t (ت ط),
two for h (ه ح), two for gh (غ ق). AI output usually gets these right but
mixes them in less common words. High-frequency traps:

<!-- fa-lint-ignore-start -->

| ❌ | ✅ | Note |
|---|---|---|
| گذاردن/گزاشتن mixed | گذاشتن (put), گزاردن (perform: نمازگزار، سپاس‌گزار، خدمتگزار) | the most famous trap |
| سپاسگذار | سپاس‌گزار | گزاردن = ادا کردن |
| خدمت‌گذار | خدمتگزار | same |
| قانون‌گزار | قانون‌گذار | گذاشتن = وضع کردن |
| بلاخره | بالاخره | |
| اطلاع رسانی | اطلاع‌رسانی | ZWNJ |
| ذغال | زغال | |
| مزخرف ✓ / مضخرف | مزخرف | |
| حاظر | حاضر | |
| تعتیل | تعطیل | |
| قضاوت ✓ / غضاوت | قضاوت | |
| مسئولیت ✓ / مسوولیت | مسئولیت | |
| ارائه ✓ / ارایه | both seen; Academy prefers ارائه | |
| هیات | هیئت | |
| بالطبع ✓ / بلطبع | بالطبع | |
| امپراطور | امپراتور | Persian/Greek loan, ت not ط |
| اطاق | اتاق | Turkish loan |
| طوفان ✓ / توفان | Academy prefers توفان; both accepted | |

<!-- fa-lint-ignore-end -->

When unsure of a rare word, prefer a common synonym over guessing a spelling.

## 7. Loanwords and Academy equivalents (واژه‌های مصوب)

Use an Academy equivalent when readers actually use it; otherwise the loanword.

<!-- fa-lint-ignore-start -->

| Settled: use the Academy word | Not settled: the loanword is normal |
|---|---|
| رایانه، پیامک، یارانه، بالگرد، رایانه‌ای، برنامه، رمز عبور، پایانه، تارنما (formal only) | ایمیل (رایانامه rare)، اینترنت، سایت/وب‌سایت (وبگاه formal)، کامپیوتر (common in speech/tech), اپلیکیشن/اپ (برنامه also fine) |

<!-- fa-lint-ignore-end -->

Government, education, and legal documents: lean Academy. Consumer, tech
community, marketing: lean common usage. Never mix two names for one thing in a
single document.

## 8. When rules conflict

1. The user's or client's style sheet.
2. An existing document being edited (keep its choices).
3. The Academy دستور خط.
4. This skill's defaults (ZWNJ ها, ه‌ی or هٔ consistently, آن‌ها). <!-- fa-lint-ignore -->
