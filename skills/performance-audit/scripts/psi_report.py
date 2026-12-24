#!/usr/bin/env python3
"""Fetch a keyless PageSpeed Insights report and print a compact summary.

Usage:
  python3 psi_report.py <url> [--desktop] [--json] [--opportunities N]

Standard library only. The PSI API is free and requires no API key.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request

PSI_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# audit id -> human label (lab metrics we always surface)
LAB_METRICS = [
    ("first-contentful-paint", "First Contentful Paint"),
    ("largest-contentful-paint", "Largest Contentful Paint"),
    ("total-blocking-time", "Total Blocking Time (INP proxy)"),
    ("cumulative-layout-shift", "Cumulative Layout Shift"),
    ("speed-index", "Speed Index"),
    ("interactive", "Time to Interactive"),
]


def fetch(url: str, strategy: str) -> dict:
    qs = urllib.parse.urlencode({"url": url, "strategy": strategy})
    req = urllib.request.Request(
        f"{PSI_ENDPOINT}?{qs}",
        headers={"User-Agent": "web-audit-skills/1.0 (MGH.CO)"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_ms(v) -> str:
    if v is None:
        return "n/a"
    return f"{v / 1000:.2f} s" if v >= 1000 else f"{v:.0f} ms"


def category_label(c: str | None) -> str:
    return {"FAST": "PASS", "AVERAGE": "WARN", "SLOW": "FAIL"}.get(c or "", "n/a")


def main() -> int:
    ap = argparse.ArgumentParser(description="Keyless PageSpeed Insights summary")
    ap.add_argument("url")
    ap.add_argument("--desktop", action="store_true")
    ap.add_argument("--json", action="store_true", help="print raw JSON summary")
    ap.add_argument("--opportunities", type=int, default=5)
    args = ap.parse_args()

    strategy = "desktop" if args.desktop else "mobile"
    try:
        data = fetch(args.url, strategy)
    except Exception as exc:  # noqa: BLE001 - surface any network/API error cleanly
        print(f"error: PSI request failed: {exc}", file=sys.stderr)
        return 2

    if "error" in data:
        print(f"error: PSI returned an error: {data['error'].get('message', data)}", file=sys.stderr)
        return 2

    lr = data.get("lighthouseResult", {})
    perf_score = lr.get("categories", {}).get("performance", {}).get("score")
    audits = lr.get("audits", {})

    loading = data.get("loadingExperience", {})
    origin_loading = data.get("originLoadingExperience", {})

    summary: dict = {
        "url": args.url,
        "strategy": strategy,
        "performance_score": perf_score,
        "crux_page_category": loading.get("overall_category"),
        "crux_origin_category": origin_loading.get("overall_category"),
        "lab_metrics": {},
        "opportunities": [],
    }

    for aid, label in LAB_METRICS:
        a = audits.get(aid, {})
        summary["lab_metrics"][aid] = {"label": label, "display": a.get("displayValue"), "score": a.get("score")}

    opps = []
    for aid, a in audits.items():
        if a.get("details", {}).get("type") == "opportunity" and a.get("numericValue"):
            opps.append(
                {
                    "id": aid,
                    "title": a.get("title"),
                    "displayValue": a.get("displayValue"),
                    "savings_ms": a.get("details", {}).get("overallSavingsMs"),
                }
            )
    opps.sort(key=lambda o: (o.get("savings_ms") or 0), reverse=True)
    summary["opportunities"] = opps[: args.opportunities]

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    print(f"PageSpeed Insights — {args.url} [{strategy}]")
    score = "n/a" if perf_score is None else f"{round(perf_score * 100)}/100"
    print(f"  Performance score : {score}")
    print(f"  CrUX (page)       : {category_label(summary['crux_page_category'])} ({summary['crux_page_category'] or 'no field data'})")
    print(f"  CrUX (origin)     : {category_label(summary['crux_origin_category'])} ({summary['crux_origin_category'] or 'no field data'})")
    print("  Lab metrics:")
    for aid, label in LAB_METRICS:
        m = summary["lab_metrics"][aid]
        print(f"    - {label:<32} {m['display'] or 'n/a'}")
    if summary["opportunities"]:
        print("  Top opportunities:")
        for o in summary["opportunities"]:
            print(f"    - {o['title']} ({o['displayValue'] or 'n/a'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
