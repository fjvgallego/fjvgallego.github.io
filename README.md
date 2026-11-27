# Personal CV website

A bilingual (EN/ES) CV site with frosted glass panels over a soft blue aurora, a responsive layout and dark mode. The pages are plain HTML and CSS, generated from one data file: **`cv.toml`**.

## Update your CV
1. Edit **`cv.toml`**. It holds everything on the page, in both languages:
   - Text that is the same in both languages is a plain value: `company = "Northwind Fintech"`.
   - Text that differs uses `{ en = "…", es = "…" }`, or `field.en = …` and `field.es = …` on separate lines.
   - To add a job, project, skill group or degree, copy a whole `[[experience]]`, `[[projects]]`, `[[skills]]` or `[[education]]` block. Order in the file is order on the page (newest job first).
   - Dates are `"YYYY-MM"` (or `"YYYY"`); use `end = "present"` for your current job.
2. Rebuild and preview:
   ```sh
   python3 tools/build.py
   python3 -m http.server 8000
   ```
   Open http://localhost:8000 (English) and http://localhost:8000/es/ (Spanish).
3. Commit and push. GitHub Actions rebuilds and publishes the site in about a minute.

You can also edit `cv.toml` directly on github.com (open the file → pencil icon → commit): the site rebuilds on its own.

`tools/build.py` needs only Python 3.11 or newer, with no packages (check with `python3 --version`; the `python3` from Xcode's command line tools can be older, so install a current one from python.org or Homebrew if needed). It reports mistakes clearly, for example a missing Spanish text or a badly formatted date, and warns about files `cv.toml` points to that don't exist yet.

**Don't edit** `index.html`, `es/index.html`, `sitemap.xml`, `robots.txt` or `favicon.svg`: they are generated (and not committed), so the next build overwrites them. Section titles, button labels and date formats are part of the site, in `UI` at the top of `tools/build.py`.

## Make it yours (first time)
1. Replace every value in `cv.toml` (they're marked `TODO`), including `site_url`.
2. Replace `assets/img/avatar.svg` with your photo (square, 320×320 px or larger) and point `photo` in `cv.toml` at it.
3. Add your CV PDF to `assets/cv/` and set `cv_pdf` in `cv.toml`. Check its contents and metadata first: everything on the site is public.
4. Put your app icons in `assets/img/projects/` and set each project's `icon`.

Tip: the page also prints cleanly (⌘P → Save as PDF): no background, no motion, and no page breaks inside a role or project.

## Deploy to GitHub Pages
1. Create a repository named **`<your-username>.github.io`**. That gives you a site at `https://<your-username>.github.io/`, and the 404 page works with root-relative links.
2. Push this folder:
   ```sh
   git branch -M main
   git remote add origin git@github.com:<your-username>/<your-username>.github.io.git
   git push -u origin main
   ```
3. On GitHub, go to **Settings → Pages → Build and deployment** and set Source to **GitHub Actions**. The workflow in `.github/workflows/deploy.yml` then builds and deploys on every push to `main` (and you can rerun it from the Actions tab). Pull requests get a build check only.
4. Optional custom domain: configure it in **Settings → Pages → Custom domain**, set up DNS as described in GitHub's docs, and update `site_url` in `cv.toml`.

Dependabot (`.github/dependabot.yml`) opens a pull request when the actions used by the workflow have new versions.

## Tech notes
- **Build:** `tools/build.py` (standard library only) turns `cv.toml` into the two pages, the sitemap, `robots.txt` and the favicon; `--site _site` also assembles the deployable folder used by CI.
- **Colors:** `oklch` tokens with `light-dark()`. Blue is the only accent color.
- **Look:** glass panels (`backdrop-filter`) over a fixed aurora background, with a near-opaque fallback where blur isn't supported. The header is a pinned glass bar that highlights the section you're reading (`site.js`; without JS the links still work).
- **Dark mode:** follows the system theme. The header toggle overrides it, and the choice is saved in `localStorage`. Without JS, the site still follows the system theme.
- **Responsive layout:** one wide column (60rem) where every section runs full width; container queries for the project grid, skills, education and timeline entries; on desktop the calling card splits into two halves.
- **Motion:** cards and panels lift on hover and sections rise in on scroll (scroll-driven animations behind `@supports`). All motion is opt-in via `prefers-reduced-motion`.
- **Accessibility:** skip link, semantic landmarks, visible focus styles, reduced-motion support and forced-colors support.
- **Design guidance:** [Chrome Modern Web Guidance](https://developer.chrome.com/docs/modern-web-guidance). The Baseline target is 2024.
