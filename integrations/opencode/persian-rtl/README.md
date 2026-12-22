# persian-rtl — OpenCode plugin

A small OpenCode V2 **server plugin** that injects the skill's RTL-output rule
into the system prompt of every session whose latest user message is Persian.
It exists for models that never load the `persian-writing` skill (for example
coding-tuned or smaller models), so a Persian reply still starts each block
with a Persian word.

The rule text lives in the skill, not in the plugin:
[`assets/rtl-output-rule.md`](../../../assets/rtl-output-rule.md). Edit that
file to change the rule; the plugin only reads it.

## Install

1. Copy this folder to `~/.config/opencode/plugins/persian-rtl/`.
2. Set `RULE_PATH` in `index.js` to the absolute path of
   `assets/rtl-output-rule.md` in your installed skill (default:
   `~/.config/opencode/skills/persian-writing/assets/rtl-output-rule.md`).
3. Add the folder to `plugins` in `~/.config/opencode/opencode.json`:

```json
{
  "plugins": ["/home/<you>/.config/opencode/plugins/persian-rtl"]
}
```

OpenCode reloads config and plugins on save; confirm with `opencode api get
/api/plugin` that `persian-rtl` is listed. The plugin registers on the
`context`, `compaction` and `generate` session hooks, adds the rule only for
Persian sessions, and skips it when the `[persian-rtl]` marker is already in
the system prompt.

OpenCode Desktop 2.6+ already lays out Persian-majority blocks right-to-left
even when they open with a Latin name or code span; this plugin covers the
model-behaviour side (leading Persian words), not the renderer.
