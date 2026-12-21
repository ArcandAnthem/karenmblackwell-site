# karenmblackwell.com — instructions for Claude

This repo is Karen M. Blackwell's personal research and teaching website. Read this file before
changing anything. It replaces the ad-hoc process previously run in ChatGPT.

## How the site is built and hosted

- Plain static HTML/CSS/JS. No build step, no framework.
- Hosted on **GitHub Pages** from the `main` branch. The domain is registered at **GoDaddy**
  (DNS points to GitHub Pages; `CNAME` holds `karenmblackwell.com`). It is **not** on Cloudflare.
- Merging to `main` publishes the site within a few minutes.
- `_redirects` is a Netlify/Cloudflare file and has **no effect** on GitHub Pages. The
  `/index.html` → `/` cleanup is done client-side in `assets/js/main.js`.
- Contact form posts to Formspree (`collaborate.html`).
- Google Search Console: Domain property `karenmblackwell.com`, owned by the Google account
  **karen@arcandanthem.com** (in Karen's Chrome the karenmblackwell@gmail.com account shows it as
  "Not verified" — don't re-verify there). Sitemap `https://karenmblackwell.com/sitemap.xml`
  submitted; do not resubmit it repeatedly. After content changes, request indexing per page via
  the URL Inspection bar (daily quota applies). As of 2026-12-20 all six pages are indexed.
- LinkedIn link preview: refresh with https://www.linkedin.com/post-inspector/ after changing the
  social card or page titles.

### Files

| Path | Purpose |
|---|---|
| `*.html` | The six public pages + `404.html` (noindex) |
| `assets/css/styles.css` | Main stylesheet (design tokens at the top) |
| `assets/css/brand.css` | Header logo, footer identity, social icons, small fixes |
| `assets/js/main.js` | Behavior only: nav toggle, contact-form submit, footer year, `/index.html` → `/` |
| `sitemap.xml`, `robots.txt` | Search engine files |
| `scripts/` | Checks and helpers (see below) |
| `CHANGELOG.md` | Human-readable record of every change |

### No content injection

All visible content — header logo, Q&A ("AEO") sections, footer, icons — is static HTML.
`main.js` handles behavior only. `check_site.py` fails if `main.js` injects HTML. This matters:
search engines and AI answer engines that don't run JavaScript must see every word.

### Images

`responsive_check.py` fully decodes every image in `assets/images/`. In August 2026 several files
were committed truncated (social cards, iPhone icon, footer logo) and looked fine in git. If you add
or replace an image, run the check. Social preview: `karen-blackwell-social-card.jpg` (1200×630);
regenerate it if her title or positioning changes.

## Workflow (every change)

1. Branch from `main`: `claude/<short-description>`.
2. Make the change in the HTML/CSS directly.
3. If any page's **content** changed, run `python3 scripts/update_sitemap.py` (or pass page names).
4. If `styles.css`, `brand.css`, or `main.js` changed, bump the `?v=YYYYMMDD` on **all** pages and
   `BRAND_VERSION` in `main.js` together, so phones don't show a stale cached file.
5. Run both checks locally; both must pass:
   - `python3 scripts/check_site.py`
   - `python3 scripts/responsive_check.py` (phone 390px, tablet 820px, desktop 1440px)
6. Look at the screenshots in `screenshots/` (git-ignored) for the pages you touched.
7. Add a line to `CHANGELOG.md`.
8. Open a pull request. GitHub Actions re-runs the checks and attaches screenshots.

### Approval rules (set by Karen, December 2026)

- **Small fixes — merge without asking** once checks pass: typos, broken links, dates, sitemap
  dates, accessibility fixes, layout/overflow bugs, cache-version bumps, check/script upkeep.
  Tell Karen afterward what changed.
- **Ask first** (leave the PR open and summarize it for her): any new or reworded claim about
  Karen (titles, roles, awards, numbers, research descriptions), new pages or sections, design
  changes she would notice, anything about the medical-dismissal research, anything that removes
  content.

## Content rules

### Identity
- Name: **Karen M. Blackwell** (never "Karen Blackwell" alone in headings or metadata).
- Positioning: marketing researcher, educator, and former healthcare executive studying consumer
  behavior across healthcare experiences, systems, information, and technologies.
- Doctoral status: **"doctoral researcher in marketing"** at Virginia Tech's Pamplin College of
  Business, or "Ph.D. in Business (Marketing), in progress." Do not use "student" as her lead
  identity. Do not use "Dr." or "Ph.D. candidate" unless Karen confirms her status has changed.
- No promotional self-labels ("rising star," "leading expert," "groundbreaking," "first-ever").
  Let specifics carry credibility.

### Research disclosure boundary
The site may name the phenomenon (medical dismissal), why it matters, and the research domain.
It must **not** publish unpublished mechanisms, hypotheses, the measurement instrument or its
items/dimensions, scoring approach, sample sizes, or future-study plans. Describe the measure as
"developing," never "validated." Don't present acknowledged scholars as collaborators or endorsers.

### Verified facts (keep consistent everywhere)
- Teaching campuses: **Cal State LA, CSUN, Cal State Long Beach, San Diego State.**
  CSULB courses: MKTG 340 Introduction to Professional Selling (Fall 2026); MKTG 494 Marketing
  Management (Spring 2027).
- 2026 AMA Foundation Valuing Diversity PhD Scholarship.
- 2026–27 CSU Chancellor's Doctoral Incentive Program (CDIP) Fellow.
- MKT 3210 Personal Selling (Cal State LA) met Quality Matters expectations; ACUE certificate.

### Not public yet — do not publish until Karen says it's announced
- CSUN AI Faculty Fellow (2027, CSUN Office of Faculty Development). Ready to add to the teaching
  page as a "Faculty leadership" callout once announced.

### Known conflicts — don't publish until Karen resolves
- CSUN "Most Valuable Professor" recognition: CV says 2025, site says 2026.
- Medtronic portfolio size ("$1.3B P&L" vs. "~$1.3B portfolio"): omit financial figures.
- Research funding: a SurveyCTO grant was applied for, not awarded. Don't list it as funding.

## Design rules
- Colors come from the CSS variables in `styles.css` (burgundy `#7b0f3d`, teal `#17353c`, blush,
  peach). Don't introduce new colors.
- Social links: monochrome inline SVG icon **plus** a text label, inside the footer "Connect"
  column; LinkedIn before Instagram. Never icon-only.
- Footer name is plain text, never an image (an image here previously broke on iPhone).
- Every change must look right at phone, tablet, and desktop widths.

## Related repos (same owner)
- `ArcandAnthem/arcandanthem-site` — Arc & Anthem agency site, hosted on **Cloudflare**.
- `ArcandAnthem/arc-anthem-content-ops` — agency content operations.
Each has (or will have) its own `CLAUDE.md`; don't apply this file's content rules to them.
