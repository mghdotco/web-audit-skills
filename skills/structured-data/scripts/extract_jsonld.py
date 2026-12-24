#!/usr/bin/env python3
"""Extract and validate JSON-LD blocks from a URL (or local HTML file).

Usage:
  python3 extract_jsonld.py <url-or-file> [--json]

Standard library only. Exit codes: 0 = all blocks parse, 1 = findings,
2 = fetch/usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

BLOCK_RE = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.S | re.I,
)

# Baseline required properties per @type (single node, non-@graph)
REQUIRED = {
    "Organization": ["name", "url", "logo"],
    "WebSite": ["name", "url"],
    "BreadcrumbList": ["itemListElement"],
    "Article": ["headline", "image", "datePublished", "author"],
    "NewsArticle": ["headline", "image", "datePublished", "author"],
    "Product": ["name", "image"],
    "FAQPage": ["mainEntity"],
    "LocalBusiness": ["name", "address"],
    "WebPage": [],
}


def load_source(src: str) -> str:
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": "web-audit-skills/1.0 (MGH.CO)"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    with open(src, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def flatten(node) -> list[dict]:
    out: list[dict] = []
    if isinstance(node, list):
        for n in node:
            out.extend(flatten(n))
    elif isinstance(node, dict):
        if "@graph" in node:
            out.extend(flatten(node["@graph"]))
        else:
            out.append(node)
    return out


def check_node(node: dict) -> list[str]:
    problems: list[str] = []
    types = node.get("@type", "")
    if isinstance(types, list):
        types = ",".join(str(t) for t in types)
    t = str(types).split(",")[0].strip()
    for prop in REQUIRED.get(t, []):
        if prop not in node or node[prop] in (None, "", [], {}):
            problems.append(f"missing required property '{prop}'")
    # absolute URL sanity for common URL-ish fields
    for field in ("url", "logo", "image"):
        v = node.get(field)
        val = v.get("@id") if isinstance(v, dict) else v
        if isinstance(val, str) and val.startswith("/"):
            problems.append(f"'{field}' is relative — must be absolute URL")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="http(s) URL or local HTML file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        html = load_source(args.source)
    except Exception as exc:  # noqa: BLE001
        print(f"error: cannot load source: {exc}", file=sys.stderr)
        return 2

    blocks = BLOCK_RE.findall(html)
    results: list[dict] = []
    parse_failures = 0

    for i, raw in enumerate(blocks, 1):
        entry: dict = {"block": i}
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            entry["valid"] = False
            entry["error"] = str(exc)
            parse_failures += 1
            results.append(entry)
            continue
        nodes = flatten(data)
        node_reports = []
        for n in nodes:
            types = n.get("@type", "?")
            if isinstance(types, list):
                types = ",".join(map(str, types))
            probs = check_node(n)
            node_reports.append({"type": types, "@id": n.get("@id"), "problems": probs})
        entry["valid"] = True
        entry["nodes"] = node_reports
        results.append(entry)

    if args.json:
        print(json.dumps({"source": args.source, "blocks": results}, indent=2, ensure_ascii=False))
    else:
        if not blocks:
            print("NO JSON-LD FOUND")
            return 1
        for r in results:
            if not r.get("valid"):
                print(f"[{r['block']}] FAIL invalid JSON: {r.get('error')}")
                continue
            for n in r["nodes"]:
                status = "OK" if not n["problems"] else "WARN"
                print(f"[{r['block']}] {status} @type={n['type']} @id={n.get('@id') or '-'}")
                for p in n["problems"]:
                    print(f"        - {p}")
        print(f"\n{len(blocks)} block(s), {parse_failures} parse failure(s)")

    return 1 if (parse_failures or any(p for r in results if r.get("valid") for n in r["nodes"] for p in n["problems"])) else 0


if __name__ == "__main__":
    sys.exit(main())
