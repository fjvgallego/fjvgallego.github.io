# Personal CV website

Static, dependency-free personal CV site (HTML + CSS + a little JS), hosted on GitHub Pages. The pages are generated from `cv.toml` by a small standard-library Python script; GitHub Actions builds and deploys on every push to `main`.

This project's Baseline target is Baseline 2024.

## Structure
- `cv.toml`: **all content**, both languages (`{ en = …, es = … }` where they differ). The only file to edit for content changes.
- `tools/build.py`: generates `index.html`, `es/index.html`, `sitemap.xml`, `robots.txt` and `favicon.svg` from `cv.toml` (`--site _site` also assembles the deployable folder). Page markup and site labels (`UI`: section titles, buttons, date formats) live here. Standard library only, Python 3.11+.
- Language on first visit: the English page has an inline head script (`LANG_SCRIPT` in `tools/build.py`) that sends readers whose browser prefers Spanish over English to `es/`; everyone else stays in English. It is skipped after an explicit choice with the switch or when navigating within the site. `x-default` stays English.
- `index.html`, `es/index.html` (and the sitemap, robots, favicon): **generated, git-ignored, never edited by hand**. The Spanish page references assets with `../`.
- `.github/workflows/deploy.yml`: builds with `tools/build.py --site _site` and deploys to Pages (push to `main`); build-only check on pull requests.
- `assets/css/styles.css`: the only stylesheet. Design tokens sit at the top in `oklch` and use `light-dark()`.
- `assets/img/badges/`: official App Store and Google Play badges, one per language. Project links to `apps.apple.com` / `play.google.com` render as these badges (`STORE_BADGES` in `tools/build.py`). The App Store badge is black in light mode and white in dark mode via the `.when-light` / `.when-dark` classes; Google only publishes a black badge. Use them unaltered (brand rules).
- `assets/img/companies/`: company logos for the experience timeline (`logo` per `[[experience]]` in `cv.toml`). They sit on a white tile (`--logo-plate`) in both themes, so they need no dark variants; prefer a symbol or square logo over a wide wordmark.
- Section menu: inline in the bar on wide screens; on narrow ones (header container < 50rem) a menu button opens the same list as a native `popover` (works without JS).
- `assets/js/site.js`: theme toggle, language switch (keeps the hash, remembers the choice in `localStorage["lang"]`), current-section highlight in the pinned menu (`aria-current`), closing the narrow menu popover after a link is followed, one-shot reveal of sections and cards (`.reveal-pending`), header-name fade once the hero name scrolls away (`data-hero-name-visible` on `<html>`, set before first paint by `HERO_NAME_SCRIPT` in `tools/build.py`), footer year. Both are IntersectionObserver-based, not scroll-driven CSS animations, which can get stuck after switching tabs. The site must work without it.
- `404.html`: self-contained, with inline styles, because GitHub Pages serves it from any path.

## Conventions
- **Keep EN and ES in sync.** Every text field in `cv.toml` needs both languages (the build fails otherwise), and both pages come from the same markup in `tools/build.py`. Section `id`s (`about`, `experience`, `projects`, `skills`, `education`, `contact`) stay in English in both, so the language switch keeps the reader on the same section.
- **No frameworks, no dependencies, no web fonts.** The only build step is `python3 tools/build.py` (standard library only); its output is plain static HTML. Use the system font stack.
- **Colors** come only from the tokens on `:root`. Never hard-code colors in components. Make tints with `color-mix(in oklab, …)`. Text needs at least 4.5:1 contrast.
- **Dark mode** follows Chrome Modern Web Guidance's `dark-mode-toggle` guide:
  - `<meta name="color-scheme">` is the source of truth.
  - CSS maps it to `color-scheme` with `:root:has(> head > meta[...])`.
  - The inline head script only prevents a flash of the wrong theme.
  - The toggle has two states: system, and the opposite of system.
- **Responsive layouts** use container queries (`@container`) for components. Don't use `vw` alone for font sizes. Use `clamp()` with max ≤ 2.5 × min.
- **Motion** is opt-in, inside `@media (prefers-reduced-motion: no-preference)`.
- **Content changes** go in `cv.toml`; markup changes go in `render_page()` in `tools/build.py`, then rebuild. Placeholder values in `cv.toml` are marked `TODO`.
- **Guidance:** consult `npx -y modern-web-guidance@latest search "<topic>"` / `retrieve "<guide>"` before adding new UI patterns.

## Local preview
`python3 tools/build.py && python3 -m http.server 8000` → http://localhost:8000 and http://localhost:8000/es/
