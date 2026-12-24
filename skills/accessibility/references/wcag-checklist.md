# WCAG 2.2 AA checklist (mapped to audit findings)

Static = provable from HTML/CSS; Dynamic = needs browser. Report UNVERIFIED when a Dynamic item wasn't tested.

## Perceivable

| SC | Requirement | Static check | Severity |
|---|---|---|---|
| 1.1.1 | Non-text content has alt | every `<img>` has `alt` (or `alt=""` decorative) | P1 |
| 1.2.x | Captions/audio descriptions | media elements present? (note only) | P2 |
| 1.3.1 | Info & relationships semantic | headings not skipped; lists are `<ul>/<ol>`; tables have `<th>`; form `<label for>` | P1 |
| 1.3.2 | Meaningful sequence | DOM order matches visual order (note) | P2 |
| 1.4.1 | Color not sole meaning | links underlined / icons+text (inspect CSS) | P1 |
| 1.4.3 | Contrast 4.5:1 (3:1 large) | compute for key pairs — Dynamic unless tokens given | P0/P1 |
| 1.4.4 | Resize text 200% | no fixed px on body text | P1 |
| 1.4.10 | Reflow at 320px | no horizontal scroll containers (CSS audit) | P1 |
| 1.4.11 | Non-text contrast 3:1 | inputs, icons — Dynamic | P2 |
| 1.4.12 | Text spacing | no `!important` locks on line-height/letter-spacing | P2 |

## Operable

| SC | Requirement | Static check | Severity |
|---|---|---|---|
| 2.1.1 | Keyboard | no `tabindex>0`; no click handlers on non-focusable divs without role+keydown | P0 |
| 2.1.2 | No keyboard trap | Dynamic | P0 (verify) |
| 2.4.1 | Bypass blocks | skip-link to `#main`/`#content` present | P1 |
| 2.4.2 | Page titled | unique `<title>` | P1 |
| 2.4.3 | Focus order | Dynamic | P1 |
| 2.4.4 | Link purpose in context | no bare "click here/more/read more" | P1 |
| 2.4.7 | Visible focus | CSS `:focus` styles exist (grep) | P1 |
| 2.5.1–2.5.8 | Pointer gestures/targets | target sizes ≥24px (CSS); Dynamic for gesture exceptions | P2 |

## Understandable

| SC | Requirement | Static check | Severity |
|---|---|---|---|
| 3.1.1 | Language of page | `<html lang>` valid | P0 |
| 3.1.2 | Language of parts | `lang` on foreign phrases (note) | P2 |
| 3.2.1/2 | No context surprises | `target=_blank` without warning → WARN; onblur auto-submit (note) | P1 |
| 3.3.1/2 | Error identification | server-rendered errors have text+`aria-describedby` (inspect forms) | P1 |
| 3.3.3/4 | Error suggestion / prevention | review forms; Dynamic | P2 |

## Robust

| SC | Requirement | Static check | Severity |
|---|---|---|---|
| 4.1.1 | Parsing | duplicate IDs, valid nesting (heuristic) | P2 |
| 4.1.2 | Name/role/value | interactive elements have accessible name (`aria-label`/`aria-labelledby`/text) | P0 |
| 4.1.3 | Status messages | `aria-live` regions exist for toasts/errors (grep) | P1 |

## Severity shorthand used in reports

- **P0** — page unusable with assistive tech: no lang, unlabelled critical control, keyboard trap (confirmed), contrast <3:1 on body text
- **P1** — major barrier: missing alt, heading chaos, no skip link, vague links, missing focus styles
- **P2** — polish: redundant links, minor target size, optional aria niceties

## Browser pass script (when you have a session)

Record results for: tab through the whole page (order + visible focus), open mobile menu with keyboard only, submit each form empty (error announced?), zoom 200% (no loss), prefers-reduced-motion (animations off), screen-reader smoke test (VoiceOver/NVDA on hero + nav + one form).
