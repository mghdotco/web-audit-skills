---
name: structured-data
description: Extracts, validates, and audits JSON-LD structured data on a page — syntax, required properties per type (Organization, WebSite, BreadcrumbList, Article, Product, FAQPage, LocalBusiness), @id graph integrity, and Google rich-result requirements — and returns a PASS/WARN/FAIL report with exact code fixes. Use when the user asks about schema markup, structured data, JSON-LD, rich results, rich snippets, FAQ schema, breadcrumbs schema, or validator errors.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# Structured data audit

Find every JSON-LD block on a page, prove it parses, check it against the **required properties** for its type, and hand back corrected code.

## When to use

- "Validate/audit the schema markup on this URL"
- "Why don't we get rich results / FAQ snippets / breadcrumbs?"
- "Is our Organization/Product/Article JSON-LD correct?"

## Procedure

### Step 1 — Extract all JSON-LD

```bash
URL="https://example.com/page/"
curl -sL "$URL" > /tmp/page.html

python3 - <<'EOF'
import json, re, sys
html = open('/tmp/page.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I)
if not blocks:
    print("NO JSON-LD FOUND"); sys.exit(0)
for i, b in enumerate(blocks, 1):
    try:
        data = json.loads(b)
        items = data if isinstance(data, list) else [data]
        for it in items:
            if isinstance(it, dict) and '@graph' in it:
                items2 = it['@graph']
            else:
                items2 = items
            for x in items2:
                if isinstance(x, dict):
                    print(f"[{i}] OK  @type={x.get('@type','?')}  @id={x.get('@id','-')}")
    except json.JSONDecodeError as e:
        print(f"[{i}] FAIL invalid JSON: {e}")
EOF
```

- **Zero blocks** → status: WARN (opportunity missed) or FAIL on pages where the type matters (home = Organization, articles = Article, products = Product).
- **Invalid JSON** → P0: print the parse error with line/column and fix the source.

### Step 2 — Validate each type's required properties

| @type | Required (baseline) | High-value optional |
|---|---|---|
| `Organization` (+`@id` on home) | `name`, `url`, `logo` | `sameAs`, `contactPoint`, `address`, `founder` |
| `WebSite` | `name`, `url` | `potentialAction` (SearchAction — only if site search exists) |
| `BreadcrumbList` | `itemListElement` ≥2 with `position`, `name`, `item` | — |
| `Article`/`NewsArticle` | `headline`, `image`, `datePublished`, `author.name` | `dateModified`, `publisher` |
| `Product` | `name`, `image` | `offers` (price, priceCurrency, availability), `aggregateRating` (real ratings only!) |
| `FAQPage` | `mainEntity` ≥2 Q&A pairs | — (Google restricts FAQ rich results to authoritative sites — still useful for AI answers) |
| `LocalBusiness` | `name`, `address`, `geo` (or `url` for reach) | `openingHoursSpecification`, `telephone` |
| `WebPage` | `@id` + `isPartOf` graph | `breadcrumb`, `primaryImageOfPage` |

Checks beyond presence:

1. **Graph integrity** — child nodes (`logo`, `author`, `breadcrumb`, `mainEntity`) resolve via `@id` to real nodes in the same `@graph` (no dangling `@id` references).
2. **Dates ISO-8601** — `2026-12-24` or full offset; never `24/12/2026`.
3. **URLs absolute** — `https://…`, never `/logo.png`.
4. **Images ≥ 1200 px wide** for Article/Product (per Google minimums; report the actual size when determinable).
5. **No markup for invisible content** — FAQ answers must be visible on the page (and vice versa: visible Q&A should be marked up).
6. **Rating integrity** — `aggregateRating` only if real reviews exist on-page; fake markup is a manual action.
7. **Duplicates** — same `@type`+`@id` twice → merge.

### Step 3 — Cross-check with the visible page

```bash
# does the visible H1/headline match the schema headline?
grep -io '<h1[^>]*>.*</h1>' /tmp/page.html | head -1
# are FAQ questions in schema actually in the HTML?
grep -c "faq" /tmp/page.html
```

Mismatch between markup and visible content → P1 ("markup must mirror the page").

### Step 4 — Report

```markdown
# Structured data audit — <URL> (<date>)

## Verdict
N blocks found (types: …) — valid/invalid — eligible rich results: …

| Block | Type | Syntax | Required props | Graph | Status |
|---|---|---|---|---|---|
| 1 | Organization | OK | logo ✓ sameAs ✗ | OK | WARN |
| 2 | BreadcrumbList | OK | ✓ | dangling @id | FAIL |

## Findings (P0 → P2)
- **P0** — block 2: `item[1].item` points to missing `@id` → add node or use absolute URL
- **P1** — Organization missing `logo` (absolute URL, ≥112×112)
…

## Corrected code
Paste-ready JSON-LD for every failing block.
```

## Edge cases

- **`@graph` vs top-level array** — both legal; normalize mentally to a flat node list before checking references.
- **JSON-LD inside comments or `<!-- -->` templates** — extract only real `<script type="application/ld+json">` tags.
- **CMS injected duplicates** (SEO plugin + theme both output Organization) — dedupe, keep one canonical node with stable `@id`.
- **AMP pages** — validate the AMP URL's markup, and ensure canonical points back to the normal URL.

## Resources

- `references/schema-types.md` — required/optional property tables with example snippets for the 8 common types
- `scripts/extract_jsonld.py` — standalone extractor/validator (JSON or text output)
