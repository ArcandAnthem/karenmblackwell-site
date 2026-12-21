# Changelog

Newest first. One entry per pull request. "Content" entries change what visitors read;
"Maintenance" entries don't.

## 2026-12-20 — Site operations foundation
**Content**
- Teaching page: added Cal State Long Beach (Marketing Management) to Academic Appointments;
  appointments now show as a 2×2 grid.
- Teaching page: added "CSUN AI Faculty Fellow, 2026–27" under a new Faculty leadership callout.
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
