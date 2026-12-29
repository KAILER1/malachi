"""Build Malachi Patton's portfolio site into docs/ (what GitHub Pages serves).

Run:  python3 build.py        (from this folder; needs only Python 3.9+, no installs)

Where things live:
  SETTINGS below ........ site address, draft banner, search engines
  content/source.json ... text and image links copied from the old Wix site
  REWRITES, PROJECTS .... the wording each project page actually shows
  home_page(), about_page(), photo_page(), project_page() ... page layouts
  static/ ............... CSS, JS, fonts and the resume PDF, copied into docs/ as-is
Never edit docs/ by hand: every build replaces it.
"""

import html
import json
from pathlib import Path

import shutil

# ---------- SETTINGS: change these ----------
# BASE_PATH: "" if the site is at the root of a domain (a repo named <username>.github.io,
# or a custom domain). "/<repo-name>" if it's a project site at <username>.github.io/<repo-name>/.
BASE_PATH = "/malachi"
# SITE_URL: the public address with no path and no trailing slash. Used for link previews.
SITE_URL = "https://kailer1.github.io"
# CUSTOM_DOMAIN: e.g. "malachipatton.com". Writes docs/CNAME. Leave "" for no custom domain.
CUSTOM_DOMAIN = ""
# DRAFT_BANNER: True shows the orange "draft" strip at the top of every page.
DRAFT_BANNER = True
# ALLOW_SEARCH_ENGINES: False adds noindex so Google won't list the site.
ALLOW_SEARCH_ENGINES = False
# Colours used outside the CSS (tab icon, phone browser bar). Keep them equal to
# --accent and --bg in static/assets/malachi.css.
ACCENT = "#6fd7ff"
BACKGROUND = "#0a0b0c"
INK = "#f2ece1"
# ---------------------------------------------

BASE = BASE_PATH.rstrip("/")
HERE = Path(__file__).resolve().parent
ROOT = HERE / "docs"
SRC = json.loads((HERE / "content" / "source.json").read_text())
P = {p["slug"]: p for p in SRC["projects"]}
E = html.escape

EMAIL = SRC["site"]["email"]
RESUME = f"{BASE}/Malachi-Patton-Resume.pdf"
LINKEDIN = next(s["href"] for s in SRC["site"]["socials"] if s["name"].lower() == "linkedin").replace("http://", "https://")


# ---------- helpers ----------

def para(slug, starts):
    """Return the one paragraph in a project that starts with `starts`, verbatim."""
    hits = [b["text"] for b in P[slug]["text_blocks"] if b["type"] == "paragraph" and b["text"].startswith(starts)]
    assert len(hits) == 1, (slug, starts, len(hits))
    return hits[0]


def media_id(url):
    return url.split("/media/")[1]


def is_wix(url):
    return "wixstatic.com" in url and "/media/" in url


def wix(url, w):
    """A Wix CDN URL resized to w. Local files are returned as-is: they are
    served from static/assets/ and have no resizer in front of them."""
    if not is_wix(url):
        return local_src(url)
    mid = media_id(url)
    ext = mid.rsplit(".", 1)[-1]
    return f"https://static.wixstatic.com/media/{mid}/v1/fit/w_{w},h_{w * 2},q_85/img.{ext}"


def local_src(url):
    """A path inside static/assets/, e.g. "work/holer-01.jpg"."""
    if url.startswith(("http://", "https://", "/")):
        return url
    return f"{BASE}/assets/{url.lstrip('/')}"


def is_light_local(url):
    """True when a local image is mostly light at its edges. On a dark page that
    artwork needs a cream mat, not a dark plate (NOTES 35). Wix-hosted images
    can't be measured at build time, so they are flagged by hand in LIGHT_WIX."""
    if url.startswith(("http://", "https://", "/")):
        return url in LIGHT_WIX
    p = HERE / "static" / "assets" / url.lstrip("/")
    if not p.exists():
        return False
    try:
        from PIL import Image
        im = Image.open(p).convert("L")
        w, h = im.size
        px = im.load()
        edge = []
        for x in range(0, w, max(1, w // 60)):
            edge += [px[x, 0], px[x, h - 1]]
        for y in range(0, h, max(1, h // 60)):
            edge += [px[0, y], px[w - 1, y]]
        return sum(edge) / len(edge) > 205
    except Exception:
        return False


LIGHT_WIX = set()  # add Wix image URLs here when they turn out to be light-ground


def local_dims(url):
    """Read a local image's pixel size at build time so the page reserves space
    for it. Silently skipped if Pillow isn't installed."""
    rel = url.lstrip("/")
    f = Path("static/assets") / rel
    if not f.exists():
        return None, None
    try:
        from PIL import Image
        with Image.open(f) as im:
            return im.size
    except Exception:
        return None, None


def img_tag(im, alt, sizes="(max-width: 720px) 100vw, 50vw", eager=False, lightbox=True):
    url = im["url"]
    w, h = im.get("width"), im.get("height")
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    if not is_wix(url):
        if not (w and h):
            w, h = local_dims(url)
        dims = f' width="{w}" height="{h}"' if w and h else ""
        return (f'<img src="{local_src(url)}" alt="{E(alt)}"{dims} {load} decoding="async" />')
    dims = f' width="{w}" height="{h}"' if w and h else ""
    srcset = f'{wix(url, 800)} 800w, {wix(url, 1600)} 1600w, {wix(url, 2400)} 2400w'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    tag = f'<img src="{wix(url, 1600)}" srcset="{srcset}" sizes="{sizes}" alt="{E(alt)}"{dims} {load} decoding="async" />'
    return tag


# A <video> has no intrinsic size until its metadata loads, so without these
# it collapses to a thin strip and then jumps once the file arrives. The Wix
# scrape carries the real pixel size and a poster frame for every video, so
# look them up by URL and emit width/height (which the global `height:auto`
# turns into a reserved aspect ratio, exactly as for images) plus the poster.
VIDEO_META = {v["url"]: v for pr in SRC["projects"] for v in pr.get("videos_detail", []) if v.get("url")}


def video_tag(src, label):
    m = VIDEO_META.get(src, {})
    dims = f' width="{m["width"]}" height="{m["height"]}"' if m.get("width") and m.get("height") else ""
    poster = f' poster="{wix(m["poster"], 1600)}"' if m.get("poster") else ""
    return (
        f'<video controls playsinline preload="metadata"{dims}{poster} aria-label="{E(label)}">'
        f'<source src="{src}#t=0.5" type="video/mp4" /></video>'
    )


def text_html(blocks):
    out = []
    for b in blocks:
        if isinstance(b, tuple) and b[0] == "h":
            out.append(f"<h3>{E(b[1])}</h3>")
        elif isinstance(b, tuple) and b[0] == "q":
            out.append(f"<blockquote>{E(b[1])}</blockquote>")
        elif isinstance(b, tuple) and b[0] == "ul":
            out.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + "</ul>")
        else:
            out.append(f"<p>{E(b)}</p>")
    return "".join(out)


def kinetic(text, start=0):
    """Split a line into per-letter spans. Orbitron has no width axis, so the
    JS drives tracking, lift and glow per letter; --i carries the stagger.
    `start` keeps the index running across two stacked lines of the headline."""
    words, i = [], start
    for word in text.split(" "):
        spans = "".join(f'<span class="k-l" style="--i:{i + n}">{E(c)}</span>' for n, c in enumerate(word))
        words.append(f'<span class="k-w">{spans}</span>')
        i += len(word)
    return " ".join(words)


# ---------- shared chrome ----------

def head(title, desc, path, og_image=None):
    og = f'<meta property="og:image" content="{og_image}" />' if og_image else ""
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <title>{E(title)}</title>
    <meta name="description" content="{E(desc)}" />
    {"" if ALLOW_SEARCH_ENGINES else '<meta name="robots" content="noindex" />'}
    <meta name="theme-color" content="{BACKGROUND}" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{E(title)}" />
    <meta property="og:description" content="{E(desc)}" />
    <meta property="og:url" content="{SITE_URL}{path}" />
    {og}
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='{BACKGROUND.replace('#', '%23')}'/%3E%3Crect y='27' width='32' height='5' fill='{ACCENT.replace('#', '%23')}'/%3E%3Ctext x='16' y='22' font-family='Arial Black,Arial' font-weight='900' font-size='17' text-anchor='middle' fill='{INK.replace('#', '%23')}'%3EMP%3C/text%3E%3C/svg%3E" />
    <link rel="preload" href="{BASE}/assets/fonts/saira-var.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="{BASE}/assets/malachi.css" />
    <script type="module" src="{BASE}/assets/malachi.js"></script>
  </head>
  <body>
"""


def top(current):
    """The mission rail. Fixed on the left at desktop, a scrolling bar on phones.
    data-sec ties a link to a home-page section so the rail can track scrolling."""
    items = [
        ("01", "Work", BASE + "/#work", "work", "work"),
        ("02", "Photo", BASE + "/photography/", "photography", "photo"),
        ("03", "About", BASE + "/about/", "about", None),
        ("04", "Resume", RESUME, "resume", None),
        ("05", "Contact", "mailto:" + EMAIL, "contact", "comms"),
    ]
    links = []
    for num, label, href, key, sec in items:
        cur = ' aria-current="page"' if key == current else ""
        ext = ' target="_blank" rel="noopener"' if href == RESUME else ""
        data = f' data-sec="{sec}"' if sec else ""
        links.append(f'<a href="{href}"{cur}{ext}{data}><b>{num}</b><span>{label}</span></a>')

    banner = ('    <p class="mp-proto">Draft redesign. The text comes from <a href="https://www.malachipatton.com/" '
              'target="_blank" rel="noopener">malachipatton.com</a> and Malachi\'s resume.</p>\n') if DRAFT_BANNER else ""
    return f"""    <a class="skip" href="#main">Skip to content</a>
{banner}    <header class="mp-top">
      <a class="mp-logo" href="{BASE}/">Malachi Patton<span>Designer &amp; Copywriter</span></a>
      <nav class="mp-nav" aria-label="Main">{"".join(links)}</nav>
      <p class="mp-top__in"><span>NYC · Open to work</span><i aria-hidden="true"></i></p>
    </header>
"""


def foot():
    return f"""    <footer class="mp-foot" id="comms">
      <div class="mp-foot__in">
        <p class="eyebrow">06 — Comms <i>/</i> Open to junior creative roles</p>
        <p class="display"><a href="mailto:{EMAIL}">{E(EMAIL)}</a></p>
        <div class="mp-foot__row">
          <span>Malachi Patton · New York City</span>
          <span><a href="{RESUME}" target="_blank" rel="noopener">Resume (PDF) ↗</a> &nbsp;·&nbsp; <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a></span>
        </div>
      </div>
    </footer>
  </body>
</html>
"""


# ---------- projects (in display order) ----------
# Order: advertising campaigns first (he wants a career in advertising),
# strongest proof first, the AI hackathon product and the spec poster series after.

PROJECTS = []

# --- TALLIED ---
s = "tallied"
T = P[s]["images"]
PROJECTS.append(dict(
    slug="tallied", src=s, title="TALLIED",
    kind="Civic campaign · Hackathon", badge="Audience Award",
    line="Tell the city. Get an answer.",
    summary=para(s, "A civic reporting service").replace(" which is built around", ", built around"),
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "Civic by Design 2026 · AIGA New York × Designpreneurs · NYC Government Hackathon"),
        ("Format", "Two days · Team of four · Nov 2026"),  # date: resume
        ("My role", "Brand and campaign, window decal, copy, presentation"),
        ("Outcome", "Winner, Audience Award"),
    ],
    links=[("Presentation (Figma) ↗", "https://www.figma.com/deck/kCwU7hIgbBK5BtYoEc3u0E")],
    hero=dict(kind="img", im=T[0], alt="TALLIED logo: tally marks and the line “Fixed by a neighbor.”"),
    video=dict(src=P[s]["videos"][0], label="TALLIED campaign video"),
    sections=[
        ("The brief", [para(s, "The NYC Office of Technology")]),
        ("The problem", [para(s, "2.5 million New Yorkers can't fully")]),
        ("The insight", [("q", para(s, "The city already has a trusted network")), para(s, "13,000 bodegas")]),
        ("How it works", [para(s, "1 · The neighbor speaks"), para(s, "2 · The city answers"),
                          para(s, "3 · The block sees").replace("and its not just", "and it's not just")]),
        ("The hardest part to design", [("q", para(s, "The window doesn't only say Fixed")), para(s, "Most civic trackers")]),
        ("The identity", [para(s, "TALLIED is past tense"), para(s, "Color — five"), para(s, "City blue #1B44E8"),
                          para(s, "Orange is work-zone orange"), para(s, "Type: Archivo Black")]),
    ],
    gallery=[
        dict(cols=3, ratio="4 / 5", items=[(T[i], f"TALLIED poster, {lang}") for i, lang in
                            zip(range(1, 7), ["English", "Spanish", "Bengali", "Arabic", "Russian", "Chinese"])]),
    ],
    sections2=[
        ("The campaign", [para(s, "Six posters in English")]),
    ],
    gallery2=[
        dict(cols=2, items=[(T[7], "TALLIED billboard"), (T[8], "TALLIED window decal")]),
        dict(cols=2, items=[(T[9], "The TALLIED slip scanner and stubs"), (T[10], "TALLIED paper slips being filled in")]),
        dict(cols=3, items=[(T[i], "TALLIED in place on a New York street") for i in (11, 12, 14, 15, 18, 19)]),
    ],
    role=[para(s, "I co-designed the brand"),
          ("ul", [para(s, "- The window decal")[2:], para(s, "- The color system")[2:],
                  "Came up with the name TALLIED", "Designed the final presentation"])],
    outcome=[para(s, "Audience Award, voted by")],
    credits=[("Nour Mohsen", "Concept and system design"), ("Aarohi Lal", "Brand and campaign, posters"),
             ("Isik Erturk", "Logo and slips"), ("Malachi Patton", "Brand and campaign, window decal, copy, presentation")],
))

# --- The Black Canon ---
s = "the-black-canon-moments-frozen-in-time"
V = P[s]["videos"]
PROJECTS.append(dict(
    slug="the-black-canon", src=s, title="The Black Canon",
    kind="Client campaign · Film", badge="Produced",
    line="Moments Frozen In Time.",
    summary="Two films for The Black Canon, an archive of Black art, film and history. The task was making people care about something they didn't know existed, without the work feeling like a history lesson.",  # his Problem section
    cover=None, cover_video=V[1],
    facts=[
        ("Client", "The Black Canon"),
        ("Agency", "100 Roses from Concrete · May – Jul 2026"),  # resume
        ("My role", "Copywriter: research, scripts, ad copy, storyboards; shot video on set"),  # resume + site
        ("Outcome", "Both films were selected by the client and produced."),
    ],
    links=[],
    hero=dict(kind="video", src=V[0], label="The Black Canon, film 1"),
    sections=[
        ("The problem", [
            # Run-on split into two sentences; otherwise verbatim.
            para(s, "The Black Canon preserves").replace("history they have an archive", "history. They have an archive"),
        ]),
        ("The idea", [para(s, "We positioned the collection"), para(s, "That thinking shaped a two-film campaign")]),
    ],
    gallery=[dict(cols=1, items=[], videos=[(V[1], "The Black Canon, film 2")])],
    role=[para(s, "Copywriter. I helped"),
          # resume bullets
          ("ul", ["Wrote scripts and ad copy for The Black Canon’s digital and social campaign, from research and storyboards to production.",
                  "Presented concepts to the client with the creative team; turned revisions around same or next day.",
                  "Supported two films from pre-production through the shoot, and shot video on set."])],
    outcome=[para(s, "Both films were selected")],
    credits=[("Account managers", "Sydney Spotts, Merina Begum"), ("Art directors", "Cing Dim, Nicole Rosas, Amy Le"),
             ("Copywriters", "Chelsea Edwards, Malachi Patton, Ilyssa Pitzer"),
             ("Production", "Maya Dubose, Marilyn Gayosso, Ethan Hutchins"),
             ("Project managers", "Mehmet Vardal, Nicholas Fernandez"),
             ("Strategy", "Gregery Clemons Jr, Yukta Kulkarni")],
    credits_by_role=True,
))

# --- REPLY. ---
s = "civic-by-design"
R = P[s]["images"]
PROJECTS.append(dict(
    slug="reply", src=s, title="REPLY.",
    kind="Brand · Figma Challenge", badge=None,
    line="A civic brand built on honesty instead of reassurance.",
    summary=para(s, "REPLY. doesn’t promise").split(" An officer")[0],
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "Figma Challenge · Civic by Design"),
        ("Brief", "Design a creative noise complaint solution where New Yorkers actually get closure."),
        ("Deliverables", "Brand, two posters"),
    ],
    links=[],
    hero=dict(kind="img", im=R[2], alt="Both REPLY. posters on a subway platform wall"),
    sections=[
        ("The challenge", [para(s, "New Yorkers file roughly"), para(s, "Design a creative noise")]),
        ("The solution", [para(s, "REPLY. doesn’t promise"), para(s, "The name is the one word")]),
        ("Strategy", [para(s, "Most responses to this brief"), para(s, "Two posters built as opposites")]),
    ],
    gallery=[dict(cols=2, items=[(R[0], "REPLY. poster: a small orange 137 over a ghosted 21,466"),
                                 (R[1], "REPLY. poster: “You filed. Here’s what happened.” on flat orange")])],
    sections2=[
        ("The system", [para(s, "Colors with a civic claim"), para(s, "Type as the whole system"), para(s, "Every number sourced")]),
    ],
))

# --- Fentanyl ---
s = "fentanyl-project"
F = P[s]["images"]
PROJECTS.append(dict(
    slug="fentanyl", src=s, title="Fentanyl Project",
    kind="Public awareness · Posters", badge=None,
    line="I wanted the typography to carry the entire message.",  # his Solution, verbatim
    summary="Three posters for New Yorkers aged 18 to 40, one each for injection, pills and powder, the ways people can be exposed to fentanyl without knowing it.",  # condensed from his Solution and Target Audience
    cover=P[s]["cover_image"],
    facts=[
        ("Audience", "Adults aged 18–40 in NYC"),
        ("Deliverables", "Three typographic posters"),
        ("My role", "Designer, copywriter and strategist"),
    ],
    links=[],
    hero=None,
    gallery_first=[dict(cols=3, items=[(F[0], "Fentanyl poster: type shaped into a syringe"),
                                       (F[1], "Fentanyl poster: type shaped into pills"),
                                       (F[2], "Fentanyl poster: type shaped into a pile of powder")])],
    sections=[
        ("The problem", [para(s, "According to the NYC Department")]),
        ("Why I chose fentanyl", [para(s, "For this campaign, I selected fentanyl")]),
        ("The solution", [para(s, "For this campaign I wanted the typography")
                          .replace("Rather than relying on graphic image I wanted the words themselves construct",
                                   "Rather than relying on a graphic image, I wanted the words themselves to construct")]),
    ],
))

# --- CityTechLink ---
s = "citytechlink"
C = P[s]["images"]
PROJECTS.append(dict(
    slug="citytechlink", src=s, title="CityTechLink",
    kind="Product · AI Hackathon", badge="3rd place",
    line="A concept that turns commutes into study sessions, with AI-generated lessons and peer matching.",  # resume bullet
    summary=para(s, "City Tech students spend hours"),
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "AI Design Hackathon · Designpreneurs × COMD, NYC College of Technology"),
        ("Timeline", "Under 24 hours · Apr 2026"),  # date: resume
        ("My role", "Co-developer"),  # resume
        ("Tools", "Claude, ChatGPT, Gemini, Lovable, Luma AI, Flora, Gamma"),
        ("Outcome", "3rd place"),
    ],
    links=[],
    hero=dict(kind="video", src=P[s]["videos"][0], label="CityTechLink pitch video"),
    sections=[
        ("The problem", [para(s, "City Tech students are commuters").replace("one direction ,", "one direction,"),
                         para(s, "After speaking with classmates")]),
        ("Our thinking", [("q", "The commute already happens."), para(s, "The core insight driving"), para(s, "We also knew that any solution")]),
        ("The solution", [para(s, "CityTechLink is a two-part system"),
                          ("h", "Track 1 — The app"), para(s, "The CityTechLink mobile app"), para(s, "Beyond studying")]),
    ],
    gallery=[dict(cols=2, items=[(C[0], "CityTechLink app screens: onboarding and home"),
                                 (C[1], "CityTechLink app screens: study session")])],
    sections2=[("", [("h", "Track 2 — The Commute Hub"), para(s, "The CityTechLink Commute Hub")])],
    gallery2=[dict(cols=2, items=[(C[2], "Commute Hub display at Jay Street–MetroTech station"),
                                  (C[3], "CityTechLink interface: “Play together. Talk only if you want.”")])],
    role=["Built and presented a working prototype, PRD and pitch video in under 24 hours using Claude, ChatGPT, Gemini, Lovable and Luma."],  # resume
    extra2=[("The AI behind it", [para(s, "The platform is powered by four AI")])],
    outcome=[para(s, "CityTechLink was developed in under 24 hours")],
    extra=[("Deliverables", [para(s, "Live clickable prototype")])],
    credits=[("Team", "Malachi Patton, Valeria Lee, Vicky Dominguez")], credits_by_role=True,
))

# --- OHG ---
s = "ohg-campaign"
O = P[s]["images"]
PROJECTS.append(dict(
    slug="obesity-without-stigma", src=s, title="Obesity Without Stigma",  # resume name; "Obesity Without Stigma Campaign" on his site
    kind="Health campaign · Omnicom Health", badge="2nd place",
    line="Small steps add up.",  # headline from his posters
    summary=para(s, "Inspire patients and HCPs").replace("HCPs", "healthcare providers (HCPs)"),
    cover=O[1]["url"],  # the doctor-and-patient poster: Malachi's own design, not a team piece
    facts=[
        ("Context", "Omnicom Health Brand Challenge · Oct – Nov 2025"),  # resume
        ("Audience", "Individuals and communities seeking professional weight-loss support"),
        ("My role", "Copywriter and designer: campaign copy, the poster, the icon set and every mock-up"),  # resume
        ("Outcome", "2nd place"),  # resume
    ],
    links=[],
    hero=dict(kind="video", src=P[s]["videos"][0], label="Obesity Without Stigma campaign video"),
    sections=[
        ("The problem", [para(s, "Obesity is often viewed")]),
        ("The insight", [para(s, "Through research and team discussion")]),
        ("Strategic idea", [para(s, "Our strategy centered")]),
        ("Execution", [para(s, "To bring the idea to life")]),
    ],
    gallery=[dict(cols=3, items=[(O[1], "Obesity Without Stigma poster: doctor and patient shaking hands"),
                                 (O[2], "Obesity Without Stigma poster: “Small steps add up”"),
                                 (O[4], "Obesity Without Stigma recipe card")], videos=[]),
             dict(cols=1, items=[(O[0], "Obesity Without Stigma rewards app screens")]),
             dict(cols=2, items=[(O[3], "Obesity Without Stigma billboard: “Small steps add up. Earn rewards when you fight obesity!”"),
                                 (O[5], "Obesity Without Stigma poster at a subway entrance"),
                                 (O[6], "Obesity Without Stigma digital billboard on the street"),
                                 (O[7], "Obesity Without Stigma social post")])],
    outcome=["2nd place, Omnicom Health Brand Challenge."],  # resume
    extra=[("Reflection", [para(s, "This project strengthened")])],
    credits=[("COMD team", "Erika Maza, Melissa Marana, Shay Paz, Miranda Norris, Amir Gamble and Malachi Patton")],
    credits_by_role=True,
))

# --- Invisible Poverty ---
s = "invisible-poverty"
I = P[s]["images"]
PROJECTS.append(dict(
    slug="invisible-poverty", src=s, title="Invisible Poverty",
    kind="Awareness campaign · Photography", badge=None,
    line="My project is focused on invisible poverty, specifically student poverty.",  # his overview (comma added)
    summary="An awareness campaign about students who struggle to cover basic needs, told with documentary-style photography and facts.",  # condensed from his overview
    cover=P[s]["cover_image"],
    facts=[
        ("My role", "Solo project, full creative control"),
        ("Deliverables", "Posters, billboards, social posts, documentary photography, website"),
    ],
    links=[("Campaign website (Figma)", "https://www.figma.com/make/YOCzRHXSNN9yh9mvzJd44v/Website")],
    hero=dict(kind="img", im=I[20], alt="Invisible Poverty billboard mockup"),
    sections=[
        ("Overview", [para(s, "My project is focused on invisible poverty")]),
        ("Strategy", [para(s, "This awareness campaign aims")
                      .replace("This project will contain", "The project contains")
                      .replace("I will also build a website that contains", "A campaign website carries")]),
    ],
    # All 26 images from the source page. Images 7-11, 14-18, 21 and 23-25 were
    # left out of the first build; they are grouped below by their pixel
    # dimensions, which is the only thing that distinguishes them without
    # opening each one. Malachi to confirm the labels.
    gallery=[dict(cols=5, ratio="9 / 16", items=[(I[i], "Invisible Poverty poster, black-and-white portrait with headline") for i in range(5)]),
             dict(cols=2, items=[(I[5], "Invisible Poverty billboard: “The heaviest backpack is the one nobody else can see”"),
                                 (I[6], "Invisible Poverty billboard: “How do you do homework if you are homeless”")]),
             dict(cols=3, items=[(I[7], "Invisible Poverty billboard mockup"),
                                 (I[8], "Invisible Poverty billboard mockup"),
                                 (I[9], "Invisible Poverty billboard mockup")]),
             dict(cols=3, items=[(I[10], "Invisible Poverty social post"),
                                 (I[11], "Invisible Poverty social post"),
                                 (I[17], "Invisible Poverty social post")]),
             dict(cols=3, items=[(I[12], "Invisible Poverty poster in a bus shelter"), (I[13], "Invisible Poverty poster on the street"),
                                 (I[19], "Invisible Poverty poster mockup")]),
             dict(cols=3, items=[(I[14], "Documentary photograph from the Invisible Poverty campaign"),
                                 (I[15], "Documentary photograph from the Invisible Poverty campaign"),
                                 (I[16], "Documentary photograph from the Invisible Poverty campaign"),
                                 (I[18], "Documentary photograph from the Invisible Poverty campaign"),
                                 (I[21], "Documentary photograph from the Invisible Poverty campaign")]),
             dict(cols=2, items=[(I[22], "Invisible Poverty campaign website on a laptop"),
                                 (I[23], "Invisible Poverty campaign website on a laptop"),
                                 (I[24], "Invisible Poverty campaign website on a laptop"),
                                 (I[25], "Invisible Poverty campaign website on a laptop")])],
))

# --- Nike ---
s = "nike"
N = P[s]["images"]
PROJECTS.append(dict(
    slug="nike", src=s, title="Nike: Play for the World",
    kind="Spec campaign · Posters", badge=None,
    line=para(s, "When the ball becomes the world").split(".")[0] + ".",
    summary="Four posters that tie each athlete's moment of action to the world they represent.",  # condensed from his Solution
    cover=P[s]["cover_image"],
    facts=[
        ("Audience", "Performance-driven high school and emerging professional athletes"),
        ("Deliverables", "Four posters"),
        ("My role", "Designer, copywriter, strategist"),
    ],
    links=[],
    hero=None,
    gallery_first=[dict(cols=4, ratio="2 / 3", items=[(N[i], "Play for the World poster") for i in range(4)])],
    sections=[
        ("The problem", [para(s, "Nike has long owned performance")]),
        ("Audience", [para(s, "The target audience is")]),
        ("The solution", [para(s, "The solution that I have")
                          .replace("The solution that I have for this problem is by visually integrating",
                                   "My solution visually integrates")]),
        ("Why it's important", [para(s, "When the ball becomes the world")]),
    ],
))


# ---------- plain-language rewrites ----------
# Malachi likely drafted some of his write-ups with AI. These rewrite them in plain
# language: same facts and ideas, none of the slogan-y phrasing. The originals stay
# in source.json. Lines that are actual campaign copy (poster headlines, taglines)
# are left as he wrote them.

REWRITES = {
    "tallied": dict(
        summary="A civic reporting service for the 2.5 million New Yorkers who can't reach the city online, run through the corner shops they already walk into.",
        sections=[
            ("The brief", ["The NYC Office of Technology and Innovation asked how New Yorkers and city government could interact more easily. We picked potholes as the test case, and New Yorkers without digital access as the audience."]),
            ("The problem", ["About 2.5 million New Yorkers can't fully use the city's apps and websites. They're often the people most affected by a broken street, and the least able to report it.",
                             "Even when someone does file a report, they rarely hear what happened to it. If nobody answers, people stop reporting, and the city loses track of its own streets."]),
            ("The insight", [("q", "The city already has a trusted network it isn't using."),
                             "New York has about 13,000 bodegas, laundromats and barbershops. They stay open late, the staff speak the languages of the block, and people trust them because they aren't the government. That matters for anyone who avoids city offices.",
                             "The city has done this before. A Department of Health program paid corner shops $500 each to act as civic infrastructure, so we were building on a relationship that already works."]),
            ("How it works", ["1. Report it. At the counter, you fill in a paper slip saying where the problem is and what it is, feed it into a small scanner and keep a numbered stub. You don't need an app, a name or an ID. The person behind the counter can read the slip aloud, help fill it in and speak your language.",
                              "2. The city handles it. The report goes into 311 and on to the Department of Transportation, the way reports already do. There's no new agency or database. The scanner is the only new object in the whole system.",
                              "3. The block sees the result. After the repair, the crew sprays a temporary stencil on the spot: “Fixed by a neighbor.” Your stub number shows up on a screen in the shop window, so the whole street sees that the city responded."]),
            ("The hardest part to design", ["The window screen has four statuses: Heard, Checked, Fixed and Bigger job.",
                                            "Most civic trackers only ever show successes, and people learn to ignore them. Including the outcomes where nothing has been fixed yet is what makes “Fixed” believable. It's the decision I'd defend hardest in the project."]),
            ("The identity", ["The name is past tense on purpose. The city can't promise every repair, but it can promise your report was counted. The logo is a tally: four strokes for reports, and a fifth across them once they're answered. It has three states: Said, Heard and Answered.",
                              "The five colors each come from something on the street: city blue (#1B44E8) for the city, signal orange (#F5821F) for cones, vests and repairs in progress, street yellow (#FFD60A) for road paint, asphalt navy (#0B2149) for the road, and slip cream (#F4F1EA) for the paper slip.",
                              "Archivo Black is used on signs, stencils and anything read from a distance. Public Sans is used on the slip and anything read up close."]),
        ],
        sections2=[
            ("The campaign", ["Six posters, in English, Spanish, Bengali, Chinese, Russian and Arabic. Each one was designed in its own script instead of being translated at the end, and the Arabic runs right to left.",
                              "Each poster goes where its language is spoken: Bengali in Parkchester, Russian in Brighton Beach, Chinese in Sunset Park, Spanish on Fordham Road and Arabic on Victory Boulevard. The campaign also includes the window decal, a billboard, the slip and stub, the shop-window screens and the street stencil."]),
        ],
        role=["I co-designed the brand and campaign. My parts:",
              ("ul", ["The window decal. It has to be recognizable from across the sidewalk, in a shop window already full of lottery, ATM and EBT signs, so I designed it as one system with the posters.",
                      "The color system, including the case for work-zone orange over the original yellow.",
                      "The name, TALLIED.",
                      "The final presentation."])],
        outcome=["We won the Audience Award, voted on by about 140 attendees, none of them competing designers. The service is meant for ordinary New Yorkers, so a general audience's vote was the right kind of win."],
    ),
    "the-black-canon": dict(
        summary="Two films for The Black Canon, an archive of Black art, film and history. Few people knew it existed, and we had to make them care without it feeling like a history lesson.",
        sections=[
            ("The problem", ["The Black Canon holds an important archive of Black art, film and history, but hardly anyone knows about it. Without visibility, it can't attract donors."]),
            ("The idea", ["We presented the archive as a source of original ideas rather than a record of the past. Our research looked at how the Getty Foundation and the Schomburg Center use their archives to inspire artists. As AI-generated content spreads, real cultural history becomes more valuable.",
                          "That led to two films. The first is set inside the archive, among its records, posters and photographs. The second puts young Black New Yorkers alongside the figures who came before them, to show the history is still being passed down."]),
        ],
        role=["I was one of three copywriters. I helped with research, wrote scripts and storyboards, and supported production on set.",
              ("ul", ["Wrote scripts and ad copy for the digital and social campaign.",
                      "Presented concepts to the client with the creative team, and turned revisions around the same or next day.",
                      "Worked on both films from pre-production through the shoot, and shot video on set."])],
        outcome=["The client chose both films, and both were produced."],
    ),
    "reply": dict(
        line="A noise-complaint service that always tells you what happened.",
        summary="REPLY. tells New Yorkers what came of their noise complaint, including when nothing could be done.",
        sections=[
            ("The challenge", ["New Yorkers file about 610,000 noise complaints a year, more than any other kind of complaint (NYC Open Data, 311). Most people who file one never find out what happened.",
                               "The brief was to design a noise-complaint solution that gives people closure."]),
            ("The solution", ["REPLY. tells you what happened, including when nothing did. For example: an officer arrived at 5:42 AM, the noise had already stopped, and under the noise code no violation could be issued. That's a worse outcome than a ticket, but a better experience than hearing nothing.",
                              "The name is the one thing the city never does. The period is the logo, and it stands for an ending, which every complaint should get."]),
            ("Strategy", ["Most responses to this brief build a status tracker. An honest tracker for this system would read Received, Routed, Closed, no violation observed: a dead end. I made that dead end the design problem.",
                          "The two posters work as opposites. The first holds back: a faint 21,466 sits behind a small orange 137, so you see the scale of the failure before you read anything. The second says it plainly on flat orange, “You filed. Here’s what happened.”, and includes a line most campaigns wouldn't run: “Even when the answer is that nothing was done.”"]),
        ],
        sections2=[
            ("The system", ["Blue and orange come from the New York City flag and the subway. Orange stands for the complaint and blue for the answer.",
                            "Archivo Black is the display face, and IBM Plex Mono handles data and captions, since the service is really a record of what happened. Each surface uses two type sizes, one left margin and five colors.",
                            "Every number is sourced where it appears, citing NYC Open Data and the State Comptroller's audits."]),
        ],
    ),
    "fentanyl": dict(
        sections=[
            ("The problem", ["Provisional data from the NYC Department of Health and Mental Hygiene shows 441 overdose deaths in the first quarter of 2025 alone. Overdose deaths are down from their peak, but fentanyl is still a central driver of them.",
                             "It's especially dangerous because it's often mixed into other drugs without the user knowing. Someone may think they're taking a familiar drug or a single pill, with no way to tell it contains fentanyl."]),
            ("Why I chose fentanyl", ["Fentanyl is still a leading cause of overdose deaths in New York City, even as the totals fall. A lot of the risk comes from people taking it without knowing. You can't see or detect it, so the campaign has to show how hidden and immediate the danger is."]),
            ("The solution", ["I let the type make the image. Each of the three posters covers one way people are exposed without knowing it: injection, pills and powder. The text is shaped into each form, so the words and the picture are the same thing.",
                              "Scale, weight and placement pick out the key words so they register first. I wanted the posters to be direct without being sensational."]),
        ],
    ),
    "citytechlink": dict(
        summary="City Tech students spend hours a week on the train with nothing to do. CityTechLink turns that into study time, with AI-generated study sessions, real-time matching with classmates, and a Commute Hub for students riding the same line.",
        sections=[
            ("The problem", ["City Tech is a commuter school. The average student spends 47 minutes getting to campus each way, which adds up to more than 500 hours a year of unstructured time on the train. Even though they ride the same trains to the same place, students arrive feeling isolated and disconnected.",
                             "When we talked to classmates, three complaints kept coming up: the commute feels like wasted time, it's lonely even with other students around, and the sense of community stops at the campus door."]),
            ("Our thinking", ["The commute happens anyway, so we didn't ask students to change their routine. We asked what that time could feel like instead.",
                              "We also knew nobody wants to approach strangers on a morning train with their headphones in. Everything had to be low pressure, optional and in the student's control. That led to two parts, one digital and one physical, that feed into the same experience."]),
            ("The solution", [("h", "Track 1: The app"),
                              "The app uses AI to match students on the same subway line in real time, for shared games and study sessions with no in-person contact. Its main feature, Smart Study Sessions, reads a student's syllabus and builds a quiz around their next exam or deadline. Students are matched by major, current courses and subway line, so the matches feel relevant.",
                              "Students can also join optional games: head-to-head quizzes, group puzzles and trivia. Everything is silent by default, and voice and chat only turn on if the student chooses."]),
        ],
        sections2=[("", [("h", "Track 2: The Commute Hub"),
                         "The Commute Hub is a concept for a digital display at Jay Street–MetroTech station. It shows how many City Tech students are in transit, the day's leaderboard from the app, and a challenge to join before the train arrives. A QR code brings new users to the app.",
                         "The display builds awareness on the platform, and the app carries the experience onto the train."])],
        extra2=[("The AI behind it", ["Four AI pieces power the platform: a language model that reads syllabi and writes study content, a matching algorithm that pairs students by route and classes, an AI video system for onboarding, and a display engine that updates the Hub screen with live activity."])],
        outcome=["We built CityTechLink in under 24 hours at a two-day AI Design Hackathon hosted by Designpreneurs with COMD at NYC College of Technology. It placed 3rd."],
    ),
    "obesity-without-stigma": dict(
        summary="A campaign to get patients and healthcare providers to treat obesity earlier and medically, by taking away the stigma around it.",
        sections=[
            ("The problem", ["Obesity is often treated as a question of willpower rather than a chronic medical condition. That stigma keeps patients from seeking treatment and keeps doctors from stepping in early, so care gets delayed until things are more serious.",
                             "We needed to move the conversation from blame to medicine."]),
            ("The insight", ["Through research and team discussion, we found that many patients believe their condition is entirely their own fault. That belief leads to shame, avoidance and delayed treatment."]),
            ("Strategic idea", ["We positioned obesity as a treatable medical condition. The campaign makes medical treatment feel normal and encourages patients to raise it with their doctors sooner. The tone had to be supportive, never corrective."]),
            ("Execution", ["We built a reward system that rewards patients for real, medically guided steps, like booking an appointment or starting a care plan. Rewarding small wins makes treatment feel less overwhelming and makes acting early feel doable."]),
        ],
        extra=[("Reflection", ["This project showed me how much tone and framing matter when you talk about a sensitive health condition, and that the strategy has to be clear before the visuals can be."])],
    ),
    "invisible-poverty": dict(
        sections=[
            ("Overview", ["This project is about student poverty: students who can't afford their basic needs while they're in school. The campaign uses documentary-style photography and data to make that struggle visible and to push back on the idea that it doesn't happen. I had full creative control."]),
            ("Strategy", ["The campaign opens with facts to correct common misconceptions, then gets quieter and more personal through individual stories and photos. That way it informs people first and then connects with them.",
                          "It includes a series of posters and billboards built around documentary-style photography, plus a website with more information about the campaign."]),
        ],
    ),
    "nike": dict(
        sections=[
            ("The problem", ["Nike already owns performance. The challenge was to show that sport is bigger than any one athlete. Events like the Olympics celebrate unity, but most sports marketing still focuses on personal achievement. I wanted to show that when athletes compete, they represent something larger than themselves."]),
            ("Audience", ["Performance-driven athletes who care about both personal excellence and the wider world. That includes high school students and emerging pros who live in digital culture and see their sport as part of their identity."]),
            ("The solution", ["I put the world into the moment of play. Instead of showing athletes as isolated figures, each poster ties their action to the world they represent. Selective color, like the yellow highlight, shows their energy reaching past them, and highlighting the gear shows Nike as what connects athletes to the world they play for."]),
            ("Why it's important", ["Once the ball is the world, each game is about more than one athlete or one medal, and Nike is the brand that connects them to it."]),
        ],
    ),
}
for _p in PROJECTS:
    _p.update(REWRITES.get(_p["slug"], {}))

# --- Pinocchio Reimagined (illustration, Side Ops) ---
# Images are local files under static/assets/, not Wix URLs.
PIN_COVER = {"url": "work/pinocchio-cover.webp"}
PIN_ALLEY = {"url": "work/pinocchio-alley.webp"}
PROJECTS.append(dict(
    slug="pinocchio", src=None, title="Pinocchio Reimagined",
    kind="Illustration \u00b7 Character design", badge=None,
    line="A childhood story retold as psychological horror.",
    summary="A retelling of Pinocchio in which the lie that gives him away becomes the thing that kills.",
    cover="work/pinocchio-cover.webp",
    facts=[
        ("Format", "Cover and interior illustration"),
        ("My role", "Illustrator and writer"),
    ],
    links=[],
    hero=dict(kind="img", im=PIN_COVER,
              alt="Pinocchio in profile, his face a cracked skull, his nose extended into a blood-covered blade. The words “No strings on me” run alongside it."),
    sections=[
        ("The challenge", ["Reimagine a well-known childhood story in a way that shifts its tone and meaning while keeping the narrative clear."]),
        ("The approach", [
            "I explored deception, consequence and the loss of innocence by altering the visual tone and atmosphere of the story. "
            "The cover and the interior layouts were built to create unease through contrast, shadow and distortion. "
            "By manipulating familiar imagery into something unsettling, the project reframes a traditional moral tale as a psychological horror."]),
        ("The story", [
            "Pinocchio lives among the villagers of a small Italian town, desperate to be accepted as one of them despite being made of wood. "
            "At first the villagers are wary but curious about the puppet boy brought to life. He wants nothing more than to fit in, to make "
            "friends, and to be seen as normal. But whenever he lies his nose grows, however small the lie, and the sharp splintered nose "
            "becomes a danger to anyone standing near him.",
            "As strange injuries start appearing around the village, people whisper about the wooden boy and the curse he carries. Pinocchio "
            "panics and hides the truth, telling more lies to protect himself from rejection, and each lie makes the transformations more "
            "violent and unpredictable. The villagers\u2019 curiosity turns to fear, then to anger. They watch him closely, convinced he is the "
            "cause of the harm spreading through the town.",
            "He is trapped between the villagers who want answers and his own growing fear that he may truly be dangerous. The more he tries "
            "to cover the truth, the more his body betrays him. When the villagers finally confront him, his nose becomes a weapon and kills "
            "everyone around him. He is horrified at first. Then he realises he does not need to be accepted by anyone, that he is better off "
            "alone, and he begins killing the rest of the villagers until no one is left alive."]),
    ],
    gallery=[dict(cols=1, items=[(PIN_ALLEY,
        "A cobblestone alley at night. Pinocchio stands under a streetlight casting a long shadow, blood running from the tip of his nose, "
        "three bodies on the stones around him.")])],
))

# --- Salvia 'Big Blue' (botanical illustration, Side Ops) ---
SALVIA = {"url": "work/salvia.webp"}
PROJECTS.append(dict(
    slug="salvia", src=None, title="Salvia \u2018Big Blue\u2019",
    kind="Botanical illustration", badge=None,
    line="Drawn by hand from the plant at the Brooklyn Botanic Garden.",
    summary="A study of Salvia longispicata \u00d7 farinacea, drawn from life and colored in Photoshop.",
    cover="work/salvia.webp", cover_fit="contain", hero_narrow=True,
    facts=[
        ("Subject", "Salvia longispicata \u00d7 farinacea"),
        ("Medium", "Hand drawing, colored in Photoshop"),
        ("Drawn from", "Brooklyn Botanic Garden"),
    ],
    links=[],
    hero=dict(kind="img", im=SALVIA,
              alt="Botanical plate of Salvia \u2018Big Blue\u2019: a purple flower spike on a green stem, with the root system drawn separately above it, titled in script."),
    sections=[
        ("The drawing", [
            "Drawn by hand from the plant at the Brooklyn Botanic Garden, then colored in Photoshop. "
            "The plate carries the flower spike with the root system drawn separately above it, under "
            "the common and botanical names."]),
    ],
    gallery=[],
))

# --- The Call of the Wild (book design, Side Ops) ---
WILD = {k: {"url": f"work/wild-{k}.webp"} for k in ("flat", "cover", "spec", "hardcover", "jacketed")}
PROJECTS.append(dict(
    slug="call-of-the-wild", src=None, title="The Call of the Wild",
    kind="Book design \u00b7 Typography", badge=None,
    line="Every letter of the title is a real bone.",
    summary="A redesign of Jack London\u2019s novel for 3527 Press, with a title built from photographed bones and a cover texture taken from bone itself.",
    cover="work/wild-hardcover.webp", cover_fit="contain",
    facts=[
        ("Format", "Hardcover, 6 \u00d7 9 inches"),
        ("Deliverables", "Jacket, cover and spine"),
        ("My role", "Design, illustration and typography"),
    ],
    links=[],
    hero=dict(kind="img", im=WILD["hardcover"], 
              alt="The hardcover for The Call of the Wild: bark brown boards and a dark umber spine, the title in copper foil."),
    hero_narrow=True,
    sections=[
        ("The book", [
            "The hardcover is bark brown with the title in copper foil, a dark umber spine, burnt "
            "orange end papers and a brown and orange end band."]),
        ("The idea", [
            "The story is about a dog, so the type on the jacket is made of bone. I bought chicken "
            "wings, ate them, and photographed the bones, then built every letter of the title out of "
            "what was left. The background is bone texture zoomed in far enough to read as scarred ground."]),
    ],
    # The case comes first and the jacket last, so the galleries read
    # hardcover -> specs -> flat jacket -> front panel and the wrapped book.
    gallery_first=[dict(cols=1, items=[
                (WILD["spec"], "Book design sheet: the hardcover and spine beside the paper, foil and finishing specifications.")])],
    gallery=[dict(cols=1, items=[
                (WILD["flat"], "The full flat jacket: flaps, back cover, spine and front cover, in dark red bone texture with the title spelled in bones.")])],
    gallery2=[dict(cols=2, items=[
                (WILD["cover"], "The jacket\u2019s front panel on its own: the title spelled in bones over dark red bone texture, with Jack London\u2019s name below."),
                (WILD["jacketed"], "The jacket wrapped on the book, three quarter view, with the spine reading The Call of the Wild above 3527 Press.")])],
))

ORDER = ["tallied", "the-black-canon", "obesity-without-stigma", "reply", "citytechlink", "fentanyl", "invisible-poverty", "nike",
         "pinocchio", "salvia", "call-of-the-wild"]
PROJECTS.sort(key=lambda p: ORDER.index(p["slug"]))

# ---------- second track: work that isn't advertising ----------
# Add a project the normal way (PROJECTS.append + ORDER), then put its slug
# here and it moves out of the campaigns grid into its own section below.
ORDER_OTHER = ["pinocchio", "salvia", "call-of-the-wild"]

ADS = [q for q in PROJECTS if q["slug"] not in ORDER_OTHER]
OTHERS = sorted((q for q in PROJECTS if q["slug"] in ORDER_OTHER),
                key=lambda q: ORDER_OTHER.index(q["slug"]))

# ---------- render ----------

CARD_COVERS = {
    "tallied": [P["tallied"]["images"][20]],
    "reply": [P["civic-by-design"]["images"][2]],
    "fentanyl": P["fentanyl-project"]["images"][:3],
    # images[1] is the doctor-and-patient poster, Malachi's own design.
    # CARD_COVERS wins over a project's own `cover`, for the grid card AND
    # the og:image, so this is the line to change, not `cover`.
    "obesity-without-stigma": [P["ohg-campaign"]["images"][1]],
    "invisible-poverty": [P["invisible-poverty"]["images"][5]],
    "nike": P["nike"]["images"][:4],
}


def card(p, n, featured=False):
    badge = f'<span class="mp-card__badge">{E(p["badge"])}</span>' if p.get("badge") else ""
    # cover_fit="contain" shows the whole image on a white plate instead of
    # cropping it to the card's 4:3, for portrait art that loses something
    # important at the edges (see NOTES 21).
    fit = " is-fit" if p.get("cover_fit") == "contain" else ""
    covers = CARD_COVERS.get(p["slug"])
    if covers:
        per = 100 // len(covers)
        sz = "(max-width: 720px) " + (f"{per}vw, " if len(covers) > 1 else "100vw, ") + ("100vw" if featured else f"{50 // len(covers)}vw")
        media = "".join(img_tag(im, f'{p["title"]}: campaign image', sizes=sz, eager=featured) for im in covers)
        if len(covers) > 1:
            media = f'<div class="mp-card__set">{media}</div>'
    elif p.get("cover"):
        media = img_tag({"url": p["cover"]}, f'{p["title"]} cover',
                        sizes="(max-width: 720px) 100vw, " + ("100vw" if featured else "50vw"), eager=featured)
    else:
        media = (f'<video muted playsinline loop preload="metadata" aria-label="{E(p["title"])} film still" '
                 f'data-hover-play><source src="{p["cover_video"]}#t=4" type="video/mp4" /></video>')
    return f"""        <a class="mp-card" data-reveal href="{BASE}/work/{p["slug"]}/">
          <div class="mp-card__img{fit}">{media}{badge}</div>
          <div class="mp-card__body"><h3><span class="mp-card__n">{n:02d}</span>{E(p["title"])}</h3><span class="mp-card__kind">{E(p["kind"])}</span></div>
          <p class="mp-card__line">{E(p["summary"] if featured else p["line"])}</p>
        </a>
"""


def gallery_html(groups):
    out = []
    for g in groups or []:
        cols = g.get("cols", 2)
        figs = []
        for im, alt in g.get("items", []):
            sizes = "(max-width: 640px) 100vw, " + f"{max(20, 100 // cols)}vw"
            lt = " is-light" if is_light_local(im["url"]) else ""
            figs.append(f'<figure class="{lt.strip()}"><button type="button" class="lb-btn" data-lb="{wix(im["url"], 2400)}" aria-label="View larger: {E(alt)}">'
                        f'{img_tag(im, alt, sizes=sizes)}</button></figure>')
        for src, label in g.get("videos", []):
            figs.append(f'<figure class="wide">{video_tag(src, label)}<figcaption>{E(label)}</figcaption></figure>')
        ratio = f';--ratio:{g["ratio"]}' if g.get("ratio") else ""
        cls = "cs-media has-ratio" if ratio else "cs-media"
        out.append(f'<div class="{cls}" style="--cols:{cols}{ratio}">{"".join(figs)}</div>')
    return "\n".join(out)


def section(label, blocks):
    head = f"<h2>{E(label)}</h2>" if label else "<div></div>"
    return f'<section class="cs-body{" cs-body--cont" if not label else ""}">{head}<div class="cs-text">{text_html(blocks)}</div></section>'


def project_page(p, nxt):
    facts = "".join(
        f'<div class="{"is-outcome" if k == "Outcome" else ""}"><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in p["facts"])
    links = ""
    if p.get("links"):
        links = '<ul class="cs-links">' + "".join(
            f'<li><a class="btn btn--solid" href="{h}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, h in p["links"]) + "</ul>"

    hero = ""
    h = p.get("hero")
    if h and h["kind"] == "img":
        narrow = " is-narrow" if p.get("hero_narrow") else ""
        narrow += " is-light" if is_light_local(h["im"]["url"]) else ""
        hero = f'<div class="cs-hero-media{narrow}">{img_tag(h["im"], h["alt"], sizes="(max-width: 1320px) 100vw, 1320px", eager=True)}</div>'
    elif h and h["kind"] == "video":
        hero = f'<div class="cs-hero-media">{video_tag(h["src"], h["label"])}</div>'

    body = [gallery_html(p.get("gallery_first"))]
    if p.get("video"):
        body.append(f'<div class="cs-media" style="--cols:1"><figure class="wide">{video_tag(p["video"]["src"], p["video"]["label"])}'
                    f'<figcaption>{E(p["video"]["label"])}</figcaption></figure></div>')
    body += [section(l, b) for l, b in p["sections"]]
    body.append(gallery_html(p.get("gallery")))
    body += [section(l, b) for l, b in p.get("sections2", [])]
    body.append(gallery_html(p.get("gallery2")))
    for l, b in p.get("extra2", []):
        body.append(section(l, b))
    if p.get("role"):
        body.append(section("My role", p["role"]))
    for l, b in p.get("extra", []):
        body.append(section(l, b))
    if p.get("outcome"):
        body.append(section("Outcome", p["outcome"]))
    if p.get("credits"):
        rows = "".join(f"<li><span>{E(a)}</span><strong>{E(b)}</strong></li>" if p.get("credits_by_role")
                       else f"<li><strong>{E(a)}</strong><span>{E(b)}</span></li>" for a, b in p["credits"])
        body.append(f'<section class="cs-body"><h2>Credits</h2><ul class="cs-credits">{rows}</ul></section>')

    og = wix((CARD_COVERS.get(p["slug"]) or [{"url": p["cover"]}])[0]["url"], 1200) if p.get("cover") else None
    nxt_cover = (CARD_COVERS.get(nxt["slug"]) or ([{"url": nxt["cover"]}] if nxt.get("cover") else []))
    if nxt_cover:
        nxt_media = img_tag(nxt_cover[0], "", sizes="(max-width: 720px) 100vw, 40vw")
    elif nxt.get("cover_video"):
        nxt_media = f'<video muted playsinline preload="metadata" aria-hidden="true"><source src="{nxt["cover_video"]}#t=4" type="video/mp4" /></video>'
    else:
        nxt_media = ""
    return (
        head(f'{p["title"]} | Malachi Patton', p["summary"], f'{BASE}/work/{p["slug"]}/', og)
        + top("work")
        + f"""    <main id="main">
      <header class="cs-head">
        <p class="eyebrow"><a href="{BASE}/#work">Work</a> / {E(p["kind"])}</p>
        <h1 class="display">{E(p["title"])}</h1>
        <p class="cs-head__line"><strong>{E(p["line"])}</strong> {E(p["summary"]) if p["summary"] != p["line"] else ""}</p>
        {links}
      </header>
      <dl class="cs-facts">{facts}</dl>
      {hero}
      {"".join(body)}
      <a class="cs-next" href="{BASE}/work/{nxt["slug"]}/">
        <div><p class="eyebrow">Next project</p><p class="display">{E(nxt["title"])}&nbsp;→</p><p class="cs-next__line">{E(nxt["line"])}</p></div>
        <div class="cs-next__img">{nxt_media}</div>
      </a>
    </main>
"""
        + foot()
    )


def other_track():
    """The non-advertising grid. Renders nothing until ORDER_OTHER has slugs in it.
    While DRAFT_BANNER is on, three placeholders stand in so the section can be
    judged before the real projects arrive. They disappear when the banner goes off."""
    if OTHERS:
        cards = "".join(card(q, i + 1) for i, q in enumerate(OTHERS))
        note = ""
    elif DRAFT_BANNER:
        slots = [
            ("Design", "Type, layout, identity or editorial work with no campaign attached."),
            ("Experiment", "Self-directed. The thing you made because you wanted to see it."),
        ]
        cards = "".join(
            '        <div class="mp-card mp-card--todo" data-reveal style="--i:%d">\n'
            '          <div class="mp-card__img"><p>Send me this project and it loads here</p></div>\n'
            '          <div class="mp-card__body"><h3><span class="mp-card__n">S%d</span>%s</h3></div>\n'
            '          <p class="mp-card__line">%s</p>\n'
            '        </div>\n' % (i, i + 1, E(t), E(d))
            for i, (t, d) in enumerate(slots))
        note = ('<p class="mp-track__note">Placeholders, visible only while DRAFT_BANNER is on. '
                'Each real project drops into this grid.</p>')
    else:
        return ""
    count = (f"{len(OTHERS)} project" + ("s" if len(OTHERS) != 1 else "")) if OTHERS else "Empty"
    return f"""      <div class="mp-section-head" id="side"><h2><em>05</em>Side Ops</h2><p>Work that isn't advertising <i>/</i> {count}</p></div>
      <div class="mp-track">{note}</div>
      <div class="mp-grid mp-grid--other">
{cards}      </div>
"""


def home_share_image():
    """Link-preview image for the home page: the first project's card image."""
    first = PROJECTS[0]
    covers = CARD_COVERS.get(first["slug"]) or ([first["cover"]] if first.get("cover") else None)
    return wix(covers[0]["url"], 1200) if covers else wix(CARD_COVERS["tallied"][0]["url"], 1200)


def home_page():
    home = SRC["home"]["sections"]
    cards = "".join(card(p, i + 1, featured=(i == 0)) for i, p in enumerate(ADS))
    return (
        head("Malachi Patton | Visual Designer & Copywriter, NYC",
             "Malachi Patton is a visual designer and copywriter in New York City, working in advertising. BFA in Communication Design, NYC College of Technology (CUNY).",
             BASE + "/", home_share_image())
        + top("home")
        + f"""    <main id="main">
      <section class="mp-hero" id="title">
        <div class="mp-hero__bg" aria-hidden="true">
          <picture>
            <source media="(max-width:760px)" srcset="{BASE}/assets/bridge-sm.webp" />
            <img src="{BASE}/assets/bridge.webp" alt="" fetchpriority="high" />
          </picture>
          <span class="smoke smoke--a"></span>
          <span class="smoke smoke--b"></span>
          <span class="smoke smoke--c"></span>
          <span class="mp-hero__fade"></span>
          <span class="mp-hero__scan"></span>
          <span class="mp-hero__sweep"></span>
        </div>
        <div class="mp-hero__top">
          <p class="eyebrow">// 01 — Title</p>
          <p class="eyebrow">New York City <i>/</i> BFA Communication Design <i>/</i> 2026</p>
        </div>
        <h1 class="display k" aria-label="Malachi Patton."><span class="k-in" aria-hidden="true">{kinetic("Malachi")}</span><span class="k-in" aria-hidden="true">{kinetic("Patton", 7)}<em>.</em></span></h1>
        <p class="mp-hero__role">Visual Designer <i>//</i> Copywriter</p>
        <p class="mp-hero__lede">I take campaigns from the idea and the words through to the finished visuals.</p>
        <div class="mp-hero__cta">
          <a class="btn btn--solid" href="#work">View the work</a>
          <a class="btn" href="{BASE}/about/">About me</a>
          <a class="btn" href="{RESUME}" target="_blank" rel="noopener">Resume</a>
        </div>
      </section>

      <div class="mp-section-head" id="record"><h2><em>02</em>Record</h2><p>4 unlocked</p></div>
      <ul class="mp-proof" aria-label="Recognition">
        <li data-reveal><strong>Audience Award</strong><span>TALLIED · Civic by Design 2026, AIGA New York × Designpreneurs</span></li>
        <li data-reveal style="--i:1"><strong>2nd place</strong><span>Obesity Without Stigma · Omnicom Health Brand Challenge</span></li>
        <li data-reveal style="--i:2"><strong>3rd place</strong><span>CityTechLink · AI Design Hackathon, Designpreneurs × COMD</span></li>
        <li data-reveal style="--i:3"><strong>Produced</strong><span>The Black Canon · both films selected by the client</span></li>
      </ul>

      <div class="mp-section-head" id="work"><h2><em>03</em>Work</h2><p>Advertising &amp; campaigns <i>/</i> {len(ADS)}</p></div>
      <div class="mp-grid">
{cards}      </div>
      <div class="mp-section-head" id="photo"><h2><em>04</em>Photo Mode</h2><p>Personal work</p></div>
      <a class="mp-band" data-reveal href="{BASE}/photography/">
        <div><p class="display">See the photos&nbsp;→</p>
        <p>Photography taught me to catch emotion, and how much a single image can say.</p></div>
        <div class="mp-band__strip">{"".join(img_tag(im, "", sizes="200px") for im in [PH[i] for i in (4, 16, 27, 41)])}</div>
      </a>
{other_track()}
    </main>
"""
        + foot()
    )


PH = P["photography"]["images"]
# Curated first view (15 of 48). Order is mine; Malachi should make the final selection.
PH_PICKS = [0, 4, 5, 1, 9, 11, 16, 27, 24, 28, 31, 41, 35, 45, 15]
# Two images are tiny at origin (240x320, 300x400) and are left out entirely.
PH_REST = [i for i in range(len(PH)) if i not in PH_PICKS and (PH[i].get("width") or 0) >= 800]


def photo_page():
    def btn(i):
        im = PH[i]
        alt = f"Photograph {i + 1} by Malachi Patton"
        return (f'<button type="button" data-lb="{wix(im["url"], 2400)}" aria-label="View larger: {alt}">'
                f'{img_tag(im, alt, sizes="(max-width: 700px) 100vw, 33vw")}</button>')
    picks = "".join(btn(i) for i in PH_PICKS)
    rest = "".join(btn(i) for i in PH_REST)
    return (
        head("Photography | Malachi Patton", "Photography by Malachi Patton, New York City.", BASE + "/photography/",
             wix(PH[4]["url"], 1200))
        + top("photography")
        + f"""    <main id="main">
      <header class="ph-head">
        <h1 class="display">Photography</h1>
        <p class="cs-head__line">Photography taught me to pay attention to detail, catch emotion and see how much a single image can say.</p>
      </header>
      <div class="ph-grid">{picks}</div>
      <details class="ph-more">
        <summary class="btn">Show all {len(PH_PICKS) + len(PH_REST)} photos</summary>
        <div class="ph-grid">{rest}</div>
      </details>
    </main>
"""
        + foot()
    )


# All from his resume ("Designed Resume 2027").
RESUME_ROWS = {
    "Recognition": [
        ("Audience Award", "TALLIED · Civic by Design 2026, AIGA NY × Designpreneurs", "Nov 2026"),
        ("3rd place", "CityTechLink · Designpreneurs AI Hackathon", "Apr 2026"),
        ("2nd place", "Obesity Without Stigma · Omnicom Health Brand Challenge", "Oct – Nov 2025"),
    ],
    "Experience": [
        ("Copywriter", "100 Roses from Concrete · New York, NY. Scripts and ad copy for The Black Canon’s digital and social campaign; presented concepts to the client; shot video on set.", "May – Jul 2026"),
        ("Design Intern", "NYPIRG (New York Public Interest Research Group). Social media infographics on voting rights, The People’s Money and NYPIRG events; turned policy statistics into data visualizations for a general audience.", "Sep – Dec 2025"),
        ("Library Assistant", "Brooklyn Educational Opportunity Center. Library resources, tech support, student records, exam proctoring.", "Oct 2023 – Present"),
    ],
    "Education": [
        ("BFA, Communication Design", "New York City College of Technology (CUNY) · Brooklyn, NY", "May 2026"),
    ],
    "Volunteering": [
        ("Photographer & Videographer", "Area Youth Ministry. Shot two youth volleyball tournaments; edited the highlight video.", "2025"),
    ],
}
RESUME_SKILLS = [
    ("Design", "Branding, campaign design, typography, layout, data visualization, web design, photography"),
    ("Writing", "Copywriting, ad & social copy, video scripts, campaign concepts, client presentations"),
    ("Software", "Photoshop, Illustrator, InDesign, Lightroom, Premiere Pro, Figma, PowerPoint, Excel, Outlook"),
    ("AI tools", "Claude, ChatGPT, Gemini, Lovable (prototyping), Luma, Flora, Magnific (image & video)"),
]


def resume_html():
    blocks = []
    for label, rows in RESUME_ROWS.items():
        items = "".join(f'<li><div><strong>{E(a)}</strong><p>{E(b)}</p></div><span>{E(c)}</span></li>' for a, b, c in rows)
        blocks.append(f'<section class="cs-body"><h2>{E(label)}</h2><ul class="rs-list">{items}</ul></section>')
        if label == "Experience":
            skills = "".join(f"<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in RESUME_SKILLS)
            blocks.append(f'<section class="cs-body"><h2>Skills &amp; tools</h2><dl class="rs-skills">{skills}</dl></section>')
    return "\n".join(blocks)


def about_page():
    about = SRC["about"]["paragraphs"]
    vision = SRC["home"]["sections"][2]
    portrait = {"url": vision["image"]["url"]}
    mission1 = about[0]
    mission2 = about[1].replace("​", "").replace(" ", " ")
    photo_part, growth = mission2.split("audiences. I hope")
    photo_part += "audiences."
    growth = "I hope" + growth
    intro = vision["paragraphs"][0].replace(" ", " ").replace("  ", " ").strip()
    return (
        head("About | Malachi Patton", intro, BASE + "/about/", wix(portrait["url"], 1200))
        + top("about")
        + f"""    <main id="main">
      <div class="ab">
        <div>
          <div class="ab__photo">{img_tag(portrait, "Portrait of Malachi Patton", sizes="(max-width: 820px) 100vw, 40vw", eager=True)}</div>
          <ul class="ab__list">
            <li><span>Title</span>Visual Designer &amp; Copywriter</li>
            <li><span>Based in</span>New York, NY</li>
            <li><span>Email</span><a href="mailto:{EMAIL}">{E(EMAIL)}</a></li>
            <li><span>LinkedIn</span><a href="{LINKEDIN}" target="_blank" rel="noopener">malachi-patton ↗</a></li>
            <li><span>Resume</span><a href="{RESUME}" target="_blank" rel="noopener">PDF ↗</a></li>
          </ul>
        </div>
        <div>
          <h1 class="display">About</h1>
          <div class="cs-text">
            <p>I'm Malachi Patton, a designer and copywriter in New York. I'm interested in advertising, marketing, photography and visual storytelling. I studied Communication Design at New York City College of Technology (City Tech) in Brooklyn, where I learned design principles, concept development and creative problem-solving.</p>
            <h3>What I want to do</h3>
            <p>I want to make advertising that people actually connect with. To me, a good campaign tells a story and builds a real relationship between a brand and its audience, beyond selling something. I try to bring creative thinking and strategy together to make work people notice and remember.</p>
            <h3>Photography</h3>
            <p>Photography shapes how I approach advertising. It taught me to pay attention to detail, catch emotion and see how much a single image can say. I bring that to campaign work.</p>
            <p>I want to keep growing as a creative and help brands show what they stand for in ways people care about.</p>
          </div>
          <ul class="cs-links"><li><a class="btn btn--solid" href="{BASE}/#work">See the work</a></li><li><a class="btn" href="{RESUME}" target="_blank" rel="noopener">Resume (PDF)</a></li><li><a class="btn" href="mailto:{EMAIL}">Email me</a></li></ul>
        </div>
      </div>
      <div class="rs">{resume_html()}</div>
    </main>
"""
        + foot()
    )


def not_found_page():
    return (
        head("Page not found | Malachi Patton", "This page doesn't exist.", BASE + "/404.html")
        + top("")
        + f"""    <main id="main">
      <section class="mp-hero">
        <h1 class="display">Page not found<em>.</em></h1>
        <p class="mp-hero__lede">That link doesn't go anywhere. <a href="{BASE}/">Back to the work</a>.</p>
      </section>
    </main>
"""
        + foot()
    )


def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print("wrote", out.relative_to(HERE))


def preview(port):
    """Serve docs/ at http://localhost:<port><BASE_PATH>/ exactly as GitHub Pages would."""
    import functools, http.server, sys
    class H(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            if BASE and (path == BASE or path.startswith(BASE + "/")):
                path = path[len(BASE):] or "/"
            elif BASE:
                path = "/__outside_base_path__"
            return super().translate_path(path)
        def send_error(self, code, message=None, explain=None):
            nf = ROOT / "404.html"
            if code == 404 and nf.exists():
                body = nf.read_bytes()
                self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            else:
                super().send_error(code, message, explain)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=str(ROOT)))
    print(f"Preview: http://localhost:{port}{BASE}/   (Ctrl+C or kill this process to stop)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    import sys
    if "USERNAME" in SITE_URL:
        print("WARNING: SITE_URL in build.py is still a placeholder. Set it to the site's public address.")
    if ROOT.exists():
        shutil.rmtree(ROOT)
    shutil.copytree(HERE / "static", ROOT)
    if CUSTOM_DOMAIN:
        (ROOT / "CNAME").write_text(CUSTOM_DOMAIN + "\n")
    write("index.html", home_page())
    write("404.html", not_found_page())
    write("about/index.html", about_page())
    write("photography/index.html", photo_page())
    # The OHG page was renamed; keep the old URL working.
    write("work/ohg/index.html", '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
          f'<meta http-equiv="refresh" content="0; url={BASE}/work/obesity-without-stigma/">'
          '<title>Moved</title>'
          f'<a href="{BASE}/work/obesity-without-stigma/">Moved to Obesity Without Stigma</a>\n')
    for i, p in enumerate(PROJECTS):
        write(f"work/{p['slug']}/index.html", project_page(p, PROJECTS[(i + 1) % len(PROJECTS)]))
    if "--preview" in sys.argv:
        args = sys.argv[sys.argv.index("--preview") + 1:]
        preview(int(args[0]) if args and args[0].isdigit() else 8000)
