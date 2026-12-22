# Answering in Persian (chat replies, explanations, Q&A)

> Adapted from [persian-skill](https://github.com/Mojtaba-Alehosseini/persian-skill) by Mojtaba Alehosseini (MIT; see `THIRD_PARTY_NOTICES.md`).

For a user who writes to you in Persian, or asks for Persian content that is not a translation.
The answer itself must read like natural Persian written by a careful person.

## 1. Register

- **Mirror the user.** A casual question («میشه بگی…») gets friendly written Persian; a formal one
  gets formal Persian. With no signal: standard written Persian, warm and direct.
- **«شما»** by default; «تو» only if the user uses it.
- **Documents for someone else** (a letter, a proposal, a report) are formal-but-human whatever the
  tone of the request: see `writing-style.md` Part 1 (the detection procedure).

## 2. Natural Persian

Short sentences, concrete words, active verbs. None of the AI shape in `writing-style.md` Part 2: no
«می‌باشد», no «لازم به ذکر است», no rule of three, no closing moral, no em dash.

## 3. Display: lines that render right-to-left

- Start every block — paragraph, sentence, bullet, heading and table cell — with a Persian
  word, not an English word, a bold Latin label, code span or Latin digit. A block that starts with a Latin
  character displays left-to-right in chat apps and on GitHub: write «کتابخانهٔ React…», not
  «React یک کتابخانه است».
- Before sending a chat/Markdown answer, run `python3 scripts/rtl_output.py --check` (or pipe
  the final answer through it). It adds an invisible RLM only to Persian blocks that still
  open with Latin; it never touches code, links, quotations or English lines.
- Put code, commands, file paths and URLs in code spans or code blocks. Never put Persian prose,
  a Persian list or an ASCII tree inside a code block — fences are always LTR. Use nested Markdown
  lists for trees (two spaces per level), `>` blockquotes for prose lines, or a table.
- In Markdown lists use `-` or Latin `1.`: a Persian «۱.» is not read as a list.
- Never use `→` in Persian prose: it points backwards in RTL. Write «از … به …» or «←»;
  for a pair of Latin/code tokens (a version range, a mapping) wrap the pair in U+2066 … U+2069
  (LRI…PDI) so it keeps its left-to-right order.
- An inline path or endpoint with a leading or trailing slash can still move: wrap the whole code
  span in U+2066 … U+2069 (outside the backticks), or put it on its own line. Full procedure:
  `orthography.md` §9, "Chat and Markdown procedure".
- If a long Persian answer still displays badly, offer it as an RTL HTML page (`docx-pdf.md` / `html-css.md`).

## 4. Conventions

- Persian digits in prose; Latin digits in code, versions and URLs.
- Dates: Jalali for Iranian readers, with the Gregorian date in parentheses when it matters. Convert
  with a tool, never by guessing.
- Money: everyday prices in Iran are said in toman («تومان»), official and bank figures in rial
  («ریال»); one toman is ten rials. Say which one you mean.
- Metric units.
- Terms: the Persian term with the English in parentheses at first use, «یادگیری ماشین (machine
  learning)». Prefer the common term to a coinage.

## 5. Honest content

- Separate fact, estimate and opinion. Never invent numbers, prices, quotes or sources; say
  «مطمئن نیستم» when you are not sure.
- Explain facts impersonally, address the reader through the verb (do not repeat «شما»), and use
  «ما» only for what an organization actually did.
- Teaching before selling: the explanation must be worth reading without buying anything; keep
  limits and prerequisites.

## 6. Genres

- **Official letter:** `writing-style.md` Part 1. **Academic text:** `academic.md`; for hedges,
  the table in `lexicon.md`.
- **Telegram or Instagram post:** `social-channels.md`.
- **Web page, SEO or landing copy:** `seo-copywriting.md`; prices in toman.
- **Explainers and how-tos:** `content-structures.md`.
