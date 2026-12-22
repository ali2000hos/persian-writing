# Persian HTML/CSS: RTL web pages, emails, and HTML→PDF

## The foundation

```html
<!DOCTYPE html>
<html dir="rtl" lang="fa">
```

`dir="rtl"` on `<html>` flips the whole layout: text flows right→left, flex/grid
main axes reverse, tables mirror, list markers move right. Most "RTL bugs" come
from fighting this with hard-coded `left`/`right` afterwards.

## CSS rules

### Use logical properties, not physical

| Physical (breaks RTL) | Logical (RTL-safe) |
|---|---|
| `margin-left` | `margin-inline-start` |
| `padding-right` | `padding-inline-end` |
| `text-align: left` | `text-align: start` |
| `border-left` | `border-inline-start` |
| `left: 0` | `inset-inline-start: 0` |

`text-align: right` is acceptable at the page level for Persian (it equals
`start` under `dir=rtl`), but inside components prefer `start`/`end` so the
component survives reuse.

### Typography

```css
body {
  font-family: "Vazirmatn", "Segoe UI", Tahoma, sans-serif;
  font-size: 17px;          /* Persian reads small — go one step larger */
  line-height: 1.8;         /* 1.6 minimum; Persian clips below that */
  letter-spacing: 0;        /* NEVER track Persian — it breaks letter joins */
}
h1, h2, h3 { line-height: 1.5; font-weight: 700; }  /* real weights, no faux bold */

/* Long URLs, identifiers and Latin tokens overflow narrow RTL cards/columns. */
.prose, .card { overflow-wrap: anywhere; }
.flex-child { min-width: 0; }  /* let flex/grid children actually shrink */
```

A 367px-wide unbreakable token overflows a 320px container unless
`overflow-wrap: anywhere` (or `overflow-wrap: break-word` plus `min-width: 0`
on flex/grid children) is set. Apply it to any prose block that may contain
URLs, code identifiers or long English names.

Display headings: `font-family: "Lalezar"` — one display face per page, max.

### Mixed-direction content (the hard part)

Latin fragments (brand names, URLs, code, phone numbers) inside Persian text
disrupt bidi ordering. Tools:

```html
<!-- isolate an LTR fragment so surrounding punctuation doesn't scramble -->
<p>افزونه <bdi>WooCommerce 9.5</bdi> را نصب کنید.</p>

<!-- force a whole block LTR (code, addresses, phone) -->
<pre dir="ltr">npm install docx</pre>
<span dir="ltr">+98 912 345 6789</span>
```

CSS equivalent: `unicode-bidi: isolate` (default for `<bdi>`).
Fix stray punctuation jumping to the wrong side with `&lrm;`/`&rlm;` marks —
but if you need many of them, wrap the fragment in `<bdi>` instead.

Numbers: use Persian digits ۰-۹ in prose (they inherit RTL correctly).
Keep inputs like phone/URL fields `dir="ltr"` with `text-align: start`.

### Layout mirroring

- Flex/grid auto-mirror under `dir=rtl` — write `flex-direction: row` and let
  the browser flip it. Don't write `row-reverse` to "fix" RTL; that double-flips.
- Icons with direction (arrows, chevrons, back buttons): mirror with
  `.icon-arrow:dir(rtl) { transform: scaleX(-1); }`. `:dir(rtl)` matches the
  element's own direction, so an icon inside a nested `<section lang="en"
  dir="ltr">` stays unflipped. Avoid `[dir="rtl"] .icon-arrow`: it matches
  every descendant of the RTL root, including icons in nested LTR/English
  sections. Symmetric icons stay. (Tailwind's `rtl:` variant compiles to
  `:where([dir=rtl], [dir=rtl] *)`, so it has the same descendant leak —
  for icons or components that can sit inside an LTR island, use a plain
  `:dir(rtl)` rule or key off the component's own `dir`.)
- Shadows/border-radius asymmetries: use logical values or mirror per-dir.
- Carousels/sliders: reverse advance direction; "next" points left in RTL.

### Lists and tables

```css
ul, ol { padding-inline-start: 1.5em; }   /* not padding-left */
```
Ordered lists: browsers render Latin digits by default. Use
`list-style-type: persian` — Chromium renders Persian digits (۴۵۶) for it.
Do **not** use `arabic-indic` for Persian: it renders Arabic-Indic digits
(٤٥٦), the wrong numeral set for Persian. Where `persian` is unsupported, <!-- fa-lint-ignore -->
generate markers manually with Persian digits.

Tables under `dir=rtl` mirror automatically: first `<th>` renders rightmost. ✓

## App UI: React / Tailwind

Wrapping an English UI in `dir="rtl"` doesn't make it Persian. Set `lang="fa"
dir="rtl"` once on `<html>`, then:

| Breaks in RTL | Use |
|---|---|
| `ml-*` / `mr-*`, `pl-*` / `pr-*` | `ms-*` / `me-*`, `ps-*` / `pe-*` |
| `left-*` / `right-*` | `start-*` / `end-*` |
| `text-left` / `text-right` | `text-start` / `text-end` |
| `border-l` / `rounded-l-*` | `border-s` / `rounded-s-*` |
| `space-x-*` | `gap-*` |
| `flex-row-reverse` to "fix" order | remove it: flex and grid already follow the document direction |

- Directional icons flip: a "next" or "continue" chevron points left; search,
  trash and other non-directional icons don't.
- Inputs for phone, OTP, Sheba, card, email, URL and code are `dir="ltr"` on
  the control inside the RTL form (`iran-forms.md`).
- `letter-spacing: 0` on Persian: no `tracking-*` classes, no `uppercase`
  (it only touches the Latin words next to it). Truncate with `line-clamp`,
  never by slicing the string (it cuts letters mid-join).
- Numeric table columns: `tabular-nums`, aligned to the start like the rest of
  the table; convert digits at the display layer, keep Latin digits in values,
  JSON and URLs.
- Dialogs, drawers, menus and tooltips rendered in a **portal** outside the
  app's RTL subtree (directly under `<body>`) do not inherit the app's
  direction: they inherit `lang="en" dir="ltr"` from `<html>` and render
  left-to-right. Set `dir="rtl" lang="fa"` on the portal root itself (or
  render the portal inside the RTL subtree) and re-apply logical classes there.
- Drawers and sheets open from the start (right) edge; enter animations move
  from the start edge.
- iOS zooms on focus below 16px: Persian inputs need at least 16px anyway.
- Visible strings, `aria-label`s and error messages in Persian
  (`localization.md` §8); props, identifiers and file names stay English.

## Persian web fonts

See fonts.md for the catalog. Online: Google Fonts serves Vazirmatn and Lalezar:

```html
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@100..900&family=Lalezar&display=swap" rel="stylesheet">
```

Offline / HTML→PDF / email: embed local files from `assets/fonts/` via
`@font-face`. Never rely on system fonts for Persian — Windows falls back to
Segoe UI (passable), macOS to Geeza Pro (wrong flavor), Linux to DejaVu (broken).

## HTML email

Email clients strip `<style>` unpredictably:
- `dir="rtl"` attribute on every structural `<table>`, `<td>`, `<div>` — not CSS.
- Inline styles only: `style="font-family:Tahoma,Arial; text-align:right; direction:rtl"`.
- Web fonts don't load in most clients → Tahoma is the classic Persian-safe
  email font stack.
- Test: Gmail web strips `<head>` styles; Outlook desktop ignores web fonts.

## HTML→PDF (weasyprint / headless Chrome)

The pagination principles from docx-pdf.md, in CSS:

```css
@page { size: A4; margin: 2cm; }
h1, h2, h3, h4 { break-after: avoid; }        /* no orphan headings */
.card, .price-box, figure { break-inside: avoid; }  /* no split cards */
p { orphans: 2; widows: 2; }                   /* no lonely lines */
.divider-page { break-before: page; break-after: page; }
```

- weasyprint honors `break-*` well and embeds @font-face fonts — good default.
- Headless Chrome (`--print-to-pdf`) also works; ensure fonts are installed
  (`bash scripts/install_fonts.sh`) or referenced via @font-face with absolute
  paths.
- Verify the output exactly like a docx-derived PDF:
  `python3 scripts/verify_pdf.py out.pdf --expect-font Vazirmatn`.

## Pre-delivery checklist

1. `<html dir="rtl" lang="fa">` present; portals/dialogs outside it carry their own `dir`/`lang`.
2. No physical left/right properties that fight RTL (grep for `margin-left`,
   `text-align: left`, `padding-right` and justify each hit).
3. `letter-spacing` nowhere on Persian text; `overflow-wrap: anywhere` on prose
   that can contain long URLs or identifiers.
4. Latin fragments wrapped in `<bdi>`/`dir="ltr"`; directional icons use
   `:dir(rtl)`, not `[dir="rtl"] .icon`.
5. Persian digits in prose; `list-style-type: persian` for ordered lists;
   `persian_cleanup.py --edit` + `fa_lint.py --check` on the text content.
6. Fonts load (DevTools → Network, or pdffonts on the exported PDF).
7. If printed/PDF: break rules applied, then verify_pdf.py.
