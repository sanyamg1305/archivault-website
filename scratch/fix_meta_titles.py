#!/usr/bin/env python3
"""
Shorten page titles, rewrite meta descriptions and show blog dates.

What it does:
  * removes the marked SEO block (so apply_seo_aeo_geo.py can rebuild it)
  * sets a new <title> (60 characters or fewer)
  * sets a new meta description (150 to 160 characters where possible)
  * updates og:title, twitter:title, og:description, twitter:description,
    og:image:alt and twitter:image:alt to match
  * adds a <time> element with the publish date on blog articles and cards

Run apply_seo_aeo_geo.py after this script to rebuild the schema block.

Safe to run again.
"""

import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "<!-- archivault-seo:start -->"
END = "<!-- archivault-seo:end -->"
PUBLISHED = "2026-07-15"
PUBLISHED_TEXT = "15 July 2026"

# file -> (title, description)
META = {
    "index.html": (
        "Archivault | Client Portal Software for Design Firms",
        "Archivault is the client portal and project system for architecture and interior design firms "
        "in India. Track approvals, budgets and site work. Book a demo.",
    ),
    "features.html": (
        "Features: Client Portal, Approvals & Budget | Archivault",
        "Client portal, approval tracking, material and budget dashboards, design version control and "
        "site logs: see every Archivault feature for Indian design firms.",
    ),
    "pricing.html": (
        "Pricing | \u20b97,999 a Month, No Per-Seat Fee | Archivault",
        "Archivault pricing is per firm, not per seat. Starter: \u20b97,999 a month for about 40 active "
        "users. Enterprise: \u20b914,999 a month, unlimited users and white-label.",
    ),
    "for-architects.html": (
        "Archivault for Architects | Client Management Software",
        "Built for architecture firms with many live projects. One source of truth from the first brief "
        "to handover: client portal, approvals, budgets and site logs.",
    ),
    "for-interior-designers.html": (
        "Archivault for Interior Designers | Client Portal",
        "Interior projects carry many material decisions and sign-offs. Archivault records every one, "
        "so no approval is lost and no cost surprise hits a client.",
    ),
    "manual.html": (
        "Help Center & User Manuals | Archivault",
        "Read the Archivault user manuals for the Admin Portal, Team Portal, Vendor Portal and Trades. "
        "Step-by-step setup guides for admins, design teams and vendors.",
    ),
    "support.html": (
        "Support & FAQ | Archivault Help Center",
        "Answers to common questions about Archivault: setup, projects, materials, approvals, budget, "
        "client portal, billing and account settings for design firms.",
    ),
    "contact.html": (
        "Contact Archivault | Book a Demo or Ask a Question",
        "Talk to the Archivault team. Book a 30-minute demo, ask about pricing, or send us a question. "
        "We reply from India on working days, usually within one day.",
    ),
    "privacy.html": (
        "Privacy Policy | Archivault",
        "How Archivault collects, uses, stores and protects your account and project data, the cookies "
        "we set, and how you can ask us to correct or delete your data.",
    ),
    "terms.html": (
        "Terms of Service | Archivault",
        "The rules for using Archivault: accounts, subscriptions and billing, acceptable use, your "
        "content, uptime, data, and how either side can end this agreement.",
    ),
    "404.html": (
        "Page Not Found | Archivault",
        "The page you asked for is not here. Go to the Archivault home page, or use the links below to "
        "find features, pricing, the blog, the help center or contact.",
    ),
    "onboarding.html": (
        "Studio Setup | Archivault",
        "Set up your Archivault studio: firm details, team invites, project templates and client portal "
        "branding. This page is for new customers during onboarding.",
    ),
    "blog/index.html": (
        "Archivault Blog | Insights for Design Firms in India",
        "Practical guides for architecture and interior design firms in India: referral growth, client "
        "communication, budget transparency and project systems that scale.",
    ),
    "blog/why-architecture-clients-dont-refer.html": (
        "Why Architecture Clients Don't Refer You",
        "Satisfied clients stay quiet. Excited clients refer. See why Indian architecture and interior "
        "design firms lose referrals, and the system that earns them.",
    ),
    "blog/architect-client-communication-india.html": (
        "Architect-Client Communication in India | Archivault",
        "Most Indian design firms run client work on WhatsApp. See what that costs in approvals, "
        "referrals and trust, and how leading firms structure project updates.",
    ),
    "blog/budget-transparency-architecture-projects.html": (
        "Budget Transparency in Architecture Projects",
        "Budget surprises are the fastest way to lose a client and their referrals. See how Indian "
        "design firms keep clients calm with clear, early budget communication.",
    ),
    "blog/client-portal-architects-india.html": (
        "Why Indian Architecture Firms Need a Client Portal",
        "A client portal turns anxious clients into informed ones. See how an architecture firm in "
        "India can set one up, what goes in it and what changes after launch.",
    ),
    "blog/grow-architecture-firm-india.html": (
        "How to Grow Your Architecture Firm in India",
        "Cold outreach rarely works for architects. See how Indian firms turn finished projects into a "
        "steady referral channel, step by step, without spending on ads.",
    ),
    "blog/whatsapp-vs-client-portal-architects.html": (
        "WhatsApp vs Client Portal for Architects",
        "WhatsApp feels fast until approvals vanish in chat history. See a side-by-side comparison of "
        "WhatsApp and a client portal for Indian architecture firms.",
    ),
    "blog/architecture-firm-software-india.html": (
        "Architecture Firm Software in India: What to Look For",
        "Most generic project tools fail Indian architecture firms. See what architecture firm software "
        "must do, the traps to avoid and questions to ask before you buy.",
    ),
    "blog/manage-multiple-architecture-projects.html": (
        "Managing Multiple Architecture Projects at Once",
        "The real limit on a multi-project architecture firm is communication, not design. See how to "
        "run eight or more projects so no client feels pushed to the back.",
    ),
    "blog/interior-design-client-management-india.html": (
        "Interior Design Client Management in India",
        "Interior design projects carry more decisions than architecture. See the client management "
        "system Indian studios use to track tile, fitting and paint sign-offs.",
    ),
}

ART_META_TIME = re.compile(
    r'(<div class="art-meta">By Archivault Team\s*&nbsp;\u00b7&nbsp;\s*)(?P<read>\d+ min read)'
)
CARD_META_TIME = re.compile(
    r'(<div class="meta">)(?P<read>\d+ min read)\s*&nbsp;\u00b7&nbsp;\s*Archivault Team(</div>)'
)


def strip_block(text):
    return re.sub(re.escape(START) + r".*?" + re.escape(END), "", text, flags=re.S)


def set_meta(text, title, desc):
    t = htmllib.escape(title, quote=False)
    d = htmllib.escape(desc, quote=False)
    text = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t}</title>", text, count=1, flags=re.S)
    if re.search(r'<meta name="description" content=".*?"', text, re.S):
        text = re.sub(
            r'<meta name="description" content=".*?"',
            lambda m: f'<meta name="description" content="{d}"',
            text,
            count=1,
            flags=re.S,
        )
    else:
        text = text.replace("<title>", f'<meta name="description" content="{d}">\n<title>', 1)
    pairs = [
        ('property="og:title"', t),
        ('name="twitter:title"', t),
        ('property="og:description"', d),
        ('name="twitter:description"', d),
        ('property="og:image:alt"', t),
        ('name="twitter:image:alt"', t),
    ]
    for key, value in pairs:
        pattern = r"<meta " + key + r' content=".*?"'
        if re.search(pattern, text, re.S):
            text = re.sub(pattern, f'<meta {key} content="{value}"', text, count=1, flags=re.S)
    return text


def add_dates(text):
    time_tag = f'<time datetime="{PUBLISHED}">{PUBLISHED_TEXT}</time>'
    if ART_META_TIME.search(text):
        text = ART_META_TIME.sub(
            lambda m: m.group(1) + time_tag + " &nbsp;\u00b7&nbsp; " + m.group("read"), text
        )
    if CARD_META_TIME.search(text):
        text = CARD_META_TIME.sub(
            lambda m: m.group(1) + time_tag + " &nbsp;\u00b7&nbsp; " + m.group("read") + m.group(3),
            text,
            count=0,
        )
    return text


def main():
    seen = set()
    for full in sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("blog/*.html")):
        rel = full.relative_to(ROOT).as_posix()
        if rel not in META:
            print(f"  SKIP {rel}: no new metadata")
            continue
        title, desc = META[rel]
        text = full.read_text(encoding="utf-8")
        text = strip_block(text)
        text = set_meta(text, title, desc)
        text = add_dates(text)
        full.write_text(text, encoding="utf-8")
        seen.add(rel)
        print(f"  {rel:52s} title={len(title):2d} desc={len(desc):3d}")
    for rel in META:
        if rel not in seen:
            print(f"  MISSING file for {rel}")


if __name__ == "__main__":
    main()
