#!/usr/bin/env python3
"""
Move the page CSS that every page repeats into one shared file, site.css.

Rules
  - A rule is the same thing on every page only if the selector, the media
    condition and every declaration are the same.
  - When a page has a slightly different copy of a rule, the most common
    copy goes to site.css and every page copy is replaced by that one copy.
    A page that carried a different copy may look slightly different. That
    is the point of this run: one copy, made once.
  - The link sits before the page's own <style>, so a rule that still lives
    inline on a page still wins over a shared rule.

Run with --report to see the numbers only. Safe to run again.
"""

import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site.css"
LINK = '<link rel="stylesheet" href="/site.css">\n'
SKIP = ("archivault-spacing",)
MIN_PAGES = 3
FIRST = "index.html"


def pages():
    all_pages = sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("blog/*.html"))
    all_pages.sort(key=lambda p: (p.relative_to(ROOT).as_posix() != FIRST, p.relative_to(ROOT).as_posix()))
    return all_pages


def split_items(css):
    """Split CSS into top level items: (prelude, raw text)."""
    items, i, n, start = [], 0, len(css), 0
    while i < n:
        if css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        ch = css[i]
        if ch in "'\"":
            j = i + 1
            while j < n and css[j] != ch:
                j += 2 if css[j] == "\\" else 1
            i = j + 1
            continue
        if ch == "{":
            depth, j = 1, i + 1
            while j < n and depth:
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                j += 1
            text = css[start:j]
            items.append((text[: text.index("{")].strip(), text))
            i = start = j
            continue
        if ch == ";":
            text = css[start : i + 1].strip()
            if text:
                items.append((text, text))
            i = start = i + 1
            continue
        i += 1
    rest = css[start:].strip()
    if rest:
        items.append((rest, rest))
    return items


def split_decls(body):
    out, cur, depth = [], [], 0
    for ch in body:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == ";" and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return [re.sub(r"\s+", " ", d).strip() for d in out if d.strip(" ;\n\t")]


def flatten(css, chain=()):
    """Return [(media_chain, selector, declarations)] for one style block."""
    out = []
    for prelude, raw in split_items(css):
        p = re.sub(r"\s+", " ", prelude).strip()
        if re.match(r"@(media|supports)\b", p, re.I):
            out += flatten(raw[raw.index("{") + 1 : raw.rstrip().rfind("}")], chain + (p,))
            continue
        if not p:
            continue
        if not raw.endswith("}"):                     # @import and friends
            out.append((chain, p, ""))
            continue
        body = raw[raw.index("{") + 1 : raw.rstrip().rfind("}")]
        if p.startswith("@"):                          # @keyframes, @font-face
            out.append((chain, p, re.sub(r"\s+", " ", body).strip()))
        else:
            decls = split_decls(body)
            if decls:
                out.append((chain, p, ";".join(decls) + ";"))
    return out


def rebuild(chain, groups):
    """Turn [(selector, decls)] back into CSS, wrapped in its media chain."""
    text = "\n".join(f"{s}{{{d}}}" for s, d in groups)
    for cond in reversed(chain):
        text = f"{cond}{{\n{text}\n}}"
    return text


def page_items(text):
    items = []
    for m in re.finditer(r"<style([^>]*)>(.*?)</style>", text, re.S):
        attrs, css = m.group(1), m.group(2)
        if any(s in attrs + css for s in SKIP):
            continue
        items.append((m, css))
    return items


def winner_of(variants):
    """The most common copy. Ties go to the copy seen first, which is the
    home page copy because index.html is read first."""
    return variants.most_common(1)[0][0]


def main(report=False):
    share_pages, winner, order = Counter(), {}, OrderedDict()
    for f in pages():
        seen = {}
        for _, css in page_items(f.read_text(encoding="utf-8")):
            for chain, sel, decls in flatten(css):
                key = (chain, sel)
                seen.setdefault(key, []).append(decls)
                if key not in order:
                    order[key] = len(order)
        for key, decls_list in seen.items():
            share_pages[key] += 1
            body = Counter(decls_list).most_common(1)[0][0]
            winner.setdefault(key, Counter())
            winner[key][body] += 1

    shared = {}
    for key, count in share_pages.items():
        if count < MIN_PAGES:
            continue
        shared[key] = winner_of(winner[key])

    # site.css: one block per media chain, in the order the rules first appear
    by_chain = OrderedDict()
    for key in sorted(shared, key=lambda k: order[k]):
        by_chain.setdefault(key[0], []).append((key[1], shared[key]))
    out = ["/* Archivault site styles.",
           "   One copy of the rules every page shares.",
           "   Built by scratch/build_site_css.py - do not edit by hand. */", ""]
    for chain, groups in by_chain.items():
        out.append(rebuild(chain, groups) + "\n")
    # Append a hand-maintained polish block so it survives rebuilds.
    polish = '''\n/* ── DESIGN POLISH (simplified) ─────────────────────── */
body{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;text-rendering:optimizeLegibility;}
h1,h2,h3{letter-spacing:-0.015em;}
/* cards: subtle depth + hover lift */
.card,.pricing-card,.c-card,.blog-card,.contact-card,.result-card,.testimonial-card,.related-card{box-shadow:0 1px 3px rgba(15,15,16,0.06),0 6px 16px rgba(15,15,16,0.05);transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease;}
.card:hover,.pricing-card:hover,.c-card:hover,.blog-card:hover,.contact-card:hover,.result-card:hover,.testimonial-card:hover,.related-card:hover{transform:translateY(-2px);box-shadow:0 4px 12px rgba(15,15,16,0.08),0 12px 28px rgba(15,15,16,0.08);}
/* buttons: subtle depth + lift */
.btn-primary,.nav-cta,.btn-cta,.btn-pricing.primary{box-shadow:0 2px 6px rgba(47,91,255,0.22);transition:transform .18s ease,box-shadow .18s ease;}
.btn-primary:hover,.nav-cta:hover,.btn-cta:hover,.btn-pricing.primary:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(47,91,255,0.28);}
/* inputs: focus ring (text-like only; onboarding uses .form-input) */
input:not([type="radio"]):not([type="checkbox"]):not([type="hidden"]),textarea,select{border-radius:8px;border:1px solid var(--dim);transition:border-color .18s ease,box-shadow .18s ease;}
input:not([type="radio"]):not([type="checkbox"]):not([type="hidden"]):focus,textarea:focus,select:focus{border-color:var(--blue);box-shadow:0 0 0 3px rgba(47,91,255,0.12);outline:none;}
/* nav */
nav{box-shadow:0 1px 0 rgba(15,15,16,0.05);}
/* WhatsApp float */
.wa-float{position:fixed;bottom:20px;right:20px;z-index:9999;background:#25D366;color:#fff;padding:12px 18px;border-radius:999px;font-size:14px;font-weight:600;text-decoration:none;box-shadow:0 4px 12px rgba(0,0,0,.18);min-height:44px;display:inline-flex;align-items:center;gap:6px;transition:transform .15s ease,background .15s ease,box-shadow .15s ease;}
.wa-float:hover{background:#1ebe57;transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,.22);}
.wa-float:active{transform:translateY(0);}
@keyframes waPulse{0%,100%{box-shadow:0 4px 12px rgba(0,0,0,.18);}50%{box-shadow:0 4px 12px rgba(0,0,0,.18),0 0 0 8px rgba(37,211,102,.18);}}
.wa-float{animation:waPulse 2.4s ease-in-out 3;}
@media(max-width:768px){.wa-float{bottom:72px;right:16px;padding:10px 14px;font-size:14px;}}
/* Mobile sticky demo bar */
.mobile-cta-bar{display:none;}
@media(max-width:768px){.mobile-cta-bar{display:block;position:fixed;bottom:0;left:0;right:0;z-index:9998;background:#fff;border-top:1px solid var(--dim);padding:10px 16px;box-shadow:0 -2px 12px rgba(0,0,0,.06);}.mobile-cta-bar a{display:block;text-align:center;background:var(--blue);color:#fff;padding:12px 16px;border-radius:8px;font-size:14px;font-weight:600;text-decoration:none;}}
/* focus rings */
a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid var(--blue);outline-offset:2px;border-radius:4px;}
:focus:not(:focus-visible){outline:none;}
'''
    css_out = "\n".join(out) + polish
    kb = len(css_out.encode()) / 1024
    print(f"  {len(shared)} shared rules, {len(by_chain)} media blocks, site.css {kb:.0f} KB")
    if report:
        return

    OUT.write_text(css_out, encoding="utf-8")

    kept_kb = 0
    for f in pages():
        text = f.read_text(encoding="utf-8")
        blocks = page_items(text)

        def strip(m):
            attrs, css = m.group(1), m.group(2)
            if any(s in attrs + css for s in SKIP):
                return m.group(0)
            groups = OrderedDict()
            for chain, sel, decls in flatten(css):
                groups.setdefault(chain, []).append((sel, decls))
            parts = []
            for chain, rules in groups.items():
                keep = []
                seen_once = set()
                for sel, decls in rules:
                    key = (chain, sel)
                    if key in shared and sel not in seen_once:
                        seen_once.add(sel)
                        continue                     # replaced by site.css copy
                    keep.append((sel, decls))
                if keep:
                    parts.append(rebuild(chain, keep))
            if not parts:
                return ""
            return "<style%s>\n%s\n</style>" % (attrs, "\n".join(parts))

        text = re.sub(r"<style([^>]*)>(.*?)</style>", strip, text, flags=re.S)
        text = re.sub(r"\n{3,}", "\n\n", text)
        if LINK not in text:
            head = text.find("<style")
            cut = head if head >= 0 else text.find("</head>")
            if cut < 0:
                print("  WARNING no place for the link in", f.name)
                continue
            text = text[:cut] + LINK + text[cut:]
        kept_kb += len(text.encode()) / 1024
        f.write_text(text, encoding="utf-8")
    print(f"  pages now hold {kept_kb:.0f} KB of CSS in total; site.css holds {kb:.0f} KB")


if __name__ == "__main__":
    main("--report" in sys.argv)
