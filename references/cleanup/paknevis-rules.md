# paknevis Editorial Rules — Detailed Reference

This file documents each editorial rule implemented from the paknevis project
(<https://github.com/afshin-ir/paknevis>), with before/after examples.

paknevis is a **conservative editorial pass**: it fixes Persian typography
without removing any content. Links, mentions, hashtags, emojis — all stay
where they are. Only the *form* of the text changes.

All functions below have the signature `(text: str) -> str` and are
**idempotent** (running twice gives the same result as running once).

---

## 1. ZWNJ for prefixed verbs — `fix_zwnj_verbs`

Persian verbs with the prefix `می` / `نمی` must be joined to the verb stem
with a **Zero-Width Non-Joiner** (ZWNJ, U+200C), not a regular space.

| Before | After |
|--------|-------|
| `می روم` | `می‌روم` |
| `نمی شود` | `نمی‌شود` |
| `می کند` | `می‌کند` |
| `نمی دانم` | `نمی‌دانم` |

The function inserts ZWNJ between `می`/`نمی` and the following verb stem
when a regular space is present.

---

## 2. Compound-verb prefix joining — `fix_zwnj_compound_verbs`

Some Persian verbs are formed from a preverb + verb stem, e.g. `فرا` + `گرفتن`
= `فراگرفتن`. When written with a space, they should be **joined without
any separator** (not even ZWNJ).

| Before | After |
|--------|-------|
| `فرا گرفتن` | `فراگرفتن` |
| `فرا گرفت` | `فراگرفت` |
| `باز گشتن` | `بازگشتن` |
| `باز گشت` | `بازگشت` |
| `وا گذاشت` | `واگذاشت` |

Join only recognized pairs on the same line. Keep «در را باز کرد» and
«پنجره باز شد» separate. When «باز» means «دوباره», check the sentence
before accepting an edit. The tool cannot infer intent from a verb alone.

---

## 3. ZWNJ for comparative / superlative / plural suffixes — `fix_zwnj_suffixes`

The comparative suffix `تر`, superlative `ترین`, and plural `ها` / `های` /
`هایی` attach to the noun/adjective with **ZWNJ**.

| Before | After |
|--------|-------|
| `کثیف تر` | `کثیف‌تر` |
| `خوب ترین` | `خوب‌ترین` |
| `کتاب ها` | `کتاب‌ها` |
| `کتاب های` | `کتاب‌های` |
| `کتاب هایی` | `کتاب‌هایی` |

---

## 4. ZWNJ for possessive enclitics — `fix_zwnj_possessives`

Possessive enclitics (`ام`, `ات`, `اش`, `مان`, `تان`, `شان`) attach with ZWNJ.

| Before | After |
|--------|-------|
| `خانه ام` | `خانه‌ام` |
| `کتاب اش` | `کتاب‌اش` |
| `خانه مان` | `خانه‌مان` |
| `کتاب تان` | `کتاب‌تان` |
| `دوست شان` | `دوست‌شان` |

Function words carry no enclitic: `یک مان` stays as it is.

---

## 5. Arabic → Persian character mapping — `fix_arabic_chars`

Persian uses a slightly different alphabet from Arabic. Common substitutions:

| Arabic | Persian | Reason |
|--------|---------|--------|
| `ي` (U+064A) | `ی` (U+06CC) | Arabic yeh → Persian yeh |
| `ك` (U+0643) | `ک` (U+06A9) | Arabic kaf → Persian kaf |
| `ة` (U+0629) | `ه` (U+0647) | Ta marbuta → heh |
| `إ` (U+0625) | `ا` (U+0627) | Alef with hamza below → alef |
| `ٰ` (U+0670) | (removed) | Superscript alef |

---

## 6. Digit conversion — `convert_digits`

| Input | `to="fa"` | `to="en"` | `to="ar"` |
|-------|-----------|-----------|-----------|
| `123` | `۱۲۳` | `123` | `١٢٣` |
| `۱۲۳` | `۱۲۳` | `123` | `١٢٣` |
| `٠١٢` | `۰۱۲` | `012` | `٠١٢` |

Persian digits: `۰۱۲۳۴۵۶۷۸۹` (U+06F0..U+06F9)
Arabic digits: `٠١٢٣٤٥٦٧٨٩` (U+0660..U+0669)
English digits: `0123456789`

---

## 7. English → Persian punctuation — `fix_persian_punctuation`

| English | Persian | Note |
|---------|---------|------|
| `?` | `؟` | Question mark |
| `;` | `؛` | Semicolon |
| `,` | `،` | Comma |
| `"..."` | `«...»` | Double quotes → guillemets (paired) |
| `'...'` | `«...»` | Single quotes → guillemets (only at word boundary) |

Inside `edit_persian`, a line or a quotation with no Persian letters keeps its
English punctuation and digits.

Quote pairing: opens with `«`, closes with `»,` alternates correctly for
multiple pairs in the same string.

---

## 8. Punctuation spacing — `fix_punctuation_spacing`

Removes space before punctuation and collapses multiple spaces after.

| Before | After |
|--------|-------|
| `hello ? world` | `hello? world` |
| `سلام ، دنیا` | `سلام، دنیا` |
| `سلام  ،  دنیا` | `سلام، دنیا` |
| `او گفت : سلام` | `او گفت: سلام` |

---

## 9. Ezafe kasre fix — `fix_ezafe`

The Persian ezafe (کسرهٔ اضافه) is the unstressed "of" connector. When
written with ZWNJ + `ی`, it should use the **hamza-above form** (U+06C0:
ARABIC LETTER HEH WITH YEH ABOVE).

| Before | After |
|--------|-------|
| `خانه‌ی بزرگ` | `خانهۀ بزرگ` |
| `دوست‌ی وفادار` | `دوستۀ وفادار` |

---

## 10. Ellipsis normalization — `fix_ellipsis`

Replaces any sequence of 3+ dots (with optional spaces between) with the
single Unicode ellipsis character `…` (U+2026).

| Before | After |
|--------|-------|
| `و...` | `و…` |
| `و ...` | `و …` |
| `. . .` | `…` |
| `....` | `…` |
| `………` | `…` |

---

## 11. Repeated punctuation collapse — `fix_repeated_punctuation`

Collapses consecutive `?`, `!`, `?` (Persian), `!` (Persian), `،`, `,`, `.`
into a single character.

| Before | After |
|--------|-------|
| `???` | `?` |
| `!!!` | `!` |
| `؟؟؟` | `؟` |
| `،،،` | `،` |

Note: this function does **not** convert English `?` to Persian `؟`. Use
`fix_persian_punctuation` for that.

---

## 12. Extra-space removal — `remove_extra_spaces`

Collapse runs of two to four spaces or tabs inside a line. Preserve
indentation and wide gaps used for signatures. The default editorial pass
also protects Markdown hard breaks (two or more spaces before a newline).

---

## 13. Spell-check — `spellcheck`

Fixes only the misspellings in a short curated table. It never replaces an
unknown word with its nearest neighbour: that turned «مؤلف» into «مکلف».
`spellcheck_suggestions()` returns the other suspect words with the closest
dictionary word, and `--spellcheck` prints them on stderr. Accept or reject each
one yourself.

Curated common misspellings (subset):

| Wrong | Right |
|-------|-------|
| `لطفا` | `لطفاً` |
| `انشاالله` | `ان‌شاءالله` |
| `بهرحال` | `به‌هرحال` |

The bundled word list (`assets/persian_words.txt`) has 453K words, from
<https://github.com/shahind/Persian-Words-Database>.

---

## 14. Full editorial pass — `edit_persian`

Applies all paknevis rules in order:

1. `fix_arabic_chars`
2. `convert_digits` (to=fa)
3. `fix_persian_punctuation`
4. `fix_zwnj_verbs`
5. `fix_zwnj_suffixes`
6. `fix_zwnj_possessives`
7. `fix_zwnj_compound_verbs`
8. `fix_punctuation_spacing`
9. `fix_ezafe`
10. `fix_ellipsis`
11. `fix_repeated_punctuation`
12. `remove_extra_spaces`

Optional: pass `do_spellcheck=True` to also fix the curated misspellings at the end.

---

## Why these rules matter

Persian typography has many ambiguities that machine-written text frequently
gets wrong:

* ZWNJ vs. space — wrong choice breaks word boundaries for tokenizers
* Arabic vs. Persian characters — breaks search and deduplication
* English vs. Persian digits — breaks numerical comparisons
* English vs. Persian punctuation — looks wrong to native readers

The paknevis rules exist to enforce the **canonical Persian typographic
form**. Applying them as a pre-processing step dramatically improves
downstream quality for: search indexing, NLP tokenization, LLM prompt
quality, deduplication, and human readability.
