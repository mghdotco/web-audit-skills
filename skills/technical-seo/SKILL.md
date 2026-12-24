---
name: technical-seo
description: Audits technical SEO and indexability of a URL or site — robots.txt, sitemap, canonicals, meta robots, status codes, redirect chains, titles, meta descriptions, headings, hreflang, and mobile viewport — using only curl and returns a PASS/WARN/FAIL report with P0-P2 fixes. Use when the user asks for an SEO audit, to check indexing or crawlability, why a page is not indexed, or to review titles, canonicals, redirects, sitemaps, or robots.txt.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# Technical SEO audit

Decide whether a page **can** be crawled, **will** be indexed, and **looks right** in the SERP — using nothing but `curl`, `grep`, and `python3`.

## When to use

- "Audit the SEO of https://example.com", "why isn't this page indexed?"
- "Check robots.txt / sitemap / canonicals / redirects"
- Pre-launch checklist for a new site or template

This skill covers **technical** SEO. For content/keyword strategy or link building, say so and handle separately.

## Procedure

### Step 1 — Crawl directives

```bash
BASE="https://example.com"

# robots.txt — must exist, must not block the page, should reference the sitemap
curl -s -o /tmp/robots.txt -w "HTTP %{http_code}\n" "$BASE/robots.txt"
grep -i "sitemap:" /tmp/robots.txt || echo "NO SITEMAP DECLARED"

# sitemap — declared and reachable
curl -sI "$BASE/sitemap.xml" | head -1
```

Checks:
- robots.txt returns **200** (never 404, never 5xx; a 404 means "allow all" but is sloppy)
- it does **not** contain `Disallow: /` under a `User-agent: *` (site-wide block = suicide)
- the target URL is not disallowed for Googlebot/Bingbot
- `Sitemap:` line present; sitemap returns 200, is XML, and contains the URL (or its canonical)

### Step 2 — The URL itself

```bash
URL="$BASE/path/"
curl -s -o /tmp/page.html -w "code=%{http_code} redirects=%{num_redirects} final=%{url_effective} time=%{time_total}s\n" -L "$URL"
```

| Result | Verdict |
|---|---|
| 200, final URL == requested URL (modulo trailing slash policy) | PASS |
| 301 → canonical version (www/non-www, http/https, trailing slash) | PASS if intentional & consistent |
| 302/307 on a permanent move | FAIL — search engines keep the old URL indexed |
| 404/410 on a URL that should exist | FAIL |
| 5xx | FAIL — crawl budget & trust damage |
| redirect chain > 1 hop | WARN — flatten to a single 301 |
| `noindex` in response headers or meta | FAIL (unless intentional staging) |

```bash
# indexability signals in parallel
grep -io '<meta name="robots"[^>]*>' /tmp/page.html
curl -sI "$URL" | grep -i "x-robots-tag"
```

### Step 3 — Canonical & alternate tags

```bash
grep -io '<link rel="canonical"[^>]*>' /tmp/page.html
grep -io '<link rel="alternate" hreflang=[^>]*>' /tmp/page.html | head -20
```

- Exactly **one** self-referencing canonical (or a deliberate consolidation target)
- Canonical returns 200 (never 404, never redirect loop)
- Canonical ≠ `noindex` contradiction
- If hreflang exists: every alternate is reciprocal, and includes `x-default`

### Step 4 — SERP essentials

```bash
python3 - <<'EOF'
import re, html
h = open('/tmp/page.html', encoding='utf-8', errors='ignore').read()
t = re.search(r'<title[^>]*>(.*?)</title>', h, re.S|re.I)
d = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', h, re.S|re.I)
h1 = re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S|re.I)
clean = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
print('title       :', clean(t.group(1)) if t else 'MISSING', '| len', len(clean(t.group(1))) if t else 0)
print('description :', (clean(d.group(1))[:160] if d else 'MISSING'), '| len', len(clean(d.group(1))) if d else 0)
print('h1 count    :', len(h1), '->', clean(h1[0])[:100] if h1 else 'MISSING')
print('viewport    :', 'yes' if 'name="viewport"' in h.lower() else 'MISSING')
print('lang attr   :', (re.search(r'<html[^>]+lang=["\']([a-zA-Z-]+)', h) or [None,'MISSING'])[1] if re.search(r'<html[^>]+lang=', h) else 'MISSING')
EOF
```

Targets: title 30–60 chars (≤600 px), meta description 70–160 chars, exactly one H1, viewport present, `<html lang>` set.

### Step 5 — Sitemap coverage & internal signals

- Does the sitemap list **only** 200, indexable, canonical URLs?
- Are lastmod dates real (not all identical)?
- Does the page linked from ≥1 crawlable internal `<a href>`? (orphan check for key pages)
- Structured data presence check → hand off to the `structured-data` skill if JSON-LD exists

## Report format

```markdown
# Technical SEO audit — <URL> (<date>)

## Verdict
Indexable: YES/NO — one line of evidence.

| Check | Status | Evidence |
|---|---|---|
| robots.txt | PASS/WARN/FAIL | … |
| Sitemap | … | … |
| Status & redirects | … | … |
| Canonical | … | … |
| Indexability (meta/X-Robots) | … | … |
| Title / description / H1 | … | … |
| hreflang | … | … |
| Mobile viewport + lang | … | … |

## Findings (P0 → P2)
- **P0** — … → fix …
```

## Severity guide

- **P0** — page cannot be crawled or indexed; wrong canonical; 5xx; accidental `noindex`; robots.txt blocking
- **P1** — missing/duplicate title or description; redirect chains; missing H1; sitemap errors
- **P2** — length polish; trailing-slash consistency; hreflang edge cases

## Edge cases

- **JS-rendered meta tags** → note that you read the raw HTML; recommend the server render titles/canonicals (they must not depend on JS).
- **Pagination / faceted URLs** → check they are canonicalized or `noindex,follow` deliberately; flag infinite crawl spaces.
- **Staging leaking** → `X-Robots-Tag` on the edge (CDN/WAF) can `noindex` even when HTML says index — always check headers too.
- **Soft-404s** → 200 status with "page not found" content: detect by content heuristics and flag as FAIL.

## Resources

- `references/checklist.md` — full 30-point crawl/index checklist used by MGH.CO audits
