# Lexicon: idioms, terms, collocations and hedges

> Adapted from [persian-skill](https://github.com/Mojtaba-Alehosseini/persian-skill) by Mojtaba Alehosseini (MIT; see `THIRD_PARTY_NOTICES.md`).

Idioms and collocations are where literal translation fails hardest, and the right term depends on
the collocation (the dictionary's first hit is often the machine-Persian tell). For a whole text,
run the lookup; it prints only the bank entries that occur in *your* text:

```bash
python3 scripts/lookup.py source.txt          # English source
python3 scripts/lookup.py --reverse fa.txt    # Persian source
```

Its entries are candidates: use one only if its sense fits your sentence. For a single idiom, or
when you can't run scripts, read the two banks directly; they are small. Full banks:
`scripts/data/idioms.tsv` and `scripts/data/glossary.tsv` (seed sets; extend them, see `THIRD_PARTY_NOTICES.md`).

Translate the function, not the words. An English idiom usually maps to a Persian idiom or a plain
clause; a word-for-word copy reads foreign unless Persian uses the same image (`translation.md` P63).
A wrong idiom is worse than a plain clause.

## High-value idiom patterns
- to my name ← «دار و ندار»: «همهٔ دار و ندارم ده دلار بود» (P37)
- establish ourselves / make it → «به جایی رسیدن» (not «خود را تثبیت کردن») (P40)
- my turn came ← «نوبت به من رسید» (P42)
- on a budget ← «حواسم به خرجم بود» / «با پول کم» (P44)
- perfect timing → «چه به‌موقع!»; how about …? → «موافقی…؟ / چطوره…؟» (P13)
- lose your temper → «از کوره در رفتن»
- out of the blue → «یک‌دفعه / بی‌مقدمه / بی‌هوا»
- a blessing in disguise → «توفیق اجباری»; the last straw → «کاسهٔ صبر را لبریز کردن»
- bite the bullet: «دندان روی جگر گذاشتن» fits only the sense *endure*. For *finally do the
  unpleasant thing*, use «تن دادن» or a plain clause («ناچار قبول کرد»).
- take the plunge → «دل به دریا زدن» (risk). Don't confuse it with bite the bullet.
- under the weather → «ناخوش بودن» (physically unwell; «دمغ» means sulky)
- no pain, no gain → «نابرده رنج گنج میسر نمی‌شود» (Saadi; the standard equivalent)
- speak of the devil → «حلال‌زاده است»
- cost an arm and a leg ← «کمرشکن بود» / «کلی آب خورد». The idiom «قیمت خون باباش را می‌خواهد»
  (asks an outrageous price) is real and common. Only the invented first-person form is wrong:
  «به قیمت خون پدرم تمام شد».

## Collocation reminders
- business partner → «شریک تجاری» (not «شریک کاری»); business (topic) → «کسب‌وکار» (not «تجارت») (P4/P7)
- smoking room → «اتاق سیگار» (everyday, on signs) or «اتاق دخانیات» (literary) (P7)
- the lights went out → «برق رفت» for a power cut; lights switched off → «چراغ‌ها خاموش شد» (P12)
- grim (mood) → «گرفته» (not «عبوس») (P4)
- comic books → «کتاب کمیک / مصور»; «کمیک» is established, «طنز» is wrong (P33)
- recital → «شعرخوانی» for poetry, «رسیتال / اجرا» for music (P14)
- artichoke → «کنگر فرنگی»; plum → «آلو»; «آلوچه» is the small sour plum (P23)
- artificial intelligence / AI → «هوش مصنوعی» (the Persian Academy's term and the common one)
- omen ← «نشانه / فال» · bad omen ← «بدشگون / بدیمن»
- statistically significant → «معنادار», not «قابل توجه» (next section)

## Hedges and claim strength (science, medicine, law)
A hedge is content. A stronger or weaker Persian verb changes the finding or the obligation, so
keep each hedge at the source's strength (`translation.md` P59).

| English | Strength | Persian | Avoid (it shifts the claim) |
|---|---|---|---|
| may, might, could (possibility) | possible | «ممکن است»، «شاید» | «می‌تواند» (reads as ability, *can*); «احتمالاً» (*probably*) |
| can | able, generally true | «می‌تواند» | «ممکن است» |
| likely, probably | probable | «احتمالاً» (very likely: «به احتمال زیاد») | «حتماً»، «قطعاً» |
| must (inference) | near certain | «حتماً»، «لابد» | «فکر می‌کنم» (weaker) |
| suggest | weak evidence | «این احتمال را مطرح می‌کند که …»، «از … برمی‌آید که …» | «نشان می‌دهد» |
| indicate | moderate evidence | «حاکی از آن است که …»، «نشان‌دهندهٔ … است» | «ثابت می‌کند» |
| show, demonstrate | strong evidence | «نشان می‌دهد» | «ثابت می‌کند» (*prove*), unless the source says prove |
| approximately, about | approximate | «حدود»، «تقریباً» | dropping it; rounding further |
| mainly, mostly, largely | most, not all | «عمدتاً»، «بیشتر» | «فقط»، «کاملاً», or dropping it |
| at least | lower bound | «دست‌کم»، «حداقل» | dropping it |
| up to | upper bound | «تا»، «حداکثر» | dropping it; «حدود» |
| statistically significant | passed a statistical test | «معنادار» («از نظر آماری معنادار») | «قابل توجه»، «چشمگیر» (*large, notable*) |
| associated with, linked to, correlated with | occur together | «با … ارتباط دارد»، «با … همبستگی دارد» | «باعث … می‌شود»، «موجب … است» (*causes*) |
| no significant difference | none detected | «تفاوت معناداری دیده نشد» | «تفاوتی نداشت» (*no difference at all*) |
| shall (contract) | obligation | «باید»، «موظف است»، «متعهد است» | «خواهد» (future); «می‌تواند» |
| may (contract) | permission | «می‌تواند»، «مجاز است» | «باید» |
| must not, shall not | prohibition | «نباید»، «حق ندارد» | «لازم نیست» (*need not*) |

Four drifts to check before you deliver a scientific, medical or legal text:
- **Rounding.** 47.3% stays «۴۷٫۳ درصد», not «نزدیک به نیمی». Keep *approximately* where the <!-- fa-lint-ignore -->
  source has it, and don't add it where the source has an exact number.
- **Hardening.** *suggests* → «نشان می‌دهد» · *may reduce* → «کاهش می‌دهد» · *associated with* → «باعث».
- **Softening.** *causes* ← «ممکن است باعث شود» · *shall* ← «می‌تواند» · *must* ← «بهتر است».
- **Scope creep.** The claim leaves its population or condition: *in mice* or *in adults over 65*
  dropped, *some patients* → «بیماران», a result *in this sample* stated as general, an open list
  (*including*) turned into a closed one.

## Names, places and specific items (P23)
Keep proper nouns and specific items as the source has them, and add a short gloss or footnote
when a Persian reader needs it. Swapping in a local equivalent (Haymarket → «بازار», yams →
«سیب‌زمینی») is a literary liberty, not a default (`translation.md`, Liberties).

## Never soften
Published Iranian translations often cut or blur alcohol, pork, sex, and politics, and a model that
learned from them may do the same. Translate as written: wine → «شراب», got drunk → «مست شد»,
pork → «گوشت خوک», bacon → «بیکن». If the user wants a sanitized version, they will ask.

## House-style coinages (opt-in only)
These are the author's own coinages. They are **not** the default. Use them only when the user asks
for "house style" or names one. Where they would read more foreign than the standard word, the
modern-standards lens wins.

| EN | Default (use this) | House-style coinage (opt-in) |
|---|---|---|
| artificial intelligence / AI | «هوش مصنوعی» | «هوشواره» |
| quote (a quotation) | «نقل‌قول» | «گفتاورد» (accepted neologism, still rarer) |
| transportation | «حمل‌ونقل» | «ترابری» (the official term; fine in formal text) |
| manipulation (the act) | «دستکاری روانی» / «فریبکاری» | «روان‌دستکاری» |
| manipulator (a person) | «فریبکار» / «سلطه‌گر» (pick by sense) | none |
| sugarcoat | «لاپوشانی / شیرین جلوه دادن» | «شکرپیچ» |
| lifestyle | «سبک زندگی» | «زیست‌شیوه» |
| Christian | «مسیحی» | «عیسوی» (archaic) |
| context | «بافت / زمینه» | «بافتار» (linguistics register) |
| impression | «برداشت / تأثیر» | avoid the loan «انطباع» in modern prose |
| situationship | a short gloss, English at first mention: «رابطه‌ای بی‌تعریف (situationship)» | «شبه‌رابطه» |
| sapiosexual | a short gloss, English at first mention: «کسی که هوش طرف مقابل جذبش می‌کند (sapiosexual)» | «هوش‌محرک» |

Accepted neologisms that are fine as defaults: «تراکنش» (transaction), «تراجنسیتی» (transgender).
For a concept with no standard Persian word, default to a short gloss with the English term in
parentheses at first mention, as in the last two rows. Offer a coinage only when the user asks.
