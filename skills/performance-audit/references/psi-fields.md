# PSI response — where to read what

`GET https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<URL>&strategy=mobile`

No API key. ~10–30 s response. Rate limits are generous but do not parallel-fire dozens of requests.

## Key JSON paths

| What | Path | Notes |
|---|---|---|
| Performance score (0–1) | `lighthouseResult.categories.performance.score` | Lab only — never present it as "user experience" |
| Field category (this URL) | `loadingExperience.overall_category` | `FAST` / `AVERAGE` / `SLOW` |
| Field metrics (this URL) | `loadingExperience.metrics.<METRIC_ID>.percentile` | e.g. `LARGEST_CONTENTFUL_PAINT_MS`, `CUMULATIVE_LAYOUT_SHIFT_QUANTILE`, `INTERACTION_TO_NEXT_PAINT_MS` |
| Field (whole origin) | `originLoadingExperience.overall_category` | Useful when the URL itself lacks samples |
| Lighthouse audits map | `lighthouseResult.audits` | keyed by audit id |
| Lab LCP | `lighthouseResult.audits.largest-contentful-paint.numericValue` | milliseconds |
| Lab TBT | `lighthouseResult.audits.total-blocking-time.numericValue` | ms — proxy for INP in lab |
| Lab CLS | `lighthouseResult.audits.cumulative-layout-shift.numericValue` | unitless |
| TTFB | `lighthouseResult.audits.time-to-first-byte.numericValue` | ms |
| Opportunities | `lighthouseResult.audits.*` where `details.type == "opportunity"` | sort by `details.overallSavingsMs` |
| Diagnostics list | `lighthouseResult.audits` with `scoreDisplayMode == "informative"` | e.g. render-blocking resources |
| Final URL (after redirects) | `lighthouseResult.finalUrl` | redirect chain hint |
| Fetch time | `lighthouseResult.fetchTime` | ISO timestamp |

## Field metric ID cheat-sheet

- `FIRST_CONTENTFUL_PAINT_MS`
- `LARGEST_CONTENTFUL_PAINT_MS`
- `CUMULATIVE_LAYOUT_SHIFT_QUANTILE` (percentile × 0.01 = CLS)
- `INTERACTION_TO_NEXT_PAINT_MS`
- `FIRST_INPUT_DELAY_MS` (legacy, replaced by INP)
- `EXPERIMENTAL_TIME_TO_FIRST_BYTE`

Percentiles: p75 is what CrUX reports and what Core Web Vitals thresholds are judged against.

## Errors you may see

| Error | Meaning | Action |
|---|---|---|
| `LighthouseRequestedTimeout` | Page too slow/heavy for the run | Retry once; then fall back to curl checks |
| `400 invalid` | URL malformed or non-http(s) | Ensure scheme, no spaces |
| `503` | PSI backend busy | Wait 10 s, retry once |
| `429 Too Many Requests` | Keyless quota temporarily exhausted (shared IP) | Wait 10–60 min, retry; meanwhile grade with curl checks + any available field data |
| empty `loadingExperience` | Not enough CrUX samples | Grade lab-only, state it in the report |
