# Example report — what your agent returns

Every skill in this collection produces findings in the same shape: a one-line **Verdict**, a **PASS/WARN/FAIL** table with evidence, and a **P0 → P2** fix plan with code. Below is a real-format sample (fictional site).

---

# Performance audit — https://shop.example.com/ (2026-12-24)

## Verdict

**FAIL — CrUX mobile SLOW: LCP 4.6 s p75, caused by an unoptimized hero image and 420 KB of render-blocking JS.** Lab agrees (Lighthouse 52/100).

## Scores

| Area | Status |
|---|---|
| Core Web Vitals (field, mobile) | **FAIL** — LCP 4.6 s · INP 310 ms · CLS 0.04 |
| Lab performance | **FAIL** — 52/100 |
| Caching & compression | **WARN** — HTML uncached, JS cached 7 d |
| Payload / render-blocking | **FAIL** — 2 blocking scripts, 420 KB |

## Findings (P0 → P2)

- **P0** — LCP element is `div.hero-bg` set via CSS `background-image` (lab LCP 3.4 s; field 4.6 s) → convert to `<img fetchpriority="high" width="1600" height="900">` with AVIF `<srcset>`, never `loading="lazy"`.
- **P0** — 420 KB of render-blocking JS in `<head>` (tag manager + 3 vendor bundles, no `defer`) → add `defer`, split vendor bundle, drop the unused A/B script (0 experiments running).
- **P1** — `Cache-Control` on `/assets/*` is `max-age=3600` and URLs are unhashed → switch to content-hashed filenames + `max-age=31536000, immutable`.
- **P1** — TTFB 1.1 s (origin) — uncached HTML hits MySQL per request → edge-cache HTML for anonymous traffic (CDN page rule), target < 400 ms.
- **P2** — `webp` served without `Accept`-aware `srcset`; 3 images > 400 KB on the category page → AVIF + explicit dimensions.

## Verification

Re-run after deploy:

```bash
python3 skills/performance-audit/scripts/psi_report.py https://shop.example.com/
```

Lab scores should move immediately; **CrUX field data follows in ~28 days** — state this to stakeholders so nobody panics on day 2.

---

# GEO/AEO audit — https://docs.example.com/ (2026-12-24)

## Verdict

**Citable: 3/7 dimensions — biggest gap: `GPTBot` and `PerplexityBot` are blocked in robots.txt while the client asks to "appear in ChatGPT".**

## Scores

| Dimension | Status | Evidence |
|---|---|---|
| AI crawler policy | **FAIL** | `robots.txt`: `User-agent: GPTBot` → `Disallow: /` |
| llms.txt | **WARN** | 404 |
| Direct answers | **WARN** | 2/6 key questions have answer blocks |
| Statistics & sources | **FAIL** | 0 outbound citations on top page |
| Dates visible | **PASS** | "Updated 2026-12-18" under H1 |
| Author/entity | **WARN** | org schema OK, no named authors |
| Server-rendered text | **PASS** | full text in HTML |

## Findings (P0 → P2)

- **P0** — Retrieval bots blocked (`GPTBot`, `PerplexityBot`) contradicts the stated goal → allow them; keep `CCBot` blocked if training exclusion is desired.
- **P1** — No `llms.txt` → publish the 12-key-page template (see skill reference).
- **P1** — "What is X?" H2s answer in paragraph 4 → move a 40-word definition directly under each H2.
- **P2** — No named authors on docs → add author bio line matching `Article.author` schema.

## 30-day action plan

1. **Week 1:** fix robots.txt · publish llms.txt · add freshness line to top 20 pages
2. **Week 2–3:** answer-block restructure on the 10 highest-impression pages
3. **Week 4:** author bios + `sameAs` entity links · re-audit with `geo-aeo`

---

*Format © [MGH.CO](https://mghdotco.ir) — used by every skill in this repository.*
