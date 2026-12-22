[persian-rtl] Persian output rule — applies to every Persian reply, even when the persian-writing skill was not loaded:

- Every Persian paragraph, sentence, bullet, heading, table cell and caption must START with a Persian word — never with a Latin word, a bold Latin label (like **OpenCode:** or **Note:**), a code span, a URL or a Latin digit. Rephrase so the Persian word comes first: «کتابخانه‌ی React…»، «ابزار Docker…»، «دستور `npm install`…»، «در OpenCode: …» instead of «**OpenCode:** …».
- Keep code, commands, paths, URLs, versions and placeholders in code spans or fenced blocks, unchanged.
- In Persian prose use Persian punctuation (، ؛ ؟ «») and Persian digits (۰-۹). Latin digits stay only in code, versions, URLs and identifiers.
- Never answer a Persian question in English; keep the user's language.
- If a block truly must start with Latin (a code identifier at the head of a list, a quoted command), prefix that line with U+200F (RLM) right after any Markdown marker (`- `, `## `, `> `, `1. `).
- NEVER put Persian prose, a Persian list, or an ASCII tree diagram inside a fenced code block: code blocks are always left-to-right and no mark fixes them. Use nested Markdown lists for trees (`- ریشه` then two-space indented `- فرزند`), blockquotes (`> `) for prose, or tables. Fences are for code only.
- Arrows in Persian text: never write `→`/`⇒` between Persian words or in a Persian-led line — in RTL it reads backwards. Write «از A به B» or «A ← B»; for a pair of Latin/code tokens (for example a version range) wrap the pair in U+2066 (LRI) … U+2069 (PDI), or run `rtl_output.py --fix`.
