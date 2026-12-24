# Technical SEO — full checklist (30 points)

Used by MGH.CO in production audits. Each item → PASS / WARN / FAIL with one line of evidence.

## Crawlability (1–8)

1. `robots.txt` returns 200 at the root
2. No global `Disallow: /` for `User-agent: *`
3. Target URLs not disallowed for Googlebot / Bingbot
4. `Sitemap:` declared in robots.txt
5. Sitemap URL returns 200 and is valid XML
6. No rogue `noindex` in `X-Robots-Tag` HTTP header
7. No rogue `<meta name="robots" content="noindex">`
8. Crawl budget not wasted: parameter/facet URLs canonicalized or noindexed

## Status & redirects (9–13)

9. URL returns 200
10. Permanent moves use 301 (never 302/307)
11. Redirect chains ≤ 1 hop (A → B, not A → B → C → D)
12. No redirect loops
13. Custom 404 page returns real 404 status (not soft-404/200)

## Canonical & duplication (14–18)

14. Exactly one canonical tag
15. Self-canonical (or deliberate consolidation) — and the canonical is indexable itself
16. Protocol/host variants (http/https, www/non-www) 301 to the canonical host
17. Trailing-slash policy consistent site-wide
18. UTM/parameter variants canonicalize to the clean URL

## On-page SERP signals (19–24)

19. `<title>` present, unique, 30–60 chars
20. Meta description present, unique, 70–160 chars
21. Exactly one `<h1>`, matching search intent
22. Heading hierarchy not skipped (H2/H3 under H1)
23. `<html lang>` matches content language
24. Viewport meta present (mobile-first indexing)

## International & discovery (25–30)

25. hreflang (if used) reciprocal, valid ISO codes, includes `x-default`
26. Sitemap contains only 200 + indexable + canonical URLs
27. `lastmod` values are real and varied
28. Page reachable via crawlable internal `<a href>` (not JS-only)
29. Breadcrumb + Organization/WebSite JSON-LD present (hand off to `structured-data`)
30. Page loads a meaningful HTML body without JS (SSR/prerender for key landings)
