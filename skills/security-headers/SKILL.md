---
name: security-headers
description: Audits HTTP security headers and transport configuration of a URL — HTTPS, HSTS, CSP, X-Content-Type-Options, frame protection, Referrer-Policy, Permissions-Policy, cookie flags, server version leaks, and mixed content — using curl only, returning a PASS/WARN/FAIL report with a ready-to-paste hardened config. Use when the user asks to check security headers, HTTPS/HSTS setup, CSP, clickjacking protection, cookie security, or general web security hardening.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# Security headers audit

One URL in, a hardened header configuration out. Pure `curl` — no scanners, no keys.

## When to use

- "Check the security headers of https://example.com"
- "Is our CSP/HSTS/cookie setup correct?", "harden this site"
- Pre-launch security review alongside the `technical-seo` skill

## Procedure

### Step 1 — Collect headers (HTTP and HTTPS)

```bash
URL="https://example.com/"

# HTTPS behaviour: does http upgrade? does cert chain work?
curl -sI "http://example.com/" | head -5

# Final response headers
curl -sIL -H "Accept-Encoding: identity" "$URL" > /tmp/headers.txt
cat /tmp/headers.txt
```

### Step 2 — Score each control

| Control | PASS | WARN | FAIL |
|---|---|---|---|
| HTTPS | valid cert, all http → 301 https | works but http 200 | no TLS / broken chain |
| HSTS | `Strict-Transport-Security: max-age≥31536000; includeSubDomains` (+preload if ready) | max-age < 1y or missing `includeSubDomains` | absent on an HTTPS site |
| CSP | policy present; at minimum `object-src 'none'; base-uri 'self'; frame-ancestors 'none'` | present but `unsafe-inline` everywhere / report-only only | absent |
| `X-Content-Type-Options` | `nosniff` | — | absent |
| Frame protection | CSP `frame-ancestors` **or** `X-Frame-Options: DENY/SAMEORIGIN` | legacy XFO only (fine) | both absent → clickjacking |
| `Referrer-Policy` | `strict-origin-when-cross-origin` (or stricter) | absent (browser default) | `unsafe-url` |
| `Permissions-Policy` | camera/mic/geolocation explicitly limited | absent | `*` granted to all |
| Cookies | `Secure; HttpOnly; SameSite=Lax` (session: `SameSite=Strict` if tolerable) | missing SameSite | missing Secure or HttpOnly on session cookie |
| Server leaks | no `Server:`/`X-Powered-By:` version detail | generic token | version disclosed (`Apache/2.4.49`, `PHP/8.1.2`) |
| Mixed content | zero http:// subresources on the https page | images only (browser warns) | scripts/xhr over http → FAIL |

```bash
# one-shot extraction
for h in strict-transport-security content-security-policy x-content-type-options \
         x-frame-options referrer-policy permissions-policy cross-origin-opener-policy; do
  printf "%-32s %s\n" "$h:" "$(grep -i "^$h:" /tmp/headers.txt | tail -1 | cut -d' ' -f2- | tr -d '\r')"
done

# version leaks
grep -iE "^(server|x-powered-by|via):" /tmp/headers.txt | tr -d '\r'

# mixed content (fetch page, list insecure subresources)
curl -sL "$URL" | grep -Eo '(src|href)="http://[^"]+"' | sort -u | head
```

### Step 3 — Cookie inspection

```bash
curl -sIL "$URL" | grep -i "^set-cookie:" | tr -d '\r'
```

Session cookie missing `Secure` or `HttpOnly` → **P0**. Missing `SameSite` → P1.

### Step 4 — Produce the fix config

Deliver a paste-ready snippet for the actual stack when detectable (Nginx / Apache / Cloudflare / WordPress):

```nginx
# Nginx reference (adjust CSP to your real script/style origins!)
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
add_header Content-Security-Policy "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
server_tokens off;
```

**CSP rule of rollout:** build the policy in `Content-Security-Policy-Report-Only` with a report endpoint first, inspect violations for 1–2 weeks, then enforce. Never ship `script-src 'unsafe-inline' 'unsafe-evidence'`-by-default as "done" — report it as WARN with a nonces/hashes migration note.

## Report format

```markdown
# Security headers audit — <URL> (<date>)

| Control | Status | Observed |
|---|---|---|
| HTTPS | PASS | TLS1.3, http→301 |
| HSTS | WARN | max-age=86400 … |
| CSP | FAIL | absent |
| … | | |

## Findings (P0 → P2)
- **P0** — session cookie without Secure → …

## Paste-ready config
<nginx / Apache / Cloudflare snippet>
```

## Edge cases

- **CDN in front** → headers may be set at the edge, not origin; fetch both `curl --resolve example.com:443:<origin-ip>` when you control DNS to attribute the layer that must change.
- **Multi-value headers** (several CSP headers) → browsers intersect them; flag duplicates for cleanup.
- **`frame-ancestors` vs `X-Frame-Options`** → prefer CSP; keeping both during migration is fine (WARN, not FAIL).
- **Login/checkout pages** → additionally require `Cache-Control: no-store` on responses containing personal data (P1).

## Resources

- `scripts/check_headers.py` — automated control-by-control checker (text/JSON output)
- `references/headers.md` — per-header reference: purpose, directives, browser support, WordPress/Cloudflare notes
