---
name: accessibility
description: Audits a page against WCAG 2.2 AA using static HTML analysis — landmarks, heading order, alt text, form labels, lang, link text, focus styles, ARIA misuse, and tap targets — and returns a PASS/WARN/FAIL report with P0-P2 fixes and corrected code. Use when the user asks to check accessibility, a11y, WCAG compliance, screen reader issues, contrast, alt text, keyboard navigation, or ADA/EN 301 549 readiness.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# Accessibility audit (WCAG 2.2 AA)

Static-first accessibility review: everything provable from the HTML/CSS response is checked mechanically; the few things that need a real browser are listed explicitly so nothing is silently skipped.

## When to use

- "Audit accessibility / WCAG of this URL", "is this ADA compliant?"
- Pre-launch a11y gate, or reviewing a component/template

**Scope honesty:** this skill audits *static* evidence. Interactive checks (keyboard traps, live-region announcements, real screen-reader pass) require a browser session — say which items you could not verify.

## Procedure

### Step 1 — Fetch and frame the document

```bash
URL="https://example.com/page/"
curl -sL "$URL" > /tmp/page.html
```

### Step 2 — Mechanical checks (run as one script)

```bash
python3 - <<'EOF'
import re
h = open('/tmp/page.html', encoding='utf-8', errors='ignore').read()
low = h.lower()

def st(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))

# 1. document language
m = re.search(r'<html[^>]+lang=["\']([a-zA-Z-]+)', h)
st("html[lang] present", bool(m), m.group(1) if m else "missing")

# 2. skip link / landmarks
st("skip-to-content link", 'skip' in low and 'href="#' in low)
for lm in ("main", "nav", "header", "footer"):
    has = f"<{lm}" in low or f"role=\"{lm}\"" in low or f"role='{lm}'" in low
    print(f"{'PASS' if has else 'WARN'}  landmark <{lm}>")

# 3. headings: exactly one H1, no skipped levels
h1 = re.findall(r'<h1[^>]*>', h, re.I)
st("exactly one <h1>", len(h1) == 1, f"found {len(h1)}")
levels = [int(x) for x in re.findall(r'<h([1-6])[^>]*>', h, re.I)]
skips = [(a, b) for a, b in zip(levels, levels[1:]) if b > a + 1]
st("no skipped heading levels", not skips, str(skips[:3]))

# 4. images: alt attribute on every <img>
imgs = re.findall(r'<img[^>]*>', h, re.I)
no_alt = [i for i in imgs if 'alt=' not in i.lower()]
st("all <img> have alt", not no_alt, f"{len(no_alt)}/{len(imgs)} missing")

# 5. form controls labelled
inputs = re.findall(r'<(?:input|select|textarea)[^>]*>', h, re.I)
unlabelled = []
for i in inputs:
    if re.search(r'type=["\'](hidden|submit|button|image)["\']', i, re.I):
        continue
    has_id = re.search(r'id=["\']([^"\']+)', i, re.I)
    has_aria = 'aria-label' in i.lower() or 'aria-labelledby' in i.lower()
    has_title = 'title=' in i.lower()
    if not (has_aria or has_title or (has_id and f'for="{has_id.group(1)}"' in h.replace("'", '"'))):
        unlabelled.append(i[:80])
st("form controls have labels", not unlabelled, f"{len(unlabelled)} suspect")

# 6. links: meaningful text (no bare "click here"/"more"/"read more")
bare = re.findall(r'<a[^>]*>\s*(?:click here|here|read more|more|learn more)\s*</a>', h, re.I)
st("no vague link text", not bare, f"{len(bare)} found")

# 7. new-tab links warn (unexpected context change)
blank = re.findall(r'<a[^>]+target=["\']_blank["\']', h, re.I)
print(f"{'WARN' if blank else 'PASS'}  target=_blank links ({len(blank)}) — require rel=noopener and an accessible warning")

# 8. positive tabindex / role abuse heuristics
st("no positive tabindex", not re.search(r'tabindex=["\'][1-9]', h, re.I))
st("no onclick on non-interactive element without role", not re.search(r'<(?:div|span)[^>]+onclick=', h, re.I))

# 9. viewport: no user-scalable=no (zoom block = fail)
vp = re.search(r'<meta[^>]+name=["\']viewport["\'][^>]+content=["\']([^"\']+)', h, re.I)
zoom_block = vp and ('user-scalable=no' in vp.group(1) or 'maximum-scale=1' in vp.group(1))
st("zoom not disabled", not bool(zoom_block))

# 10. title
st("document has <title>", bool(re.search(r'<title[^>]*>.+?</title>', h, re.S | re.I)))
EOF
```

### Step 3 — Things static analysis cannot prove (verify in browser or declare UNVERIFIED)

- Color contrast ratios (compute manually for text pairs: ≥ 4.5:1 normal, 3:1 large text ≥ 24px/19px-bold)
- Keyboard operability: every interactive element reachable, visible focus ring, no keyboard traps (dialogs, custom menus)
- Focus order follows DOM order; focus moves into/out of modals correctly
- `aria-expanded`/`aria-controls` toggle behavior; accordion state correctness
- Live regions announce async updates (toasts, cart, form errors)
- Motion: `prefers-reduced-motion` respected by animations
- Touch targets ≥ 24×24 CSS px (WCAG 2.2 AA 2.5.8), ≥ 44×44 for primary CTAs (best practice)

### Step 4 — Report

```markdown
# Accessibility audit — <URL> (WCAG 2.2 AA) (<date>)

## Verdict
X PASS / Y WARN / Z FAIL — top risk in one line.

| Check | Status | Evidence / fix |
|---|---|---|
| html[lang] | PASS | lang="fa" |
| Headings | FAIL | 3 × <h1> → keep one, demote others |
| Alt text | FAIL | 12/40 images missing alt |
| … | | |

## Findings (P0 → P2)
- **P0** — unlabelled email input (line …) → add <label for="…"> or aria-label="Email"

## UNVERIFIED (needs browser)
- contrast, keyboard pass, screen reader pass
```

Severity: **P0** = blocks assistive tech entirely (unlabelled critical input, no lang, keyboard trap); **P1** = major barrier (missing alt on meaningful image, heading chaos, contrast fail); **P2** = polish (link text, `rel=noopener` warning).

## Edge cases

- **Decorative images** → `alt=""` is correct, not a failure (the script treats any `alt=` as present; judge semantics yourself).
- **SVG icons** → need `role="img"` + `aria-label` (or `aria-hidden="true"` if decorative).
- **CSS background images conveying text** → flag as WARN (text must be real text).
- **Iframe content** (embeds, payments) → audit the embed's title attribute; note the third-party boundary.

## Resources

- `references/wcag-checklist.md` — the full AA checklist MGH.CO maps findings to (SC numbers included)
