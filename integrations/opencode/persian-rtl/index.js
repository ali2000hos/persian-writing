// OpenCode 2 server plugin: adds the short right-to-left output rule to the
// system prompt while the user is writing Persian, for sessions in which the
// persian-writing skill was not loaded. The rule text is read from the skill.
import { Plugin } from "@opencode/plugin"
import { existsSync, readFileSync } from "node:fs"
import { homedir } from "node:os"
import { join } from "node:path"
import { fileURLToPath } from "node:url"

const MARK = "[persian-rtl]"
const RULE_FILE = "assets/rtl-output-rule.md"
const FALLBACK = `${MARK} When you answer in Persian, start every paragraph, bullet, heading and table cell with a Persian word, use Persian punctuation and digits in prose, and keep code and URLs unchanged.`

function loadRule() {
  const candidates = [
    process.env.PERSIAN_RTL_RULE,
    fileURLToPath(new URL(`../../../${RULE_FILE}`, import.meta.url)), // run from inside the skill
    join(homedir(), ".config/opencode/skills/persian-writing", RULE_FILE),
    join(homedir(), ".claude/skills/persian-writing", RULE_FILE),
  ]
  const path = candidates.find((p) => p && existsSync(p))
  return path ? readFileSync(path, "utf8").trim() : FALLBACK
}

// The last two user messages: a short «ok» after a Persian question keeps the rule.
function writesPersian(messages) {
  return messages
    .filter((m) => m.role === "user")
    .slice(-2)
    .some((m) => m.content.some((part) => part.type === "text" && /[\u0621-\u06d3]/.test(part.text)))
}

export default Plugin.define({
  id: "persian-rtl",
  async setup(ctx) {
    const rule = loadRule()
    const addRule = (event) => {
      if (!writesPersian(event.messages)) return
      if (event.system.some((part) => part.text.includes(MARK))) return
      event.system.push({ type: "text", text: rule })
    }
    await ctx.session.hook("context", addRule)
    await ctx.session.hook("generate", addRule)
  },
})
