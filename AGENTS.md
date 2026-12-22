# AGENTS.md

Guidance for ANY AI agent (Claude, Codex, Cursor, Gemini-based agents, Warp,
OpenCode, custom LLM harnesses...) using or maintaining this package. Nothing
here is specific to one vendor: the skill is Markdown instructions + optional
Python scripts (stdlib only).

## What this package is

A complete toolkit for producing professional Persian (Farsi) output:
natural human-sounding prose in the correct register, correct orthography
(ZWNJ, Persian digits/punctuation), correct right-to-left documents
(Word/PDF/PowerPoint/HTML/Excel/images), Persian SEO writing and copywriting,
plus deterministic scripts for cleanup, spell-check, linting, and PDF
verification. Bundled Vazirmatn and Lalezar fonts (SIL OFL).

## How an agent should use it

1. Read `SKILL.md` first — it is the entry point and source of truth. Its
   routing table says which file in `references/` to read for the task at
   hand. Do not skip register detection (writing-style.md, Part 1).
2. If you can execute code: use the scripts —
   `scripts/persian_cleanup.py --edit` (fix), `scripts/fa_lint.py --check`
   (lint), `scripts/verify_pdf.py` (PDF QA), `scripts/install_fonts.sh`
   (before any PDF conversion). Python 3.8+, standard library only.
3. If you can NOT execute code (chat-only environment): every rule the
   scripts enforce is also stated in prose in `references/orthography.md`
   and `references/writing-style.md` — apply them manually. A fully inlined
   single-file version for paste/upload use is at
   `universal/persian-writing-universal.md` (regenerate with
   `scripts/build_universal.py`).
4. Fonts: reference by family name (`Vazirmatn`, `Lalezar`); files live in
   `assets/fonts/`. Install them into the OS/font cache before rendering
   PDFs or images, or output silently falls back to broken glyphs.

## Layout

- `SKILL.md` — entry point (YAML frontmatter + core rules + routing)
- `references/` — depth: writing-style, orthography, translation,
  translation-fa-en, chat-answers, lexicon, localization, styles,
  imla-academy, neutral-documentation, locale, market-copy, iran-forms,
  reports, academic,
  seo-copywriting, fonts, docx-pdf, pptx, html-css, format-skills-fa,
  cleanup/ (paknevis+davat docs)
- `scripts/` — persian_cleanup.py, fa_lint.py, rtl_output.py, verify_docx.py, verify_pdf.py,
  lookup.py (+ data/*.tsv), docx_rtl.py, latex_to_omml.py, iran_ids.py,
  update_toc.py, compare_docx.py,
  install_fonts.sh, download_fonts.py, build_universal.py
- `portable/` — short system prompt for custom-instruction fields
- `assets/` — fonts/ (TTFs), persian_words.txt (453K-word frequency
  dictionary for spell-check), rtl-output-rule.md (rule text for the OpenCode
  plugin)
- `integrations/opencode/persian-rtl/` — optional OpenCode 2 plugin
- `universal/` — generated single-file edition for chat-only AIs
- `.claude-plugin/` — optional Claude Code plugin manifests
- `evals/` — test prompts for regression-testing the skill

## Maintenance contract

- `SKILL.md` and the references must not contradict each other; SKILL.md
  summarizes, references specify.
- After editing SKILL.md or any reference, regenerate the universal file:
  `python3 scripts/build_universal.py`.
- Bump the version in all FIVE places together, or they drift apart:
  `SKILL.md` frontmatter (`version:`), `.claude-plugin/plugin.json` and the
  root `plugin.json` (`"version"`), `scripts/persian_cleanup.py`
  (`__version__`), and the Version history list in `README.md`
  (`scripts/check_version.py --set X.Y.Z` writes the first four; run
  `scripts/check_version.py` to verify).
- `skills/persian-writing/` is the Agent Plugins v1 / Claude Code plugin view
  of the skill: symlinks to the real files. Never put copies there.
- Keep wording harness-neutral; name specific tools as examples, not limits.
- Translation rules in `references/translation.md` keep stable P-numbers:
  never renumber or reuse them; add new ones at the end of their section.
  Term banks (`scripts/data/*.tsv`) have five tab-separated columns: EN, FA,
  SENSE, NOTE, MATCH — keep every entry's SENSE.
- Keep the package brand-free: no company names, no real client stats,
  placeholder colors only.
- Run `python3 scripts/fa_lint.py --check` on any Persian example text you
  add to the docs — the skill must pass its own linter.
- When documentation intentionally shows an invalid Persian form, mark it with
  `<!-- fa-lint-ignore-next-line -->`, or wrap a whole table of wrong/right
  examples in `<!-- fa-lint-ignore-start -->` … `<!-- fa-lint-ignore-end -->`.
  `--fix` restores suppressed lines, so error examples survive a fix pass.
- The linter must not report Unicode codepoint notation (`U+06CC`, `U+200C`,
  `U+066A`) as Latin digits, and `convert_digits` must not rewrite it. The
  notation can appear glued to Markdown punctuation or inside a table cell, so
  detection has to work mid-token.
- Persian rules apply to Persian prose. The docs are bilingual: em dashes and
  Latin commas are flagged only between two Persian words, so English sentences
  that quote a Persian term stay correct English. If a rule fires on correct
  English, scope the rule — do not rewrite the English.
- One dictionary. `assets/persian_words.txt` is the only copy; scripts locate
  it through `persian_cleanup.resolve_dictionary_path()`, which also honours
  the `PERSIAN_WORDS` environment variable. Never add a second copy to make an
  import path work.
- Standard library only, and no packaging layer (`pyproject.toml`, `src/`).
  See CONTRIBUTING.md for why.
