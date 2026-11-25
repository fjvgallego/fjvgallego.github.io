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

  // Language switch keeps you on the same section (section ids match in both languages).
  for (const link of document.querySelectorAll("[data-lang-switch]")) {
    link.addEventListener("click", () => {
      if (location.hash) link.hash = location.hash;
    });
  }

  // Footer year.
  for (const el of document.querySelectorAll("[data-year]")) {
    el.textContent = String(new Date().getFullYear());
  }
})();
