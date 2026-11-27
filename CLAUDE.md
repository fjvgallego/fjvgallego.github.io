# Personal CV website

Static, dependency-free personal CV site (HTML + CSS + a little JS), hosted on GitHub Pages.

This project's Baseline target is Baseline 2024.

## Structure
- `index.html`: English page (default)
- `es/index.html`: Spanish page. Uses the same markup with translated text, and references assets with `../`.
- `assets/css/styles.css`: the only stylesheet. Design tokens sit at the top in `oklch` and use `light-dark()`.
- `assets/js/site.js`: theme toggle, language-switch hash preservation, current-section highlight in the pinned menu (`aria-current`), footer year. The site must work without it.
- `404.html`: self-contained, with inline styles, because GitHub Pages serves it from any path.

## Conventions
- **Keep EN and ES in sync.** Any content or markup change goes into both files. Section `id`s (`about`, `experience`, `projects`, `skills`, `education`, `contact`) stay in English in both, so the language switch keeps the reader on the same section.
- **No build step, no frameworks, no web fonts.** Use the system font stack.
- **Colors** come only from the tokens on `:root`. Never hard-code colors in components. Make tints with `color-mix(in oklab, …)`. Text needs at least 4.5:1 contrast.
- **Dark mode** follows Chrome Modern Web Guidance's `dark-mode-toggle` guide:
  - `<meta name="color-scheme">` is the source of truth.
  - CSS maps it to `color-scheme` with `:root:has(> head > meta[...])`.
  - The inline head script only prevents a flash of the wrong theme.
  - The toggle has two states: system, and the opposite of system.
- **Responsive layouts** use container queries (`@container`) for components. Don't use `vw` alone for font sizes. Use `clamp()` with max ≤ 2.5 × min.
- **Motion** is opt-in, inside `@media (prefers-reduced-motion: no-preference)`.
- **Placeholders** are marked with `<!-- TODO: replace -->`.
- **Guidance:** consult `npx -y modern-web-guidance@latest search "<topic>"` / `retrieve "<guide>"` before adding new UI patterns.

## Local preview
`python3 -m http.server 8000` → http://localhost:8000 and http://localhost:8000/es/
