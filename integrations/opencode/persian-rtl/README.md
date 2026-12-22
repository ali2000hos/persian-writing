# persian-rtl: OpenCode plugin

A small server plugin for OpenCode 2. While the user is writing Persian, it adds
a short rule to the system prompt so that replies display right-to-left, also
with models that did not load the `persian-writing` skill. English sessions are
not changed.

The rule text is [`assets/rtl-output-rule.md`](../../../assets/rtl-output-rule.md).
Edit that file to change it.

## Install

If the whole package is on your machine, point OpenCode at this folder in
`~/.config/opencode/opencode.json`:

```json
{
  "plugins": ["/absolute/path/to/persian-writing/integrations/opencode/persian-rtl"]
}
```

Or copy the folder to `~/.config/opencode/plugins/persian-rtl/`, which OpenCode
loads by itself (no config entry needed). A copied plugin looks for the rule in
`~/.config/opencode/skills/persian-writing/` and `~/.claude/skills/persian-writing/`.
For any other location, set `PERSIAN_RTL_RULE` to the full path of
`rtl-output-rule.md`. Without the file, a one-line version of the rule is used.

It does not run in OpenCode 1, which has a different plugin API.
