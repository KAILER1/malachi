# Notes and open questions

Everything on the site comes from your old Wix site (malachipatton.com, as of Dec 2026, saved in `content/source.json`) or from your resume. Project write-ups were reworded in plainer language with the same facts and ideas. Read each page and change anything that doesn't sound like you.

## Questions only you can answer

1. **Email.** The site and resume use Kai60219@gmail.com. A firstname.lastname address reads more professionally.
2. **Phone number.** The resume PDF on the site includes your phone number, and the site is public. Keep it, or swap in a version without it.
3. **Nike** is labeled "Spec campaign". Is that right?
4. **Years** for REPLY., Fentanyl, Invisible Poverty and Nike.
5. **CityTechLink.** One sentence on what you built yourself versus what the AI tools did.
6. **Outcomes** for REPLY., Fentanyl, Invisible Poverty and Nike, if any (grades, shows, feedback, results).
7. **The Black Canon.** A higher-resolution still, and which film is "the archive" and which is "the present".
8. **TALLIED.** The Wix page mentioned a Figma link that wasn't clickable. Only the presentation link is on the site now.
9. **Photography.** Choose your final 12–15 and add captions (place, year).
10. **NYPIRG work** (infographics, data visualizations) isn't in the portfolio yet. It could be a strong 9th project.
11. **Resume link.** The resume points to malachipatton.com. Update it if the address changes.
12. **CityTechLink video** is only 720p. Upload a sharper version if you have one.

## Known technical gaps

- Images and videos still load from Wix. See "Before cancelling Wix" in README.md before you shut that site down.
- Old Wix links: only `/work/ohg/` redirects. Other old Wix addresses won't carry over.

---

## Redesign pass (Dec 2026)

The dark theme is gone. The site now runs on Malachi's own colour system,
the one he defended in REPLY. and TALLIED: slip cream ground (`#f4f1ea`),
asphalt navy ink (`#0b2149`), MTA blue (`#0039a6`), signal orange (`#ff6319`).

**Orange is a fill colour only.** On cream it measures 2.65:1, so it cannot
carry text and does not. Accent *text* uses `--accent-text`, which is the blue
(8.7:1). The award chip is a white card with an orange bar rather than orange
with text on it, for the same reason.

What was added:

- **Kinetic hero.** The name is split into per-letter spans and the Archivo
  width axis (62%–125%) is animated instead of moving boxes: letters widen and
  rise on load, drift on a slow wave while idle, and open toward the cursor.
  `prefers-reduced-motion` and coarse pointers get the static version.
- **Gloss and depth.** Hard offset plus soft drop shadow, a sheen that travels
  across each card on hover, and a small (4.5°) lean toward the cursor.
  No frosted glass anywhere: it dates the work and reads as default AI output.
- **Scroll reveals**, staggered by position within their group.
- **Second track** for non-advertising work (`ORDER_OTHER` in build.py).
  Empty for now. While `DRAFT_BANNER` is on, three dashed placeholders show
  the shape of the section; they disappear the moment the banner goes off.
- The nav subtitle and hero eyebrow both now read "Designer & Copywriter",
  not "Advertising", since non-advertising work is coming.

Still open:

13. **Which positioning line is right.** Three different ones were on the page
    (tab title, nav subtitle, hero). They now all say designer and copywriter.
    Confirm that's the one.
14. **Non-advertising projects.** Each needs: title, what it is, what he made,
    the year, and the images. Then a `PROJECTS.append(...)` block and its slug
    in `ORDER_OTHER`.
15. **`SITE_URL`** in build.py is still the `USERNAME` placeholder. It has to be
    set before launch or link previews break.
16. **`ALLOW_SEARCH_ENGINES`** is True and `DRAFT_BANNER` is True. Turn the
    banner off at launch; leave search engines on.

---

## Game-UI port (Dec 26, 2026)

The cream editorial version is gone. The site is now a console-game interface
on white, built from the same content. Three rules hold the system together:

1. **Orange is a fill.** On white it measures 2.6:1, so it never carries text.
   `--flame` (3.9:1) is for display type only, 24px+ or bold 19px+. Small
   accents use `--blue` (8.7:1). This is why "OPEN" and the project numbers
   are blue rather than orange.
2. **Media sits in an ink mount.** Artwork with no frame floats on white.
   Every image gets a notched ink plate with a hairline inside it, so dark
   work doesn't merge into its own frame.
3. **Structure is ink, not grey.** Hairline greys read as an unfinished
   template on white. Rules are 1px ink.

What changed:

- **Type.** Archivo is out, Saira is in for display. Saira also carries a
  width axis (50%–125%), so the kinetic headline still works and the type
  now reads game instead of editorial. Chakra Petch carries every HUD label.
  All five font files are self-hosted in `static/assets/fonts/`.
- **The top bar became a fixed left rail**, solid ink, with numbered sections.
  On the home page it tracks which section you're in. Under 900px it turns
  into a scrolling bar at the top.
- **The home page is a title screen**: the Brooklyn Bridge photo at about half
  strength over near-black, three layers of generated smoke screen-blended and
  drifting, masked to the lower half so it reads as mist off the river. Then it
  hard-cuts to the white page. `assets/smoke.webp` is a seamless 1024px tile
  (20KB) made from fractal noise; the three `.smoke` layers reuse it at
  different scales and speeds.
- **Sections are numbered**: 01 Title, 02 Record, 03 Missions, 04 Side Ops,
  05 Photo Mode, 06 Comms.
- Cards lift and their mount snaps orange on hover, with a sheen that travels
  across the plate and bracket corners that frame it.

Watch out for: every single-column grid uses `minmax(0,1fr)`, never `1fr`.
Plain `1fr` lets a track grow to the image's intrinsic width and the page
scrolls sideways on phones. That bug hit four grids during the port.

Still open:

17. **Non-advertising projects.** Side Ops renders placeholders while
    `DRAFT_BANNER` is on. Each real project needs a `PROJECTS.append(...)`
    block and its slug in `ORDER_OTHER`.
18. **`SITE_URL`** is still the `USERNAME` placeholder.
19. **`DRAFT_BANNER`** is True. Turn it off at launch; the Side Ops
    placeholders disappear with it.
20. The images still come from Wix. See the section above before cancelling.

---

## Adding a non-advertising project yourself

The build used to accept Wix URLs only; `media_id()` crashed on anything else.
It now takes local files too, so a new project needs no Wix upload.

1. Put the images in `static/assets/work/` (any folder under `static/assets/`).
2. Add the project near the other `PROJECTS.append(...)` blocks in `build.py`.
   An image is `{"url": "work/your-file.jpg"}` — the path relative to
   `static/assets/`, no leading slash. Width and height are read from the file
   at build time, so you don't supply them. Wix URLs still work as before.
3. Put the slug in `ORDER` *and* in `ORDER_OTHER`. `ORDER` sets the position,
   `ORDER_OTHER` moves it out of Work and into Side Ops.
4. Run `python3 build.py`.

The shortest project that will build:

    s = "your-slug"
    PROJECTS.append({
        "slug": s,
        "title": "Your Title",
        "kind": "Poster series · Self-directed",
        "line": "One line for the card.",
        "summary": "A longer line for the top of its own page.",
        "cover": "work/your-cover.jpg",
        "facts": [("Format", "Four posters"), ("My role", "Design")],
        "hero": {"kind": "img", "im": {"url": "work/your-hero.jpg"}, "alt": "Describe it"},
        "sections": [("The work", ["A paragraph."])],
        "gallery": [{"cols": 2, "items": [({"url": "work/a.jpg"}, "Alt text")]}],
    })
    ORDER.append(s); ORDER_OTHER.append(s)

Every image needs real alt text. Keep it to what the image shows.

21. **Portrait covers get cropped.** The cards are 4:3 landscape; the TALLIED
    posters are 4:5 portrait, so a poster used as a card cover loses its top
    line. It showed up the moment real artwork went into a preview, and the
    abstract placeholders had hidden it completely. Three ways out, none of
    them chosen yet:
    - give `.mp-card__img` a taller aspect ratio (4:5 or 1:1) so posters fit;
    - use the mockups as covers and keep raw posters for the project pages;
    - set `object-position` per project so the headline always survives.
    Landscape mockups and photographs are unaffected. Decide this with the real
    covers in front of you, not from a mockup.

22. **`height:auto` on images is load-bearing.** `img_tag` emits `width` and
    `height` attributes so the page reserves space while images load. Browsers
    treat those as low-priority CSS, so a rule setting `width:100%` overrides
    the width hint but leaves the height hint in force, and every uncropped
    image renders at its full attribute height. A 1600x2400 image came out
    818x2400. The global `img,video` rule in the stylesheet carries
    `height:auto` for this reason. Don't remove it. Images that crop
    (`object-fit:cover` with `height:100%` or an `aspect-ratio`) were never
    affected, which is why only the project galleries and the About photo
    showed it.

23. **Credits are a list, not a paragraph.** `project_page()` emits
    `<ul class="cs-credits">` with `<li><strong>names</strong><span>role</span></li>`
    — and the two flip order when `credits_by_role` is set. Styling the `ul`
    as a block ran the role and the names together with nothing between them
    ("Account managersSydney Spotts, Merina Begum"). The stylesheet now lays
    each `li` out as a row, styling whichever element comes FIRST as the label.
    An earlier attempt used `order` to force the role left, which made TALLIED
    read backwards ("Concept and system design — Nour Mohsen"), because that
    project lists people first and their role second. Don't reorder them.

24. **No years anywhere, on purpose.** The Wix scrape never carried dates, so
    no project page shows one. Fall 2025 was briefly added to the two Side Ops
    pages and then removed, because two dated projects beside eight undated
    ones reads as an oversight. If years ever go on, they go on all ten.

25. **First project with local images.** `static/assets/work/pinocchio-*.webp`.
    Nothing about it touches Wix, which is the pattern for everything added
    from here on.

26. **`cover_fit="contain"` and `hero_narrow`.** Two options added for the
    Salvia plate and reusable elsewhere. `cover_fit="contain"` shows a whole
    image on a white plate inside the ink mount instead of cropping it to the
    card's 4:3 — this is the per-project answer to the portrait-crop problem in
    item 21, so it can be applied to the poster covers too. `hero_narrow=True`
    caps the case-study hero at 720px, for originals too small to fill the
    page without going soft.

27. **Salvia source file is only 612x792.** Malachi's upload was shrunk in
    transit. Get the original and rebuild `static/assets/work/salvia.webp`;
    `hero_narrow` can come off once it does.

28. **Neither Side Ops project has a year.** Ask Malachi for both.

29. **The Call of the Wild spec sheet was on a flat yellow background.** The
    yellow was removed to white so it sits with the rest of the site. Method,
    in case it's ever needed again: yellow has red and green within a few
    points of each other and blue far below. The copper foil on the book
    measures R-G of 54 and up, the orange swatches 100 and up, so a threshold
    of 20 separates them cleanly. A first attempt at 48 caught the copper
    highlights and turned them lilac. The source file is unchanged; only
    `static/assets/work/wild-spec.webp` is the edited version.

30. **The jacket mockup is composited, not photographed.** Malachi had a
    hardcover mockup but none of the jacket. `work/wild-jacketed.webp` was
    built by perspective-warping his flat jacket artwork onto the exact
    geometry of his own hardcover mockup, then relighting it from that
    mockup's own shading. The panel boundaries in the flat artwork are back
    0-452, spine 452-545, front 545-992; the faces in the mockup are
    front (278,205)(921,92)(921,1250)(278,1434) and
    spine (135,168)(278,138)(278,1440)(135,1410).
    Two things had to be got right, and both were wrong on the first attempt:

    - The flat spine face ends at x=242, not 278. From 242 to 278 is the book's
      own groove, left untouched so the real fold highlight and shadow survive.
      Running the spine art across the groove made it read as one wide flat
      panel with no fold at all.
    - The lighting blur must be a NORMALISED convolution, masked to the book
      silhouette: blur(lum x mask) / blur(mask). A plain blur at sigma 38
      borrows the white backdrop across a spine only 107px wide and lifts it to
      brighter than the cover. Each face then keeps its true brightness
      relative to the cover (applied at full strength) while only the variation
      within the face is softened, power 0.62, because applying the original
      contrast 1:1 blew the highlights out on lighter artwork.

    - A straight-edged quad can never fit the head of the book. The spine's
      top is bounded by a rounded roll-over on the left and by the page block
      on the right, so the mask is clipped to the real face (large bright
      regions = backdrop and page block are cut out, small bright regions =
      the copper type are kept) and then faded in from every boundary with a
      distance transform, radius 11-13px. That keeps the book's rounded edges
      and their highlights instead of slicing them off square, which was what
      made the first versions read as a flat card leaning against something.

    - The destination quad IS the homography. An earlier version flattened the
      spine's top edge to a horizontal line in order to overshoot it for
      clipping, which skewed every horizontal line in the artwork and left
      "LONDON" visibly tilted. The quads must sit on the measured face corners;
      the distance-transform fade is what handles the rounded edges.
    - The front panel's left edge is x=242, meeting the spine, so the jacket
      wraps continuously. Leaving it at 276 exposed the hardcover's own groove
      as a dark brown gap. The fold is now drawn: a narrow dark band at x=262
      with a wider board-edge shadow at x=305.

    - The spine's top edge must converge to the SAME vanishing point as its
      foot. Measuring it off the silhouette gave (135,167)->(242,146), tilting
      up to the right while the foot tilts down to the right: the two edges
      diverged, and horizontal type on the spine came out leaning against the
      book instead of with it. The silhouette top is the rounded roll-over and
      the far board, not the flat face.
      Derived properly: the front face's two clean edges (page-block bottom,
      slope -0.156, and the foot, slope -0.286) meet at (9740,-1272). Verticals
      stay vertical here, so there is no roll and the horizon is that same
      y=-1272. The spine's foot carried back to the horizon puts its vanishing
      point at (-8379,-1272), which makes the spine's top edge
      (135,170)->(242,188), slope +0.169. "LONDON" then sits at about +10 deg,
      falling to the right with the book.

    Malachi knows it is a composite and can say so if anyone asks.

31. Gallery figures must not stretch to the row height.
    `.cs-media` is a grid and each `figure` carries the ink mount as its
    background. Grid cells default to `align-items:stretch`, so in any row of
    mixed-height images every mount grew to the tallest one and the shorter
    images sat on a slab of dead ink. Worst cases before the fix, measured at
    1280px: TALLIED 341px, Obesity Without Stigma 179px, CityTechLink 63px.
    `align-items:start` on `.cs-media` fixes it everywhere at once. Every
    figure on every project page now ends 9px below its image, which is the
    mount's own padding.
    Only rows of MIXED aspect ratios were affected, so galleries that set
    `ratio=` (Nike, Fentanyl) never showed it. Don't "fix" this by giving the
    images a fixed aspect-ratio: that crops Malachi's posters.

32. CARD_COVERS beats a project's own `cover`.
    For any slug listed in CARD_COVERS, that entry supplies the grid card AND
    the og:image, and the project's `cover` is ignored. Changing `cover` alone
    looks right in the source and changes nothing on the page. To change what
    a project shows on the work grid or when its link is shared, edit
    CARD_COVERS first and check whether `cover` still needs to agree.

33. Videos need width, height and a poster or they collapse.
    A <video> has no intrinsic size until its metadata loads, so it renders as
    a thin strip and then jumps to full height when the file arrives. On the
    Obesity hero that measured 1073x152 instead of 1073x605. The Wix scrape
    carries the true pixel size and a poster frame for every video in
    `videos_detail`, so VIDEO_META looks them up by URL and video_tag emits
    width/height (the global `height:auto` turns these into a reserved aspect
    ratio, same mechanism as note 22) plus poster. Five videos site-wide.
    The two card videos have no metadata and need none: they sit inside
    fixed-ratio card frames.

34. The mounts are glass now, and two things keep it working.
    Malachi's reference was a clear glass pane on a blue field. Three
    attempts to get there:
    - Near-white glass on white: invisible. The frame stopped existing and
      the artwork floated again, which is what rule 2 exists to prevent.
    - Smoked (dark) glass: handsome and close to the old ink, but it is
      not what he asked for.
    - Clear glass with a cool tint: works. The tint is the whole trick --
      it is what makes the pane visible against white.
    The gloss break stops at the frame. Swept across the artwork it lays a
    diagonal seam over his work and tints it; never do that in a
    portfolio.
    No backdrop-filter. The only thing behind a mount is the faint
    blueprint grid, so blurring it buys nothing and costs a composite per
    image. The glass is painted: gradient with a hard stop, inset rim,
    edge sparkle, and a drop-shadow.
    Use `filter:drop-shadow`, not `box-shadow`, for the lift: clip-path
    cuts the notch and would clip an outer box-shadow away entirely.
    Padding went up (9-12px to 14-18px) because the gloss needs room to
    read. Shrink it again and the glass flattens back to a flat border.

35. The site is dark now. What the conversion turned on.
    The stylesheet was rewritten rather than patched: ground #0a0b0c, type in
    cream #f2ece1 (never pure white, which vibrates on near-black), accent
    #6fd7ff. The four governing rules are in the stylesheet header.
    - The left rail is gone. `--rail` is now 0 and `.mp-top` is a sticky bar
      with the nav spread evenly across the full width. `.mp-top__in` is the
      status line, NOT a wrapper: logo, nav and status are siblings.
    - The headline is Orbitron, which has no width axis, so the old
      font-stretch driver would do nothing. The cursor now drives letter
      tracking, a few pixels of lift, and a blue glow with a faint channel
      split. The entrance decodes each glyph out of noise.
    - `kinetic()` takes a `start` index so the two stacked lines of the
      headline keep one running stagger.
    - The hero's first eyebrow ("// 01 — Title") is hidden; it collided with
      the location line once the hero centred.

36. Light-ground artwork needs a cream mat on a dark page.
    A lot of Malachi's work is photographed or mocked up on white. On the dark
    plate those read as holes burnt in the page: the Call of the Wild spec
    sheet was the worst case. `is_light_local()` samples a local image's edge
    pixels at build time and tags anything averaging over 205, and `.is-light`
    swaps the dark plate for a cream one.
    IT CANNOT MEASURE WIX-HOSTED IMAGES, because the build has no network
    access to wixstatic.com. Those are flagged by hand: add the URL to
    LIGHT_WIX. Candidates to check in a browser: the Obesity recipe card,
    REPLY.'s screens, and the Invisible Poverty mock-ups.

