# Security headers — reference

## Strict-Transport-Security (HSTS)

```
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
```

- Browser remembers "this host is HTTPS-only for N seconds" — prevents ssl-strip on first visit after a hit.
- `preload` requires submitting to the HSTS preload list; only after the site is 100% HTTPS (all subdomains!).
- **Gotcha:** test on a staging host first — you cannot easily un-instruct browsers within `max-age`.
- WARN: `max-age` < 31536000 or missing `includeSubDomains`. FAIL: absent on an HTTPS site.

## Content-Security-Policy (CSP)

Directives that matter for a baseline:

| Directive | Baseline value | Why |
|---|---|---|
| `default-src` | `'self'` | fall-back for everything |
| `object-src` | `'none'` | kills Flash/plugin vectors |
| `base-uri` | `'self'` | blocks `<base>` injection |
| `frame-ancestors` | `'none'` (or `'self'`) | modern clickjacking defense |
| `form-action` | `'self'` | forms can't post offsite |
| `script-src` | migrate to nonces/hashes | the real work — no `'unsafe-inline'` in final state |
| `img-src` | `'self' data: https:` | typical allowance |
| `connect-src` | list your APIs | prevents exfiltration to random origins |

Rollout: **Report-Only → collect violations (1–2 weeks) → enforce**. Multiple CSP headers = intersection (be strict but avoid accidental double policies).

Other useful: `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-site`, `X-Permitted-Cross-Domain-Policies: none`.

## X-Content-Type-Options: nosniff

Stops MIME sniffing (e.g. uploaded image interpreted as script). One line, zero risk. Always PASS/FAIL.

## X-Frame-Options vs frame-ancestors

`X-Frame-Options: DENY|SAMEORIGIN` — legacy, still fine. CSP `frame-ancestors` — modern, more flexible (`'none'`, `'self'`, origins). Keep both during migration.

## Referrer-Policy

- `strict-origin-when-cross-origin` — default in modern browsers; safe recommendation.
- `no-referrer` — when URLs contain tokens.
- FAIL only for `unsafe-url` (full URLs cross-origin).

## Permissions-Policy (formerly Feature-Policy)

Explicitly disable what you don't use:

```
Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()
```

WARN when absent; FAIL only if it grants everything implicitly via wildcards.

## Cookies

Session cookie minimum: `Secure; HttpOnly; SameSite=Lax` (Strict for CSRF-paranoid flows; Lax keeps normal navigation working).

```
Set-Cookie: session=…; Path=/; Max-Age=…; Secure; HttpOnly; SameSite=Lax
```

- Missing `Secure` on HTTPS site = P0 (cookie can leak over http).
- Missing `HttpOnly` = P0 (JS can read session → XSS = account takeover).
- Missing `SameSite` = P1 (CSRF exposure; browsers default to Lax now, but be explicit).

## Server leaks

`Server: nginx/1.24.0`, `X-Powered-By: PHP/8.1.2` hand attackers version-matched exploits. Disable tokens (`server_tokens off;` in nginx; `expose_php = Off` in PHP-FPM). P2 — real but low direct risk.

## Stack-specific notes

- **Cloudflare** → Security → Settings → TLS/SSL (Full strict) + Security Headers via Transform Rules / Managed Transforms; CSP via a Transform Rule or the origin.
- **WordPress** → set headers in the host's nginx/Apache config or a tiny mu-plugin; avoid plugins that add 10 header plugins (they fight over duplicates).
- **Apache** → `Header always set …` in `.htaccess` or vhost; mind duplicate headers from multiple `Header set` calls (use `edit`/`append` deliberately).
