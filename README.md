# Malachi Patton: portfolio site

This is the code for Malachi's portfolio: 8 project pages, photography, About and resume. It's a plain static site. A short Python script (`build.py`) writes the pages into `docs/`, and GitHub Pages hosts `docs/` for free.

**Nothing to install.** It needs Python 3.9 or newer, which comes with macOS, plus git. No Node, npm or frameworks.

---

## If you're Malachi

Open this folder in Claude Code (or Claude in the desktop app) and paste one of these:

- **First time:** "Read README.md and put this site live on my GitHub Pages. Ask me anything you need."
- **To change something:** "Read README.md, then change ___ on my portfolio and publish it."
- **To preview:** "Build the site and show it to me in a browser."

The rest of this file is written so Claude can do those for you. The open questions only you can answer are in [NOTES.md](NOTES.md).

---

## Folder layout

```
build.py              The generator. Settings at the top; all page layouts and wording inside.
content/source.json   Text, image and video links copied from the old Wix site (malachipatton.com), Dec 2026.
                      The build reads it every run. Don't edit or delete it (see "Making changes").
static/               Copied into docs/ unchanged on every build:
  assets/malachi.css    All styling. Colours are the variables in :root at the top.
  assets/malachi.js     Photo viewer (click, arrow keys, swipe) and hover-to-play on video cards.
  assets/fonts/         Archivo (SIL Open Font License, see OFL-LICENSE.txt).
  Malachi-Patton-Resume.pdf
  .nojekyll             Tells GitHub Pages to serve the files as they are.
docs/                 THE BUILT SITE. Generated. Never edit by hand; every build deletes and rewrites it.
NOTES.md              Open questions and known gaps.
CLAUDE.md             Short rules for Claude Code (points back here).
```

## Build and preview

Run from this folder (the one with `build.py`):

```bash
python3 build.py              # build into docs/
python3 build.py --preview    # build, then serve at http://localhost:8000/ (+ BASE_PATH)
```

`--preview` serves the site exactly as GitHub Pages will, including under `BASE_PATH`, so a project site previews at `http://localhost:8000/<repo-name>/`. Use `--preview 8001` if port 8000 is taken. Stop it with Ctrl+C. An agent should run it in the background and stop it by its process id when done.

**Quick check without a browser** (swap in your BASE_PATH): each should print 200.

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8000/<BASE_PATH>/
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8000/<BASE_PATH>/assets/malachi.css
```

Images and videos load from Wix's servers, so a visual check needs an internet connection.

## Settings (top of `build.py`)

| Setting | What it does |
|---|---|
| `BASE_PATH` | `""` when the site sits at the root of a domain: a repo named `<username>.github.io`, or any custom domain. `"/<repo-name>"` when it's a project site at `https://<username>.github.io/<repo-name>/`. **If this is wrong, the styling and links break.** |
| `SITE_URL` | The public address, scheme and host only (no path), e.g. `https://malachipatton.github.io` or `https://malachipatton.com`. Used for link previews when the site is shared. |
| `CUSTOM_DOMAIN` | e.g. `"malachipatton.com"`. Writes `docs/CNAME`. Leave `""` without one. |
| `DRAFT_BANNER` | `True` shows an orange "draft redesign" strip on every page. Off by default. |
| `ALLOW_SEARCH_ENGINES` | `False` adds `noindex` so Google won't list the site. On by default. |
| `ACCENT`, `BACKGROUND` | Colours for the tab icon and the phone browser bar. Keep them equal to `--accent` and `--bg` in the CSS. |

The build prints a warning while `SITE_URL` still holds the `USERNAME` placeholder.

---

## Put it live on GitHub Pages (instructions for the agent)

Do these in order. Ask Malachi only for what you can't find out yourself.

### 1. Check the tools

```bash
python3 --version   # 3.9+
git --version
gh --version        # GitHub CLI; optional but makes steps 4–6 one command each
gh auth status      # if not logged in: gh auth login (Malachi completes the browser step himself)
```

If `gh` isn't installed, either install it (`brew install gh`) with Malachi's OK, or do steps 4–5 in the GitHub website and tell him exactly what to click.

### 2. Pick the address

Ask Malachi which one he wants (recommend the first):

| Option | Repo name | Site URL (call this `<site>` below) | `BASE_PATH` | `SITE_URL` |
|---|---|---|---|---|
| **User site (recommended)** | `<username>.github.io` (exactly) | `https://<username>.github.io/` | `""` | `https://<username>.github.io` |
| Project site | anything, e.g. `portfolio` | `https://<username>.github.io/portfolio/` | `"/portfolio"` | `https://<username>.github.io` |
| Custom domain | either of the above | `https://his-domain.com/` | `""` | `https://his-domain.com` |

`<site>` is always the full URL with `https://` and, for a project site, the `/<repo-name>/` path.

Get his GitHub username with `gh api user --jq .login`. Each account can have only one user site. If `<username>.github.io` already exists, check with him before touching it.

### 3. Set and build

Edit the SETTINGS block in `build.py` (`BASE_PATH`, `SITE_URL`, and `CUSTOM_DOMAIN` if any), then run:

```bash
python3 build.py
```

Then run `python3 build.py --preview` and do the quick check from "Build and preview". In a browser, the home page should be dark, use the Archivo font and show the project images.

### 4. Create the repo and push

**Ask Malachi before running these.** They create a public repo on his account.

```bash
git init -b main
git add -A
git commit -m "Portfolio site"
gh repo create <repo-name> --public --source=. --push
```

The repo must be **public** for free GitHub Pages; private-repo Pages needs a paid plan. Nothing in here is secret, but note that `static/Malachi-Patton-Resume.pdf` includes his phone number. If he doesn't want that public, ask him for a version without it before pushing.

### 5. Turn on Pages (deploy from `main`, folder `/docs`)

```bash
gh api -X POST repos/<owner>/<repo>/pages -f "source[branch]=main" -f "source[path]=/docs"
```

- If that returns 409 (Pages already exists), update it instead with `-X PUT` and the same fields.
- Without `gh`, use the website: repo → **Settings** → **Pages** → Build and deployment → Source **Deploy from a branch** → Branch **main**, folder **/docs** → **Save**.

### 6. Wait and verify

```bash
gh api repos/<owner>/<repo>/pages/builds/latest --jq .status   # repeat until "built" (usually 1–2 minutes)
curl -sI <site> | head -1                                       # expect 200
```

Right after Pages is turned on, `builds/latest` can return 404 for a minute until the first build starts. That's normal, so wait and retry.

Open the address and check, desktop and phone-width (375px):
- The home page, one project page, Photography (click a photo; arrows and Escape work) and About.
- The Resume link opens the PDF.
- `<site>work/ohg/` redirects to Obesity Without Stigma.

Then tell Malachi the live address.

### 7. Custom domain (only if he has one)

1. Set `CUSTOM_DOMAIN` and `SITE_URL` in `build.py`, with `BASE_PATH = ""`. Rebuild, commit and push.
2. At his domain registrar, add these DNS records. Malachi does this himself, or tells you what the registrar's page shows.
   - Apex (`malachipatton.com`): `A` records to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. Optional `AAAA` records: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`.
   - `www`: a `CNAME` record to `<username>.github.io`.
3. In repo **Settings → Pages**, confirm the custom domain shows, then tick **Enforce HTTPS** once it's available. That can take up to a day after DNS changes.
4. Recommended: verify the domain under his GitHub account settings → Pages, so nobody else can claim it.
5. **If the domain currently points at Wix,** moving the DNS takes the Wix site down. That's expected, but first read "Before cancelling Wix" below.

Check against GitHub's current docs if anything here doesn't match what you see: [publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), [Pages REST API](https://docs.github.com/en/rest/pages/pages).

---

## Making changes (instructions for the agent)

**The loop:** edit `build.py` or `static/`, then `python3 build.py`, preview, commit **both the source change and `docs/`**, and push. The live site updates 1–2 minutes after the push. Never edit `docs/` directly; the next build erases it.

| He wants to… | Edit |
|---|---|
| Change the wording of a project | `REWRITES` in `build.py` (the plain-language versions, keyed by slug). It overrides `PROJECTS`, which holds titles, kinds, facts, sections and which images show. |
| Change the project order | `ORDER` (a list of slugs; see below). **The first slug is the big featured card** on the home page, and its card image becomes the home page's link-preview image. "Next project" links follow the same order. |
| Change a home-page card image | `CARD_COVERS`, keyed by slug. One image, or a list of up to 4 for a strip. A project with no entry uses its own `cover` (an image) or `cover_video` (a muted clip that plays on hover). |
| Change the home intro or the awards strip | `home_page()` |
| Change the About text, or the resume details on the About page | `about_page()`, `RESUME_ROWS`, `RESUME_SKILLS` |
| Choose which photos show first | `PH_PICKS` (positions in the photo list; the rest go behind "Show all") |
| Change colours | `:root` at the top of `static/assets/malachi.css`: `--bg` background, `--ink` text, `--muted` secondary text, `--accent` the one accent colour (`--orange` follows it automatically). Then set `ACCENT` and `BACKGROUND` in `build.py` to match. A few greys for the dark theme are in the "dark scheme fixes" block at the end of the CSS. |
| Replace the resume | Overwrite `static/Malachi-Patton-Resume.pdf`, keeping the file name. |
| Add a new project | Add a `PROJECTS.append(dict(...))` block (copy an existing one), add its slug to `ORDER`, and optionally add a `CARD_COVERS` entry. If its images aren't on Wix, see "Adding new images". |

**Project slugs** (used in `ORDER`, `REWRITES`, `CARD_COVERS` and the page address `/work/<slug>/`):

| Slug | Title |
|---|---|
| `tallied` | TALLIED |
| `the-black-canon` | The Black Canon |
| `obesity-without-stigma` | Obesity Without Stigma |
| `reply` | REPLY. |
| `citytechlink` | CityTechLink |
| `fentanyl` | Fentanyl |
| `invisible-poverty` | Invisible Poverty |
| `nike` | Nike: Play for the World |

`content/source.json` uses some older names for the same projects (`civic-by-design` = REPLY., `ohg-campaign` = Obesity Without Stigma, `fentanyl-project` = Fentanyl). You'll see them in lines like `P["ohg-campaign"]`, which read images and text from that file.

**About `content/source.json`:** the build reads it every time, for image and video links, email, LinkedIn, and some paragraphs pulled in with `para(slug, "first words…")`. `para()` stops the build if the paragraph it looks for has changed. So to change wording, edit `REWRITES` or the page functions in `build.py`, never `source.json`.

**Rules:**
- **Facts and wording come from Malachi.** Don't invent results, clients, dates, numbers or quotes. If something is missing, ask him, or leave it out and add it to NOTES.md. `content/source.json` holds his original Wix text for reference.
- **Keep the writing plain.** No slogan lines, no "it's not X, it's Y", no em dashes, and no filler like "passionate" or "seamless". Real campaign copy (poster lines, taglines) stays exactly as designed.
- **Every image needs alt text** describing what's in it.
- **Check phone width (375px)** after layout changes. Nothing should scroll sideways.
- **Keep text contrast readable** on the dark background (WCAG AA, 4.5:1 or more, for body text).

### Adding new images

Put files in `static/media/` (create it), at most about 2400px wide, as JPG or WebP, under ~500 KB each. Reference them as `f"{BASE}/media/name.jpg"`. Note that `img_tag()` builds Wix resize links (`wix()`), so for local files either write a simple `<img src=... alt=... loading="lazy">` or extend `img_tag()` to handle local paths.

### Before cancelling Wix (important)

All current images and videos load straight from Wix's servers (`static.wixstatic.com`, `video.wixstatic.com`). They stay up while the Wix account and those files exist. **If the Wix site or media is deleted, the images on this site break.** Before Malachi cancels Wix:

1. Collect every unique Wix media id the build uses: `grep -oE 'static\.wixstatic\.com/media/[^/"]+' -r docs | sort -u`, plus the `video.wixstatic.com` links.
2. Download each one into `static/media/`. For images, use the 2400px version `https://static.wixstatic.com/media/<id>/v1/fit/w_2400,h_4800,q_85/img.<ext>`; for videos, the full `.mp4` link.
3. Change `wix()` / `img_tag()` / the video links in `build.py` to use `f"{BASE}/media/<id>"`, rebuild, and check no `wixstatic` links remain: `grep -c wixstatic -r docs`.
4. Keep the repo under 1 GB. If videos push it close, move them to YouTube or Vimeo and embed them instead.

---

## Credits

Content, photos and campaign work: Malachi Patton. Font: Archivo by Omnibus-Type (SIL Open Font License 1.1).
