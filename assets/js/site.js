// Personal CV — small progressive enhancements.
// The page works fully without this file: it follows the system color scheme
// and only the theme toggle stays hidden.
(() => {
  const KEY = "color-scheme";
  const meta = document.querySelector('meta[name="color-scheme"]');
  const systemDark = window.matchMedia("(prefers-color-scheme: dark)");

  const read = () => {
    try {
      const value = localStorage.getItem(KEY);
      return value === "light" || value === "dark" ? value : null;
    } catch {
      return null;
    }
  };

  const write = (value) => {
    try {
      if (value) localStorage.setItem(KEY, value);
      else localStorage.removeItem(KEY);
    } catch {
      /* Storage blocked: the theme still applies for this page view. */
    }
  };

  let stored = read();
  const apply = () => {
    if (meta) meta.content = stored ?? "light dark";
  };

  // Two-state toggle (system ↔ opposite of what is rendered), as recommended
  // by Chrome's Modern Web Guidance "dark-mode-toggle" guide.
  const toggle = document.querySelector(".theme-toggle");
  if (toggle && meta) {
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
      const system = systemDark.matches ? "dark" : "light";
      const rendered = stored ?? system;
      const target = rendered === "dark" ? "light" : "dark";
      // Going back to the system scheme clears the override instead of pinning it.
      stored = target === system ? null : target;
      write(stored);
      apply();
    });
  }

  // Keep other open tabs in sync.
  window.addEventListener("storage", (event) => {
    if (event.key === KEY || event.key === null) {
      stored = read();
      apply();
    }
  });

  // Language switch keeps you on the same section (section ids match in both
  // languages) and remembers the choice, so the English page stops picking the
  // language from the browser (see LANG_SCRIPT in tools/build.py).
  for (const link of document.querySelectorAll("[data-lang-switch]")) {
    link.addEventListener("click", () => {
      if (location.hash) link.hash = location.hash;
      try {
        localStorage.setItem("lang", link.hreflang);
      } catch {
        /* Storage blocked: the same-site referrer still prevents a bounce. */
      }
    });
  }

  // Narrow screens: the section links sit in a native popover. Close it once a
  // link is followed, and when the window grows wide enough to show them inline.
  const menu = document.querySelector(".site-nav ul[popover]");
  const menuButton = document.querySelector(".menu-button");
  if (menu && menuButton && "hidePopover" in menu) {
    const close = () => {
      if (menu.matches(":popover-open")) menu.hidePopover();
    };
    menu.addEventListener("click", (event) => {
      if (event.target.closest("a")) close();
    });
    window.addEventListener(
      "resize",
      () => {
        if (getComputedStyle(menuButton).display === "none") close();
      },
      { passive: true },
    );
  }

  // Mark the nav link of the section being read (aria-current), so the pinned
  // menu can highlight it. Sections without a link keep the last one.
  const links = new Map(
    [...document.querySelectorAll('.site-nav a[href^="#"]')].map((a) => [a.hash.slice(1), a]),
  );
  const linked = [...document.querySelectorAll("main > section[id]")].filter((s) => links.has(s.id));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let currentId;
  let ticking = false;

  const updateCurrent = () => {
    ticking = false;
    const line = window.innerHeight * 0.4;
    const atBottom =
      window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
    let id = null;
    for (const section of linked) {
      if (section.getBoundingClientRect().top <= line) id = section.id;
    }
    if (atBottom) id = linked.at(-1)?.id ?? id;
    if (id === currentId) return;
    currentId = id;
    for (const [key, link] of links) {
      if (key === id) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
  };

  if (linked.length) {
    const schedule = () => {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(updateCurrent);
      }
    };
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
    updateCurrent();
  }

  // Sections and cards rise in the first time they scroll into view, then stay
  // shown for good. Only those below the fold start hidden, so nothing on
  // screen flashes (deep links included). Time-based on purpose: scroll-driven
  // CSS animations can get stuck after switching tabs and hide content.
  if ("IntersectionObserver" in window && !reduceMotion.matches) {
    const reveal = new IntersectionObserver(
      (entries) => {
        for (const { isIntersecting, target } of entries) {
          if (!isIntersecting) continue;
          reveal.unobserve(target);
          target.classList.replace("reveal-pending", "revealing");
          target.addEventListener(
            "animationend",
            () => target.classList.remove("revealing"),
            { once: true },
          );
        }
      },
      { rootMargin: "0px 0px -10% 0px" },
    );
    for (const el of document.querySelectorAll("main > section:not(#projects, .hero), .card")) {
      if (el.getBoundingClientRect().top > window.innerHeight) {
        el.classList.add("reveal-pending");
        reveal.observe(el);
      }
    }
  }

  // The header shows only the initials while the hero's big name is on screen
  // below the bar (4rem), and the full name once it has scrolled under it.
  // An inline head script already set the attribute (assuming the page opens
  // at the top), so the name never flashes in the bar before this runs.
  const root = document.documentElement;
  const setHeroVisible = (visible) => root.toggleAttribute("data-hero-name-visible", visible);
  const heroName = document.querySelector(".hero h1");
  if (!heroName || !("IntersectionObserver" in window)) {
    setHeroVisible(false);
  } else {
    const barLine = () => parseFloat(getComputedStyle(root).fontSize) * 4;
    // Correct it right away (e.g. a reload restored a scrolled position).
    const rect = heroName.getBoundingClientRect();
    setHeroVisible(rect.bottom > barLine() && rect.top < window.innerHeight);
    new IntersectionObserver(([entry]) => setHeroVisible(entry.isIntersecting), {
      rootMargin: `-${barLine()}px 0px 0px 0px`,
    }).observe(heroName);
  }

  // Footer year.
  for (const el of document.querySelectorAll("[data-year]")) {
    el.textContent = String(new Date().getFullYear());
  }
})();
