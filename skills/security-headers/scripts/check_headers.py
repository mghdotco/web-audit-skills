#!/usr/bin/env python3
"""Check HTTP security headers for a URL. curl-free (urllib), stdlib only.

Usage:
  python3 check_headers.py <url> [--json]

Exit codes: 0 = no FAIL, 1 = at least one FAIL, 2 = fetch/usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

UA = "web-audit-skills/1.0 (MGH.CO)"

# name -> (pass_test, warn_test) taking the header value (lowercased, stripped)
def _hsts_ok(v: str) -> bool:
    m = re.search(r"max-age=(\d+)", v)
    return bool(m and int(m.group(1)) >= 31536000 and "includesubdomains" in v)


def _hsts_warn(v: str) -> bool:
    m = re.search(r"max-age=(\d+)", v)
    return bool(m and int(m.group(1)) >= 86400) or "max-age=" in v


def _csp_ok(v: str) -> bool:
    need = ["object-src 'none'", "base-uri 'self'"]
    return all(n in v for n in need) and ("frame-ancestors 'none'" in v or "frame-ancestors 'self'" in v)


def _csp_warn(v: str) -> bool:
    return "default-src" in v or "content-security-policy" in v


def _xfo_ok(v: str) -> bool:
    return v.strip().lower() in ("deny", "sameorigin")


CONTROLS = [
    # (label, header name, pass, warn, severity_if_fail)
    ("HSTS", "strict-transport-security", _hsts_ok, _hsts_warn, "P1"),
    ("CSP", "content-security-policy", _csp_ok, _csp_warn, "P1"),
    ("X-Content-Type-Options", "x-content-type-options", lambda v: v.strip().lower() == "nosniff", lambda v: False, "P1"),
    ("Frame protection", "x-frame-options", _xfo_ok, lambda v: False, "P1"),
    ("Referrer-Policy", "referrer-policy",
     lambda v: v.strip().lower() in ("strict-origin-when-cross-origin", "same-origin", "no-referrer", "strict-origin"),
     lambda v: False, "P2"),
    ("Permissions-Policy", "permissions-policy",
     lambda v: ("camera=()" in v.replace(" ", "")) and ("microphone=()" in v.replace(" ", "")),
     lambda v: len(v.strip()) > 0, "P2"),
    ("COOP", "cross-origin-opener-policy",
     lambda v: v.strip().lower() in ("same-origin", "same-origin-allow-popups"), lambda v: False, "P2"),
]


def fetch(url: str) -> tuple[int, dict[str, str], str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        headers = {k.lower(): v for k, v in resp.headers.items()}
        # note: urllib joins multiple Set-Cookie poorly; capture raw when possible
        raw_set_cookie = resp.headers.get_all("Set-Cookie") if hasattr(resp.headers, "get_all") else []
        body = resp.read(65536).decode("utf-8", errors="ignore")
        if raw_set_cookie:
            headers["set-cookie"] = " || ".join(raw_set_cookie)
        return resp.status, headers, body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    # http→https upgrade check
    upgrade = None
    if url.startswith("http://"):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                upgrade = r.geturl()
        except Exception:  # noqa: BLE001
            upgrade = None

    try:
        status, headers, body = fetch(url)
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 2

    results = []
    fails = 0
    for label, hname, ok, warn, sev in CONTROLS:
        val = headers.get(hname, "")
        if not val and hname == "x-frame-options":
            # frame-ancestors in CSP counts as frame protection
            csp = headers.get("content-security-policy", "").lower()
            if "frame-ancestors" in csp:
                results.append({"control": label, "status": "PASS", "observed": "via CSP frame-ancestors", "severity": ""})
                continue
        if not val:
            status_s, sev_s = ("FAIL", sev) if hname in (
                "strict-transport-security", "content-security-policy",
                "x-content-type-options", "x-frame-options",
            ) else ("WARN", "P2")
        elif ok(val.lower()):
            status_s, sev_s = "PASS", ""
        elif warn(val.lower()):
            status_s, sev_s = "WARN", "P1"
        else:
            status_s, sev_s = "FAIL", sev
        if status_s == "FAIL":
            fails += 1
        results.append({"control": label, "status": status_s, "observed": val[:160], "severity": sev_s})

    # server leaks
    leaks = [h for h in ("server", "x-powered-by") if h in headers and re.search(r"\d", headers[h])]
    results.append({
        "control": "Server version leak",
        "status": "FAIL" if leaks else "PASS",
        "observed": "; ".join(f"{h}: {headers[h]}" for h in leaks) or "none",
        "severity": "P2" if leaks else "",
    })
    if leaks:
        fails += 1

    # cookies
    ck = headers.get("set-cookie", "")
    if ck:
        low = ck.lower()
        problems = []
        if "secure" not in low:
            problems.append("missing Secure")
        if "httponly" not in low:
            problems.append("missing HttpOnly")
        if "samesite" not in low:
            problems.append("missing SameSite")
        results.append({
            "control": "Cookies",
            "status": "FAIL" if ("secure" not in low or "httponly" not in low) else ("WARN" if problems else "PASS"),
            "observed": (", ".join(problems) or "flags OK") + f" — {ck[:100]}",
            "severity": "P0" if ("secure" not in low or "httponly" not in low) else "P1",
        })
        if "secure" not in low or "httponly" not in low:
            fails += 1
    else:
        results.append({"control": "Cookies", "status": "PASS", "observed": "no Set-Cookie on this URL", "severity": ""})

    # mixed content heuristics
    insecure = sorted(set(re.findall(r'(?:src|href)="(http://[^"]+)"', body)))
    mixed = [u for u in insecure if url.startswith("https://") and not u.startswith("http://localhost")]
    results.append({
        "control": "Mixed content",
        "status": "FAIL" if any(re.search(r"\.(js|css)(\?|$)", u) for u in mixed) else ("WARN" if mixed else "PASS"),
        "observed": f"{len(mixed)} insecure subresource(s)" + (f": {mixed[:3]}" if mixed else ""),
        "severity": "P1" if mixed else "",
    })

    if args.json:
        print(json.dumps({"url": url, "http_status": status, "results": results}, indent=2, ensure_ascii=False))
    else:
        print(f"Security headers — {url} (HTTP {status})")
        if upgrade and upgrade.startswith("https://"):
            print(f"  [PASS] http→https upgrade → {upgrade}")
        elif url.startswith("http://"):
            print("  [FAIL] plain HTTP with no observable upgrade")
        for r in results:
            sev = f" ({r['severity']})" if r["severity"] else ""
            print(f"  [{r['status']}]{sev:>7} {r['control']:<24} {r['observed']}")
        print(f"\n{fails} FAIL item(s)")

    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
