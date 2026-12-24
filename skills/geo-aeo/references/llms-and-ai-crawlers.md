# AI crawlers, llms.txt, and answer-block patterns

## Crawler user-agents

| User-agent | Who | Purpose | Typical robots.txt token |
|---|---|---|---|
| `GPTBot` | OpenAI | training crawl | `User-agent: GPTBot` |
| `OAI-SearchBot` | OpenAI | search indexing (ChatGPT search) | `OAI-SearchBot` |
| `ChatGPT-User` | OpenAI | live retrieval on user request | `ChatGPT-User` |
| `ClaudeBot` / `Claude-Web` | Anthropic | training + grounding | `ClaudeBot` |
| `anthropic-ai` | Anthropic | product use | `anthropic-ai` |
| `PerplexityBot` | Perplexity | indexing | `PerplexityBot` |
| `Perplexity-User` | Perplexity | live fetch | `Perplexity-User` |
| `Google-Extended` | Google | Gemini training/grounding (not a crawl for AI Overviews) | `Google-Extended` |
| `Googlebot` | Google | search — controls AI Overviews inclusion indirectly | `Googlebot` |
| `CCBot` | Common Crawl | open dataset | `CCBot` |
| `Bytespider` | ByteDance | training | `Bytespider` |
| `Applebot-Extended` | Apple | Apple Intelligence training | `Applebot-Extended` |

Reading the table:

- **Being cited in ChatGPT search** requires `OAI-SearchBot` + `ChatGPT-User` allowed (and Google search for AI Overviews: `Googlebot`).
- **Training inclusion** (`GPTBot`, `ClaudeBot`, `Google-Extended`) is a business decision — surface it as an explicit client choice, never silently.
- Blocking `Googlebot` blocks AI Overviews by definition.

## llms.txt template (llmstxt.org convention)

```markdown
# <Site name>
> <One sentence: what the site is, who it serves, what makes it authoritative.>

## <Topic / product area>
- [<Page title>](<absolute URL>): <one-line summary an LLM can use to decide relevance>
- [<Docs>](https://example.com/docs): <summary>

## Optional sections
- [Pricing](...): ...
- [Contact](...): ...
```

Rules of thumb:

- Markdown only, absolute URLs, one line per link — quality over quantity (10–50 key pages, not a sitemap dump).
- Keep it updated with `lastmod`-worthy changes; a stale llms.txt is worse than none.
- Link it from `robots.txt` as a comment: `# See https://example.com/llms.txt for site summary`.

## Answer-block patterns that get extracted

Engines lift passages that are **self-contained, specific, and attributed**:

1. **Definition first** — `<h2>What is X?</h2>` immediately followed by: "X is a …" (25–60 words), not a story that buries the definition in paragraph 4.
2. **Question → answer pairs** — H2/H3 phrased as the query itself; answer in the first sentence.
3. **Numbers with context** — "median LCP 1.8 s (p75, mobile, 2026, n=400 sites)" beats "fast".
4. **Claim → source** — every non-obvious statistic gets an outbound link to the primary source.
5. **Tables and lists** — comparisons ("A vs B", "pricing tiers") are extracted verbatim from `<table>`/`<ul>`.
6. **Named entities defined once** — first mention: "MGH.CO (mghdotco.ir), a digital engineering agency in Tehran…" — consistent across site, schema `sameAs`, and social profiles.
7. **Freshness line** — visible "Last updated: 2026-12-24" under the H1.

## Quick scoring rubric (use in the report)

| Dimension | PASS | WARN | FAIL |
|---|---|---|---|
| AI crawlers allowed (for citation goal) | all retrieval bots allowed | training bots blocked only | retrieval bots blocked |
| llms.txt | 200 + curated | 200 stub / auto dump | 404 |
| Answer blocks | every key H2 has a direct answer | partial | buried / JS-only |
| Statistics + sources | numbers cited with links | numbers, no sources | vague claims |
| Dates visible | published + updated in content | JSON-LD only | none |
| Author/entity | named author + org consistency | org only | anonymous |
| Server-rendered text | full text in HTML | partial hydration | empty shell |
