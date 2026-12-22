// Thin injector: keeps the Persian RTL-output rule in every request when the
// user writes in Persian, for models that did not load the persian-writing
// skill. The rule text itself lives in the skill (single source of truth).
import { Plugin } from "@opencode/plugin"
import { readFileSync } from "node:fs"

const RULE_PATH =
  process.env.PERSIAN_RTL_RULE ||
  `${process.env.HOME}/.config/opencode/skills/persian-writing/assets/rtl-output-rule.md`
const MARK = "[persian-rtl]"
const FALLBACK = MARK + " Every Persian paragraph, bullet, heading, table cell and caption must start with a Persian word (not Latin, a code span, URL or Latin digit); keep code/URLs unchanged; use Persian punctuation and digits in prose."

function rule() {
  try {
    return readFileSync(RULE_PATH, "utf8").trim()
  } catch {
    return FALLBACK
  }
}

function hasPersian(messages) {
  // Look at the latest user message (and the one before it): once the user
  // writes Persian, the rule stays for the reply; English-only sessions pay
  // no tokens.
  let seen = 0
  for (let i = messages.length - 1; i >= 0 && seen < 2; i--) {
    const m = messages[i]
    if (!m || m.role !== "user") continue
    seen++
    const parts = Array.isArray(m.content) ? m.content : []
    const text = parts.map((p) => (p && typeof p.text === "string" ? p.text : "")).join("\n")
    if (/[\u0600-\u06FF]/.test(text)) return true
  }
  return false
}

export default Plugin.define({
  id: "persian-rtl",
  async setup(ctx) {
    const hook = (event) => {
      if (!event || !Array.isArray(event.messages) || !hasPersian(event.messages)) return
      if (!Array.isArray(event.system)) return
      if (event.system.some((p) => p && typeof p.text === "string" && p.text.includes(MARK))) return
      event.system.push({ type: "text", text: rule() })
    }
    await ctx.session.hook("context", hook)
    await ctx.session.hook("compaction", hook)
    await ctx.session.hook("generate", hook)
  },
})
