<div align="center">

<img src="https://mghdotco.ir/assets/images/apple-touch-icon.png" width="96" alt="MGH.CO logo" />

# Web Audit Skills for AI Agents

**Give your coding agent the judgment of a senior web auditor — performance, technical SEO, structured data, accessibility, security, GEO/AEO, and WordPress — with zero installs, zero API keys, and one consistent report format.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-spec%20compliant-8A2BE2)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-C9A227.svg)](LICENSE)
[![Validation](https://img.shields.io/badge/SKILL.md-validated%20in%20CI-brightgreen)](.github/workflows/validate.yml)
[![Zero dependencies](https://img.shields.io/badge/dependencies-zero-1a7f37)](skills/)
[![Built by MGH.CO](https://img.shields.io/badge/built%20by-MGH.CO-0b1220?logo=github&labelColor=0b1220)](https://mghdotco.ir)

**Built & maintained by [MGH.CO](https://mghdotco.ir) — the digital engineering agency behind [mghdotco.ir](https://mghdotco.ir)**

</div>

---

## Why this exists

Your agent can write code — but can it **audit**? Most "audit" skills are demos that need Lighthouse installed, a paid API, or a browser MCP that breaks in CI. These skills work with what every agent already has: **`curl` and `python3`**.

Every skill:

- ✅ Follows the official **[Agent Skills specification](https://agentskills.io/specification)** — one `SKILL.md`, validated in CI
- ✅ Runs with **stdlib Python + curl only** — no pip install, no npm, no API key (PageSpeed Insights used keyless)
- ✅ Produces the **same report format** every time: `PASS / WARN / FAIL` tables + `P0 → P2` fix plan
- ✅ Ships **paste-ready fixes** (nginx snippets, corrected JSON-LD, WP hardening steps) — not vague advice
- ✅ Keeps `SKILL.md` lean and puts depth in `references/` (progressive disclosure, < 500 lines each)

## The skills

| Skill | What your agent will do | Use when you say… |
|---|---|---|
| [`performance-audit`](skills/performance-audit/) | Core Web Vitals via **keyless PageSpeed Insights API** + curl checks; grades LCP/INP/CLS/TTFB with field-vs-lab discipline | *"audit the speed of this site"*, *"fix Core Web Vitals"* |
| [`technical-seo`](skills/technical-seo/) | robots.txt, sitemaps, canonicals, indexability, redirects, titles — 30-point crawl/index checklist | *"SEO audit"*, *"why isn't this page indexed?"* |
| [`structured-data`](skills/structured-data/) | Extracts & validates JSON-LD: syntax, required props per type, `@id` graph integrity; returns corrected code | *"validate our schema"*, *"rich results not showing"* |
| [`accessibility`](skills/accessibility/) | WCAG 2.2 AA static analysis: lang, headings, alt, labels, focus, ARIA misuse — with honest UNVERIFIED list | *"check accessibility / WCAG"* |
| [`security-headers`](skills/security-headers/) | HTTPS, HSTS, CSP, cookies, frame protection, leaks, mixed content → paste-ready hardening config | *"check security headers"*, *"harden this site"* |
| [`geo-aeo`](skills/geo-aeo/) | **AI-search readiness**: AI crawlers in robots.txt, `llms.txt`, citable answer blocks, statistics+sources, entity consistency | *"will ChatGPT cite us?"*, *"GEO / AEO / AI Overviews"* |
| [`wordpress-audit`](skills/wordpress-audit/) | WP fingerprinting, xmlrpc/users/readme exposure, plugin inventory, debug.log leaks, hardening checklist | *"audit this WordPress site"* |

> **The differentiators:** a real `geo-aeo` skill (AI answer engines) and a real `wordpress-audit` skill (40% of the web) — neither exists in other skill collections — plus a strict zero-dependency rule so every skill runs anywhere your agent runs.

## Install

### One command (Claude Code · Codex · Cursor · Copilot · VS Code)

```bash
npx skills add mghdotco/web-audit-skills
```

### Manual — project-level

```bash
git clone https://github.com/mghdotco/web-audit-skills.git
mkdir -p .claude/skills .agents/skills
cp -r web-audit-skills/skills/* .claude/skills/   # Claude Code
cp -r web-audit-skills/skills/* .agents/skills/   # Codex · Cursor · VS Code · Copilot
```

### Manual — personal (all projects)

```bash
cp -r web-audit-skills/skills/* ~/.claude/skills/     # Claude Code
cp -r web-audit-skills/skills/* ~/.agents/skills/     # Codex & friends
```

## Usage — just ask your agent

```text
Audit https://example.com with the performance and technical-seo skills.
```

```text
Use geo-aeo to check whether ChatGPT and Perplexity can cite our docs,
then give me a 30-day action plan.
```

```text
Run wordpress-audit on https://shop.example.com and fix the P0 findings
in our nginx config.
```

Every skill returns the same shape:

```markdown
## Verdict          ← one line, evidence-backed
| Check | Status | Evidence |   ← PASS / WARN / FAIL
## Findings (P0 → P2)          ← prioritized, with the number that proves it
## Paste-ready fix              ← code/config you can apply immediately
```

See a full example: [`examples/sample-audit-report.md`](examples/sample-audit-report.md)

## Example run

```bash
$ python3 skills/security-headers/scripts/check_headers.py https://example.com

Security headers — https://example.com/ (HTTP 200)
  [PASS]  HSTS max-age=31536000; includeSubDomains
  [FAIL]  (P1) CSP                      — absent
  [PASS]  X-Content-Type-Options        — nosniff
  [WARN]  (P1) Referrer-Policy          — absent
  …

$ python3 skills/performance-audit/scripts/psi_report.py https://example.com

PageSpeed Insights — https://example.com/ [mobile]
  Performance score : 64/100
  CrUX (page)       : FAIL (SLOW)
  Lab metrics:
    - Largest Contentful Paint          4.10 s
    - Cumulative Layout Shift           0.18
```

## Repository layout

```
web-audit-skills/
├── skills/                      # one folder per skill (the install unit)
│   └── <skill>/
│       ├── SKILL.md             # frontmatter + workflow (< 500 lines)
│       ├── references/          # deep checklists, loaded on demand
│       └── scripts/             # stdlib-only helpers (curl/urllib)
├── scripts/validate.py          # spec validator run in CI
├── examples/sample-audit-report.md
└── .github/workflows/validate.yml
```

## Who is MGH.CO

<div align="center">

[**MGH.CO**](https://mghdotco.ir) is a digital engineering agency specializing in **custom web development (PHP/WordPress), technical SEO, Core Web Vitals engineering, and GEO/AEO optimization for AI search**.

These skills are the same methodology our team runs in production client audits — turned into instructions any coding agent can follow.

**[🌐 mghdotco.ir](https://mghdotco.ir) · [🔧 Free site audit tool](https://mghdotco.ir/audit/) · [📊 SEO services](https://mghdotco.ir/seo-site/) · [🛠 Web design services](https://mghdotco.ir/tarahi-site/)**

</div>

## Contributing

PRs welcome — read [CONTRIBUTING.md](CONTRIBUTING.md). Every push runs `scripts/validate.py` against the [Agent Skills spec](https://agentskills.io/specification).

## License

[MIT](LICENSE) © MGH.CO ([mghdotco.ir](https://mghdotco.ir))

---

<div align="center">

**Star the repo if your agent's audits got better** ⭐ — it helps others find these skills.

</div>
