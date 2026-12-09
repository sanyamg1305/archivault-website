#!/usr/bin/env python3
"""
One-time SEO / AEO / GEO upgrade for the Archivault static site.

What it does, for every indexable page:
  * inserts one JSON-LD @graph (Organization, WebSite, WebPage, BreadcrumbList)
  * adds BlogPosting schema with real dates on blog articles
  * adds FAQPage schema built from the FAQ markup already on the page
  * adds SoftwareApplication + Offers (pricing) on home and pricing pages
  * adds CollectionPage + ItemList on the blog index
  * adds missing Open Graph / Twitter tags, hreflang, theme-color, manifest
  * rewrites .html URLs to the clean URLs that vercel.json serves
  * removes duplicate font stylesheet links
  * rewrites sitemap.xml from the page list

Safe to run again: every block it adds is marked and replaced.
"""

import html as htmllib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://archivault.in"
TODAY = "2026-12-09"
PUBLISHED = "2026-07-15"

START = "<!-- archivault-seo:start -->"
END = "<!-- archivault-seo:end -->"
ORG_ID = SITE + "/#organization"
SITE_ID = SITE + "/#website"
SOFTWARE_ID = SITE + "/#software"

LABELS = {
    "/": "Home",
    "/features": "Features",
    "/pricing": "Pricing",
    "/for-architects": "For Architects",
    "/for-interior-designers": "For Interior Designers",
    "/manual": "Manuals",
    "/support": "Support & FAQ",
    "/contact": "Contact",
    "/blog/": "Blog",
    "/privacy": "Privacy Policy",
    "/terms": "Terms of Service",
}

# path -> (url, schema kind)
PAGES = [
    ("index.html", "/", "home"),
    ("features.html", "/features", "SoftwareApplication"),
    ("pricing.html", "/pricing", "pricing"),
    ("for-architects.html", "/for-architects", "page"),
    ("for-interior-designers.html", "/for-interior-designers", "page"),
    ("manual.html", "/manual", "CollectionPage"),
    ("support.html", "/support", "FAQPage"),
    ("contact.html", "/contact", "ContactPage"),
    ("privacy.html", "/privacy", "page"),
    ("terms.html", "/terms", "page"),
    ("blog/index.html", "/blog/", "blogindex"),
]

BLOG_ARTICLES = [
    ("why-architecture-clients-dont-refer", "Referral Growth"),
    ("architect-client-communication-india", "Client Communication"),
    ("budget-transparency-architecture-projects", "Budget Management"),
    ("client-portal-architects-india", "Client Experience"),
    ("grow-architecture-firm-india", "Business Growth"),
    ("whatsapp-vs-client-portal-architects", "Tools & Systems"),
    ("architecture-firm-software-india", "Tools & Systems"),
    ("manage-multiple-architecture-projects", "Project Management"),
    ("interior-design-client-management-india", "Client Management"),
    ("client-onboarding-checklist-design-firm", "Client Management"),
    ("handle-scope-changes-design-projects", "Scope Management"),
    ("project-handover-checklist-design-firm", "Project Handover"),
]

# slug -> publish date, for articles added after the first set
ARTICLE_DATES = {
    "client-onboarding-checklist-design-firm": "2026-12-09",
    "handle-scope-changes-design-projects": "2026-12-09",
    "project-handover-checklist-design-firm": "2026-12-09",
}


# ---------------------------------------------------------------- helpers
def clean_text(raw):
    raw = re.sub(r"<span class=\"faq-arrow\">.*?</span>", " ", raw, flags=re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = htmllib.unescape(raw)
    return re.sub(r"\s+", " ", raw).strip()


def page_title(text):
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    return clean_text(m.group(1)) if m else "Archivault"


def page_description(text):
    m = re.search(r'<meta name="description" content="(.*?)"', text, re.S)
    return clean_text(m.group(1)) if m else ""


def extract_faq(text):
    pairs = []
    for m in re.finditer(
        r'<div class="faq-item"[^>]*>\s*<button class="faq-q"[^>]*>(.*?)</button>'
        r'\s*<div class="faq-a">(.*?)</div>\s*</div>',
        text,
        re.S,
    ):
        q, a = clean_text(m.group(1)), clean_text(m.group(2))
        if q and a:
            pairs.append((q, a))
    for m in re.finditer(
        r'<h3 class="faq-q">(.*?)</h3>\s*<p class="faq-a">(.*?)</p>', text, re.S
    ):
        q, a = clean_text(m.group(1)), clean_text(m.group(2))
        if q and a:
            pairs.append((q, a))
    return pairs


def graph_jsonld(nodes):
    doc = {"@context": "https://schema.org", "@graph": nodes}
    out = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + out.replace("</", "<\\/") + "</script>"


def breadcrumb(url, label):
    items = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": "Home",
            "item": {"@id": SITE + "/", "@type": "WebPage", "url": SITE + "/"},
        }
    ]
    if url == "/":
        return items
    if url.startswith("/blog/") and url != "/blog/":
        items.append(
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Blog",
                "item": {"@id": SITE + "/blog/#webpage", "@type": "CollectionPage", "url": SITE + "/blog/"},
            }
        )
    items.append(
        {
            "@type": "ListItem",
            "position": len(items) + 1,
            "name": label,
            "item": {"@id": SITE + url + "#webpage", "@type": "WebPage", "url": SITE + url},
        }
    )
    return items


# ---------------------------------------------------------------- schema nodes
def organization_node():
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "Archivault",
        "alternateName": "Archivault by Aashiyana Build Pro Mart",
        "url": SITE + "/",
        "logo": {
            "@type": "ImageObject",
            "@id": SITE + "/#logo",
            "url": SITE + "/logo.svg",
            "contentUrl": SITE + "/logo.svg",
            "width": 512,
            "height": 512,
            "caption": "Archivault",
        },
        "image": {"@id": SITE + "/#logo"},
        "description": (
            "Archivault is the architect-client relationship operating system for architecture "
            "and interior design firms in India: client portal, documented approvals, material and "
            "budget tracking, design version control and site logs."
        ),
        "slogan": "The Architect-Client Relationship OS",
        "email": "hello@archivault.in",
        "telephone": "+91-9082525482",
        "foundingLocation": {"@type": "Place", "name": "India"},
        "areaServed": {"@type": "Country", "name": "India"},
        "knowsLanguage": "en-IN",
        "parentOrganization": {"@type": "Organization", "name": "Aashiyana Build Pro Mart"},
        "contactPoint": [
            {
                "@type": "ContactPoint",
                "contactType": "sales",
                "email": "hello@archivault.in",
                "telephone": "+91-9082525482",
                "areaServed": "IN",
                "availableLanguage": ["en", "hi"],
            },
            {
                "@type": "ContactPoint",
                "contactType": "customer support",
                "email": "hello@archivault.in",
                "areaServed": "IN",
            },
        ],
        "sameAs": ["https://twitter.com/archivault_in"],
    }


def website_node():
    return {
        "@type": "WebSite",
        "@id": SITE_ID,
        "url": SITE + "/",
        "name": "Archivault",
        "description": "The architect-client relationship operating system for Indian design firms.",
        "publisher": {"@id": ORG_ID},
        "inLanguage": "en-IN",
    }


def software_node(url="/"):
    return {
        "@type": "SoftwareApplication",
        "@id": SOFTWARE_ID,
        "name": "Archivault",
        "alternateName": "Archivault Client Portal OS",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Client portal and project management for design firms",
        "operatingSystem": "Web browser (Chrome, Safari, Firefox, Edge)",
        "url": SITE + "/",
        "description": (
            "Web platform that gives architecture and interior design firms a branded client "
            "portal, documented approvals, material and vendor management, budget transparency, "
            "design version control and site execution logs."
        ),
        "publisher": {"@id": ORG_ID},
        "inLanguage": "en-IN",
        "featureList": [
            "White-label client portal",
            "Documented approval workflow",
            "Material and vendor management",
            "Budget dashboard with client visibility",
            "Design version control",
            "Site execution logs and progress photos",
            "Audit trail for every decision",
            "Role-based access: Admin, Team Member, Vendor, Trades, Client",
        ],
        "audience": {
            "@type": "BusinessAudience",
            "name": "Architecture and interior design firms",
            "geographicArea": {"@type": "Country", "name": "India"},
        },
        "offers": [
            {
                "@type": "Offer",
                "name": "Starter",
                "price": "7999",
                "priceCurrency": "INR",
                "url": SITE + "/pricing",
                "availability": "https://schema.org/InStock",
                "description": "Per firm, per month. Up to 40 active users. All core features.",
                "eligibleRegion": {"@type": "Country", "name": "India"},
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": "7999",
                    "priceCurrency": "INR",
                    "billingDuration": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"},
                },
            },
            {
                "@type": "Offer",
                "name": "Enterprise",
                "price": "14999",
                "priceCurrency": "INR",
                "url": SITE + "/pricing",
                "availability": "https://schema.org/InStock",
                "description": "Per firm, per month. Unlimited active users and white-label custom domain.",
                "eligibleRegion": {"@type": "Country", "name": "India"},
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": "14999",
                    "priceCurrency": "INR",
                    "billingDuration": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"},
                },
            },
        ],
    }


def faq_node(url, pairs):
    return {
        "@type": "FAQPage",
        "@id": SITE + url + "#faq",
        "url": SITE + url,
        "name": "Archivault frequently asked questions",
        "isPartOf": {"@id": SITE + url + "#webpage"},
        "inLanguage": "en-IN",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in pairs
        ],
    }


# ---------------------------------------------------------------- main pass
def upgrade(path, url, kind):
    f = ROOT / path
    text = f.read_text(encoding="utf-8")
    original = text

    # 1. clean URLs: /x.html -> /x for blog links and self references
    text = re.sub(r'href="/blog/([a-z0-9\-]+)\.html"', r'href="/blog/\1"', text)
    text = re.sub(r'content="' + re.escape(SITE) + r'/blog/([a-z0-9\-]+)\.html"',
                  r'content="' + SITE + r'/blog/\1"', text)
    text = re.sub(r'href="' + re.escape(SITE) + r'/blog/([a-z0-9\-]+)\.html"',
                  r'href="' + SITE + r'/blog/\1"', text)

    # 2. drop the old single-purpose JSON-LD blocks this script owns
    def strip_block(m):
        block = m.group(0)
        if '"@graph"' in block:
            return block
        legacy = ('"SoftwareApplication"', '"@type":"Article"', '"@type": "Article"',
                  '"@type":"WebPage"', '"@type": "WebPage"')
        if any(n in block for n in legacy):
            return ""
        return block

    text = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', strip_block, text, flags=re.S)

    # 3. remove a block added by an earlier run
    text = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)

    title = page_title(text)
    desc = page_description(text)
    og_image = SITE + "/og-image.png"

    # 4. build the schema graph
    nodes = [organization_node(), website_node()]

    page_node = {
        "@type": "WebPage" if kind in ("home", "page") else "WebPage",
        "@id": SITE + url + "#webpage",
        "url": SITE + url,
        "name": title,
        "description": desc,
        "isPartOf": {"@id": SITE_ID},
        "about": {"@id": ORG_ID},
        "inLanguage": "en-IN",
        "primaryImageOfPage": og_image,
        "dateModified": TODAY,
        "breadcrumb": {"@id": SITE + url + "#breadcrumb"},
    }
    if kind == "home":
        page_node["@type"] = "WebPage"
        page_node["description"] = (
            "Archivault is the architect-client relationship OS for Indian design firms: a branded "
            "client portal, documented approvals, budget transparency and site logs."
        )
    if kind == "CollectionPage":
        page_node["@type"] = "CollectionPage"
    if kind == "ContactPage":
        page_node["@type"] = "ContactPage"
    nodes.append(page_node)

    bc = {
        "@type": "BreadcrumbList",
        "@id": SITE + url + "#breadcrumb",
        "itemListElement": breadcrumb(url, LABELS.get(url, title)),
    }
    nodes.append(bc)

    if kind in ("home", "SoftwareApplication", "pricing"):
        nodes.append(software_node(url))

    if kind == "FAQPage":
        pairs = extract_faq(text)
        if pairs:
            nodes.append(faq_node(url, pairs))

    if kind == "pricing":
        pairs = extract_faq(text)
        if pairs:
            nodes.append(faq_node(url, pairs))

    if kind == "home":
        pairs = extract_faq(text)
        if pairs:
            nodes.append(faq_node(url, pairs))

    if kind == "blogindex":
        items = []
        for i, m in enumerate(
            re.finditer(r'<a class="blog-card" href="(/blog/[^"]+)">\s*<div class="tag">(.*?)</div>\s*<h2>(.*?)</h2>', text, re.S),
            start=1,
        ):
            items.append(
                {
                    "@type": "ListItem",
                    "position": i,
                    "url": SITE + m.group(1),
                    "name": clean_text(m.group(3)),
                }
            )
        if items:
            nodes.append(
                {
                    "@type": "ItemList",
                    "@id": SITE + "/blog/#itemlist",
                    "name": "Archivault blog articles",
                    "numberOfItems": len(items),
                    "itemListElement": items,
                }
            )

    # blog article
    if url.startswith("/blog/") and url != "/blog/":
        slug = url.rsplit("/", 1)[-1]
        section = dict(BLOG_ARTICLES).get(slug, "Client Management")
        article = {
            "@type": "BlogPosting",
            "@id": SITE + url + "#article",
            "headline": title.replace(" | Archivault", ""),
            "description": desc,
            "articleSection": section,
            "inLanguage": "en-IN",
            "datePublished": ARTICLE_DATES.get(slug, PUBLISHED),
            "dateModified": TODAY,
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "image": [og_image],
            "isPartOf": {"@id": SITE + url + "#webpage"},
            "mainEntityOfPage": {"@id": SITE + url + "#webpage"},
            "url": SITE + url,
        }
        m = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
        if m:
            article["headline"] = clean_text(m.group(1))
        nodes.append(article)
        page_node["mainEntity"] = {"@id": SITE + url + "#article"}

    # 5. meta tags, only the ones the page does not already have
    extras = [
        ('name="theme-color"', '<meta name="theme-color" content="#2F5BFF">'),
        ('rel="manifest"', '<link rel="manifest" href="/site.webmanifest">'),
        ('rel="apple-touch-icon"', '<link rel="apple-touch-icon" href="/favicon.png">'),
        ('hreflang="en-IN"', '<link rel="alternate" hreflang="en-IN" href="' + SITE + url + '">'),
        ('hreflang="x-default"', '<link rel="alternate" hreflang="x-default" href="' + SITE + url + '">'),
        ('property="og:image"', '<meta property="og:image" content="' + og_image + '">'),
        ('property="og:image:width"', '<meta property="og:image:width" content="1200">'),
        ('property="og:image:height"', '<meta property="og:image:height" content="630">'),
        ('property="og:image:alt"', '<meta property="og:image:alt" content="' + htmllib.escape(title) + '">'),
        ('property="og:site_name"', '<meta property="og:site_name" content="Archivault">'),
        ('property="og:locale"', '<meta property="og:locale" content="en_IN">'),
        ('property="og:title"', '<meta property="og:title" content="' + htmllib.escape(title) + '">'),
        ('property="og:description"', '<meta property="og:description" content="' + htmllib.escape(desc) + '">'),
        ('property="og:url"', '<meta property="og:url" content="' + SITE + url + '">'),
        ('name="twitter:card"', '<meta name="twitter:card" content="summary_large_image">'),
        ('name="twitter:site"', '<meta name="twitter:site" content="@archivault_in">'),
        ('name="twitter:title"', '<meta name="twitter:title" content="' + htmllib.escape(title) + '">'),
        ('name="twitter:description"', '<meta name="twitter:description" content="' + htmllib.escape(desc) + '">'),
        ('name="twitter:image"', '<meta name="twitter:image" content="' + og_image + '">'),
        ('name="twitter:image:alt"', '<meta name="twitter:image:alt" content="' + htmllib.escape(title) + '">'),
    ]
    meta_lines = [tag for key, tag in extras if key not in text]

    block = [START, '<!-- SEO / AEO / GEO: schema.org graph, social cards, canonical signals -->']
    block += meta_lines
    block.append(graph_jsonld(nodes))
    block.append(END)

    text = text.replace("</head>", "\n".join(block) + "\n</head>", 1)

    # 6. drop duplicate font stylesheet lines
    seen, kept = set(), []
    for line in text.split("\n"):
        if "@fontsource/google-sans" in line and 'rel="stylesheet"' in line:
            key = line.strip()
            if key in seen:
                continue
            seen.add(key)
        kept.append(line)
    text = "\n".join(kept)

    if text != original:
        f.write_text(text, encoding="utf-8")
    print(f"  {path:55s} meta+{len(meta_lines):2d} nodes={len(nodes)} faq={sum(1 for n in nodes if n['@type']=='FAQPage')}")


def write_sitemap():
    urls = [(u, LABELS.get(u, "")) for _, u, _ in PAGES]
    urls += [(f"/blog/{s}", "") for s, _ in BLOG_ARTICLES]
    priority = {"/": "1.0", "/features": "0.9", "/pricing": "0.9", "/for-architects": "0.9",
                "/for-interior-designers": "0.9", "/blog/": "0.8", "/support": "0.7",
                "/manual": "0.7", "/contact": "0.8", "/privacy": "0.3", "/terms": "0.3"}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, _ in urls:
        out += [
            "  <url>",
            f"    <loc>{SITE}{url}</loc>",
            f"    <lastmod>{TODAY}</lastmod>",
            f"    <changefreq>{'weekly' if url in ('/', '/blog/') else 'monthly'}</changefreq>",
            f"    <priority>{priority.get(url, '0.8')}</priority>",
            "  </url>",
        ]
    out.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"  sitemap.xml: {len(urls)} URLs")


def main():
    print("Archivault SEO / AEO / GEO pass")
    for path, url, kind in PAGES:
        upgrade(path, url, kind)
    for slug, _ in BLOG_ARTICLES:
        upgrade(f"blog/{slug}.html", f"/blog/{slug}", "article")
    write_sitemap()


if __name__ == "__main__":
    main()
