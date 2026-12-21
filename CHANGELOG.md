# Changelog

Newest first. One entry per pull request. "Content" entries change what visitors read;
"Maintenance" entries don't.

## 2026-12-20 — Search Console follow-up
**Maintenance**
- Requested re-indexing of all six pages in Search Console (all were already indexed).
- Refreshed LinkedIn's cached link preview; it now shows the new card.
- `CLAUDE.md`: noted which Google account owns the Search Console property.

## 2026-12-21 — Static content and broken-image repair
**Content** (no wording changes; pages look identical)
- Q&A sections on all six pages ("What does Karen M. Blackwell study?", etc.) are now in the HTML
  instead of being added by JavaScript, so search engines and AI answer tools can read them.
- Header logo and name are now in the HTML on every page.

**Repairs**
- Replaced damaged image files: link-preview card (new design from the headshot), iPhone home-screen
  icon, and Android icons. Removed three damaged files no longer used (old PNG card, header-k icon,
  footer script logo — the source of the August broken-image box).
- All pages now share one link-preview image with size and alt text; previously interior pages
  pointed to a damaged PNG.
- Web app manifest now lists PNG icons as well as the SVG.
- 404 page: links work from any URL depth; removed its canonical tag.
- `main.js` reduced to behavior only (from 251 to 77 lines).

**Checks**
- Image files are fully decoded on every run; damaged files fail the build.
- Build fails if `main.js` injects page content or a manifest icon is missing.

## 2026-12-20 — Site operations foundation
**Content**
- Teaching page: added Cal State Long Beach (Introduction to Professional Selling, Marketing
  Management) to Academic Appointments; appointments now show as a 2×2 grid.
- Structured data on all pages now lists Cal State Long Beach as an affiliation.

**Maintenance**
- Footer LinkedIn/Instagram icons are now written into every page instead of being added by
  JavaScript after load (looks the same; no longer depends on the script).
- Footer name is plain text styled in `brand.css`; removed the script that swapped in a logo
  image and the CSS that hid it (the cause of the August iPhone broken-image box).
- `brand.css` is now linked directly in each page (it was only injected by JavaScript).
- All pages load CSS/JS with one cache version (`?v=20261220`); the homepage had an older one.
- Sitemap `lastmod` refreshed to 2026-12-20 for all pages.
- Added `CLAUDE.md`, `CHANGELOG.md`, `scripts/check_site.py`, `scripts/responsive_check.py`,
  `scripts/update_sitemap.py`, and a GitHub Actions workflow that runs the checks on every pull
  request, on every push to `main`, and weekly against live external links.

## 2026-08-03 to 2026-08-04 — Initial build (ChatGPT era)
- Six-page site launched; SEO/AEO foundation, favicons, header monogram, footer fixes.
  See git history for details.
