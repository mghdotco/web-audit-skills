# WordPress hardening checklist (30 items)

Black-box items are checkable with curl from outside; server items go to the client's wp-admin/hosting checklist.

## Exposure (black-box, 1–12)

1. `generator` meta does not disclose core version — FAIL if present
2. Asset `?ver=` params do not expose core/plugin versions (or are meaningless hashes)
3. `/readme.html` returns 404/403 — FAIL if 200
4. `/?author=1` does not redirect to an author slug — FAIL if it leaks usernames
5. `/wp-json/wp/v2/users` does not list users unauthenticated — FAIL if it does (or has only `id`/`name`, never `slug`/`email`)
6. `xmlrpc.php` disabled or WAF-blocked — FAIL if `system.listMethods` responds
7. `/wp-login.php` protected (WAF rate-limit / geo / IP allowlist) — WARN if wide open
8. `/wp-content/debug.log` not readable — FAIL (P0) if 200
9. Directory listing off for `/wp-content/uploads/` and plugin dirs
10. No `wp-config.php.bak`, `.git`, `dump.sql`, `error_log` readable (HEAD-probe)
11. `wp-content/uploads/` does not execute PHP (verify: upload a `.php` test only on staging!)
12. REST API exposes no sensitive routes unauthenticated (`/wp-json/` index reviewed)

## Transport & headers (13–17)

13. All traffic HTTPS with redirect from HTTP (P0 if not)
14. HSTS present (hand off detail to `security-headers`)
15. Admin over HTTPS only; `FORCE_SSL_ADMIN` true (server-side)
16. Cookies: `wordpress_logged_in_*` has `Secure; HttpOnly; SameSite`
17. `wp-admin` responses `Cache-Control: private/no-store`

## Core hygiene (server-side checklist, 18–24)

18. Core, theme, plugins on current versions; auto-updates enabled for minor releases
19. `DISALLOW_FILE_EDIT` true in `wp-config.php`
20. `WP_DEBUG` false, `WP_DEBUG_DISPLAY` false, `WP_DEBUG_LOG` off or outside web root
21. Default table prefix `wp_` changed (only matters once an SQLi exists — still standard hygiene)
22. File permissions: files 644, dirs 755, no world-writable
23. Only necessary users; admins use unique strong passwords + 2FA; no `admin` username
24. Roles audited; subscribers cannot edit; `wp-admin` limited by role plugin if exposed

## Plugins & content (25–30)

25. Inventory every active plugin from HTML/asset fingerprints; no abandoned plugins (no release in 12+ months)
26. Remove unused plugins/themes (attack surface even inactive — especially on shared hosting)
27. Nulled/pirated themes replaced (backdoor risk) — flag `envato`/crack-style slugs
28. File-manager / "upload anything" plugins absent or strictly restricted
29. Backup strategy: offsite backups + tested restore (ask client; P1 if none)
30. Security plugin or edge WAF present for login brute-force + malware scanning

## Severity mapping

- **P0**: 8, 13, or any directly readable secret/log; active backdoor indicators
- **P1**: 5, 6, 7, 9, 10, 25–27, 29
- **P2**: 1, 2, 3, 4, 11–12, 18–28 hygiene items
