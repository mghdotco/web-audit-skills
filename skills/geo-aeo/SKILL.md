---
name: geo-aeo
description: Audits a site's readiness for AI search — GEO (Generative Engine Optimization) and AEO (Answer Engine Optimization) — checking AI crawler access in robots.txt, llms.txt, citable content structure, extractable answers, statistics and sources, schema for machines, and brand entity consistency, then returns a PASS/WARN/FAIL report with P0-P2 fixes. Use when the user asks about appearing in ChatGPT, Perplexity, Google AI Overviews, AI citations, GEO, AEO, llms.txt, or being cited by AI assistants.
license: MIT
metadata:
  author: MGH.CO
  org: https://mghdotco.ir
  version: "1.0"
---

# GEO / AEO audit — readiness for AI search

Search is no longer ten blue links. This skill checks whether **answer engines** (ChatGPT, Perplexity, Google AI Overviews/AI Mode, Gemini, Copilot) can crawl, understand, extract, and *cite* a page.

## When to use

- "Will ChatGPT/Perplexity cite this site?", "are we ready for AI search?"
- "Add GEO", "AEO optimization", "llms.txt", "AI Overviews visibility"
- Anytime `technical-seo` passes but the client asks "why aren't we in AI answers?"

## Procedure

### Step 1 — AI crawler policy

```bash
BASE="https://example.com"
curl -s "$BASE/robots.txt" > /tmp/robots.txt
for bot in GPTBot OAI-SearchBot ChatGPT-User ClaudeBot Claude-Web PerplexityBot Perplexity-User Google-Extended CCBot Bytespider; do
  printf "%-18s " "$bot:"
  awk -v b="User-agent: $bot" 'BEGIN{f=0} tolower($0)==tolower(b){f=1;next} /^User-agent:/{f=0} f&&/^Disallow:/{print $2}' /tmp/robots.txt | tr '\n' ' '
  echo
done
```

Verdict rules:
- **P0 FAIL** — `GPTBot`/`ClaudeBot`/`PerplexityBot` blocked with `Disallow: /` *while the goal is being cited in AI answers* (blocking is fine only if the client explicitly wants AI exclusion)
- **WARN** — `Google-Extended` blocked (hurts AI Overviews training/grounding options, explain the tradeoff), or no policy at all
- **PASS** — AI crawlers allowed; `User-agent: *` sane

### Step 2 — `llms.txt` (the emerging standard)

```bash
curl -s -o /tmp/llms.txt -w "HTTP %{http_code}\n" "$BASE/llms.txt"
head -40 /tmp/llms.txt
```

| State | Status |
|---|---|
| 404 | WARN → missing opportunity (create it) |
| 200, has H1 + short site summary + links to key pages in markdown | PASS |
| 200 but auto-generated link dump / empty stub | WARN → rewrite |
| Exists but robots.txt blocks AI bots anyway | FAIL (contradiction) |

Format to recommend ([llmstxt.org](https://llmstxt.org)):

```markdown
# Example Corp
> One-sentence description of what this site is and who it serves.

## Key pages
- [Pricing](https://example.com/pricing): plans and what's included
- [Docs](https://example.com/docs): technical documentation
```

### Step 3 — Extractability of the page itself

Fetch and judge the **answer blocks** — can a crawler lift a complete answer without rendering JS?

```bash
curl -sL "https://example.com/page/" > /tmp/page.html
python3 - <<'EOF'
import re, html
h = open('/tmp/page.html', encoding='utf-8', errors='ignore').read()
text = html.unescape(re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S|re.I))
text = re.sub(r'<[^>]+>', ' ', text)
text = re.sub(r'\s+', ' ', text)
print('visible text chars:', len(text))
print('has definition pattern (X is / X means):', bool(re.search(r'\b\w+ (is|means|refers to)\b', text, re.I)))
print('has FAQ/question headings:', len(re.findall(r'<h[2-6][^>]*>\s*(what|how|why|when|which|who)\b', h, re.I)))
print('has numbers/stats:', len(re.findall(r'\d+(\.\d+)?%', text)))
print('has outbound source links:', len(re.findall(r'<a[^>]+href="https?://(?!example\.com)', h, re.I)))
EOF
```

Score each dimension (PASS/WARN/FAIL):

1. **Direct answers** — for each key question on the page, is there a 1–3 sentence answer directly under an H2/H3 that restates the question? (Featured-snippet-shaped.)
2. **Self-contained paragraphs** — answers that stand alone without "the above" / "this section" pronouns pointing elsewhere.
3. **Statistics with context** — numbers plus their meaning and time frame ("median LCP of 1.8 s in 2026, n=400 sites"), because engines quote *specifics*.
4. **Citations & sources** — outbound links to primary sources; AI answers favor claim+source pairs.
5. **Entities** — proper nouns defined once (product names, people, standards) with consistent naming across the site.
6. **Freshness signals** — visible `datePublished`/`dateModified` *in content*, not just in JSON-LD; a "last updated" line.
7. **Author/E-E-A-T block** — who wrote it, why they're qualified (bio line), matching `Article.author` schema.

### Step 4 — Machine-readable layer

- Run the `structured-data` skill: `Article`, `FAQPage`, `Organization` (with `sameAs`) are the highest-leverage types for AI understanding.
- `sitemap.xml` lastmod must be honest (engines detect frozen dates).
- Check `hreflang`/`lang` correctness — a Persian page cited as English is a citation-killer.

### Step 5 — Brand entity consistency (one quick sweep)

```bash
# same NAP/name spelling everywhere?
curl -sL "$BASE" | grep -io "example corp\|example corporation\|exampleco" | sort | uniq -c
```

Inconsistent names across site/social/schema → engines merge entities poorly → fewer citations.

## Report format

```markdown
# GEO/AEO audit — <domain> (<date>)

## Verdict
AI-crawlable: YES/NO — citable: 4/7 dimensions — biggest gap: …

| Dimension | Status | Evidence |
|---|---|---|
| AI crawler policy | FAIL | GPTBot: Disallow: / |
| llms.txt | WARN | 404 |
| Direct answers | WARN | 2/6 key questions have answer blocks |
| Statistics & sources | FAIL | no outbound citations |
| … | | |

## Findings (P0 → P2)
- **P0** — GPTBot blocked while chasing AI citations → remove or justify

## 30-day action plan
1. Unblock target crawlers + publish llms.txt (week 1)
2. Restructure top-10 pages with answer blocks (week 2–3)
3. …
```

## Edge cases

- **Client *wants* AI exclusion** (paywalled/regulated content) → invert the rubric: blocking is PASS, and the report shifts to *which* bots are correctly blocked.
- **`llms.txt` for huge programmatic sites** → recommend grouping templates, not thousands of URLs; link to the sitemap instead.
- **JS-only content** → static curl sees nothing: P0 for GEO (engines ground on rendered HTML but extraction is cheaper and more reliable server-side).
- **Perplexity/ChatGPT user-agents** differ from training crawlers — block `ChatGPT-User` kills *live* retrieval even if `GPTBot` training is allowed; evaluate both separately.

## Resources

- `references/llms-and-ai-crawlers.md` — full crawler user-agent table + llms.txt template + answer-block patterns
