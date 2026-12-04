#!/usr/bin/env python3
"""Build the CV site from cv.toml.

    python3 tools/build.py               Regenerate the pages in place, for local preview:
                                         index.html, es/index.html, sitemap.xml,
                                         robots.txt and favicon.svg.
    python3 tools/build.py --site _site  Also assemble a ready-to-deploy copy of the site
                                         in _site/ (used by GitHub Actions).

Standard library only (Python 3.11+). The generated files are not committed:
cv.toml is the single source of truth, and CI builds the site on every push.
Labels that belong to the site rather than to you (section titles, button
text, date formats) live in UI below.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

if sys.version_info < (3, 11):
    sys.exit(f"error: tools/build.py needs Python 3.11 or newer (this is {sys.version.split()[0]}). "
             "Install a current Python from python.org or Homebrew.")

import tomllib  # noqa: E402  (standard library since 3.11)

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "cv.toml"
LANGS = ("en", "es")

# Files copied as-is into a deployable site (everything else is generated).
STATIC = ["404.html", ".nojekyll", "assets"]

UI = {
    "en": {
        "og_locale": "en_US",
        "skip": "Skip to content",
        "nav_label": "Sections",
        "menu": "Menu",
        "nav": {"about": "About", "experience": "Experience", "projects": "Projects",
                "skills": "Skills", "contact": "Contact"},
        "titles": {"about": "About", "experience": "Experience", "projects": "Personal projects",
                   "skills": "Skills", "education": "Education & certifications",
                   "contact": "Contact"},
        "switch": {"label": "ES", "hidden": "Ver en español", "lang": "es", "href": "es/"},
        "to_dark": "Switch to dark theme",
        "to_light": "Switch to light theme",
        "portrait": "Portrait of {name}",
        "status": "Open to new opportunities",
        "get_in_touch": "Get in touch",
        "cv": "CV (PDF)",
        "technologies": "Technologies",
        "present": "Present",
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "built_with": "Built with HTML & CSS",
        "back_to_top": "Back to top ↑",
        "new_tab": "opens in a new tab",
        "badges": {"app_store": "Download on the App Store", "google_play": "Get it on Google Play"},
    },
    "es": {
        "og_locale": "es_ES",
        "skip": "Saltar al contenido",
        "nav_label": "Secciones",
        "menu": "Menú",
        "nav": {"about": "Sobre mí", "experience": "Experiencia", "projects": "Proyectos",
                "skills": "Habilidades", "contact": "Contacto"},
        "titles": {"about": "Sobre mí", "experience": "Experiencia",
                   "projects": "Proyectos personales", "skills": "Habilidades",
                   "education": "Formación y certificaciones", "contact": "Contacto"},
        "switch": {"label": "EN", "hidden": "View in English", "lang": "en", "href": "../"},
        "to_dark": "Cambiar a tema oscuro",
        "to_light": "Cambiar a tema claro",
        "portrait": "Retrato de {name}",
        "status": "Abierto a nuevas oportunidades",
        "get_in_touch": "Contactar",
        "cv": "CV (PDF)",
        "technologies": "Tecnologías",
        "present": "actualidad",
        "months": ["ene.", "feb.", "mar.", "abr.", "may.", "jun.",
                   "jul.", "ago.", "sept.", "oct.", "nov.", "dic."],
        "built_with": "Hecho con HTML y CSS",
        "back_to_top": "Volver arriba ↑",
        "new_tab": "se abre en una pestaña nueva",
        "badges": {"app_store": "Consíguelo en el App Store", "google_play": "Disponible en Google Play"},
    },
}

# Official store badges, picked by the link's host; any other link stays a text
# link. Files live in assets/img/badges/, one per language ({lang}). Apple has a
# black badge (shown in light mode) and a white one (dark mode); Google only
# publishes a black badge, whose grey border is made for dark backgrounds, so it
# is used in both. Width × 40 is each badge's aspect ratio (CSS sets the size).
STORE_BADGES = {
    "apps.apple.com": {"alt": "app_store", "width": 120,
                       "light": "app-store-black-{lang}.svg", "dark": "app-store-white-{lang}.svg"},
    "play.google.com": {"alt": "google_play", "width": 134,
                        "light": "google-play-{lang}.png", "dark": "google-play-{lang}.png"},
}

ICONS = """\
  <!-- Icon sprite -->
  <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
    <symbol id="i-mail" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></symbol>
    <symbol id="i-pin" viewBox="0 0 24 24"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></symbol>
    <symbol id="i-download" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/></symbol>
    <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></symbol>
    <symbol id="i-moon" viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></symbol>
    <symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
    <symbol id="i-close" viewBox="0 0 24 24"><path d="M18 6 6 18M6 6l12 12"/></symbol>
    <symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></symbol>
  </svg>"""

# A link to `url` around `inner` (already-escaped HTML); `attrs` are extra
# attributes, each with a leading space. External links (http/https) open in a
# new tab, with a visually hidden note saying so for screen readers; browsers
# imply rel="noopener" for target="_blank". mailto:, in-page and local links
# stay in the same tab.
def anchor(url: str, inner: str, lang: str, attrs: str = "") -> str:
    if urlsplit(url).scheme in ("http", "https"):
        attrs += ' target="_blank"'
        inner += f'<span class="visually-hidden"> ({esc(UI[lang]["new_tab"])})</span>'
    return f'<a href="{attr(url)}"{attrs}>{inner}</a>'


ARROW = '<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>'

# The inline script only prevents a flash of the wrong theme (see CLAUDE.md).
THEME_SCRIPT = ('<script>try{var s=localStorage.getItem("color-scheme");if(s==="light"||s==="dark")'
                'document.querySelector(\'meta[name="color-scheme"]\').content=s}catch(e){}</script>')

# English page only: first visit picks the language from the browser. Walk the
# reader's preferred languages and go to /es/ if Spanish comes before English;
# anything else stays in English. Skipped once the reader has chosen a language
# with the switch (site.js stores it) or when arriving from another page of the
# site, so choosing English on /es/ never bounces back.
# The header hides its name while the hero's big name is on screen (site.js
# keeps data-hero-name-visible up to date). Set it before the first paint so
# the name doesn't flash in the bar on load; without JS it is never set.
HERO_NAME_SCRIPT = '<script>document.documentElement.setAttribute("data-hero-name-visible","")</script>'

LANG_SCRIPT = ('<script>(()=>{try{if(localStorage.getItem("lang"))return}catch(e){}'
               'if(document.referrer.startsWith(location.origin+"/"))return;'
               'for(const l of navigator.languages??[navigator.language]){'
               'const p=String(l).split("-")[0].toLowerCase();if(p==="en")return;'
               'if(p==="es"){location.replace("es/"+location.search+location.hash);return}}})()</script>')


# ---------------------------------------------------------------------------
#  Errors and warnings
# ---------------------------------------------------------------------------
class CVError(Exception):
    """A problem in cv.toml, reported without a traceback."""


def warn(message: str) -> None:
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning file=cv.toml::{message}")
    else:
        print(f"warning: {message}", file=sys.stderr)


# ---------------------------------------------------------------------------
#  Reading cv.toml
# ---------------------------------------------------------------------------
def need(table: dict, key: str, where: str):
    if key not in table or table[key] in ("", [], {}):
        raise CVError(f"{where}: '{key}' is missing")
    return table[key]


def tr(value, lang: str, where: str):
    """A plain value is used for both languages; {en = ..., es = ...} picks one."""
    if isinstance(value, dict):
        missing = [code for code in LANGS if code not in value]
        if missing:
            raise CVError(f"{where}: missing the '{missing[0]}' text")
        return value[lang]
    return value


def text(value, lang: str, where: str) -> str:
    result = tr(value, lang, where)
    if not isinstance(result, str):
        raise CVError(f"{where}: expected text, got {type(result).__name__}")
    return result


def text_list(value, lang: str, where: str) -> list[str]:
    result = tr(value, lang, where)
    if not isinstance(result, list) or not all(isinstance(item, str) for item in result):
        raise CVError(f"{where}: expected a list of text, like [\"a\", \"b\"]")
    return result


def parse_date(value: str, where: str, *, allow_present: bool) -> str | None:
    """Return 'YYYY' or 'YYYY-MM', or None for "present"."""
    value = str(value).strip()
    if allow_present and value.lower() == "present":
        return None
    parts = value.split("-")
    ok = (len(parts) in (1, 2) and len(parts[0]) == 4 and parts[0].isdigit()
          and (len(parts) == 1 or (len(parts[1]) == 2 and parts[1].isdigit()
                                   and 1 <= int(parts[1]) <= 12)))
    if not ok:
        hint = ', or "present"' if allow_present else ""
        raise CVError(f'{where}: "{value}" is not a date; use "YYYY-MM" or "YYYY"{hint}')
    return value


# ---------------------------------------------------------------------------
#  HTML helpers
# ---------------------------------------------------------------------------
def esc(value) -> str:
    """Escape text content."""
    return html.escape(str(value), quote=False)


def attr(value) -> str:
    """Escape an attribute value (also quotes)."""
    return html.escape(str(value), quote=True)


def local(path: str, prefix: str) -> str:
    """Paths in cv.toml are relative to the site root; pages in es/ need ../."""
    if "://" in path or path.startswith(("mailto:", "/", "#")):
        return path
    return prefix + path


def versioned(path: str, prefix: str) -> str:
    """URL of a stylesheet or script with a hash of its content (?v=…), so browsers
    fetch the new file as soon as it changes instead of pairing a fresh page with
    a cached, older file."""
    digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:10]
    return f"{prefix}{path}?v={digest}"


def store_badge(url: str, badge: dict, lang: str, prefix: str) -> str:
    """A store link drawn as the store's official badge, in the page's language.

    When the light and dark files differ, both are rendered and CSS shows the
    one that matches the rendered theme (.when-light / .when-dark). The hidden
    one is lazy, so it is only downloaded if the reader switches theme."""
    alt = attr(UI[lang]["badges"][badge["alt"]])
    size = f'width="{badge["width"]}" height="40"'
    light, dark = (badge[mode].format(lang=lang) for mode in ("light", "dark"))
    if light == dark:
        imgs = [f'<img src="{prefix}assets/img/badges/{light}" {size} alt="{alt}" loading="lazy">']
    else:
        imgs = [f'<img class="when-{mode}" src="{prefix}assets/img/badges/{name}" {size} alt="{alt}" loading="lazy">'
                for mode, name in (("light", light), ("dark", dark))]
    return anchor(url, "".join(imgs), lang, ' class="store-badge"')


def time_tag(date: str, lang: str) -> str:
    if "-" in date:
        year, month = date.split("-")
        label = f"{UI[lang]['months'][int(month) - 1]} {year}"
    else:
        label = date
    return f'<time datetime="{date}">{esc(label)}</time>'


def date_range(start: str, end: str | None, lang: str, *, single: bool = False) -> str:
    if single:
        return time_tag(start, lang)
    finish = esc(UI[lang]["present"]) if end is None else time_tag(end, lang)
    return f"{time_tag(start, lang)} – {finish}"


def tag_items(items: list[str]) -> str:
    return "".join(f"<li>{esc(item)}</li>" for item in items)


# ---------------------------------------------------------------------------
#  The page
# ---------------------------------------------------------------------------
def render_page(cv: dict, lang: str) -> str:
    ui = UI[lang]
    other = "es" if lang == "en" else "en"
    prefix = "" if lang == "en" else "../"
    site = need(cv, "site_url", "cv.toml")
    if not site.endswith("/"):
        site += "/"
    urls = {"en": site, "es": site + "es/"}

    person = need(cv, "person", "cv.toml")
    name = need(person, "name", "[person]")
    given, family = person.get("given_name"), person.get("family_name")
    if bool(given) != bool(family):
        raise CVError("[person]: set both 'given_name' and 'family_name', or neither")
    if given and f"{given} {family}" != name:
        warn(f"[person]: given_name + family_name ('{given} {family}') differ from name ('{name}')")
    role = text(need(person, "role", "[person]"), lang, "[person] role")
    email = need(person, "email", "[person]")
    github = person.get("github")
    linkedin = person.get("linkedin")
    seo = cv.get("seo", {})
    description = text(need(seo, "description", "[seo]"), lang, "[seo] description")
    share = text(seo.get("share_description", seo["description"]), lang, "[seo] share_description")

    out: list[str] = []
    add = out.append

    # ---- head ----
    add("<!doctype html>")
    add(f'<html lang="{lang}">')
    add("<!-- Generated by tools/build.py from cv.toml. Edit cv.toml, not this file. -->")
    add("<head>")
    add('  <meta charset="utf-8">')
    add('  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
    add('  <meta name="color-scheme" content="light dark">')
    add(f"  {THEME_SCRIPT}")
    add(f"  {HERO_NAME_SCRIPT}")
    if lang == "en":
        add(f"  {LANG_SCRIPT}")
    add("")
    add(f"  <title>{esc(name)} — {esc(role)}</title>")
    add(f'  <meta name="description" content="{attr(description)}">')
    add(f'  <link rel="canonical" href="{attr(urls[lang])}">')
    add(f'  <link rel="alternate" hreflang="en" href="{attr(urls["en"])}">')
    add(f'  <link rel="alternate" hreflang="es" href="{attr(urls["es"])}">')
    add(f'  <link rel="alternate" hreflang="x-default" href="{attr(urls["en"])}">')
    add("")
    add('  <meta property="og:type" content="profile">')
    add(f'  <meta property="og:title" content="{attr(name)} — {esc(role)}">')
    add(f'  <meta property="og:description" content="{attr(share)}">')
    add(f'  <meta property="og:url" content="{attr(urls[lang])}">')
    add(f'  <meta property="og:locale" content="{ui["og_locale"]}">')
    add(f'  <meta property="og:locale:alternate" content="{UI[other]["og_locale"]}">')
    add('  <meta name="twitter:card" content="summary">')
    add("")
    add('  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#ebf3fd">')
    add('  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#050a16">')
    add(f'  <link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">')
    add(f'  <link rel="stylesheet" href="{versioned("assets/css/styles.css", prefix)}">')
    add(f'  <script src="{versioned("assets/js/site.js", prefix)}" defer></script>')
    add("")
    person_ld = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": name,
        **({"givenName": given, "familyName": family} if given else {}),
        "jobTitle": role,
        "url": urls[lang],
        "email": f"mailto:{email}",
    }
    if person.get("city"):
        person_ld["address"] = {"@type": "PostalAddress", "addressLocality": person["city"]}
        if person.get("country_code"):
            person_ld["address"]["addressCountry"] = person["country_code"]
    if seo.get("known_for"):
        person_ld["knowsAbout"] = text_list(seo["known_for"], lang, "[seo] known_for")
    same_as = [link for link in (github, linkedin) if link]
    if same_as:
        person_ld["sameAs"] = same_as
    ld = json.dumps(person_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    add('  <script type="application/ld+json">')
    add("\n".join("  " + line for line in ld.splitlines()))
    add("  </script>")
    add("</head>")

    # ---- header ----
    add('<body id="top">')
    add(ICONS)
    add("")
    add(f'  <a class="skip-link" href="#main">{esc(ui["skip"])}</a>')
    add("")
    add('  <header class="site-header">')
    add('    <div class="header-inner">')
    add('      <a class="brand" href="#top">')
    add(f'        <span class="brand-mark" aria-hidden="true">{esc(person.get("initials", ""))}</span>')
    if given:
        # Each part stays on one line, so the name can only wrap between them.
        add(f'        <span class="brand-name"><span>{esc(given)}</span> <span>{esc(family)}</span></span>')
    else:
        add(f'        <span class="brand-name">{esc(name)}</span>')
    add("      </a>")
    add("")
    # Narrow screens: the list is a native popover opened by the menu button
    # at the end of the actions (works without JS; Tab from the button moves
    # into the open list). Wide screens: CSS shows the same list inline.
    add(f'      <nav class="site-nav" aria-label="{attr(ui["nav_label"])}">')
    add('        <ul id="site-menu" popover>')
    for section, label in ui["nav"].items():
        add(f'          <li><a href="#{section}">{esc(label)}</a></li>')
    add("        </ul>")
    add("      </nav>")
    add("")
    switch = ui["switch"]
    add('      <div class="header-actions">')
    add(f'        <a class="lang-switch" href="{switch["href"]}" hreflang="{switch["lang"]}" '
        f'lang="{switch["lang"]}" data-lang-switch>')
    add(f'          <span aria-hidden="true">{switch["label"]}</span>'
        f'<span class="visually-hidden">{esc(switch["hidden"])}</span>')
    add("        </a>")
    add('        <button class="theme-toggle" type="button" hidden>')
    add('          <span class="when-light">')
    add('            <svg class="icon" aria-hidden="true"><use href="#i-moon"/></svg>')
    add(f'            <span class="visually-hidden">{esc(ui["to_dark"])}</span>')
    add("          </span>")
    add('          <span class="when-dark">')
    add('            <svg class="icon" aria-hidden="true"><use href="#i-sun"/></svg>')
    add(f'            <span class="visually-hidden">{esc(ui["to_light"])}</span>')
    add("          </span>")
    add("        </button>")
    add('        <button class="menu-button" type="button" popovertarget="site-menu" aria-controls="site-menu">')
    add('          <svg class="icon icon-open" aria-hidden="true"><use href="#i-menu"/></svg>')
    add('          <svg class="icon icon-close" aria-hidden="true"><use href="#i-close"/></svg>')
    add(f'          <span class="visually-hidden">{esc(ui["menu"])}</span>')
    add("        </button>")
    add("      </div>")
    add("    </div>")
    add("  </header>")
    add("")
    add('  <main id="main" class="container">')

    # ---- hero ----
    add("    <!-- ============ Hero ============ -->")
    add('    <section class="hero" aria-labelledby="name">')
    add('      <div class="hero-top">')
    if person.get("photo"):
        alt = ui["portrait"].format(name=name)
        add(f'        <img class="avatar" src="{attr(local(person["photo"], prefix))}" width="88" height="88" '
            f'alt="{attr(alt)}">')
    if person.get("open_to_work", False):
        add(f'        <p class="status">{esc(ui["status"])}</p>')
    add("      </div>")
    add("")
    add(f'      <h1 id="name">{esc(name)}</h1>')
    add(f'      <p class="hero-role">{esc(role)}</p>')
    if person.get("location"):
        add('      <p class="hero-location">')
        add('        <svg class="icon" aria-hidden="true"><use href="#i-pin"/></svg>')
        add(f'        {esc(text(person["location"], lang, "[person] location"))}')
        add("      </p>")
    if person.get("pitch"):
        add('      <p class="hero-pitch">')
        add(f'        {esc(text(person["pitch"], lang, "[person] pitch").strip())}')
        add("      </p>")
    add("")
    add('      <div class="actions">')
    add(f'        <a class="btn btn-primary" href="mailto:{attr(email)}">')
    add('          <svg class="icon" aria-hidden="true"><use href="#i-mail"/></svg>')
    add(f"          {esc(ui['get_in_touch'])}")
    add("        </a>")
    if github:
        add("        " + anchor(github, "GitHub", lang, ' class="btn" rel="me"'))
    if linkedin:
        add("        " + anchor(linkedin, "LinkedIn", lang, ' class="btn" rel="me"'))
    cv_pdf = text(person["cv_pdf"], lang, "[person] cv_pdf") if person.get("cv_pdf") else ""
    if cv_pdf and ("://" in cv_pdf or (ROOT / cv_pdf).is_file()):  # no button for a missing PDF
        # Saved as "CV <full name>.pdf", whatever the file is called in assets/cv/.
        add(f'        <a class="btn" href="{attr(local(cv_pdf, prefix))}" download="{attr("CV " + person["name"] + ".pdf")}">')
        add('          <svg class="icon" aria-hidden="true"><use href="#i-download"/></svg>')
        add(f"          {esc(ui['cv'])}")
        add("        </a>")
    add("      </div>")
    add("    </section>")

    def section_open(key: str, extra_class: str = "") -> None:
        cls = f' class="{extra_class}"' if extra_class else ""
        add("")
        add(f"    <!-- ============ {key.capitalize()} ============ -->")
        add(f'    <section id="{key}"{cls} aria-labelledby="{key}-title">')
        add(f'      <h2 class="section-title" id="{key}-title">{esc(ui["titles"][key])}</h2>')

    # ---- about ----
    about = cv.get("about")
    if about:
        section_open("about")
        add('      <div class="prose">')
        for paragraph in text_list(about, lang, "[about]"):
            add(f"        <p>{esc(paragraph.strip())}</p>")
        add("      </div>")
        add("    </section>")

    # ---- experience ----
    jobs = cv.get("experience", [])
    if jobs:
        section_open("experience")
        add('      <ol class="timeline">')
        for i, job in enumerate(jobs, 1):
            where = f"[[experience]] #{i} ({job.get('title', '?')})"
            title = text(need(job, "title", where), lang, f"{where} title")
            company = text(need(job, "company", where), lang, f"{where} company")
            start = parse_date(need(job, "start", where), f"{where} start", allow_present=False)
            end = parse_date(need(job, "end", where), f"{where} end", allow_present=True)
            current = " is-current" if end is None else ""
            company_html = esc(company)
            if job.get("company_url"):
                company_html = anchor(job["company_url"], company_html, lang)
            meta = company_html + (f" · {esc(text(job['city'], lang, where))}" if job.get("city") else "")
            add(f'        <li class="entry{current}">')
            add('          <div class="entry-head">')
            if job.get("logo"):
                # Decorative: the company name is right next to it.
                add(f'            <span class="entry-logo"><img src="{attr(local(job["logo"], prefix))}" '
                    f'alt="" loading="lazy"></span>')
            add(f'            <h3 class="entry-title">{esc(title)}</h3>')
            add(f'            <p class="entry-meta">{meta}</p>')
            add(f'            <p class="entry-dates">{date_range(start, end, lang)}</p>')
            add("          </div>")
            if job.get("highlights"):
                add('          <ul class="entry-body">')
                for point in text_list(job["highlights"], lang, f"{where} highlights"):
                    add(f"            <li>{esc(point)}</li>")
                add("          </ul>")
            if job.get("tags"):
                tags = text_list(job["tags"], lang, f"{where} tags")
                add(f'          <ul class="tags" aria-label="{attr(ui["technologies"])}">')
                add(f"            {tag_items(tags)}")
                add("          </ul>")
            add("        </li>")
        add("      </ol>")
        add("    </section>")

    # ---- projects ----
    projects = cv.get("projects", [])
    if projects:
        section_open("projects")
        add('      <div class="project-grid">')
        for i, project in enumerate(projects, 1):
            where = f"[[projects]] #{i} ({project.get('name', '?')})"
            pname = text(need(project, "name", where), lang, f"{where} name")
            add('        <article class="card">')
            add('          <div class="card-head">')
            if project.get("icon"):
                add(f'            <img class="card-icon" src="{attr(local(project["icon"], prefix))}" '
                    f'width="48" height="48" alt="" loading="lazy">')
            add("            <div>")
            add(f'              <h3 class="card-title">{esc(pname)}</h3>')
            if project.get("platforms"):
                add(f'              <p class="card-kicker">{esc(text(project["platforms"], lang, where))}</p>')
            add("            </div>")
            add("          </div>")
            if project.get("description"):
                desc = text(project["description"], lang, f"{where} description")
                add(f'          <p class="card-desc">{esc(desc)}</p>')
            if project.get("tags"):
                tags = text_list(project["tags"], lang, f"{where} tags")
                add(f'          <ul class="tags" aria-label="{attr(ui["technologies"])}">')
                add(f"            {tag_items(tags)}")
                add("          </ul>")
            links = project.get("links", [])
            if links:
                add('          <ul class="card-links">')
                for j, link in enumerate(links, 1):
                    lwhere = f"{where} link #{j}"
                    url = need(link, "url", lwhere)
                    badge = STORE_BADGES.get(urlsplit(url).hostname or "")
                    if badge:
                        add(f'            <li>{store_badge(url, badge, lang, prefix)}</li>')
                        continue
                    label = text(need(link, "label", lwhere), lang, f"{lwhere} label")
                    add(f'            <li>{anchor(url, f"{esc(label)} {ARROW}", lang)}</li>')
                add("          </ul>")
            add("        </article>")
        add("      </div>")
        add("    </section>")

    # ---- skills ----
    skills = cv.get("skills", [])
    if skills:
        section_open("skills")
        add('      <div class="skill-groups">')
        for i, group in enumerate(skills, 1):
            where = f"[[skills]] #{i}"
            label = text(need(group, "group", where), lang, f"{where} group")
            items = text_list(need(group, "items", where), lang, f"{where} items")
            add('        <div class="skill-group">')
            add(f"          <h3>{esc(label)}</h3>")
            add(f'          <ul class="tags">{tag_items(items)}</ul>')
            add("        </div>")
        add("      </div>")
        add("    </section>")

    # ---- education ----
    education = cv.get("education", [])
    if education:
        section_open("education")
        add('      <ul class="entry-list">')
        for i, item in enumerate(education, 1):
            where = f"[[education]] #{i}"
            title = text(need(item, "title", where), lang, f"{where} title")
            start = parse_date(need(item, "start", where), f"{where} start", allow_present=False)
            end = item.get("end")
            if end is not None:
                end = parse_date(end, f"{where} end", allow_present=True)
            add('        <li class="entry">')
            add('          <div class="entry-head">')
            add(f'            <h3 class="entry-title">{esc(title)}</h3>')
            if item.get("school"):
                add(f'            <p class="entry-meta">{esc(text(item["school"], lang, where))}</p>')
            dates = date_range(start, end, lang, single="end" not in item)
            add(f'            <p class="entry-dates">{dates}</p>')
            add("          </div>")
            add("        </li>")
        add("      </ul>")
        add("    </section>")

    # ---- contact ----
    contact = cv.get("contact", {})
    section_open("contact", "contact")
    if contact.get("lead"):
        add(f'      <p class="contact-lead">{esc(text(contact["lead"], lang, "[contact] lead"))}</p>')
    add(f'      <a class="contact-email" href="mailto:{attr(email)}">{esc(email)}</a>')
    if github or linkedin:
        add('      <div class="actions">')
        if github:
            add("        " + anchor(github, "GitHub", lang, ' class="btn" rel="me"'))
        if linkedin:
            add("        " + anchor(linkedin, "LinkedIn", lang, ' class="btn" rel="me"'))
        add("      </div>")
    add("    </section>")
    add("  </main>")

    # ---- footer ----
    add("")
    add('  <footer class="site-footer">')
    add('    <div class="container">')
    add(f'      <p>© <span data-year>{dt.date.today().year}</span> {esc(name)}</p>')
    add(f'      <p>{esc(ui["built_with"])} · <a href="#top">{esc(ui["back_to_top"])}</a></p>')
    add("    </div>")
    add("  </footer>")
    add("</body>")
    add("</html>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
#  Other generated files
# ---------------------------------------------------------------------------
def render_favicon(initials: str) -> str:
    size = 26 if len(initials) <= 2 else 20
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#2f5bd3"/>
  <text x="32" y="32" dy=".35em" text-anchor="middle" fill="#fff"
        font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif"
        font-size="{size}" font-weight="700">{esc(initials)}</text>
</svg>
"""


def render_sitemap(site: str) -> str:
    en, es = attr(site), attr(site + "es/")
    alternates = (f'    <xhtml:link rel="alternate" hreflang="en" href="{en}"/>\n'
                  f'    <xhtml:link rel="alternate" hreflang="es" href="{es}"/>\n'
                  f'    <xhtml:link rel="alternate" hreflang="x-default" href="{en}"/>\n')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!-- Generated by tools/build.py from cv.toml. -->\n"
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            f"  <url>\n    <loc>{en}</loc>\n{alternates}  </url>\n"
            f"  <url>\n    <loc>{es}</loc>\n{alternates}  </url>\n"
            "</urlset>\n")


def render_robots(site: str) -> str:
    return ("# Generated by tools/build.py from cv.toml.\n"
            "User-agent: *\nAllow: /\n\n"
            f"Sitemap: {site}sitemap.xml\n")


def check_files(cv: dict) -> None:
    """Warn (don't fail) about files that cv.toml points to but don't exist yet."""
    cv_pdf = cv["person"].get("cv_pdf") or {}
    paths = [("[person] photo", cv["person"].get("photo"))]
    paths += [(f"[person] cv_pdf ({lang})", path) for lang, path in
              (cv_pdf.items() if isinstance(cv_pdf, dict) else [("en, es", cv_pdf)])]
    paths += [(f"[[experience]] {j.get('company', '?')} logo", j.get("logo")) for j in cv.get("experience", [])]
    paths += [(f"[[projects]] {p.get('name', '?')} icon", p.get("icon")) for p in cv.get("projects", [])]
    for where, path in paths:
        if path and "://" not in path and not (ROOT / path).is_file():
            warn(f"{where}: {path} doesn't exist yet")


# ---------------------------------------------------------------------------
#  Build
# ---------------------------------------------------------------------------
def build(out: Path, *, check: bool = True) -> list[Path]:
    try:
        cv = tomllib.loads(SOURCE.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise CVError(f"cv.toml is not valid TOML: {error}") from None

    site = need(cv, "site_url", "cv.toml")
    if not site.endswith("/"):
        site += "/"
    files = {
        out / "index.html": render_page(cv, "en"),
        out / "es" / "index.html": render_page(cv, "es"),
        out / "favicon.svg": render_favicon(cv["person"].get("initials", "")),
        out / "sitemap.xml": render_sitemap(site),
        out / "robots.txt": render_robots(site),
    }
    if check:
        check_files(cv)
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return list(files)


def assemble_site(out: Path) -> None:
    """A clean, deployable copy: static files plus freshly generated ones."""
    if out.resolve() == ROOT:
        raise CVError("--site must be a separate folder, like _site")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in STATIC:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, out / name, ignore=shutil.ignore_patterns("README.md", ".DS_Store"))
        elif source.exists():
            shutil.copy2(source, out / name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the CV site from cv.toml.")
    parser.add_argument("--site", type=Path, help="also assemble a deployable copy of the site here")
    args = parser.parse_args()
    try:
        written = build(ROOT)
        if args.site:
            assemble_site(args.site)
            build(args.site, check=False)
    except CVError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for path in written:
        print(f"wrote {path.relative_to(ROOT)}")
    if args.site:
        print(f"assembled the site in {args.site}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
