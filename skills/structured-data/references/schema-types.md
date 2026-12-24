# Schema.org types — required properties & snippets

Google's rich-result requirements are the de-facto bar. Always mirror the visible page (markup ≠ content = manual action risk).

## Organization (home page)

Required: `name`, `url`, `logo` (absolute URL, ≥112×112 recommended).

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "@id": "https://example.com/#organization",
  "name": "Example Corp",
  "url": "https://example.com/",
  "logo": { "@type": "ImageObject", "url": "https://example.com/logo.png", "width": 512, "height": 512 },
  "sameAs": ["https://x.com/example", "https://www.linkedin.com/company/example"]
}
```

`sameAs` is the highest-value optional: it feeds the knowledge panel / entity merging.

## WebSite

```json
{ "@context": "https://schema.org", "@type": "WebSite",
  "@id": "https://example.com/#website", "url": "https://example.com/",
  "name": "Example Corp", "publisher": { "@id": "https://example.com/#organization" } }
```

SearchAction only if a real search results page exists (`?q={search_term_string}`).

## BreadcrumbList

Required: `itemListElement` with `position`, `name`, `item` (absolute URL).

```json
{ "@context": "https://schema.org", "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://example.com/" },
    { "@type": "ListItem", "position": 2, "name": "Blog", "item": "https://example.com/blog/" },
    { "@type": "ListItem", "position": 3, "name": "Post title" } ] }
```

Last item often omits `item` (current page) — acceptable.

## Article / NewsArticle

Required: `headline`, `image` (≥1200px wide recommended), `datePublished` (ISO-8601), `author.name`.

```json
{ "@context": "https://schema.org", "@type": "Article",
  "headline": "…", "image": ["https://example.com/img.jpg"],
  "datePublished": "2026-12-24T09:00:00+03:30", "dateModified": "2026-12-24T11:00:00+03:30",
  "author": { "@type": "Person", "name": "Jane Doe", "url": "https://example.com/author/jane/" },
  "publisher": { "@id": "https://example.com/#organization" },
  "mainEntityOfPage": { "@type": "WebPage", "@id": "https://example.com/post/" } }
```

## Product

Required: `name`, `image`. Rich results need `offers` (price, priceCurrency, availability) and optionally `aggregateRating` — **only with real reviews present on-page**.

```json
{ "@context": "https://schema.org", "@type": "Product",
  "name": "…", "image": "https://example.com/p.jpg", "sku": "SKU-1",
  "offers": { "@type": "Offer", "price": "49.00", "priceCurrency": "USD",
              "availability": "https://schema.org/InStock", "url": "https://example.com/p/" },
  "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.7", "reviewCount": "123" } }
```

## FAQPage

Required: `mainEntity` — array of `Question` → `acceptedAnswer` pairs; **answers must be visible on the page**.

Google restricts FAQ rich results to authoritative sites, but FAQPage markup still helps AI answers extract Q&A — keep it, just don't promise blue-link snippets.

## LocalBusiness

Required: `name`, `address` (PostalAddress), plus `geo` or `url` for reachability. Add `openingHoursSpecification`, `telephone`, `priceRange`.

## WebPage (+ graph glue)

```json
{ "@context": "https://schema.org", "@type": "WebPage",
  "@id": "https://example.com/page/#webpage", "url": "https://example.com/page/",
  "name": "…", "isPartOf": { "@id": "https://example.com/#website" },
  "breadcrumb": { "@id": "https://example.com/page/#breadcrumb" },
  "primaryImageOfPage": { "@id": "https://example.com/page/#primaryimage" } }
```

## Graph hygiene rules

1. One stable `@id` per entity; reference with `{"@id": …}` instead of duplicating nodes.
2. Dangling `@id` (points to a node that doesn't exist) → FAIL.
3. Duplicate identical nodes (SEO plugin + theme) → merge.
4. Dates ISO-8601 with offset; URLs absolute; logos/images absolute.
5. `@type` arrays (`["Article","BlogPosting"]`) are legal — pick the most specific single type for clarity.

## Where markup must appear

- Home: Organization + WebSite (same graph)
- Breadcrumbs: every page with a hierarchy (mirror visible breadcrumb text exactly)
- Articles: Article + BreadcrumbList
- Products: Product (+ Offer/AggregateRating) + BreadcrumbList
- Local service pages: LocalBusiness + GeoCoordinates + areaServed
