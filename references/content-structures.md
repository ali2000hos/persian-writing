# Persian content craft: point of view, structure, and honesty

Register (writing-style.md) decides *how formal* the text is. This file decides
*who is speaking*, *in what order the ideas arrive*, and *what you are allowed
to claim*. These are the disciplines that separate content a professional
editorial team would publish from content that merely reads smoothly.

Applies to educational articles, documentation, product and service pages,
internal reference docs, and the long-form half of social content — in any
field. The examples below use ordinary business situations on purpose: the
same rules govern a clinic's patient guide, a law firm's explainer, a
workshop's how-to, and a software company's release note.
Channel-specific mechanics live in social-channels.md.

## 1. Point of view — the most-broken rule in Persian content

Most Persian brand content slips between «ما»، «شما» and impersonal narration
inside a single paragraph. The result feels like a sales letter interrupting a
tutorial. One rule fixes it:

> **Explain the subject impersonally, teach the reader directly, and use "we"
> only for what the organization actually did or is responsible for.**

| Content type | Voice | Example |
|---|---|---|
| Fact, definition, cause, how a system behaves, advantage, limitation | Impersonal, subject-centred | «سفارش پس از تأیید پرداخت ثبت می‌شود.» |
| A step the reader performs | Second person; the verb alone carries it | «در صفحه‌ی سفارش‌ها، گزینه‌ی ویرایش را انتخاب کنید.» |
| The organization's own action, decision, policy, commitment, investigation | First person plural «ما» | «ما این محدودیت را در نسخه‌ی بعدی برطرف می‌کنیم.» |
| How people in general behave | «کاربر» / third person | «کاربر معمولاً پیش از خرید، نظرات را می‌خواند.» |

Supporting rules:

- **Don't repeat «شما».** Persian verb endings already encode the person.
  «شما می‌توانید فایل را حذف کنید» → «می‌توانید فایل را حذف کنید». Repetition
  reads as translated-from-English.
- **Don't switch POV inside a short section** without a reason. If a paragraph
  starts impersonal, finishing it with «ما» makes the reader re-parse it.
- **«شما باید» only for a real obligation with a real consequence.** Otherwise
  it sounds bossy for no reason. «باید» earns its place when skipping the step
  breaks something: «پیش از حذف، باید نسخه‌ی پشتیبان بگیرید؛ این عمل <!-- fa-lint-ignore -->
  برگشت‌پذیر نیست.»
- A neutral explanation is not "cold". It is exactly what makes the reader
  trust the later paragraph where you do speak as the organization.

## 2. Education, product, and promotion

The fastest way to destroy the credibility of educational content is to bend it
toward a product halfway through. Keep the three separated:

- **The teaching must be worth reading even for someone who never buys.**
  If the article only works as a funnel, it is an ad wearing a tutorial's
  clothes, and readers notice.
- **Don't withhold the main answer.** Putting the actual answer behind a
  signup, or delaying it to the last paragraph, is the fastest way to lose both
  the reader and the ranking.
- **Present the problem before the solution**, and the solution before the
  product name.
- **Introduce a product only where it genuinely solves the problem** being
  discussed. Otherwise the mention is noise.
- **Tie every feature to a use case and a checkable result.** «امکان ثبت
  خودکار دارد» says nothing; «سفارش‌ها هر شب یک‌بار ثبت می‌شوند، پس در بدترین
  حالت یک روز تأخیر دارید» says something the reader can act on.
- **Never delete limitations, prerequisites, or conditions of use.** They are
  the part of the text that proves the rest is honest.
- **Don't present general industry knowledge as a proprietary advantage**, and
  don't attack competitors — describe your own trade-offs instead.
- **Don't repeat the brand or product name without reason.** Once the reader
  knows whose text this is, repetition only reads as insecurity.

## 3. Source fidelity and the four kinds of statement

Content built on sources (documentation, reports, a client brief, research)
must keep the distinction between what is known and what is guessed:

| | Definition | How to write it |
|---|---|---|
| **واقعیت** | verifiable, in the source | state plainly |
| **نظر** | someone's judgement | attribute it: «به گفته‌ی [نام یا نقش]...» |
| **پیش‌بینی** | about the future | mark it: «انتظار می‌رود»، «احتمالاً» — never as settled fact |
| **ادعا** | asserted, unverified | attribute and, where it matters, note it is unverified |

Working rules:

- **Never invent** a statistic, date, version number, price, company name,
  quote, command, output, or comparison to fill a structural slot. An empty
  section is honest; a fabricated one is a liability.
- **If data is incomplete**, either write the sentence cautiously or drop it.
- **If missing information blocks a correct answer**, ask one specific question
  before writing rather than guessing.
- **Don't hide contradictions between sources.** Either present the
  contradiction explicitly, or leave the disputed point out entirely — but
  never resolve it silently by picking the more convenient version.
- **Volatile facts** (versions, prices, compatibility, limits, commands) should
  not be stated as permanent without verification. Date them or hedge them.
- **Preserve names, numbers, dates and amounts exactly** as the source has
  them. Precision here is what earns the reader's trust everywhere else.

## 4. General structure for educational content

Use this order and delete any section that has nothing real to say:

1. **عنوان** — names the subject, problem, or result. No clickbait, no
   curiosity gaps.
2. **طرح مسئله** — one or two sentences: what this is about and why it matters.
   Cut the historical preamble and the «در دنیای امروز» opener entirely.
3. **زمینه لازم** — only the concept or prerequisite the reader needs in order
   to follow the solution. Not everything you know about the topic.
4. **بدنه** — the substance, in whichever pattern fits (§5).
5. **نتیجه‌ی مورد انتظار** — what changes if the reader does this, or what
   decision they can now make.
6. **محدودیت، استثنا، هشدار** — version, platform, condition, risk,
   irreversible effect. Placed *next to the relevant step*, not collected in a
   graveyard at the end.
7. **جمع‌بندی** — compresses the answer or the decision criterion. Introduces
   nothing new and does not restate the article.

For a comprehensive article, the internal progression that works is:
**تعریف → نحوه‌ی کار → کاربردها → اجزا یا ویژگی‌ها → مزایا و محدودیت‌ها →
مقایسه → مخاطب مناسب → آموزش عملی → جمع‌بندی → پرسش‌های متداول.**
General before specific; understanding before action.

Three questions carry almost any explanatory piece: **«چیست؟»،
«چگونه کار می‌کند؟»، «چه زمانی به کار می‌آید؟»** Answer a complex idea in one
plain sentence first, then add the technical detail.

## 5. Six body patterns

Pick the one that matches the content; don't force everything into steps.

**مرحله‌ای (procedure).** Prerequisites stated first. Steps numbered. One
action per step. Exact path and option names. The expected result of each step.
Warnings sit beside the step they concern, never at the end.

**نکته‌ای (tips).** Each tip gets a short heading and its own paragraph. Order
by importance, execution order, or logic — not randomly. Keep recommendations
visibly separate from requirements.

**مقایسه‌ای (comparison).** Define the options and the criteria first. Apply
*the same* criteria to every option — usually some of: use case, resources,
scalability, management effort, cost, stability, security, required expertise.
**Conclude conditionally**: which option suits which situation. Declaring an
absolute winner is almost always a sign the comparison was rigged. If two
options are complementary rather than rival, say so and explain when to use
both.

**تعریف مفهوم (concept).** تعریف ساده → نحوه‌ی کار → کاربرد → مزیت و محدودیت
→ مثال → زمان مناسب استفاده.

**مسئله و راه‌حل (troubleshooting).** نشانه → علت‌های محتمل → بررسی از
ساده‌ترین و کم‌ریسک‌ترین اقدام → راهکار → نتیجه‌ی مورد انتظار → نقطه‌ای که
باید سراغ پشتیبانی یا متخصص رفت. Ordering diagnostics from cheapest and safest
outward is what makes troubleshooting content actually usable.

**معرفی محصول یا قابلیت.** نیاز → راهکار → کاربرد → مخاطب مناسب → قابلیت
مرتبط → محدودیت و پیش‌نیاز → تفاوت با نزدیک‌ترین گزینه → مسیر بررسی بیشتر.
Never open with adjectives; open with the need.

## 6. Specialist terminology and proper names

Applies to any field with its own vocabulary — medicine, law, finance,
engineering, design, cooking — not just technology.

- **Keep the term the field actually uses.** If practitioners and readers say
  it in English (or in an established loanword), keep that form. Inventing an
  unfamiliar Persian equivalent hurts comprehension more than the loanword
  does; forcing a purist coinage nobody uses is a translation error, not
  linguistic care.
- **Explain on first use only**, with a plain Persian explanation in
  parentheses, then use one fixed form for the rest of the text. Consistency
  beats variety here — synonym-cycling a specialist term confuses readers and
  is an AI tell (writing-style.md T18).
- **Never translate official names**: product names, menu items, buttons,
  options, form fields, legal titles, drug names, standards. Whatever the
  reader will see in front of them is what the text must say, unchanged.
- Keep the boundary between the official name and your Persian explanation
  visible, so the reader knows which words to look for.
- Write names, figures, units, dates and any codes consistently throughout —
  mixed conventions make one text look like it had several authors.
- Where a field uses commands, formulas, references or identifiers, present
  them in a fixed format and keep them LTR when they're in Latin script
  (html-css.md, docx-pdf.md).

## 7. Clarity mechanics

- Short-to-medium sentences, active verbs. Avoid stacking several independent
  claims into one sentence.
- One idea per paragraph; typically 2–5 sentences.
- Keep chronological and logical order intact.
- Cut redundant phrases, heavy nominalisation (اسم‌سازی: «انجام بررسی را به عمل
  آورد» → «بررسی کرد»), ambiguous pronouns, and translationese.
- Replace a vague phrase with the precise word.
- Keep the text scannable on a phone — but scannable is not the same as
  fragmented; don't chop prose into disconnected lines.

## 8. Formatting discipline

- **Bold** is for a heading, a key concept, a warning, or a critical result.
  Bold as decoration destroys its own signal.
- **Numbered lists = sequence. Bulleted lists = independent items.** Using a
  numbered list for unordered things implies an order that doesn't exist.
- Keep list items grammatically parallel, and merge lists that overlap.
- Start each bullet with the concept name, then a colon and a short practical
  explanation — but avoid turning an entire article into bold-header bullets
  (writing-style.md T16). Prose carries argument; lists carry inventories.
- Avoid long, nested, or repetitive bullets.
- **Tables** for three or more options across fixed criteria. For two options,
  a paragraph or short list is usually clearer.
- Present advantages and limitations under separate, explicit labels.
- Anything meant to be copied or typed exactly — a code snippet, a reference
  number, a formula, an address — goes in code formatting and stays LTR when
  it's Latin script (html-css.md, docx-pdf.md).
- Keep heading hierarchy regular and headings self-explanatory: a reader
  skimming only the headings should still learn the outline of the argument.

## 9. Notes, warnings, and limits

- **نکته** = supplementary information. **هشدار** = risk. **محدودیت** =
  a condition or boundary on the result. Don't blur them.
- State the consequence precisely: not «مراقب باشید» but «اگر این گزینه را
  فعال کنید، آدرس‌های قبلی از کار می‌افتند».
- Put the warning **next to the action it concerns**. A warning discovered
  after the damage is decoration.
- Examples earn their place only when they improve understanding or the
  reader's decision. Keep them short, realistic, and matched to the audience.

## 10. Conclusion and call to action

- The conclusion states the answer, the decision criterion, or the next step.
  It is not a summary of the text and not a brand slogan.
- **One primary call to action**, only where it is the logical continuation of
  the content. Name the destination and what happens there. No pressure, no
  manufactured urgency.
- Link to the most specific relevant page — the exact documentation page, not
  the homepage — and say what the reader will find there.
- For statistics, standards, security reports, and consequential claims, cite a
  credible, primary, current source, and state the date, period, unit, and
  context of the data.

## 11. Pre-delivery checklist

- Does every claim come from the source material or the brief?
- Is the core definition clear near the beginning?
- Does the text move from understanding → evaluation → action?
- Is each term explained on first use, then used consistently?
- Does every feature appear with its practical effect?
- Are comparisons criteria-based and conclusions conditional?
- Are steps, commands and prerequisites complete and mutually consistent?
- Are repetition, exaggeration, unintended promotion, and invented detail gone?
- Is the point of view consistent and correct per §1?
- Is the deliverable the finished text only, with no internal labels
  («مقدمه»، «بدنه»، «نسخه‌ی بازنویسی‌شده») left in the published output?
