# Personal CV website

A bilingual (EN/ES) CV site with frosted glass panels over a soft blue aurora, a responsive layout and dark mode. It is plain HTML and CSS with no build step.

## Preview locally
```sh
python3 -m http.server 8000
```
Then open http://localhost:8000 (English) and http://localhost:8000/es/ (Spanish).

## Make it yours
1. Search for `TODO` in the project. Every placeholder is marked.
2. Replace the content in **both** `index.html` and `es/index.html`:
   - Name, role, location, pitch and links (email, GitHub, LinkedIn)
   - Experience entries: newest first, with `is-current` on your current job
   - Projects: copy an `<article class="card">` block to add one. App icons go in `assets/img/projects/`.
   - Skills and education
3. Replace `assets/img/avatar.svg` with your photo. A square image of 320×320 px or larger works well. Update the `src` if you change the file name.
4. Add your CV PDF to `assets/cv/` and check the "CV (PDF)" link.
5. Replace `your-username.github.io` in the `<head>` of both pages, in `robots.txt` and in `sitemap.xml`.
6. Optional: update the "AR" monogram in the header and in `favicon.svg`.

Tip: the page also prints cleanly (⌘P → Save as PDF): no background, no motion, and no page breaks inside a role or project.

## Deploy to GitHub Pages
1. Create a repository named **`<your-username>.github.io`**. That gives you a site at `https://<your-username>.github.io/`, and the 404 page works with root-relative links.
2. Push this folder:
   ```sh
   git add . && git commit -m "Initial CV site"
   git branch -M main
   git remote add origin git@github.com:<your-username>/<your-username>.github.io.git
   git push -u origin main
   ```
3. On GitHub, go to **Settings → Pages → Build and deployment**. Set Source to *Deploy from a branch*, Branch to `main`, and folder to `/ (root)`.
4. Optional custom domain: add a `CNAME` file containing your domain (e.g. `alexrivera.dev`), configure DNS as described in GitHub's docs, and update the URLs from step 5 above.

## Tech notes
- **Colors:** `oklch` tokens with `light-dark()`. Blue is the only accent color.
- **Look:** glass panels (`backdrop-filter`) over a fixed aurora background, with a near-opaque fallback where blur isn't supported. The header is a pinned glass bar that highlights the section you're reading (`site.js`; without JS the links still work).
- **Dark mode:** follows the system theme. The header toggle overrides it, and the choice is saved in `localStorage`. Without JS, the site still follows the system theme.
- **Responsive layout:** one wide column (60rem) where every section runs full width; container queries for the project grid, skills, education and timeline entries; on desktop the calling card splits into two halves.
- **Motion:** cards and panels lift on hover and sections rise in on scroll (scroll-driven animations behind `@supports`). All motion is opt-in via `prefers-reduced-motion`.
- **Accessibility:** skip link, semantic landmarks, visible focus styles, reduced-motion support and forced-colors support.
- **Design guidance:** [Chrome Modern Web Guidance](https://developer.chrome.com/docs/modern-web-guidance). The Baseline target is 2024.
