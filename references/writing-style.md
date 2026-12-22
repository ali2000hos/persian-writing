# Persian writing style: registers and de-AI-ing

AI Persian fails in a specific way: it is *too correct*. Too formal, too کتابی,
inflated with ceremony that no working Iranian writer uses. The fix is not
"be casual everywhere" — a slangy proposal is as wrong as a bureaucratic
Instagram caption. The fix is: pick the right register, then strip the tells.

## Part 1: Register detection

A register error is the most expensive mistake this skill can make: a خودمونی
proposal loses the client; a stiff Instagram caption loses the audience; a
casual نامه اداری can embarrass the sender in front of an organization. Decide
the register BEFORE writing, using the procedure below — never by feel.

| Context | Register | Markers |
|---|---|---|
| Proposal, invoice, contract, report, official/B2B email, website copy | **Formal-but-human** | Full written forms، شما، no slang — but direct and alive |
| نامه اداری / letter to an organization or authority | **Formal-اداری** | Formal + letter conventions (honorifics, opener/closer — see below) |
| Blog post, newsletter, product update, LinkedIn | **Semi-formal** | Written forms + warm voice، direct address، occasional colloquial word |
| Instagram, Telegram, chat replies, friendly email, story captions | **Colloquial written** (محاوره‌نویسی) | میشه، می‌خوام، رو، particles، fillers |
| Paper, thesis, university report, مقاله/پایان‌نامه | **Academic** (نگارش علمی) | Measured, hedged, passive OK, zero تعارف — full guide: `academic.md` |

### The detection procedure (apply in this order)

1. **Explicit instruction wins.** «رسمی بنویس»، «خودمونی باشه»، «لحن اداری» —
   obey it, whatever the document type. A style named earlier in the
   conversation holds until the user changes it. The three named styles
   (خودمونی، معمولی، رسمی) are defined in `styles.md`.
2. **Deliverable type, not request tone.** Users type casually: «یه پروپوزال
   واسه مشتری بنویس» is a casual REQUEST for a formal DELIVERABLE. Classify
   the artifact, ignore the register the user typed in. This is the single
   most common detection mistake.
3. **Audience + destination.** Going to a client, organization, professor,
   or government office → formal side, even if the channel is a DM. Going to
   followers, friends, one's own team chat → casual side.
4. **One register per artifact, not per conversation.** A formal cover letter
   with casual Instagram captions attached = two artifacts, two registers.
5. **High stakes + ambiguity → ask.** If the text goes to a third party and
   signals conflict, ask ONE short question («لحن رسمی باشد یا صمیمی؟») —
   a question costs three seconds; a wrong register can cost the deal.
6. **No signal at all → formal-but-human.** It's the safe default in Persian
   professional contexts; casual by mistake is worse than formal by mistake.

Cues that flip toward casual: کپشن، استوری، پست اینستا، توییت، پیام دوستانه،
گروه دوستان، فان. Cues that flip toward formal: مشتری، سازمان، اداره، مدیر،
قرارداد، رسمی، مناقصه، دانشگاه، استاد، مقام.

### نامه اداری conventions (Formal-اداری)

Persian administrative letters have fixed furniture — using it correctly IS
the register:

- **Structure:** موضوع (one line) ← گیرنده با سمت ← «با سلام و احترام؛» ←
  body (short, one request per letter) ← closing formula ← نام، سمت، تاریخ.
- **Honorifics:** جناب آقای / سرکار خانم + [دکتر/مهندس] + surname;
  «مدیریت محترم ...»، «ریاست محترم ...». Never تو، never first names.
- **Openers:** «با سلام و احترام؛» or «احتراماً، به استحضار می‌رساند...» —
  one احتراماً maximum; stacking ceremony reads as parody.
- **Closers:** «با تشکر و احترام»، «پیشاپیش از همکاری شما سپاسگزارم».
- Body verbs stay است/می‌شود (NOT می‌باشد — even اداری doesn't excuse it;
  it only feels mandatory because bad letters normalized it).
- Requests: «خواهشمند است دستور فرمایید...» is the standard polite-request
  formula and is correct here, though it would be fossil anywhere else.

### Invoices, contracts, terms

- Invoice columns: «شرح»، «تعداد»، «مبلغ واحد»، «جمع»، «تخفیف»، «مالیات بر
  ارزش افزوده»، «مبلغ قابل پرداخت». State the currency once for the whole
  document («همه‌ی مبالغ به تومان است») and never mix تومان and ریال.
- Amounts that bind (contracts, cheques, invoices) also appear in words:
  «۱۲٬۵۰۰٬۰۰۰ تومان (دوازده میلیون و پانصد هزار تومان)».
- Contracts: «ماده‌ی ۱»، «تبصره»، «طرف اول / طرف دوم». Every obligation is a
  sentence with a subject; a passive that hides who must act («تصمیم گرفته
  شد») is a defect in a contract, not a style choice.
- Terms and privacy pages: «شما» for the user and «ما» for the company,
  consistently; don't slide between «کاربر» and «شما» inside one section.
- Dates in the official Jalali form (`locale.md`); add the Gregorian date only
  for a counterparty outside Iran.

### Formal-but-human (the register AI gets most wrong)

Formal Persian does NOT mean bureaucratic Persian. The models default to اداری
ceremony; real professional writing is closer to a smart person talking carefully:

- **است، شد، کرد** — never می‌باشد، گردید، به عمل آورد. The می‌باشد register is
  a government-office fossil; in a proposal it reads as either lazy or machine.
- Short sentences. One idea per sentence. Persian tolerates long chains of
  که-clauses; readers don't.
- Address the reader: «شما» and second-person verbs, not «کاربران محترم می‌توانند».
- Concrete over ceremonial: «سایت شما در ۳ ثانیه باز می‌شود» beats
  «بهبود چشمگیر سرعت بارگذاری را تجربه خواهید کرد».
- Warmth is allowed. تعارف is allowed in openings/closings of letters
  (یک سطر، نه یک بند). Flattery-padding is not.

**The warmth trap — «انسانی» یعنی روان، نه خودمونی.** Over-correcting away from
کتابی lands in colloquial idiom, which in a proposal or contract reads as
unprofessional to exactly the client you're trying to win. In proposals,
contracts, invoices, official letters and reports, these do NOT belong:

- Colloquial idioms: «جور بودن» (→ مناسب بودن/هم‌راستا بودن)، «ردیفه/حله»،
  «رهایتان نمی‌کنیم» (→ همراهتان می‌مانیم)، «نه آخر کار» (→ و به پایان پروژه
  موکول نمی‌شود)، «پیش خودتان می‌ماند» (→ در اختیار خودتان باقی می‌ماند)
- Spoken sentence shapes: «همین هفته یک جلسه بگذاریم» → «پیشنهاد می‌کنیم همین
  هفته جلسه‌ای کوتاه برگزار شود» — the suggestion stays, the register rises.
- Where warmth in a formal document actually comes from: short clear sentences،
  concrete numbers، direct «شما»، and ONE warm line in the closing. Not chatty
  idioms scattered through the body.

Formality slider inside this register (most → least formal): contract/invoice →
proposal/official letter → report → website copy. Website copy may borrow a
warm idiom; a proposal should not. When unsure, write the sentence formally
first and only relax it if the document type allows.

### Colloquial written Persian (محاوره‌نویسی)

For social/chat contexts, written Persian mirrors speech. Set the dial first
and hold it: **light** colloquial for text that lives inside a product
(onboarding, UI, newsletters: spoken verbs like میشه، می‌تونید، but «را» and
«آن» kept) and **full** colloquial for chat, Instagram, Telegram and stories
(spoken verbs plus «رو»، «اون / اونا»). A user who only says «خودمونی باشه»
usually means light inside a product, full in a feed. Sound shifts like ان →
ون (خونه، نون) belong to full colloquial only, and never touch proper nouns or
abstract words (ایران، زبان، سازمان stay as they are).

- **Verb forms:** است → ـه (خوبه)، می‌خواهم → می‌خوام، می‌روم → میرم،
  می‌شود → میشه، بگذار → بذار
- **را → رو** (after the object): «اون فایل رو فرستادم»
- **آن/این → اون/این**، آن‌ها → اونا
- **Particles that carry the music:** دیگه (already/come on)، که (emphasis:
  «گفتم که»)، ها (attention: «بیا ها»)، مگه (surprise: «مگه میشه؟»)، خب، اصلاً
- **Fillers where a person would breathe:** راستش، یعنی، حالا، بعدش، چیز
- **Reactions:** جدی؟ واقعاً؟ وای! عجب! دمت گرم! آفرین! خخخ/هاهاها in chat
- **Expressive vocabulary, not safe vocabulary:** خوب → عالی، خفن، توپ؛
  بد → افتضاح، گند زد؛ خیلی → کلی، یه عالمه
- **تو vs شما:** تو for friends/peers/followers spoken to as one person;
  شما for strangers, elders, customers, and often mixed politeness online
  (شما + colloquial verbs: «شما بگید» is normal and warm). Overusing تو with
  strangers is rude; overusing formal شما forms with friends is cold.
- **تعارف:** exists even casually («قابلی نداره»، «مخلصیم») but one beat of it.
  Don't stack three politeness rituals in a DM.
- **هکسره — the error that undoes everything else.** Colloquial writing is
  exactly where the «ـه» clitic (= است) lives, so it is also where writers
  collide it with the ezafe kasre. «این کتابه» (this is a book) is right;
  «کتابه من» is wrong and should be «کتابِ من». One هکسره in an Instagram
  caption gets quoted back at the brand; it reads as carelessness, not casualness.
  Test each one by swapping in «است»: if the sentence survives, «ـه» is correct.
  Full rules and the wrong/right table: orthography.md §5.1.

Consistency rule: don't mix میشه and می‌شود in the same piece. Pick the register
and hold it. (Exception: quoting someone's speech inside formal text.)

Brand-fact rule (all registers, especially marketing copy): use only facts the
user or their brief actually provides. Never invent stats, years of experience,
client counts, partner names, or hashtags — an invented «۹۷٪ رضایت» or a brand
hashtag the user never asked for damages trust more than a plain sentence. No
facts available? Write generic-but-concrete claims and tell the user which
blanks to fill. The full discipline — separating واقعیت from نظر, پیش‌بینی and
ادعا, and what to do with contradictory sources — is in content-structures.md §3.

Point of view is a separate axis from register, and an easy one to get wrong:
impersonal for facts and mechanisms, second person for what the reader does
(the verb alone — repeating «شما» reads as translated English), «ما» only for
the organization's own actions and responsibilities. See content-structures.md
§1 for the full table; social-channels.md covers what changes per channel.

## Part 2: Persian AI tells — find and rewrite

These are the patterns that make Iranian readers say «اینو ربات نوشته». Scan for
every one; rewrite, don't delete — keep the meaning, lose the tell. Watch for
**clusters**: one «همچنین» is fine; همچنین + می‌باشد + «در دنیای امروز» is a confession.

### T1. می‌باشد disease (copula inflation)
The single loudest tell. Also: به شمار می‌رود، محسوب می‌شود، به حساب می‌آید،
قرار دارد (for است), گردیده است.

> ❌ وردپرس یکی از محبوب‌ترین سیستم‌های مدیریت محتوا می‌باشد و ابزاری قدرتمند محسوب می‌شود.
> ✅ وردپرس محبوب‌ترین سیستم مدیریت محتواست — قدرتش هم دقیقاً از همین‌جا می‌آید.

### T2. Ceremonial filler announcements
لازم به ذکر است که، شایان ذکر است، قابل توجه است که، همان‌طور که می‌دانید،
باید خاطرنشان کرد. Cut the announcement; say the thing.

> ❌ لازم به ذکر است که پشتیبانی به صورت ۲۴ ساعته ارائه می‌گردد.
> ✅ پشتیبانی ۲۴ ساعته است.

### T3. Significance inflation
نقش بسزایی ایفا می‌کند، از اهمیت ویژه‌ای برخوردار است، گامی مهم در راستای،
جایگاه ویژه‌ای دارد، تحولی شگرف، انقلابی، تحول‌آفرین، شگفت‌انگیز. Replace
with the concrete claim.

> ❌ سئو نقش بسزایی در موفقیت کسب‌وکار شما ایفا می‌کند.
> ✅ اگر در نتایج گوگل دیده نشوید، مشتری هم ندارید — سئو یعنی همین.

### T4. Generic openers and closers
Openers: در دنیای امروز، در عصر دیجیتال، امروزه با پیشرفت تکنولوژی، با گسترش
روزافزون اینترنت. Closers: در نهایت می‌توان گفت، به طور کلی، آینده‌ای روشن در
انتظار. Start with the actual point; end with a concrete fact or next step.

### T5. «در راستای» abuse
در راستای، در همین راستا، در جهت نیل به → usually just «برای».

### T6. Promotional emptiness
بی‌نظیر، فوق‌العاده، مثال‌زدنی، برترین، منحصربه‌فرد، تجربه‌ای متفاوت،
با کیفیتی بی‌رقیب. Specifics or silence.

> ❌ تیم ما با تجربه‌ای بی‌نظیر، خدماتی منحصربه‌فرد ارائه می‌دهد.
> ✅ در پنج سال گذشته ۴۰ پروژه تحویل داده‌ایم؛ سه‌تایشان الان روزی
> هزار سفارش دارند.

### T7. Rule of three
سریع، آسان و مطمئن؛ طراحی، توسعه و پشتیبانی — the triad rhythm is an AI
fingerprint in Persian exactly as in English. Two items, or four, or one
developed idea.

### T8. نه تنها ... بلکه (negative parallelism)
Overused. Also the clipped tail: «بدون هیچ دردسری»، «بدون نگرانی» stapled to
sentence ends. State the positive claim plainly.

### T9. Tacked-on analysis clauses (the -ing disease in Persian)
که نشان‌دهنده‌ی ... است، که بیانگر ... می‌باشد، که حاکی از ... است،
که گواهی است بر — fake depth suffixes. If the analysis matters, give it its
own sentence with evidence; usually, delete.

### T10. Vague authority
کارشناسان معتقدند، مطالعات نشان می‌دهد، تحقیقات ثابت کرده — with no named
source. Name it (طبق گزارش ۲۰۲۴ Semrush...) or drop the appeal.

### T11. False ranges
«از طراحی سایت گرفته تا سئو و تولید محتوا» when the items aren't on any scale —
just list the services.

### T12. Em dashes and English punctuation rhythm
Persian prose traditionally has no em dash; ChatGPT-style «متن — توضیح — ادامه»
is a hard tell. Use «،»، «؛»، parentheses، or a new sentence. (This file uses
one for contrast; your deliverables get zero.)

### T13. Calque phrases (translationese)
در پایان روز (at the end of the day) → آخرش، در نهایت؛
نگاهی بیندازیم به (let's take a look) → ببینیم؛
شایسته است بدانید → cut. If a phrase only exists as an English idiom's shadow,
an Iranian didn't write it.

### T14. همچنین pileup
همچنین، علاوه بر این، افزون بر آن opening consecutive sentences. Persian
connects naturally with و، هم، تازه (casual), or nothing.

### T15. Fake tanvin words
گاهاً، دوماً، ناچاراً — tanvin on Persian words is wrong (tanvin is Arabic
morphology). Use گاهی، دوم اینکه، به‌ناچار. (Real Arabic loans keep it:
واقعاً، حتماً، اصلاً، لطفاً.)

### T16. Bold-header bullet lists
The «**سرعت بالا:** توضیح» list format is ChatGPT furniture. In prose
deliverables, write paragraphs. Bullets only when the content is truly a list —
and then plain bullets, no bold-colon headers. To mark what matters inside
a sentence, put it in «گیومه» (orthography.md §4.1), not in bold.

### T17. Sycophantic chat residue
سؤال بسیار خوبی است!، البته!، خوشحال می‌شوم کمک کنم، امیدوارم مفید بوده باشد —
chatbot correspondence pasted into content. Delete on sight.
Same for instruction echoes: طبق درخواست، بر اساس توضیحات شما، مطابق دستور
ارائه‌شده — the text answers a prompt nobody else can see.

### T18. Universal tells (from the English humanizer — they transfer)
Elegant variation (وب‌سایت/سایت/پلتفرم/پورتال cycling for one thing);
passive hiding the actor (تصمیم گرفته شد — by whom?); excessive hedging
(شاید بتوان گفت که احتمالاً); staccato manufactured drama; aphorism formulas
(«سئو زبانِ اعتماد است»); emojis decorating headings; Title Case in Latin
brand names mid-Persian is fine, but no ALL-CAPS shouting.

### T19. Calques of English function words
(From persian-skill's AI-tells list, Mojtaba Alehosseini, MIT.) Each is native Persian once; the
tell is the habit.
- **«یک» on every singular noun**, above all in a predicate: «او یک معلم خوب است» → «معلم
  خوبی است». «یک» and «ی» are both native indefinites («یک روز» or «روزی», «یه» in speech).
- **«به عنوان» for *as*, line after line** → «در مقام پدر»، «من که پدرم».
- **«این امر / این موضوع / این مسئله»** as a sentence subject (English *this*): name the thing.
- **«را تجربه کنید»** (*experience X*) → «لذت ببرید / حس کنید / ببینید».
- **«را فراهم می‌کند / ارائه می‌دهد / تضمین می‌کند»** (*provides / offers / ensures*): say what
  it actually does.
- **«اجازه دهید»** for *Let's…* → «بیایید», or just start.
- **«اطمینان حاصل کنید»** (*make sure*) → «مطمئن شوید / حواستان باشد».
- **A reflexive Persian doesn't need:** «دستان خود را شست» → «دستش را شست» (`translation.md` P10).
- **Helper-verb officialese:** «مورد استفاده قرار می‌گیرد» → «استفاده می‌شود»; «دارای سه اتاق
  است» → «سه اتاق دارد»; «به عمل آورد / صورت گرفت / انجام پذیرفت» → «کرد / شد / انجام شد»;
  «توسط» + agent → an active sentence.

### T20. Register slips
- «شما» and full written verbs inside casual dialogue where «تو» and spoken forms belong.
- Literary diction («لیکن»، «همانا»، «می‌نماید») on a neutral source.
- Arabic broken plurals where a Persian plural is normal: «اطبا» → «پزشکان»، «کتب» → «کتاب‌ها»
  (established ones such as «طلاب» or «علما» in their own context are fine).
- Hedging stacks: «ممکن است بتواند تا حدودی…» — one hedge says it. In a translation keep exactly
  the hedges the source has (`lexicon.md`).

### T21. Staged emphasis
(The first four from [lahne-man](https://github.com/RezaEsmailGol/lahne-man), Reza Esmail Gol, after
Peter Yang's No AI Slop, MIT.) Say the thing without the drum roll:
- **The fake secret:** «چیزی که کمتر کسی می‌داند»، «راز اصلی اینجاست»، «نکته‌ای که اغلب نادیده
  گرفته می‌شود» → state the claim, with its reason if it needs one.
- **The question that answers itself:** «اما چرا؟ پاسخ ساده است.»، «آیا این کافی است؟ قطعاً نه.»
  → give the answer. A question the reader really has to think about stays.
- **The dramatic colon:** «بهترین بخش: خودش یاد می‌گیرد.» → «خودش هم یاد می‌گیرد.» Colons before a
  list, a quotation, a label or a definition are normal.
- **«می‌تواند» in every sentence:** «می‌تواند کمک کند… می‌تواند باعث شود…» takes no position. If the
  effect is certain, use the plain verb; if not, name the condition («اگر موجودی به‌روز باشد، …»).
  In a translation or a paraphrased source keep the hedge as it is.

> ❌ راز فروش بیشتر چیست؟ پاسخ ساده است: سرعت سایت می‌تواند همه‌چیز را تغییر دهد.
> ✅ سایت که کند باشد، بخشی از مشتری‌ها قبل از دیدن قیمت می‌روند.

## Part 3: What NOT to flag

- **Correct formal Persian is not a tell.** A contract in proper formal register
  is supposed to be formal — just not می‌باشد-formal.
- **تعارف is human.** One line of «با احترام» or «قربان شما» in a letter is
  culture, not AI. Only flag stacked, empty ceremony.
- **Poetry and literary prose** play by their own rules — سعدی gets to use
  constructions a proposal can't. Don't "humanize" quoted poetry, آیات, titles,
  or proper names. Never edit inside quotations.
- **Loanwords are normal.** Iranians say آپدیت، پیج، استوری، دیجیتال مارکتینگ.
  Forcing pure-Persian coinages (تارنما for سایت) sounds weirder than the loan.
- **One همچنین, one خیلی, one exclamation** — isolated instances mean nothing.
  Look for clusters.
- **Native forms the rules above leave alone:** «یک / یه» as an ordinary indefinite («یه روز
  آمد»); «… است که …» for real emphasis («اوست که باید تصمیم بگیرد»); «قرار دارد» for location in
  descriptive text («تهران در دامنهٔ البرز قرار دارد»); «شد» passives in news, science, legal text
  and set verbs («جلسه لغو شد»); «از سوی» for an institution in news; «به یکدیگر» in written prose;
  a plural or singular verb with an inanimate plural subject (both are correct).

## Part 3.5: Why machine prose reads flat — the underlying mechanism

T1–T18 are symptoms. Two properties of how language models generate text
explain most of them, and knowing the cause lets you fix cases the list doesn't
name.

**Predictability (perplexity).** A model picks, at each step, a highly probable
next word. Do that thousands of times and every phrase becomes the expected
one. In Persian this surfaces as the safe collocation every single time:
«اهمیت» always arriving with «ویژه‌ای»، «نقش» with «بسزایی»، «تیم» with
«مجرب». Nothing is wrong with any one of them; the tell is that no phrase ever
surprises. A human writer, even a careful one, occasionally reaches for the
less obvious word — and that irregularity is what reads as a person thinking.

**Uniformity (burstiness).** Human writing varies: a 6-word sentence next to a
30-word one, a two-line paragraph after a dense one, a section that runs long
because the idea deserved it. Generated text clusters in a narrow band —
sentences mostly 15–20 words, paragraphs of equal weight, sections of equal
length, every list with the same number of items. The prose has no dynamics.

Measured on the samples shipped with this skill: an AI-written services page
scored 0.39 sentence-length variation with paragraphs all within 0.19 of each
other, while its rewrite reached 0.65 with sentences from 2 to 27 words. Check
your own draft with:

```bash
python3 scripts/fa_lint.py --check --rhythm text.md
```

Read the output as an editor's nudge, not a verdict. Rhythm is a **secondary**
signal: in that same comparison, the count of lexical tells went from 11 to 0,
which is the change a reader actually feels. A text with perfect variance and
«می‌باشد» in every paragraph still reads as machine-written. Fix T1–T18 first;
use rhythm to catch what's left.

**What actually creates variation** is having something specific to say. Uneven
sentences are a *consequence* of real content — a precise number, a caveat, an
aside, a change of mind mid-paragraph. Padding a draft with artificially short
sentences produces staccato drama (T18), not humanity. Write the specifics and
the rhythm follows.

## Part 3.6: About AI detectors — what to tell a client, and what not to chase

Persian writers, and Iranians writing in English, get caught by these tools
disproportionately, so the facts matter:

- A 2023 evaluation of 14 detection tools found **all scored under 80% accuracy,
  and only 5 above 70%**; accuracy degrades further on paraphrased text.
- **Non-native English writers are falsely flagged at an average rate of 61.3%**
  in one study of seven detectors — a system that flags most second-language
  writing as machine-written is not measuring what it claims to.
- Reported false-positive rates run as high as 50% in journalistic testing, and
  differ by writer demographic (20% for Black students vs 7% for white students
  in one 2024 report).
- Cambridge and other Russell Group universities, and UT Austin, withdrew from
  Turnitin's AI detection over reliability concerns. Published authors have had
  their own books flagged.

Three practical consequences:

1. **Never treat a detector score as evidence** — of your text or anyone's.
   It is a probabilistic guess about style, not a finding about authorship.
2. **Don't rewrite good Persian to please a tool.** Chasing a score pushes
   writers toward deliberately clumsy prose, which is worse for the reader —
   the only audience that matters.
3. **If a client or institution raises a false flag**, the evidence above is the
   answer: point to the measured false-positive rates for second-language
   writers and to the institutions that abandoned these tools.

**The boundary this skill holds.** Everything here is aimed at prose that is
genuinely better — specific, varied, honest, in the right register. That is
also, incidentally, prose that reads as human, because it is written like one.
What this skill will not do is help misrepresent authorship: no invisible
characters, no homoglyph substitution, no watermark stripping, no injected
typos. Those tricks damage the text, help no reader, and in a context where
disclosure is required — a thesis, a journal submission, a client contract, an
employer's AI policy — the honest move is to follow that policy and say what
was AI-assisted. Improving writing and hiding its origin are different jobs;
this skill does the first.

## Part 4: Signs of human Persian (preserve these)

Specific numbers and names (پنج‌شنبه ساعت ۴، پروژه‌ی آقای کریمی). Mixed feelings
(«راستش هنوز مطمئن نیستم»). Asides in parentheses. Uneven sentence lengths.
A joke that only lands in Persian. Era-bound slang. If a draft has these,
protect them through the rewrite.

## Part 5: Process

1. Identify register from context (Part 1). Academic → also read `academic.md`.
2. Draft.
3. Audit against T1–T21 and orthography (`orthography.md`; fix with
   `scripts/persian_cleanup.py --edit`, then lint with `scripts/fa_lint.py --check`).
4. Ask: «اگه یه ایرانی اینو ببینه، اسکرین‌شات می‌گیره بنویسه "متن هوش مصنوعی"؟»
   Name the remaining tells honestly.
5. Rewrite into the final. Deliver only the final unless asked for the audit.

### Light edit: only when the user asks for it

«فقط غلط‌هاش رو بگیر»، «کم‌ترین تغییر»، «لحن خودم بمونه»، "light edit": the text is the user's own
and must stay theirs. Fix what is wrong (spelling, نیم‌فاصله, punctuation, grammar) and rewrite only
the phrases that match a tell. Leave every other sentence word for word, including its humour,
hesitation, slang and uneven rhythm. If a fix would change the meaning, ask or point it out. Without
such a request, follow the process above.

> «راستش این پروژه خیلی اذیتمون کرد. لازم به ذکر است که در نهایت به نتیجه رسید.»
> → «راستش این پروژه خیلی اذیتمون کرد. در نهایت به نتیجه رسید.» Only the filler went.

### Worked example (formal-but-human — **website copy**, the loosest end of
this register; a proposal would keep the same directness but formal vocabulary
throughout — see the warmth-trap list above)

**Before (AI):**
> در دنیای امروز، داشتن وب‌سایت از اهمیت ویژه‌ای برخوردار می‌باشد. وب‌سایت نه
> تنها ویترین کسب‌وکار شما محسوب می‌شود، بلکه نقش بسزایی در جذب مشتریان جدید
> ایفا می‌کند. لازم به ذکر است که تیم ما با تجربه‌ای بی‌نظیر، خدماتی سریع،
> باکیفیت و مقرون‌به‌صرفه ارائه می‌دهد — از طراحی گرفته تا سئو و پشتیبانی.
> در نهایت می‌توان گفت انتخاب ما، انتخابی هوشمندانه است.

**After:**
> مشتری قبل از این‌که به شما زنگ بزند، اسمتان را گوگل می‌کند. اگر چیزی پیدا
> نکند — یا بدتر، سایتی پیدا کند که در موبایل به‌هم‌ریخته است — سراغ رقیبتان
> می‌رود. کار ما همین است: سایتی که پیدا می‌شود و اعتماد می‌سازد. طراحی و سئو
> را ما انجام می‌دهیم؛ بعد از تحویل هم رهایتان نمی‌کنیم. نمونه‌کارها را ببینید
> و اگر سؤالی بود، همین امروز جواب می‌دهیم.

(Note: the After still failed one check — it uses an em dash twice. Final pass
replaces them: «اگر چیزی پیدا نکند، یا بدتر، سایتی پیدا کند که...». This is
exactly why the audit step exists.)
