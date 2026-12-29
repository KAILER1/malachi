// Lightbox for any image marked [data-lb] (photography grid and case-study galleries).
const items = [...document.querySelectorAll("[data-lb]")];
if (items.length) {
  const box = document.createElement("div");
  box.className = "lb";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "Image viewer");
  box.innerHTML =
    '<img alt="" /><button class="lb-close" type="button">Close ✕</button>' +
    '<button class="lb-prev" type="button" aria-label="Previous image">←</button>' +
    '<button class="lb-next" type="button" aria-label="Next image">→</button><p class="lb-count"></p>';
  document.body.append(box);
  const img = box.querySelector("img");
  const count = box.querySelector(".lb-count");
  let i = 0;
  let opener = null;

  let set = items;
  const show = (n) => {
    i = (n + set.length) % set.length;
    const el = set[i];
    img.src = el.dataset.lb;
    img.alt = el.querySelector("img")?.alt || "";
    count.textContent = `${i + 1} / ${set.length}`;
  };
  const open = (from) => {
    opener = from;
    set = items.filter((el) => !el.closest("details:not([open])"));
    show(set.indexOf(from));
    box.classList.add("open");
    document.body.style.overflow = "hidden";
    box.querySelector(".lb-close").focus();
  };
  const close = () => {
    box.classList.remove("open");
    document.body.style.overflow = "";
    opener?.focus();
  };

  items.forEach((el) => el.addEventListener("click", () => open(el)));
  box.querySelector(".lb-close").addEventListener("click", close);
  box.querySelector(".lb-prev").addEventListener("click", () => show(i - 1));
  box.querySelector(".lb-next").addEventListener("click", () => show(i + 1));
  box.addEventListener("click", (e) => { if (e.target === box) close(); });
  let x0 = null;
  box.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    x0 = null;
    if (Math.abs(dx) > 40) show(dx < 0 ? i + 1 : i - 1);
  });
  document.addEventListener("keydown", (e) => {
    if (!box.classList.contains("open")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") show(i - 1);
    if (e.key === "ArrowRight") show(i + 1);
  });
}

// Cards whose cover is a film: play the muted loop on hover / focus.
document.querySelectorAll("[data-hover-play]").forEach((v) => {
  const card = v.closest("a");
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  card.addEventListener("mouseenter", () => v.play().catch(() => {}));
  card.addEventListener("mouseleave", () => v.pause());
});

// ---------------------------------------------------------------
// Motion. All of it is optional: nothing here is needed to read the
// site, and every piece checks prefers-reduced-motion first.
// ---------------------------------------------------------------
const REDUCE = matchMedia("(prefers-reduced-motion: reduce)").matches;
const FINE = matchMedia("(hover: hover) and (pointer: fine)").matches;

// Kinetic headline. Orbitron carries no width axis, so the cursor drives
// tracking, lift and glow instead, and the entrance decodes each glyph out of
// noise. Three states: boot, an idle charge, then live under the pointer.
const kin = document.querySelector(".k");
if (kin) {
  const L = [...kin.querySelectorAll(".k-l")];
  const zone = kin.closest("section") || kin;

  if (REDUCE) {
    kin.classList.add("ready");
  } else {
    const NOISE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/\\<>#*+";
    L.forEach((el, i) => {
      const real = el.textContent;
      el.dataset.ch = real;
      el.classList.add("boot");
      let n = 0;
      const runs = 7 + ((i * 3) % 6);
      const id = setInterval(() => {
        el.textContent = NOISE[(Math.random() * NOISE.length) | 0];
        if (++n >= runs) {
          clearInterval(id);
          el.textContent = real;
          el.classList.remove("boot");
        }
      }, 34);
    });
    setTimeout(() => kin.classList.add("ready"), L.length * 60 + 900);

    if (FINE && L.length) {
      let centers = [], frame = 0, x = 0;
      const measure = () => {
        centers = L.map((el) => {
          const r = el.getBoundingClientRect();
          return r.left + r.width / 2;
        });
      };
      const paint = () => {
        frame = 0;
        for (let i = 0; i < L.length; i++) {
          const t = Math.max(0, 1 - Math.abs(x - centers[i]) / 300);
          L[i].style.letterSpacing = (t * t * 0.085).toFixed(4) + "em";
          L[i].style.transform = "translateY(" + (-t * t * 7).toFixed(2) + "px)";
          if (t > 0.45) L[i].setAttribute("data-near", "");
          else L[i].removeAttribute("data-near");
        }
      };
      zone.addEventListener("pointerenter", () => { measure(); kin.classList.add("live"); });
      zone.addEventListener("pointermove", (e) => {
        x = e.clientX;
        if (!frame) frame = requestAnimationFrame(paint);
      });
      zone.addEventListener("pointerleave", () => {
        kin.classList.remove("live");
        L.forEach((el) => {
          el.style.letterSpacing = "";
          el.style.transform = "";
          el.removeAttribute("data-near");
        });
      });
      addEventListener("resize", () => { if (kin.classList.contains("live")) measure(); }, { passive: true });
    }
  }
}

// Sections arrive as you reach them, staggered by position in their group.
const reveals = [...document.querySelectorAll("[data-reveal]")];
if (REDUCE || !("IntersectionObserver" in window)) {
  reveals.forEach((el) => el.classList.add("in"));
} else if (reveals.length) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const sibs = [...entry.target.parentElement.querySelectorAll(":scope > [data-reveal]")];
      const n = sibs.indexOf(entry.target);
      if (n > 0 && !entry.target.style.getPropertyValue("--i")) {
        entry.target.style.setProperty("--i", Math.min(n, 6));
      }
      entry.target.classList.add("in");
      io.unobserve(entry.target);
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.05 });
  reveals.forEach((el) => io.observe(el));
}

// On the home page the rail tracks the section you are in, like a mission list.
const railLinks = new Map(
  [...document.querySelectorAll(".mp-nav a[data-sec]")].map((a) => [a.dataset.sec, a]));
const tracked = [...railLinks.keys()]
  .map((id) => document.getElementById(id))
  .filter(Boolean);
if (tracked.length && "IntersectionObserver" in window) {
  const visible = new Set();
  const io2 = new IntersectionObserver((entries) => {
    entries.forEach((en) => en.isIntersecting ? visible.add(en.target.id) : visible.delete(en.target.id));
    const first = tracked.find((s) => visible.has(s.id));
    railLinks.forEach((a) => a.removeAttribute("aria-current"));
    if (first) railLinks.get(first.id).setAttribute("aria-current", "true");
  }, { rootMargin: "-45% 0px -45% 0px" });
  tracked.forEach((s) => io2.observe(s));
}
