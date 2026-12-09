#!/usr/bin/env python3
"""
Add new blog articles to the Archivault site.

What it does:
  * builds each article from the existing article template
    (blog/client-portal-architects-india.html), so styling and nav match
  * sets title, description, keywords, canonical and social tags
  * adds the publish date in .art-meta
  * inserts a card at the top of the .blog-grid on blog/index.html

Run apply_seo_aeo_geo.py after this script to build the schema block,
the blog ItemList and sitemap.xml.

Safe to run again: files are rebuilt from the template each time.
"""

import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "blog" / "client-portal-architects-india.html"
START = "<!-- archivault-seo:start -->"
END = "<!-- archivault-seo:end -->"
DATE = "2026-12-09"
DATE_TEXT = "9 December 2026"

POSTS = [
    {
        "slug": "client-onboarding-checklist-design-firm",
        "kicker": "Client Management",
        "h1": "Client Onboarding: The 7-Step Checklist for Design Firms",
        "title": "Client Onboarding Checklist for Design Firms",
        "desc": "The first two weeks decide how a client behaves for the whole project. Use this seven-step onboarding checklist for architecture and design firms in India.",
        "keywords": "client onboarding checklist architecture, design firm client onboarding, architecture client onboarding process, interior design client onboarding, new client checklist design firm, project brief checklist architecture, client portal India",
        "read": "7 min read",
        "card_h2": "Client Onboarding: The 7-Step Checklist for Design Firms",
        "card_p": "The first two weeks set how a client behaves for the rest of the project. Use this seven-step checklist to start every project the same calm way.",
        "body": """
    <p>Most client problems do not start in week eight. They start in week one, in the quiet gap between "we have chosen you" and "the work has begun". Nobody tells the client what happens next, who to contact, or what is expected of them. The firm assumes the client knows. The client assumes the firm will handle everything.</p>

    <p>Two weeks later, both sides are confused, and the confusion becomes the habit of the project. A fixed onboarding routine prevents this. It sets the rules once, in writing, before any decisions need to be made.</p>

    <h2>Why onboarding decides the rest of the project</h2>

    <p>A client in the first two weeks is forming three beliefs: how organised you are, how much they will be told, and how much control they have. Every later message either confirms these beliefs or fights them. It is much easier to set a good pattern at the start than to repair a bad one in month four.</p>

    <p>Onboarding also protects the firm. It is the moment when scope, payment schedule, decision rights and communication channels are agreed. If these are settled calmly at the start, most later conflicts become simple questions instead of arguments.</p>

    <div class="pullquote"><p>"The project does not need a perfect start. It needs a predictable one."</p></div>

    <h2>The 7-step checklist</h2>

    <h3>1. Confirm the scope in one page</h3>
    <p>Write one page that lists what is included, what is not included, and what happens if the client asks for something outside it. Keep it short enough that the client reads it. Attach it to the welcome message so it lives in the same place as every later update.</p>

    <h3>2. Name one contact person on each side</h3>
    <p>Give the client one name, one phone number and one email. Do the same for your own side - one project lead, not five people. When a client has to guess who to ask, they ask everyone, and the answers start to differ.</p>

    <h3>3. Agree the channel for decisions</h3>
    <p>WhatsApp is fine for quick questions. Decisions need a record. Tell the client plainly: "Approvals happen in the portal, and nothing is final until it is approved there." Say it once at the start and it will not feel bureaucratic later.</p>

    <h3>4. Share the schedule in phases</h3>
    <p>Most clients cannot read a detailed programme. They can read four or five phases with a start and end week. Show which phase you are in now, and which decisions they must make in that phase. A schedule the client understands is the single best defence against "why is this taking so long".</p>

    <h3>5. Show the budget structure</h3>
    <p>Explain the budget the same way. Give the total, the main heads of cost, and the stage at which each is committed. Clients do not need every line item on day one. They need to know that nothing large will appear without warning.</p>

    <h3>6. Collect the client's own inputs early</h3>
    <p>Ask for the things only the client can give: family requirements, existing furniture, religious or Vastu preferences, society rules, loan timelines, decision makers. Get these before design starts, not after the first drawings. A missing decision maker is the most common cause of a stalled project.</p>

    <h3>7. Set the update rhythm</h3>
    <p>Tell the client exactly when they will hear from you: a site update every Friday, a phase review at the end of each phase, and a monthly budget note. Then keep it. A client who knows a Friday update is coming stops asking on Wednesday.</p>

    <h2>What to send in the welcome message</h2>

    <p>One message, sent within a day of the contract, should contain:</p>

    <ul>
      <li>The scope page, in PDF or on the portal</li>
      <li>The phase schedule</li>
      <li>The budget structure</li>
      <li>Your named contact and the client's named contact</li>
      <li>The portal link and a two-line explanation of what they will see there</li>
      <li>The date of the first update</li>
    </ul>

    <p>This message does more for client trust than any brochure. It shows that the firm already knows how the project will run.</p>

    <h2>Set up the portal before the first meeting</h2>

    <p>An empty portal creates doubt. Before the first project meeting, add the project, the phase list, the scope document and the first set of contacts. When the client logs in, they find their own project already there, waiting. That first look is the strongest proof that the project is organised.</p>

    <p>Archivault is built around this idea. Each client gets one dedicated portal, with approvals, budget and site updates in one place. Onboarding becomes a short setup, not a long explanation.</p>

    <h2>Keep a checklist you actually use</h2>

    <p>A checklist that lives in someone's head is not a checklist. Keep it as a template inside your project system. Copy it for each new project, and tick the steps as they are done. After ten projects, you will know which steps your team skips, and which skipped step causes the most trouble.</p>

    <p>Firms that do this find that onboarding time drops, not rises. The first project takes an hour to set up correctly. The tenth takes fifteen minutes, because the pattern already exists and the client follows it.</p>
""",
    },
    {
        "slug": "handle-scope-changes-design-projects",
        "kicker": "Scope Management",
        "h1": "How to Handle Scope Changes Without Losing the Client",
        "title": "Scope Changes in Design Projects: A Calm Method",
        "desc": "Scope changes are normal in Indian design projects. See a calm, documented way to price and approve them, so the client stays happy and the firm stays paid.",
        "keywords": "scope change architecture project, change order design firm, scope creep interior design, handle client changes architecture India, additional work approval design firm, design project variation, client approval process architecture",
        "read": "7 min read",
        "card_h2": "How to Handle Scope Changes Without Losing the Client",
        "card_p": "A client asking for one more change is normal. The trouble starts when the change is not priced, not recorded, and not agreed. Here is a calmer method.",
        "body": """
    <p>Every design project changes. A client sees the first render and wants a different kitchen. A family elder asks for one more bedroom. A society rejects a balcony plan. None of this is a failure of the brief. It is normal work.</p>

    <p>What damages projects is not the change. It is the way the change is handled. If it is done quietly, the firm absorbs the cost and the client never learns that a decision had a price. If it is handled badly, the client feels tricked by an invoice that arrives months later.</p>

    <p>There is a third way, and it protects both sides.</p>

    <h2>Name the change out loud</h2>

    <p>The first rule is simple: every change gets a name. "Additional wardrobe in the guest room" is a name. "Some small additions" is not. When the change has a name, it can be estimated, approved and recorded. When it stays vague, it becomes a slow leak in the budget.</p>

    <p>Train the team to say one sentence when a client asks for something new: "That is outside the current scope, so I will send you the time and cost impact before we start." This sentence is not rude. It is the most professional thing you can say, because it protects the client from a surprise later.</p>

    <div class="pullquote"><p>"A change is not a problem. An unpriced change is a problem."</p></div>

    <h2>Separate the three kinds of change</h2>

    <p>Not all changes are the same, and lumping them together confuses clients. Sort them into three groups:</p>

    <ul>
      <li><strong>Correction</strong> - the drawing does not match what was agreed. This is the firm's cost, and it should be fixed fast and without argument.</li>
      <li><strong>Client change of mind</strong> - the client wants something different from what was approved. This is a new decision, and it carries a price in time and money.</li>
      <li><strong>Site condition</strong> - something found on site, such as a beam that cannot be moved or a service line in the wrong place. This is nobody's fault, and it should be shown to the client with options.</li>
    </ul>

    <p>Clients accept all three when they are labelled honestly. They resent only the case where a client change is quietly presented as a site condition, or the reverse.</p>

    <h2>Price the change before the work starts</h2>

    <p>A change should never start on a phone call. Send a short note with four things: what will change, the extra fee or the extra cost, the effect on the schedule, and a date by which the client must confirm.</p>

    <p>Keep the note short. Two paragraphs and a total are enough for most changes. The point is not a formal contract for every tile. The point is that both sides see the same number before work begins.</p>

    <p>For small changes, agree a minimum threshold - say, changes under a set value are handled in the next monthly note. This keeps the process light, while still keeping a record.</p>

    <h2>Put the change in writing, in one place</h2>

    <p>The record matters more than the format. A change that exists only in a WhatsApp thread will be argued about in month five. A change that sits in the project portal, with the date, the client's approval and the amount, cannot be argued about.</p>

    <p>This single practice removes most end-of-project disputes. When a client asks "why is the final bill higher?", the answer is a list of approved changes, each with their own date and their own confirmation. Nobody has to remember anything.</p>

    <h2>Show the budget effect, not just the fee</h2>

    <p>Clients often think about the extra fee and forget the extra construction cost. If a change adds a wardrobe, the fee may be small, but the carpentry cost is not. Show both numbers in the same note. A client who sees the full cost makes a better decision, and later feels informed rather than ambushed.</p>

    <h2>Say no, with an option</h2>

    <p>Some changes should be refused. A change that breaks the structure, the approval, or the schedule may not be possible. Refusing flatly ends the conversation badly. Refusing with two options keeps it open: "We cannot move this wall, but we can do a half-height partition or a sliding screen. Here is the cost of each."</p>

    <p>The client wanted a feeling, not a wall. Give them the feeling in a way that works, and the change becomes a good memory of the project.</p>

    <h2>Review the pattern every few projects</h2>

    <p>After every few projects, look at the changes you recorded. You will usually find that most changes fall into two or three types - extra storage, extra electrical points, a later kitchen redesign. Fix those in your standard brief, and the count drops. That is not scope creep. That is your brief getting better.</p>

    <p>Archivault keeps every change in the project portal, tied to the approval and the budget line. The client sees the same record the firm sees, which is the simplest way to keep a difficult conversation calm.</p>
""",
    },
    {
        "slug": "project-handover-checklist-design-firm",
        "kicker": "Project Handover",
        "h1": "Project Handover: The Checklist That Earns Referrals",
        "title": "Project Handover Checklist for Design Firms",
        "desc": "Handover is where referrals are won or lost. Use this checklist to close every project with a clean file, a happy client and a reason to be remembered.",
        "keywords": "project handover checklist architecture, design project closeout India, architecture project completion checklist, interior design handover documents, client handover process design firm, warranty documents architecture, architect referral after handover",
        "read": "6 min read",
        "card_h2": "Project Handover: The Checklist That Earns Referrals",
        "card_p": "The last week of a project decides whether the client remembers the work or the mess. Here is a handover checklist that closes projects cleanly.",
        "body": """
    <p>The handover week is the most under-managed week in most design projects. The team is tired, the next project is already demanding attention, and the client is excited to move in. Documents get sent in a rush, some are missed, and the file closes quietly.</p>

    <p>That is a lost opportunity. Handover is the moment when the client's memory of the whole project is formed. A clean close makes the story easy to tell. A messy close makes people remember the small problems instead of the good work.</p>

    <h2>Why the last week matters more than it seems</h2>

    <p>For eight months, the client judged you on the work in progress. In the last week, they judge you on the finish. A missing warranty, a wrong paint tin, or an unanswered call about a loose handle can undo months of careful communication.</p>

    <p>Handover is also the point where the relationship changes from active to long-term. If the client leaves with a complete file and knows where to find it, they will come back for the next project. If they leave with a folder of loose papers, they will call a different firm next time.</p>

    <div class="pullquote"><p>"A project ends twice: once on site, and once in the client's memory."</p></div>

    <h2>The handover checklist</h2>

    <h3>1. Close every open approval</h3>
    <p>Before handover, go through the approval list and close what is done. Any item still open should either be completed or clearly written off with the client's agreement. A project with three open items is not finished.</p>

    <h3>2. Reconcile the budget</h3>
    <p>Send the final budget statement: planned, actual, and the approved changes that moved the number. Put it next to the original structure so the client can see the whole story in one page. This is the document that prevents a complaint two months later.</p>

    <h3>3. Collect the warranty and service documents</h3>
    <p>Ask every vendor for their warranty card, contact details for service, and the date the warranty starts. Missing vendor documents are the most common gap in handover, and they matter most in year two, when a client needs a repair.</p>

    <h3>4. Hand over the as-built drawings</h3>
    <p>The drawings the client approved are rarely the drawings the site followed. Send the as-built set: electrical points, plumbing routes, false ceiling details, and any change made on site. A client doing a repair in three years will thank you for this page.</p>

    <h3>5. Give the material list with sources</h3>
    <p>List the tiles, paints, laminates, fittings and hardware used, with the brand, shade code and vendor where possible. This helps the client match a broken tile or repaint a room without guessing.</p>

    <h3>6. Walk the site with the client</h3>
    <p>Do a final walkthrough and note anything that needs attention. Fix what can be fixed in the same week. Record the rest with a date. Do not leave the walkthrough as a verbal list, because both sides will remember it differently.</p>

    <h3>7. Explain the maintenance basics</h3>
    <p>Ten minutes of explanation saves many calls: how to clean a stone floor, which surfaces should not get wet, how the waterproofing was done, when to service the air conditioners. Clients rarely ask for this, and always need it.</p>

    <h3>8. Keep the portal open</h3>
    <p>The portal should not close when the project closes. The client should still be able to open their file and find every document. This is what turns a finished project into a permanent reference point, and a permanent reason to mention your firm.</p>

    <h2>Make the close a small event</h2>

    <p>A short, planned close is worth more than a large party. Bring the client, the project lead and the site supervisor together for twenty minutes. Walk through the documents, hand over the file, and say clearly: "Everything is here, and you can reach us at this number for one year after handover."</p>

    <p>That sentence does two things. It sets an expectation the firm can meet, and it gives the client a reason to stay in touch. Both matter for referrals, which remain the main growth channel for design firms in India.</p>

    <h2>Ask for the next step, not a review</h2>

    <p>When the close is done well, the client is at their happiest. This is the right moment for a simple request, not a hard sell: "If a friend is planning a home, we would be glad to talk to them." A client with a complete file and a good memory will usually say yes.</p>

    <p>Archivault keeps the handover file in the same portal the client used during the project - approvals, budget, drawings and documents in one place, still open after the last invoice.</p>
""",
    },
]

RELATED = [
    ("whatsapp-vs-client-portal-architects", "Tools & Systems", "WhatsApp vs Client Portal: Which Should Architects Use?"),
    ("architect-client-communication-india", "Client Communication", "The Architect-Client Communication Problem in India"),
    ("budget-transparency-architecture-projects", "Budget Management", "Budget Transparency in Architecture Projects: Why Clients Leave"),
    ("interior-design-client-management-india", "Client Management", "Interior Design Client Management in India"),
]


def strip_block(text):
    return re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)


def set_head(text, post):
    url = "https://archivault.in/blog/" + post["slug"]
    t = htmllib.escape(post["title"], quote=False)
    d = htmllib.escape(post["desc"], quote=False)
    text = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t}</title>", text, count=1, flags=re.S)
    text = re.sub(r'<meta name="description" content=".*?"',
                  lambda m: f'<meta name="description" content="{d}"', text, count=1, flags=re.S)
    text = re.sub(r'<meta name="keywords" content=".*?"',
                  lambda m: f'<meta name="keywords" content="{post["keywords"]}"', text, count=1, flags=re.S)
    text = re.sub(r'<link rel="canonical" href=".*?"',
                  lambda m: f'<link rel="canonical" href="{url}"', text, count=1, flags=re.S)
    text = re.sub(r'<meta property="og:url" content=".*?"',
                  lambda m: f'<meta property="og:url" content="{url}"', text, count=1, flags=re.S)
    for key in ('property="og:title"', 'name="twitter:title"'):
        text = re.sub(r"<meta " + key + r' content=".*?"',
                      lambda m, key=key: f'<meta {key} content="{t}"', text, count=1, flags=re.S)
    for key in ('property="og:description"', 'name="twitter:description"'):
        text = re.sub(r"<meta " + key + r' content=".*?"',
                      lambda m, key=key: f'<meta {key} content="{d}"', text, count=1, flags=re.S)
    return text


def set_body(text, post):
    t = htmllib.escape(post["h1"], quote=False)
    text = re.sub(r'<div class="crumbs" role="navigation".*?</div>',
                  '<div class="crumbs" role="navigation" aria-label="Breadcrumb">'
                  '<a href="/">Home</a><span class="crumb-sep" aria-hidden="true">/</span>'
                  '<a href="/blog/">Blog</a><span class="crumb-sep" aria-hidden="true">/</span>'
                  f'<span aria-current="page">{t}</span></div>',
                  text, count=1, flags=re.S)
    text = re.sub(r'<p class="art-kicker">.*?</p>',
                  f'<p class="art-kicker">{post["kicker"]}</p>', text, count=1, flags=re.S)
    text = re.sub(r'<h1 class="art-title">.*?</h1>',
                  f'<h1 class="art-title">{t}</h1>', text, count=1, flags=re.S)
    text = re.sub(r'<div class="art-meta">.*?</div>',
                  '<div class="art-meta">By Archivault Team &nbsp;·&nbsp; '
                  f'<time datetime="{DATE}">{DATE_TEXT}</time> &nbsp;·&nbsp; {post["read"]}</div>',
                  text, count=1, flags=re.S)
    text = re.sub(r'<div class="art-body">.*?\n  </div>\n\n  <div class="cta-block">',
                  '<div class="art-body">' + post["body"].rstrip() + '\n  </div>\n\n  <div class="cta-block">',
                  text, count=1, flags=re.S)
    links = []
    for slug, tag, h2 in RELATED:
        links.append(
            f'      <a class="related-card" href="/blog/{slug}">\n'
            f'        <div class="tag">{tag}</div>\n'
            f'        <h4>{htmllib.escape(h2, quote=False)}</h4>\n'
            f'      </a>'
        )
    text = re.sub(r'<div class="related-grid">.*?</div>\n    </div>',
                  '<div class="related-grid">\n' + "\n".join(links) + "\n    </div>\n  </div>",
                  text, count=1, flags=re.S)
    return text


def add_cards():
    index = ROOT / "blog" / "index.html"
    text = index.read_text(encoding="utf-8")
    # remove cards this script owns, so re-runs do not duplicate them
    for post in POSTS:
        text = re.sub(
            r'  <a class="blog-card" href="/blog/' + re.escape(post["slug"]) + r'">.*?</a>\n',
            "", text, flags=re.S,
        )
    cards = []
    for post in POSTS:
        cards.append(
            f'  <a class="blog-card" href="/blog/{post["slug"]}">\n'
            f'    <div class="tag">{post["kicker"]}</div>\n'
            f'    <h2>{htmllib.escape(post["card_h2"], quote=False)}</h2>\n'
            f'    <p>{htmllib.escape(post["card_p"], quote=False)}</p>\n'
            f'    <div class="meta"><time datetime="{DATE}">{DATE_TEXT}</time> '
            f'&nbsp;·&nbsp; {post["read"]}</div>\n'
            f'  </a>\n'
        )
    text = text.replace('<div class="blog-grid">\n', '<div class="blog-grid">\n' + "".join(cards), 1)
    index.write_text(text, encoding="utf-8")
    print(f"  blog/index.html: {len(POSTS)} new cards")


def main():
    template = TEMPLATE.read_text(encoding="utf-8")
    for post in POSTS:
        text = strip_block(template)
        text = set_head(text, post)
        text = set_body(text, post)
        out = ROOT / "blog" / (post["slug"] + ".html")
        out.write_text(text, encoding="utf-8")
        print(f"  {out.name:52s} title={len(post['title']):2d} desc={len(post['desc']):3d}")
    add_cards()


if __name__ == "__main__":
    main()
