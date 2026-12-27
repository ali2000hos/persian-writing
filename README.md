<p align="center">
  <img src="docs/banner.png" alt="persian-writing — فارسی، به زبان خودمان" width="100%">
</p>

# persian-writing

**نگارش فارسی حرفه‌ای برای هوش مصنوعی — Professional Persian (Farsi) writing & RTL documents for any AI**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-cc785c)](https://claude.ai)
[![Works with any agent](https://img.shields.io/badge/agents-any-blue)](AGENTS.md)
[![Fonts: Vazirmatn + Lalezar](https://img.shields.io/badge/fonts-Vazirmatn%20%2B%20Lalezar-8A2BE2)](references/fonts.md)

AI output in Persian has two chronic failures: prose that screams «متن هوش
مصنوعی» (می‌باشد، لازم به ذکر است، rule-of-three triads, em dashes) and
documents that betray the text (left-aligned "RTL", broken نیم‌فاصله, Arabic
ي/ك, orphan headings, DejaVu fallback glyphs). This skill fixes both, in one
package, for any AI that can read Markdown.

## What it does

| Layer | Coverage |
|---|---|
| **Register detection** | ۶-step procedure: رسمی / اداری / محاوره / علمی — classifies the deliverable, not the request tone; asks when stakes are high |
| **Reports** | Ten report types, feasibility studies and business plans, evidence rules, specialist terms; contents list, English footnotes and text comparison in Word |
| **Translation EN→FA** | Fidelity-first workflow, 66 machine-Persian rules with published-translation exemplars, review lenses with back-translation, hedge-strength table for science/medicine/law |
| **Translation FA→EN** | «او» without gender, respect plurals, taarof by function, tense and aspect, Jalali dates |
| **Answering in Persian** | Register mirroring, lines that render right-to-left in chat, toman vs rial, terms with English at first use |
| **Lexicon + lookup** | Idiom/collocation banks; `scripts/lookup.py` prints only the candidates that occur in your text |
| **Localization** | JSON/PO/XLIFF strings, placeholders and bidi isolates, CLDR plurals, subtitles |
| **Named styles** | خودمونی / معمولی / رسمی on request, checked by `fa_lint.py --style` |
| **Spelling (املا)** | Persian Academy دستور خط: joined/separate, hamza, tanvin, homophone traps (گذاشتن/گزاردن), Academy vs loanwords |
| **Plain documentation** | Docs, help center, UI strings and error messages in plain formal Persian; number+noun singular |
| **Locale** | Solar Hijri dates, تومان/ریال, «٬» and «٫» separators, Thursday–Friday weekend, address form |
| **Iranian forms** | کد ملی، شبا، کارت، موبایل، کد پستی، پلاک: rules, `iran_ids.py` validators, field copy and error messages |
| **App UI** | React/Tailwind logical classes, LTR inputs in RTL forms, UI glossary, dialogs and empty/error states |
| **Market copy** | Claims check (no invented price, stock, urgency or reviews), payment/OTP/delivery microcopy |
| **De-AI-ing (humanizer-fa)** | 21 Persian AI-tell patterns with before/after fixes، مکانیزم زیربنایی، و گزارش ریتم جمله |
| **Orthography** | نیم‌فاصله (ZWNJ)، ی/ک فارسی، اعداد فارسی، «گیومه»، کسره‌ی اضافه، **هکسره** |
| **Cleanup toolkit** | paknevis + davat merged: `--edit`, `--preset persian`, spell-check against a 453K-word frequency dictionary — zero dependencies |
| **RTL documents** | Word/docx (START-not-RIGHT, `bidi`, `cs` fonts, ready-made `docx_rtl.py` helpers), pagination (keepNext, cantSplit, no blank pages), PDF verification (incl. reversed/unshaped letter detection against the source text), PowerPoint, HTML/CSS/email, Excel (`rightToLeft`), images (PIL raqm) |
| **Academic** | نگارش علمی: structure, citations without fabrication, formulas/stats LTR |
| **Content craft** | POV discipline، آموزش vs تبلیغ، الگوهای بدنه، وفاداری به منبع |
| **Social channels** | تلگرام و اینستاگرام: قالب، هوک، کاروسل، ریلز، استوری، کپشن، بازطراحی |
| **SEO + copywriting** | Search intent, Persian keyword variants, E-E-A-T, doorway-page warning, PAS/AIDA, CTA per register, «قیمت همیشه با تومان» |
| **Fonts** | Vazirmatn (5 weights) + Lalezar bundled (SIL OFL); catalog & pairings for 8 families |

## Install

**Claude.ai / Cowork:** download `persian-writing.skill` from
[Releases](../../releases) → open in Claude → **Save skill**.

**Claude Code:**
```bash
git clone https://github.com/ali2000hos/persian-writing ~/.claude/skills/persian-writing
```
or as a plugin: `/plugin marketplace add ali2000hos/persian-writing`

**Hermes Agent and other Agent Plugins v1 hosts:** the repository is a
portable package (`plugin.json` + `skills/persian-writing/`):
```bash
hermes plugins install ali2000hos/persian-writing --enable
```
Without `--enable`, run `hermes plugins enable persian-writing` later; check with
`hermes plugins list`. (Package layout contributed by the AlirezaM02 fork.)

**OpenCode 2:** a small optional plugin keeps Persian replies right-to-left even
when a model has not loaded the skill. See
[`integrations/opencode/persian-rtl`](integrations/opencode/persian-rtl/README.md).

**Cursor / Windsurf / other agents:** clone into your repo (e.g.
`skills/persian-writing/`) and add one rule line:
`For any Persian/Farsi task, read skills/persian-writing/SKILL.md and follow it.`
See [AGENTS.md](AGENTS.md).

**ChatGPT / Gemini / chat-only AIs:** upload
[`universal/persian-writing-universal.md`](universal/persian-writing-universal.md)
as knowledge (GPTs / Projects / Gems) — the whole skill in one self-contained file.

**No AI at all (plain CLI):**
```bash
python3 scripts/persian_cleanup.py --edit --spellcheck --in draft.txt --out edited.txt  # fix + spelling
python3 scripts/fa_lint.py --check edited.txt                      # lint report
python3 scripts/rtl_output.py --check reply.md                     # right-to-left display of a reply
python3 scripts/latex_to_omml.py --docx out.docx                   # LaTeX → Word OMML math
python3 scripts/verify_docx.py out.docx --fix --sanitize            # DOCX RTL + integrity
python3 scripts/verify_pdf.py out.pdf --expect-font Vazirmatn      # PDF QA
```
Python 3.8+, standard library only.

## Before / after (one of 18 patterns)

> ❌ در دنیای امروز، داشتن وب‌سایت از اهمیت ویژه‌ای برخوردار می‌باشد و نقش
> بسزایی در جذب مشتریان ایفا می‌کند.
>
> ✅ مشتری قبل از این‌که به شما زنگ بزند، اسمتان را گوگل می‌کند. اگر چیزی
> پیدا نکند، سراغ رقیبتان می‌رود.

## Package layout

```
SKILL.md                 entry point: routing + non-negotiables
AGENTS.md                guidance for any AI agent
references/              writing-style, orthography, content-structures, academic,
                         social-channels, seo-copywriting, fonts, docx-pdf, pptx,
                         html-css, format-skills-fa, cleanup/
scripts/                 persian_cleanup, fa_lint, rtl_output, latex_to_omml, verify_docx,
                         verify_pdf, check_version, install_fonts, download_fonts,
                         build_universal
assets/                  fonts (TTF) + 453K-word dictionary
universal/               single-file edition for chat-only AIs
integrations/            OpenCode plugin (optional)
.claude-plugin/          Claude Code plugin manifests
evals/                   regression test prompts
```

After editing SKILL.md or references, regenerate the single-file edition:
`python3 scripts/build_universal.py`

## Version history

- **2.1.1** — four bug fixes. Word equations: an unbraced script or argument is one
  character again, so `x^2 = 1` is no longer x^(2=1), and `H_2O`, `\frac12` and
  `\sqrt2` come out right (reported with a fix and a test by
  [@aminanvary](https://github.com/aminanvary) in
  [#13](https://github.com/ali2000hos/persian-writing/issues/13)). `fa_lint.py --fix`
  turns «۱,۲۵۰,۰۰۰» into «۱٬۲۵۰٬۰۰۰» instead of three numbers
  ([#14](https://github.com/ali2000hos/persian-writing/issues/14)). On Windows,
  `verify_pdf.py` reads Persian text from `pdftotext`
  ([#15](https://github.com/ali2000hos/persian-writing/issues/15)), and every script
  reads and prints UTF-8 whatever the console encoding is
  ([#16](https://github.com/ali2000hos/persian-writing/issues/16)); all three
  reported by [@hgbeigi](https://github.com/hgbeigi).
- **2.1.0** — safer cleanup and right-to-left chat output, based on
  [#12](https://github.com/ali2000hos/persian-writing/pull/12) by
  [@F1uxionF1uent](https://github.com/F1uxionF1uent). New `rtl_output.py` checks or
  fixes a Persian reply: lines that open with Latin, arrows that read backwards,
  Persian text in code fences. Optional OpenCode plugin with the same rules.
  `--edit` no longer changes link targets, file names, identifiers, versions,
  message placeholders, front matter, list numbers or English sentences, and
  leaves «ماه می میلادی» and «لباس تر» alone. Spell-check fixes only sure
  misspellings and lists the rest as suggestions. Word check: relationships and
  switched-off right-to-left settings read from the XML. PDF check: changed
  numbers, blank last page, font names with spaces. Equations keep the tabs and
  breaks beside them. CSS: `:dir(rtl)` icons, `list-style-type: persian`, portals,
  long-word wrapping. HTML tags stay untouched
  ([#8](https://github.com/ali2000hos/persian-writing/issues/8), reported by
  [@azolfagharj](https://github.com/azolfagharj)). Commands in the single-file
  edition are runnable again.
- **2.0.0** — professional reports. New `references/reports.md`: ten report
  types, what each section must do, evidence and number rules, feasibility
  studies and business plans. 64 finance, market, production, stock, project
  and contract terms in the term bank, each with the concept it is confused
  with. Word: automatic contents list, English footnotes and dates that keep
  their order (`docx_rtl.py`), PDF export with the contents list filled
  (`update_toc.py`) and a text comparison against the approved version
  (`compare_docx.py`). Persian page numbers now also work in documents with a
  contents list. New AI tell T21 (fake secrets, self-answered questions,
  dramatic colons, «می‌تواند» in every sentence) and a light-edit mode for
  users who ask for minimal changes.
- **1.9.1** — Preserve IPv4 endpoints and positional placeholders during Persian
  editing. Restore nested Markdown spans correctly and clarify how to edit
  structured localization files.
- **1.9.0** — product and developer side. New `references/iran-forms.md` and
  `scripts/iran_ids.py` (stdlib validators and display formats for national ID,
  mobile, landline, Sheba mod-97, card Luhn and postal code, with tests). UI
  microcopy glossary, dialogs and states (localization.md §8); software dates:
  `Asia/Tehran` +03:30 without DST, Gregorian/UTC storage, `Intl` persian
  calendar, pickers, fiscal quarters, holidays as data (locale.md §4.5);
  technical SEO checklist: lang/hreflang, `og:locale`, slugs without ZWNJ,
  JSON-LD `inLanguage` (seo-copywriting.md A3.5); React/Tailwind RTL rules
  (html-css.md); commercial-font licensing note; invoice/contract rules and a
  light/full colloquial dial (writing-style.md). Two evals.
- **1.8.0** — ideas from the community forks (all MIT). Persian chat and
  Markdown procedure with direction isolates for inline paths
  (orthography.md §9, from the AlirezaHossaini79 fork). Field terminology over
  coinages and a coursework section for lab reports, pre-labs and homework
  (academic.md §4 and §7.4), Persian page numbers in Word/LibreOffice with the
  newly bundled Vazirmatn FD (`docx_rtl.py add_page_number`, tested through
  LibreOffice), theme-font removal, IBM Plex Sans Arabic in the font catalog
  (from the h3sam fork). Agent Plugins v1 package for Hermes Agent: root
  `plugin.json` and `skills/persian-writing/` as symlinks, which also gives the
  Claude Code plugin its `skills/` folder (from the AlirezaM02 fork).
- **1.7.0** — spelling, documentation, locale and market copy, with ideas from
  a community fork (MIT). New references: `imla-academy.md` (Academy دستور خط,
  hamza, tanvin, homophone traps), `neutral-documentation.md` (plain docs, UI
  strings, error messages), `locale.md` (Solar Hijri dates, تومان/ریال,
  separators, weekend, تعارف), `market-copy.md` (claims check,
  payment/OTP/delivery microcopy) and `styles.md` (خودمونی / معمولی / رسمی as
  named styles on request; register detection still decides when none is
  named), all from the areeskandari fork. «گیومه» marks key terms, UI names and
  titles inside Persian sentences instead of bold (orthography.md §4.1), and
  translation rules P65–P68 with a terminology sheet (from the areeskandari
  fork). `fa_lint.py` gains `--translationese`, `--json`, `--style` and a کشیده
  (tatweel) check (from the areeskandari fork). Three new evals.
- **1.6.0** — translation and localization, adapted from
  [persian-skill](https://github.com/Mojtaba-Alehosseini/persian-skill) by
  Mojtaba Alehosseini (MIT, see `THIRD_PARTY_NOTICES.md`). New references:
  `translation.md` (English → Persian: fidelity-first workflow, 62 rules from
  published translations, review lenses), `translation-fa-en.md`,
  `chat-answers.md`, `lexicon.md` (idioms, collocations, hedge strength) and
  `localization.md` (app strings, placeholders, subtitles). New scripts:
  `lookup.py` with idiom/term banks, and `docx_rtl.py` (ready-made RTL
  python-docx helpers). `verify_pdf.py` now catches reversed or unshaped
  Persian (`--source`, common-word check) and renders page 1 (`--png`);
  `verify_docx.py` warns on Persian tables without `bidiVisual`, bold without
  `bCs`, `w:lang` not fa-IR, Latin-only complex-script fonts and footnotes
  without bidi. `persianize_styles()` now sets `fa-IR`. New AI tells T19–T20
  (English function-word calques, register slips), a short portable prompt in
  `portable/`, and 14 translation/display/safety evals. Fixed #7's tests to
  place section `<w:bidi/>` in schema order.
- **1.5.0** — native Word equations from LaTeX (`<m:oMath>` / `<m:oMathPara>`).
  Writing raw `$x^2$` into a `.docx` leaves literal dollar signs, and plain
  Unicode math inside an RTL paragraph lets bidi reverse operators and
  parentheses. New zero-dependency `scripts/latex_to_omml.py` converts LaTeX
  math (fractions, roots, sums/integrals, limits, matrices, `cases`, `aligned`,
  accents, Greek letters, `\mathbb`, `\mathcal`, `\text{...}`) into native
  editable Word OMML, with `add_inline_math` and `add_display_math` helpers for
  `python-docx` (including a 3-column borderless `cantSplit` RTL table for
  Persian equation numbers like `(۲-۱)` and `\tag{...}`) plus a `--docx`
  post-processor for `docx-js` and template workflows (docx-pdf.md §7).
  `persian_cleanup.py --edit` and `fa_lint.py` now protect `$...$` and `$$...$$`
  math regions (without misclassifying `$100` currency), and `verify_docx.py`
  warns on raw unrendered LaTeX in text runs or display equations missing
  `<w:bidi w:val="0"/>`. Contributed by
  [@yousefi-abolfazl](https://github.com/yousefi-abolfazl) (#7). Also in this
  release, from [@smrh1379](https://github.com/smrh1379): `<w:bidi/>` placed and
  validated in its ECMA-376 `<w:sectPr>` position instead of first child (#9),
  schema-ordered python-docx helpers in docx-pdf.md §6 (#10), and accurate
  `--sanitize` reporting and paragraph-bidi counting in `verify_docx.py` (#11).
- **1.4.0** — source-faithful academic paraphrase. Rewriting a paper into a
  thesis chapter now follows one rule: change wording and structure only. No
  inference or bridging link is added, nothing is dropped, and every qualifier
  keeps its strength: a mapping table for approximately, mainly, may, suggest,
  up to, at least, significantly and more, plus the four drifts that change a
  finding (rounding, hardening, softening, scope creep). The researcher's own
  reasoning is marked «این بخش در مقاله وجود ندارد» rather than folded in, and
  a four-question fidelity check runs before handover (academic.md §5.5). Also
  new: instruction-residue and decorative-vocabulary tells, list-vs-prose rules
  for thesis parts, and §7.5 on house style. A department's banned-word list is
  honoured, but never at the cost of a hedge the source has, and a negative
  finding is never rewritten as a positive one. The linter no longer reads
  section references (§5.5) as Latin digits.
- **1.3.9** — Persian text that mixes in English words no longer renders
  backwards. Chat apps, GitHub, Telegram and most editors set a paragraph's
  direction from its first letter, so a Persian line opening with a Latin word
  («React یک کتابخانه است.») displayed left-to-right: wrong alignment, the
  period on the wrong side, words scrambled. New non-negotiable rule: every
  Persian sentence, bullet, heading and table cell starts with a Persian word
  («کتابخانه‌ی React…»), with a full guide in orthography.md §9.
  `fa_lint.py` reports offending lines as `bidi-start`, and the new opt-in
  `persian_cleanup.py --bidi` adds an invisible RLM (U+200F) to exactly those
  lines for plain-text output. It skips code and English lines, is idempotent,
  and is never applied by default. Reported by
  [@aliamini587](https://github.com/aliamini587) in
  [#4](https://github.com/ali2000hos/persian-writing/issues/4).
- **1.3.8** — `--edit` stopped corrupting the non-prose inside Persian
  documents. URLs (`?lang=fa` became `؟lang=fa`), email addresses, IBANs,
  international phone numbers, software versions, DOIs and English citations
  are now protected before the typographic pass, so their digits and
  punctuation stay exact. Fixed: ezafe on a final ه produced a doubled heh
  (`خانهۀ` → `خانهٔ`); the prepositions بی/در/بر were fused onto verbs
  (`در گفتن` → `درگفتن`); `أ` and `ؤ` were stripped of hamza, turning
  standard spellings like مؤلف، تأکید، سؤال into nonstandard ones; «تر و تازه»
  got a ZWNJ; commas inside numbers now become the Persian thousands separator
  (`۴٬۷۵۰٬۰۰۰`); deliberate wide spacing (signature lines, aligned columns)
  survives. `fa_lint.py` shares the same protected regions, no longer flags
  -انه adverbs (همکارانه) as هکسره, and skips the rhythm warning on technical
  text. `verify_docx.py` reads style-level `w:rtl`/`w:cs`/`w:szCs` from
  `styles.xml`, and `verify_pdf.py` ignores en-dashes in numeric ranges.
  First test suite added under `tests/`. Contributed by
  [@nimagh-18](https://github.com/nimagh-18) in
  [#3](https://github.com/ali2000hos/persian-writing/pull/3).
- **1.3.7** — the linter stopped crying wolf. Unicode codepoint notation
  (`U+06CC`) was reported as Latin digits and rewritten by `convert_digits`
  into `U+۰۶CC`, which damaged the typography documents this toolkit exists
  for. Persian rules are now scoped to Persian prose: an em dash or Latin
  comma is flagged only between two Persian words, so bilingual glosses and
  English sentences quoting a Persian term are left correct instead of being
  reworded. Deliberate error examples can be marked with
  `<!-- fa-lint-ignore-next-line -->` or a `…-start`/`…-end` block, and `--fix`
  restores them instead of quietly repairing them. Also fixed: `--fix` glued
  punctuation onto Markdown list markers (`- !` → `-!`), and the dictionary is
  now located by search rather than one hardcoded path, so the scripts work
  from any call site while the repository keeps a single copy. Across the
  bundled docs, reported issues fell from 246 to 73 with no rule weakened;
  `references/orthography.md` now passes clean. The codepoint bug was found and
  fixed by [@bbmo9892-cpu](https://github.com/bbmo9892-cpu) in
  [#2](https://github.com/ali2000hos/persian-writing/pull/2). New
  `CONTRIBUTING.md` documents the design contract.
- **1.3.6** — `--edit` no longer damages structured files. Code fences, inline
  code and table rows are now lifted out before the typographic pass and
  restored unchanged, and leading indentation is preserved. Previously the
  Persian rules ran over everything: straight quotes inside a code block became
  «guillemets» (breaking the code), ASCII digits became Persian, and collapsing
  runs of spaces flattened both indentation and table alignment. Verified across
  four real reference files and nine edge cases; the pass is idempotent.
- **1.3.5** — fixed a silent structure-destroying bug: `persian_cleanup.py --edit`
  used `\s` in its punctuation-spacing rules, and since `\s` matches newlines, a
  sentence-ending period followed by a blank line collapsed into one line. Running
  it on a Markdown file merged paragraphs and folded lists into prose. Both rules
  now use `[ \t]`, a trailing newline is preserved, and the behaviour is verified
  against a real reference file (line count, blank lines, headings and table rows
  all unchanged). Repo banner added.
- **1.3.0** — the mechanism behind AI-sounding prose (predictability and uniformity),
  measured on the bundled samples, plus `fa_lint.py --rhythm` for sentence-rhythm
  hints; evidence on AI-detector unreliability and its heavy bias against
  second-language writers, with an explicit boundary: this skill improves writing
  and never helps disguise authorship.
- **1.2.0** — content craft from professional editorial practice: point-of-view
  discipline (impersonal / second person / «ما»), separation of teaching from
  selling, the واقعیت-نظر-پیش‌بینی-ادعا distinction and source-fidelity rules,
  six body patterns for educational content, and a Telegram/Instagram module
  (formats, hooks, carousels, reels, stories, captions, repurposing, and the
  bidi reason the first word after an emoji must be Persian).
- **1.1.0** — هکسره detection (ezafe kasre vs the colloquial «ـه» clitic) with a
  dictionary-backed linter in both directions; OOXML package-integrity validation
  (Content_Types ordering, dangling relationships, malformed XML, control chars)
  and `--sanitize` to strip the Word-for-Mac template artifacts python-docx
  inherits — the classic "file is corrupt" fingerprint. Repairs are validated
  before replacing the original.
- **1.0.2** — verified RTL fixes: section-level `<w:bidi/>` position (silent column reversal), built-in list numbering producing Latin digits, Word template heading colors, font fallback. New `scripts/verify_docx.py` with `--fix`.
- **1.0.0** — initial release: 4 registers + detection procedure, 18 AI-tell
  patterns, paknevis+davat cleanup with frequency-ranked spell-check, RTL
  recipes for docx/pptx/html/xlsx/images, PDF verification, academic + SEO +
  copywriting modules, Vazirmatn/Lalezar bundled. Benchmarked at 100% vs 79%
  (with/without skill) on register, orthography and RTL-structure assertions.

## Credits & license

MIT — see [LICENSE](LICENSE). Fonts under SIL OFL: [Vazirmatn](https://github.com/rastikerdar/vazirmatn)
and the rastikerdar family, [Lalezar](https://github.com/BornaIz/Lalezar) by
Borna Izadpanah. Cleanup toolkit merges [paknevis](https://github.com/afshin-ir/paknevis)
(afshin-ir) and [davat](https://github.com/mh-salari/davat) (mh-salari);
dictionary from [Persian-Words-Database](https://github.com/shahind/Persian-Words-Database).
AI-tell patterns adapted for Persian from Wikipedia's
["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
via the [humanizer](https://github.com/blader/humanizer) skill. E-E-A-T and
quality-gate principles adapted from [claude-seo](https://github.com/AgriciDaniel/claude-seo).

Translation, lexicon, localization and parts of the Word/PDF checks adapted from
[persian-skill](https://github.com/Mojtaba-Alehosseini/persian-skill) by Mojtaba
Alehosseini (MIT) — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Fork contributions: [@areeskandari](https://github.com/areeskandari)
(Academy spelling, plain documentation, locale, market copy, named styles,
translationese checks), [@AlirezaHossaini79](https://github.com/AlirezaHossaini79)
(chat and Markdown bidi procedure), [@h3sam](https://github.com/h3sam)
(coursework, field terminology, Persian page numbers),
[@AlirezaM02](https://github.com/AlirezaM02) (Agent Plugins / Hermes package).

Report writing and the business term bank adapted from
[persian-docx](https://github.com/sadeghr64/persian-docx) by Sadegh Roozmand (MIT);
staged-emphasis patterns from [lahne-man](https://github.com/RezaEsmailGol/lahne-man)
by Reza Esmail Gol, based on Peter Yang's
[No AI Slop](https://github.com/petergyang/no-ai-slop) (MIT).

Code contributors: [@yousefi-abolfazl](https://github.com/yousefi-abolfazl)
(LaTeX → Word OMML equations), [@smrh1379](https://github.com/smrh1379)
(OOXML schema-order fixes in the Word tooling),
[@nimagh-18](https://github.com/nimagh-18) (protected regions in cleanup and
linting, first test suite), [@bbmo9892-cpu](https://github.com/bbmo9892-cpu)
(codepoint handling in the linter),
[@F1uxionF1uent](https://github.com/F1uxionF1uent) (right-to-left output check,
OpenCode plugin, cleanup protection, Word/PDF check fixes, CSS corrections). Bug
reports: [@aliamini587](https://github.com/aliamini587) (mixed-direction lines),
[@azolfagharj](https://github.com/azolfagharj) (HTML tags in cleanup),
[@aminanvary](https://github.com/aminanvary) (unbraced arguments in Word equations,
with the fix), [@hgbeigi](https://github.com/hgbeigi) (thousands separators, PDF
check and console encoding on Windows).

## Sponsor

Thanks to [ParsPack (پارس‌پک)](https://parspack.com/) for supporting this project.
