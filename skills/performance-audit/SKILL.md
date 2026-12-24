---
name: performance-audit
description: Audits website loading performance and Core Web Vitals (LCP, INP, CLS, TTFB) with the free keyless PageSpeed Insights API plus curl-based checks, then returns a PASS/WARN/FAIL report and a P0-P2 fix plan. Use when the user asks to audit, measure, diagnose, or improve site speed, page performance, Core Web Vitals, PageSpeed, Lighthouse score, slow loading, or bad CWV field data.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# Performance audit

Make any page measurable in under a minute with nothing but `curl`, `python3`, and the **free, keyless PageSpeed Insights (PSI) API**. No Lighthouse install, no npm, no API key.

## When to use

- "Audit the speed of https://example.com"
- "Why is LCP bad on this page?", "fix Core Web Vitals", "PageSpeed score is low"
- Before/after measurement for a performance change

For whole-site (multi-page) work, audit the 3–5 most important URLs: home, a key landing page, a key article/product page.

## Procedure

### Step 1 — Run PageSpeed Insights (mobile strategy first)

```bash
URL="https://example.com/"
curl -s "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=${URL}&strategy=mobile" > /tmp/psi.json
```

Or use the bundled helper (prints a compact summary + opportunities):

```bash
python3 scripts/psi_report.py "$URL"            # mobile (default)
python3 scripts/psi_report.py "$URL" --desktop  # desktop
```

The response takes 10–30 s. If it returns an error field, retry once, then continue with Step 2 only.

### Step 2 — Read the three data layers

1. **Field data (CrUX)** — `loadingExperience.overall_category` and `originLoadingExperience`: what *real users* experience. This outranks lab data in every judgment call.
2. **Lab data** — `lighthouseResult.audits`: `first-contentful-paint`, `largest-contentful-paint`, `total-blocking-time` (INP proxy), `cumulative-layout-shift`, `speed-index`, `interactive`.
3. **Opportunities & diagnostics** — `lighthouseResult.audits` entries with `details.type === "opportunity"` sorted by `numericValue` savings.

### Step 3 — Cheap independent checks (curl)

```bash
# Compression
curl -sI -H "Accept-Encoding: gzip, br" "$URL" | grep -i content-encoding

# Cache headers for static assets
curl -sI "https://example.com/assets/app.css" | grep -i cache-control

# HTML size (uncompressed source)
curl -s "$URL" | wc -c

# Count blocking <script>/<link> in head (heuristic)
curl -s "$URL" | python3 -c "import sys,re; h=sys.stdin.read().split('</head>')[0]; print('scripts:', len(re.findall(r'<script(?![^>]*type=.application/json.)[^>]*src=', h)), 'render-blocking css:', len(re.findall(r'<link[^>]*rel=.stylesheet.[^>]*>', h)))"
```

### Step 4 — Grade and prioritize

Score each area `PASS` / `WARN` / `FAIL` against the thresholds below, then write remediation items as P0/P1/P2.

## Thresholds

| Metric | PASS (good) | WARN | FAIL (poor) |
|---|---|---|---|
| LCP (field or lab) | ≤ 2.5 s | ≤ 4.0 s | > 4.0 s |
| INP (field; TBT as lab proxy) | ≤ 200 ms | ≤ 500 ms | > 500 ms |
| CLS | ≤ 0.1 | ≤ 0.25 | > 0.25 |
| TTFB | ≤ 800 ms | ≤ 1.8 s | > 1.8 s |
| Lighthouse performance | ≥ 90 | 50–89 | < 50 |
| HTML document size | ≤ 100 KB | ≤ 250 KB | > 250 KB |
| Static assets cached | `max-age ≥ 7d` immutable | some caching | no caching |

## Report format

```markdown
# Performance audit — <URL> (<date>)

## Verdict
One line: field data category (e.g. "CrUX: FAIL — LCP 4.6 s mobile") + top cause.

## Scores
| Area | Status |
|---|---|
| Core Web Vitals (field) | PASS/WARN/FAIL |
| Lab performance | PASS/WARN/FAIL |
| Caching & compression | PASS/WARN/FAIL |
| Payload / render-blocking | PASS/WARN/FAIL |

## Findings (P0 → P2)
- **P0** — <finding, with the number that proves it> → <specific fix>
- **P1** — …

## Verification
How to re-measure after fixes (same PSI command; expect CrUX to move in ~28 days).
```

## Fix playbooks (most common causes)

- **LCP is an image** → add `fetchpriority="high"` + explicit `width`/`height`, serve AVIF/WebP in `<srcset>`, preload only if the LCP URL is known early, never lazy-load the LCP image.
- **LCP is text** → ensure the font isn't invisible: `font-display: swap` (or `optional`), preload the primary font, inline critical CSS.
- **High INP/TBT** → split long tasks: defer non-critical JS (`defer`), remove unused third-party tags, break up long tasks with `scheduler.postTask`/`setTimeout`, audit tag manager.
- **CLS** → reserve space for images/ads/embeds with `width`/`height` or `aspect-ratio`; never inject banners above existing content; font fallback metric override.
- **Slow TTFB** → page/cache in front of the app, CDN for HTML, avoid per-request heavy queries; check the server is not throttling the PSI/crawler user agent.
- **No caching / no compression** → set `Cache-Control: public, max-age=31536000, immutable` on hashed assets, enable `gzip`/`brotli` at the CDN, strip query strings from static URLs only if they never change.

## Edge cases

- **PSI returns `LighthouseRequestedTimeout`** → retry once with `&strategy=mobile`; if it still fails, report lab data as unavailable and lean on curl checks + field data from the `loadingExperience` block.
- **PSI returns `429`** → the keyless quota on this IP is temporarily exhausted; wait 10–60 min and retry, and continue the audit with curl checks so the report is never blocked on quota.
- **Field data missing** → the URL lacks CrUX coverage (low traffic). Say so explicitly; grade on lab data and mark the verdict "lab only".
- **SPA with no server-rendered HTML** → document that first-paint depends on JS; recommend prerendering/SSR for landing pages.
- **Different mobile vs desktop verdicts** → always report mobile first (CrUX mobile is the ranking-relevant view), desktop second.

## Resources

- `scripts/psi_report.py` — keyless PSI fetch + compact report (mobile/desktop, JSON or text)
- `references/psi-fields.md` — exact JSON paths inside the PSI response
