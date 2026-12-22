# Persian academic writing (نگارش علمی فارسی)

For theses (پایان‌نامه), journal papers (مقاله علمی-پژوهشی), student reports,
technical analyses, research reviews (مرور پژوهش), and case studies
(مطالعه موردی). Academic Persian is a *fourth register* — more formal than
business writing, but the same enemies apply: bureaucratic fossils and AI
patterns make a paper feel machine-written, and reviewers notice.

## 1. Two genre families — decide first

**Journal/thesis format (ساختارمند):** section names are conventional and
expected — چکیده، مقدمه، پیشینه پژوهش، روش، یافته‌ها، بحث و نتیجه‌گیری، منابع. <!-- fa-lint-ignore -->
Do NOT invent creative headings here; the convention IS the genre.

**Essay/report format (تحلیل، گزارش، مطالعه موردی):** descriptive headings <!-- fa-lint-ignore -->
that preview content beat generic labels:
- Instead of «مقدمه» → «داکر و تغییر معنای استقرار نرم‌افزار»
- Instead of «نتیجه‌گیری» → «آنچه از مهاجرت پایگاه‌داده بدون توقف آموختیم»

## 2. The academic register

What it IS:
- Precise, measured, impersonal-leaning. Third person or «نگارنده/پژوهشگر»؛
  first-person plural («بررسی کردیم») is accepted in modern Persian papers.
- **Passive is legitimate here** («داده‌ها گردآوری شد»، «نشان داده شد») —
  the one register where the passive-voice warning in writing-style.md relaxes.
  Still prefer active when the agent matters.
- Hedged claims: «به نظر می‌رسد»، «شواهد نشان می‌دهد»، «احتمالاً» — one hedge
  per claim, not three (شاید بتوان گفت که احتمالاً... is AI stacking).
- Standard scholarly formulas are FINE and expected: «هدف این پژوهش... است»،
  «در این بخش... بررسی می‌شود». Formulaic ≠ AI in this genre.

What it is NOT (these stay banned even in the most formal paper):
- می‌باشد، می‌گردد for است/می‌شود — the Academy's style guidance and every
  serious آیین نگارش condemn them. «این روش کارآمد می‌باشد» marks the text
  as bureaucratic, not scholarly.
- لازم به ذکر است، شایان ذکر است — say the thing.
- Significance inflation: «نقش بسزایی»، «از اهمیت ویژه‌ای برخوردار» — state
  the finding and its measured effect instead.
- تعارف and reader-flattery. Academic Persian has zero تعارف.

## 3. AI tells specific to academic text

**A1. Mechanical enumeration.** اولاً... ثانیاً... در نهایت / نخست... دوم... <!-- fa-lint-ignore -->
سرانجام as paragraph skeletons. Real papers connect by content: the result of
one paragraph raises the question the next answers.

**A2. Bullet-point substitution for prose.** Academic argument lives in
paragraphs. When information is genuinely a list, embed it:

> ❌ مزایای این روش عبارتند از:
> • کاهش زمان اجرا
> • کاهش هزینه
> • دقت بیشتر
>
> ✅ این روش سه مزیت عملی داشت: زمان اجرای هر آزمون از ۸ دقیقه به ۲ دقیقه
> رسید، هزینه‌ی هر نمونه حدود ۳۰٪ کاهش یافت و خطای اندازه‌گیری از ۵٪ به ۲٪
> رسید.

**A3. Source-listing instead of synthesis.** «اسمیت (۲۰۱۸) روشی ارائه کرد...
جانسون (۲۰۱۹) مدلی توسعه داد... براون (۲۰۲۰) بررسی کرد...» is an annotated
bibliography, not a پیشینه. Synthesize: group by idea, show the line of
development, name the disagreement, end at the gap your work fills.

**A4. Generic claims where numbers belong.** «دقت قابل توجهی حاصل شد» → «دقت
از ۸۴٪ به ۹۱٪ رسید (جدول ۲)». If you don't have the number, don't imply it.

**A5. The empty «چالش‌ها و چشم‌انداز آینده» section.** Limitations must be
specific to THIS study (sample size, single-domain data, unmeasured variables),
not boilerplate about «چالش‌های پیش رو».

**A6. Elegant variation on terminology.** In academic prose, terminology
consistency is a virtue: pick ONE term per concept (یادگیری ماشین, not
alternating with فراگیری ماشینی and ماشین لرنینگ) and repeat it. Synonym
cycling reads as AI *and* confuses reviewers.

**A7. Instruction residue.** Phrases that show the text was produced in answer
to a request: «طبق درخواست»، «بر اساس توضیحات شما»، «در ادامه‌ی خواسته‌ی <!-- fa-lint-ignore -->
شما»، «مطابق دستور ارائه‌شده». They are leftovers of a conversation, not part
of a thesis, and they go. «همان‌طور که گفته شد» is fine only when it points to
an earlier section of the same text. Whether AI assistance must be declared is
a separate matter, handled through the institution's disclosure route (§9.5),
not by stray phrases.

**A8. Decorative academic vocabulary.** Words that machine-written Persian
papers lean on until they mean nothing: جامع، کلیدی، نظام‌مند (as praise, not
as a method name), محور and حول محور، پیوند (for every relation),
«تصویر روشنی از ... ترسیم می‌کند»، «از دل ... به دست می‌آید»، «گام‌به‌گام».
Replace each with the specific relation or result. Many advisors keep a banned
list of exactly these; see §7.5.

**A9. Slashes and hyphens between words.** «کیفی/کمی»، «معلم‌-دانش‌آموز» are
note-taking shorthand. Write the relation out: «کیفی و کمی»، «کیفی یا کمی»،
«رابطه‌ی معلم و دانش‌آموز». Hyphens stay in section numbering and fixed
compound labels.

## 4. Terminology and Latin material

Write a technical term the way people in the field say it, in Persian script:
the word a supervisor uses in the lab and a classmate uses in the group chat.
Over-localizing is the more common error: a coinage the reader has to translate
back to English in their head is a failed term, however correct it is in a
dictionary. (From the h3sam fork, MIT.)

<!-- fa-lint-ignore-start -->

| Say | Over-localized |
|---|---|
| ولتاژ، جریان، مقاومت، خازن، سلف | (already Persian or long-settled loans) |
| ترانزیستور، آپ‌امپ، دیود، اسیلوسکوپ، فانکشن ژنراتور | تقویت‌کننده‌ی عملیاتی for every op-amp mention |
| فیدبک، گین، بایاس، نویز، فیلتر | پس‌خورد، بهره‌ی ولتاژ every time، پیش‌ولت |
| پاسخ پله، پاسخ فرکانسی، فرکانس قطع، پهنای باند | پاسخ گام‌گونه |
| کنترلر PID، لید، لگ، سیستم حلقه‌بسته | جبران‌ساز پیش‌فاز when the course says لید |

<!-- fa-lint-ignore-end -->

- **The course or field decides ties.** When the lab manual, the lecture
  slides or the journal use a Persian term (بهره، تقویت‌کننده، جبران‌ساز), use
  theirs: the grader or reviewer reads with it. When they use the loan, use
  the loan.
- **First use:** Persian term + Latin in parentheses or footnote for a term
  the reader may not know — «یادگیریِ انتقالی (Transfer Learning)»; after
  that, the Persian term alone. A term every reader in the field knows
  (ولتاژ، گین) needs no parentheses.
- **One form per concept** for the whole document: pick گین or بهره and keep it.
- Use فرهنگستان equivalents where they're actually current (رایانه، داده،
  الگوریتم is fine as-is); don't force coinages nobody uses (تارنما) — the
  established loan is more scholarly than a strange purism.
- Latin abbreviations stay Latin and LTR: CNN، API، p-value. Wrap in LTR
  runs/`<bdi>` per the format references.
- Footnotes (پانویس) are the classic Persian-academic home for Latin
  equivalents and side notes. In docx they inherit RTL problems — each
  footnote paragraph needs the same bidi treatment (docx-pdf.md).

## 5. Citations and references

- In-text: (نویسنده، سال) for Persian sources — (کریمی، ۱۴۰۲)؛ Latin sources
  stay Latin — (Esteva et al., 2017). Page for direct quotes:
  (کریمی، ۱۴۰۲، ص. ۴۵). Direct quotes in «گیومه».
- Reference list (منابع): Persian sources first (alphabetical by surname),
  then Latin sources. Persian dates in هجری شمسی as published; don't convert.
- Never fabricate sources. If the user hasn't supplied references, write
  the citation slots as placeholders — «(منبع؟)» — and tell them; an invented
  DOI is fatal in this genre. Vague authority («کارشناسان معتقدند») is
  doubly banned in academic text.

## 5.5 Rewriting from a source: fidelity and the strength of every claim

The commonest academic task given to an AI is paraphrasing a paper into a
thesis chapter. It is also where the quietest damage happens: the Persian
reads well, and the source no longer says what the chapter claims it says.

**The governing rule.** A paraphrase changes only the wording and the sentence
structure. Nothing is added, nothing is dropped, and the strength, scope and
certainty of every claim stay exactly as the source has them.

**1. Add nothing.** No inference, interpretation, conclusion, explanation or
new connection, neither the model's nor the researcher's, enters text that is
attributed to the source. This includes the "helpful" bridge sentence written
to make two paragraphs flow or to complete an argument: if the source does not
make that link, the paraphrase does not either. A paragraph that reads a little
less smoothly is the correct price.

**2. Separate the researcher's own reasoning.** When revising an existing
chapter against its source, sentences that are the researcher's inference or
analysis are not silently kept inside the source-based text:

1. separate them from the material attributed to the paper
2. mark them with «این بخش در مقاله وجود ندارد»
3. do not carry them automatically into the rewritten, source-based version
4. if the claim needs support, mark it «نیازمند منبع مستقل است» and leave it
   for the researcher to source.

The researcher's own interpretation is legitimate. It belongs in the بحث
chapter, in the researcher's voice, not presented as what the paper found.

**3. Preserve every qualifier.** Each hedge, quantity, frequency and degree in
the source keeps its meaning in Persian. Neither drop one nor add one:

<!-- fa-lint-ignore-start -->

| Source | Persian | Note |
|---|---|---|
| approximately, about | حدود، تقریباً | |
| nearly, almost | نزدیک به، تقریباً | |
| mainly, primarily, largely | عمدتاً، در درجه‌ی نخست | |
| partly, to some extent | تا حدی | |
| in most cases | در بیشتر موارد | |
| generally | به‌طور کلی | only if the source itself generalizes |
| may, might | ممکن است | |
| can, could | می‌تواند | capability, not likelihood |
| likely, probably | احتمالاً، به احتمال زیاد | |
| suggest, indicate | حاکی از آن است، نشان می‌دهد که احتمالاً | weaker than show; never «ثابت می‌کند» |
| show, demonstrate | نشان می‌دهد | |
| up to | تا | a ceiling, not a typical value |
| at least / at most | حداقل / حداکثر | |
| on average | به‌طور متوسط | |
| significantly | به‌طور معنادار | only for statistical significance |
| no significant difference | تفاوت معناداری مشاهده نشد | NOT «یکسان بودند» |
| associated with, correlated with | با ... ارتباط داشت | NOT «باعث ... شد» |
| in this sample, among participants | در این نمونه، در میان شرکت‌کنندگان | keep the scope |

<!-- fa-lint-ignore-end -->

The four drifts to watch for, each of which changes a finding:

<!-- fa-lint-ignore-start -->

- **Rounding.** 58.8% stays ۵۸٫۸ درصد. Do not turn it into «حدود ۵۹ درصد».
- **Hardening.** «approximately 59%» stays «حدود ۵۹ درصد», not «۵۹ درصد».
  «suggests» does not become «نشان می‌دهد» or «ثابت می‌کند».

<!-- fa-lint-ignore-end -->

- **Softening.** A claim the source states firmly is not weakened with
  «احتمالاً» or «ممکن است» to sound cautious.
- **Scope creep.** A result in one sample, region or period does not become
  «در ایران» or «به‌طور کلی». Correlation does not become causation, and
  «تفاوت معناداری مشاهده نشد» does not become «تفاوتی وجود ندارد».

This is where §2's "one hedge per claim" yields. That rule is about stacking
hedges in your own prose. In a paraphrase, the hedges mirror the source,
including a double hedge if the source has one.

**Fidelity check.** Before handing over a source-based paraphrase, answer
these. Every answer must be «خیر»:

- آیا چیزی خارج از منبع وارد متن شده است؟
- آیا استنباط پژوهشگر یا مدل وارد متنِ منبع‌محور شده است؟
- آیا قیدی از قیدهای شدت، مقدار، دامنه یا عدم قطعیت منبع حذف یا تضعیف شده است؟
- آیا قیدی بدون معادل در منبع اضافه شده است؟

When the user asks for an audit, show it as a table: source sentence, Persian
paraphrase, qualifiers kept, and a flag column.

## 6. Numbers, statistics, formulas

- Persian digits in prose: «۱۲۸ شرکت‌کننده»، «۹۱٪». Spell out small counts
  at sentence start.
- Statistical notation stays Latin and LTR: p < 0.05, F(2,45) = 3.71, R².
  Keep the whole expression in one LTR run so bidi doesn't scramble it.
- Formulas: write in LaTeX (`$...$` inline, `$$...$$` display; `persian_cleanup.py --edit`
  protects LaTeX math automatically so ASCII digits and symbols stay intact).
  In Word/`.docx`, NEVER leave raw `$...$` text or plain Unicode math — convert
  LaTeX to native editable Word OMML equations (`<m:oMath>` / `<m:oMathPara>`)
  via `scripts/latex_to_omml.py` (`add_inline_math`, `add_display_math`, or
  `--docx`), set `<w:bidi w:val="0"/>` on display-math paragraphs, and place
  Persian equation numbers («(۱)»، «(۲-۱)»، cited in prose as «رابطه‌ی ۱») in a
  3-column borderless `cantSplit` RTL table — see docx-pdf.md §7.
- Tables: «جدول ۱: عنوان» ABOVE the table, «شکل ۱: عنوان» BELOW the figure.
  Caption paragraphs get keepNext (caption never strands on the wrong page) —
  see docx-pdf.md.

## 7. Structure conventions (journal/thesis format)

- **چکیده:** ۱۵۰–۳۰۰ words, one paragraph: مسئله ← روش ← یافته‌ی اصلی ←
  نتیجه. No citations, no abbreviations, findings in past tense.
- **واژگان کلیدی:** ۳–۶ terms, separated by «؛».
- **مقدمه:** funnel — the problem, what's known, the gap, «هدف این پژوهش».
- **روش:** replicable detail; passive natural here.
- **یافته‌ها:** report, don't interpret; every claim tied to a table/figure/test.
- **بحث:** interpret against the literature; limitations (specific);
  one-paragraph practical implication beats a «چشم‌انداز روشن» closer.

**List or prose, in a thesis.** Argument lives in paragraphs (A2), but some
thesis parts are conventionally lists, one item per line:

- فرضیه‌ها، پرسش‌ها و اهداف پژوهش: numbered, one sentence each;
- پیشنهادها برای پژوهش‌های آتی: numbered;
- تعاریف نظری و عملیاتی in chapter one: the term, then one or two lines of
  definition, each term on its own.

Everything else is prose. Each paragraph carries one idea, and its length
follows the idea. Paragraphs of identical length are a sign of templated
writing; vary them because the content varies, not by a word-count formula.

**Diacritics.** No اعراب in running text. Add a vowel mark only where a word
is genuinely ambiguous without it (کُرد / کَرد) or in a direct quotation that
has one. ZWNJ is not optional: می‌شود، پژوهش‌ها.

<!-- fa-lint-ignore-next-line -->
## 7.4 Coursework: تمرین، گزارش آزمایش، پیش‌گزارش، پروژه‌ی درسی

University coursework is academic writing with a house style on top. (Adapted
from the h3sam fork, MIT.)

- **Voice.** A lab report says what the group did, in the past tense, with
  «ما» or the passive: «مدار را بستیم»، «ولتاژ کلکتور ۵٫۲ ولت اندازه‌گیری شد».
  A pre-lab (پیش‌گزارش) is calculation and prediction: present tense, results
  stated as expected values. Homework follows the brief's numbering exactly
  («سؤال ۲، بخش ب»): the answer first, then the working. No چکیده or
  واژگان کلیدی unless the brief asks for them.
- **Lab report skeleton** when the brief or manual gives none: هدف آزمایش ←
  مبانی نظری ← شرح آزمایش (one section per step of the manual) ← نتایج و
  تحلیل ← پاسخ پرسش‌ها ← نتیجه‌گیری. A section the manual names («مرحله‌ی
  ۳») keeps the manual's name.
- **Numbering per top-level section:** headings «۱-»، «۷-۱-»; the third
  figure in section ۲ is «شکل ۲-۳» (caption below the figure), tables «جدول
  ۳-۱» (caption above), display equations «(۲-۱)» on the left of a centred
  equation (`latex_to_omml.py` numbered equations). Refer to them by number in
  the text («طبق رابطه‌ی (۲-۱)») and check the references after the last edit.
- **Cover page:** university, faculty, course, the kind of work («گزارش
  آزمایش ۳»), title, instructor (and TA if required), each student with ID,
  and the Shamsi month and year (`locale.md`).
- **Deliver the PDF** when the course accepts it: a .docx names its fonts but
  doesn't carry them. Persian page numbers: `docx_rtl.py add_page_number`.

## 7.5 House style (شیوه‌نامه) and advisor preferences

Departments and advisors often add their own rules: banned word lists, no
Latin in the body, preferred synonyms (ارتباط for پیوند، بخش for محور),
paragraph length targets. Follow them; the شیوه‌نامه outranks this file on
matters of taste. Three cases need care, because a house rule applied blindly
would change what the text says:

- **A banned hedge.** If «احتمالاً» or «ممکن است» is on the banned list but the
  source hedges, keep the hedge with a permitted word of the same strength:
  «به احتمال زیاد»، «امکان دارد»، «به نظر می‌رسد». A ban on a word never
  overrides §5.5.
- **"No negative sentences."** Avoid needless negation (double negatives,
  «نه‌تنها ... بلکه ...»), but a negative finding stays negative.
  «تفاوت معناداری مشاهده نشد» rewritten as «دو گروه مشابه بودند» claims an
  equivalence the test never established.
- **No Latin in the body.** Move the English equivalents to پانویس or a
  واژه‌نامه at the end of the thesis rather than dropping them. Statistical
  notation (p، F، R²) stays as it is.

Guillemets «» are the standard Persian quotation mark. Replace them only if the
شیوه‌نامه explicitly requires another mark.

## 8. First-person calibration (by document type)

| Type | Voice |
|---|---|
| تحلیل فنی / گزارش آزمایش | Objective; «ما» sparingly for design decisions |
| مرور پژوهش | Moderate; evaluative stances hedged («به نظر می‌رسد شواهد...») |
| مطالعه موردی / گزارش تجربه | First person welcome for decisions and lessons: «اگر دوباره طراحی می‌کردیم...» |
| پایان‌نامه | Follow the university's شیوه‌نامه; default «نگارنده» or «ما» |

## 9. Worked example

**❌ AI-style:**
> در دنیای امروز، یادگیری ماشین نقش بسزایی در تشخیص پزشکی ایفا می‌نماید.
> مطالعات متعددی در این زمینه انجام شده است. اولاً، اسمیت و همکاران (۲۰۱۸)
> روشی مبتنی بر CNN ارائه کردند. ثانیاً، جانسون (۲۰۱۹) مدلی عمیق توسعه داد.
> نتایج این مطالعات نشان‌دهنده‌ی دقت بالا، سرعت مناسب و پتانسیل قابل توجه
> می‌باشد.

**✅ Scholarly Persian:**
> کاربرد یادگیری ماشین در تشخیص پزشکی از سامانه‌های قاعده‌محور آغاز شد و با
> ظهور شبکه‌های عمیق پس از ۲۰۱۲ مسیر تازه‌ای یافت. نقطه‌ی عطف، کار Esteva و
> همکاران (2017) بود که با آموزش شبکه‌ای پیچشی بر ۱۲۹٬۴۵۰ تصویر بالینی، به <!-- fa-lint-ignore -->
> دقتی هم‌سنگ ۲۱ متخصص پوست رسید. پژوهش‌های بعدی همین الگو را به حوزه‌های
> دیگر بردند؛ اما هرچه دامنه گسترده‌تر شد، مسئله‌ی تعمیم‌پذیری پررنگ‌تر شد:
> Liu و همکاران (2020) نشان دادند عملکرد مدل روی داده‌ی بیمارستان‌هایی جز <!-- fa-lint-ignore -->
> منبعِ آموزش، ۱۵ تا ۲۰ درصد افت می‌کند. همین شکاف، انگیزه‌ی اصلی پژوهش
> حاضر است.

Note what changed: synthesis with a through-line, real numbers, Latin names
left Latin, one hedge, no اولاً/ثانیاً, no می‌باشد, ends at the gap.

## 9.5 AI assistance, disclosure, and detector accusations

Academic work is where authorship claims carry the most weight, so two things
need saying plainly.

**Disclosure follows the institution's rule, not convenience.** Universities and
journals differ: some permit AI assistance for language editing, some require a
declaration, some prohibit it for substantive drafting. Find the actual policy
(شیوه‌نامه‌ی دانشگاه، راهنمای نویسندگان مجله) and follow it. Writing help that
is disclosed where disclosure is required stays honest; the same help concealed
does not. This skill improves the writing — it does not launder authorship, and
the techniques for disguising it (invisible characters, homoglyphs, injected
errors) are not here and should not be sought elsewhere.

**If a detector falsely flags a student's or researcher's work**, that is a
documented and common failure, not proof of anything. Persian-speaking authors
writing in English are hit hardest: one study of seven detectors measured a
**61.3% average false-positive rate for non-native English writers**, a 2023
evaluation of 14 tools found none reached 80% accuracy, and several major
universities withdrew from these tools over reliability concerns. A score is a
style guess, never evidence of authorship. Anyone facing such an accusation
should present drafts, notes, version history and sources — the ordinary
evidence of having done the work — rather than trying to satisfy the tool.

## 10. Checklist before delivering academic text

1. Register: no می‌باشد/لازم به ذکر است; hedges single; تعارف zero.
2. No اولاً/ثانیاً skeletons; no bullet lists where prose belongs.
3. پیشینه synthesizes; every number claim has a number; no invented sources.
3b. Source-based text: nothing added, nothing dropped, every qualifier and
   number exactly as in the source; the researcher's own inferences marked
   and kept out (§5.5). No instruction residue (A7).
4. Terminology: the field's term, one form per concept, Latin on first use only where the reader may not know it (§4).
5. Statistics/formulas in LTR runs; in `.docx`, LaTeX converted to native OMML (`<m:oMath>`) via `scripts/latex_to_omml.py`; Persian digits in prose and equation labels.
6. Structure matches genre (conventional sections for papers/theses).
7. Run `scripts/persian_cleanup.py --edit` then `scripts/fa_lint.py --check`
   on the text; fix everything contextual (dashes, میشود forms).
8. If producing docx/PDF: all rules in docx-pdf.md apply (RTL, keepNext
   captions, footnote bidi, fonts installed before conversion).
