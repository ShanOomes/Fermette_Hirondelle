# Repo policy — Fermette Hirondelle

## Deploy flow

GitHub Pages serves this site from the **`live`** branch (not `main`).
After every content or code change, publish by:

1. Commit changes on `main`.
2. Push `main` to origin.
3. Fast-forward `live` to `main` and push `live`.

```powershell
git add <files>
git commit -m "<message>"
git push origin main
git checkout live
git merge --ff-only main
git push origin live
git checkout main
```

The site is live within ~1–2 minutes at https://vakantiehuishirondelle.nl/.

Never push directly to `live` with changes that are not on `main` — the
monthly Natuurhuisje review sync (`.github/workflows/sync-reviews.yml`)
commits `reviews.json` straight to `live`, so always fetch and
fast-forward before deploying, and expect `live` to occasionally be one
commit ahead of `main` on `reviews.json`.

## Branches

- `main` — working branch, all edits land here first.
- `live` — deployed branch. GitHub Pages builds from this.
- `backup_original` / `backup-original` — archived pre-redesign state. Do not modify.

## Build

- Tailwind is precompiled: `npm run build:css` writes to `css/tailwind.css`.
- There is no bundler or framework — plain HTML + Tailwind + a little vanilla JS.
- `sitemap.xml` is hand-edited. Bump `<lastmod>` when content changes.
- Cache-busting: `css/tailwind.css` and `js/getij.js` are linked with `?v=YYYYMMDD`. After changing either, bump the version in `index.html`, `404.html` and `ASSET_VERSION` in `scripts/build-regio.py` (then rerun it), otherwise browsers keep the old file.
- Blog (`blog/**`) is generated from `content/blog/*.md` (how to write one: `content/blog/LEESMIJ.txt`). Never edit `blog/**` or the `<!-- blog:... -->` parts of `index.html` and `sitemap.xml` by hand.
  - Preview with drafts: `python3 scripts/build-blog.py --preview DIR` (needs `pip install markdown`), then build the CSS in DIR.
  - Publish: remove `concept: ja`, run `python3 scripts/build-blog.py` and `npm run build:css`, bump `ASSET_VERSION`, run the script again, then follow the deploy flow. This also rebuilds `regio/**`.
  - Without published posts there is no `/blog/`, no menu item and no sitemap entry. `content/blog/voorbeeldbericht.md` is an example and stays a draft.
  - Own photos: `node scripts/blog-foto.mjs <photo.jpg> <name>` resizes and strips GPS data. Never commit the originals.
- Region pages (`regio/**`) are generated: edit `scripts/build-regio.py`, then run `python3 scripts/build-regio.py` and `npm run build:css`.

## Content sources of truth

- Visitor-facing prices live in the "Prijzen & Beschikbaarheid" section of `index.html`.
- The same prices are mirrored in the `VacationRental` JSON-LD `offers` block at the top of `index.html`. Keep both in sync.
- Check-in / check-out times live in three places and must match: visible FAQ, FAQ JSON-LD, and VacationRental JSON-LD (`checkinTime` / `checkoutTime`).
- Reviews auto-sync monthly from Natuurhuisje into `reviews.json` on the `live` branch.
- Brocante agenda (`regio/eten-en-praktisch`): `data/brocantes.json` is filled from Brocabrac by `scripts/fetch-brocantes.mjs`. `.github/workflows/sync-brocantes.yml` refreshes it monthly, straight on `live`, like the reviews. Past dates are hidden by `js/brocantes.js`.
- Kalender (`regio/kalender`): `js/kalender.js` calculates the French public holidays itself. School holidays and yearly events are hand-kept in `data/kalender.json`: check them once or twice a year. Brocantes and tides come from `data/brocantes.json` and `data/getij-*.json`.
- Weersinvloed op het getij (`regio/eb-en-vloed`): `scripts/fetch-opzet.py` reads Météo-France's storm surge, wind and air pressure forecast. `.github/workflows/sync-opzet.yml` runs it four times a day and force-pushes one file to the separate branch `data-getij`; `js/getij-nu.js` (tide page) and `js/kalender.js` read it from there. `js/getij.js` calculates the tide state and hands it to `js/getij-nu.js`, which has its own `?v=` in `scripts/build-regio.py`. Do not merge that branch. Without a forecast under 30 hours old the page just shows the calculated tide.
