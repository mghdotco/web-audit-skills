---
name: wordpress-audit
description: Audits a WordPress site for security and health — detects WordPress, leaks (version, users, xmlrpc), exposed endpoints (wp-json, wp-login, readme), plugin/theme inventory, update status, and common hardening gaps — using curl only, returning a PASS/WARN/FAIL report with a prioritized hardening plan. Use when the user asks to audit, check, or harden a WordPress site, review wp-login/xmlrpc/wp-json exposure, enumerate plugins, or run a WP security/health check.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# WordPress audit

A curl-only health & exposure check for WordPress sites — the stack MGH.CO builds and maintains in production.

## When to use

- "Audit/harden this WordPress site", "is wp-login exposed?", "which plugins are they running?"
- Pre-launch review or periodic security hygiene pass (pair with `security-headers`)

**Scope note:** this detects *exposure and hygiene* from the outside (black-box). It cannot confirm whether installed versions are patched — treat version hits as "inventory leads" and verify in `wp-admin` / hosting.

## Procedure

### Step 1 — Confirm WordPress & fingerprint

```bash
BASE="https://example.com"

curl -sL "$BASE/" > /tmp/home.html
# markers
grep -io 'wp-content/\|wp-includes/\|generator[^>]*WordPress[^<]*' /tmp/home.html | sort -u | head
curl -sI "$BASE/wp-login.php" | head -1
curl -s -o /dev/null -w "wp-json: %{http_code}\n" "$BASE/wp-json/"
```

Not WordPress → stop and hand off to the general skills.

### Step 2 — Exposure checks

| Check | Command | FAIL if |
|---|---|---|
| Version in meta | `grep -io 'generator[^>]*WordPress [0-9.]*' /tmp/home.html` | version string present (remove or keep patched & current) |
| Version in assets | `grep -o 'wp-includes/js/wp-embed.min.js?ver=[0-9.]*' /tmp/home.html` | tells attackers exact core version |
| `readme.html` | `curl -sI $BASE/readme.html` | 200 (returns version) |
| User enumeration | `curl -sI "$BASE/?author=1"` | 301/302 to `/author/<name>/` (leaks usernames) |
| REST users API | `curl -s "$BASE/wp-json/wp/v2/users"` | returns user list (names/logins) |
| xmlrpc.php | `curl -s -d '<?xml version="1.0"?><methodCall><methodName>system.listMethods</methodName></methodCall>' $BASE/xmlrpc.php` | 200 with methods → brute-force/pingback vector |
| wp-login exposure | `curl -sI $BASE/wp-login.php` | 200 on a hardened site (restrict by policy/geo/WAF) |
| Directory listing | `curl -sI $BASE/wp-content/uploads/` | 200 with HTML index |
| Backup/sql files | probe `wp-config.php.bak`, `.git`, `dump.sql` (HEAD only) | any 200 |

```bash
# compact run
for p in readme.html wp-config.php.bak .git/HEAD dump.sql wp-content/debug.log; do
  printf "%-24s " "$p"; curl -s -o /dev/null -w "%{http_code}\n" -I "$BASE/$p"
done
```

`wp-content/debug.log` 200 → **P0** (stack traces, paths, sometimes secrets).

### Step 3 — Plugin & theme inventory (leads for update audit)

```bash
grep -Eo 'wp-content/(plugins|themes)/[a-z0-9_-]+' /tmp/home.html | sort -u
# also catch CSS/JS version params
grep -Eo 'wp-content/plugins/[a-z0-9_-]+[^"']*ver=[0-9.]+' /tmp/home.html | sort -u
```

- List every plugin/theme slug found; if `ver=` versions are visible, record them.
- Flag **known-risky categories** by slug: page builders with active CVE history, SEO plugins exposing sitemaps to unauth users, "file manager" plugins, nulled/null themes (slugs like `envato`, `themeforest` nulled packs), unused sliders.
- Same plugin on many pages + old `ver` → ask the owner to confirm updates.

### Step 4 — Transport & login hygiene

```bash
# force-HTTPS + HSTS (or defer to security-headers skill)
curl -sI "http://$BASE_HOST/" | head -3
```

- WP_HOME/ADMIN over http → P0
- No rate limiting / WAF on `/wp-login.php` → P1 (recommend limit-login-attempts style control or edge WAF)
- `DISALLOW_FILE_EDIT` and automatic updates status can only be checked server-side → list as "verify in wp-admin" checklist items.

### Step 5 — Report

```markdown
# WordPress audit — <domain> (<date>)

## Verdict
WP <version-if-found> — exposure score: X FAIL / Y WARN — top risk: …

| Check | Status | Evidence |
|---|---|---|
| Fingerprint | PASS | wp-content markers |
| xmlrpc.php | FAIL | 200, 40+ methods |
| REST users | FAIL | 2 users leaked |
| … | | |

## Findings (P0 → P2)
- **P0** — debug.log publicly readable → move outside web root / disable WP_DEBUG_LOG in production

## Verify-in-wp-admin checklist
- [ ] Core/theme/plugins updated; auto-updates enabled for minors
- [ ] DISALLOW_FILE_EDIT true; file perms 644/755; non-default table prefix
- [ ] 2FA on admin accounts; roles audited
```

Severity: **P0** = directly exploitable or leaking secrets/credentials; **P1** = reconnaissance aid (versions, users, xmlrpc, login exposure); **P2** = hygiene.

## Edge cases

- **Headless WP / decoupled frontends** → wp-content markers may be absent on the frontend; probe `wp-json` and `/wp-admin/` directly before concluding "not WordPress".
- **Behind Cloudflare WAF** → xmlrpc/wp-login probes may be pre-blocked (403 from CF): report as "protected by edge rule", still WARN to verify it's intentional.
- **Multi-site** → inventory per site path (`/site2/`), and check `BLOG_ID` leaks in HTML.
- **Cannot verify server-side config** → never claim "updates are missing"; state what the *outside* evidence shows and give the internal checklist.

## Resources

- `references/wp-checklist.md` — the full hardening checklist (30 items) MGH.CO runs on client sites
