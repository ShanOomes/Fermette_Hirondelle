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
- Region pages (`regio/**`) are generated: edit `scripts/build-regio.py`, then run `python3 scripts/build-regio.py` and `npm run build:css`.

## Content sources of truth

- Visitor-facing prices live in the "Prijzen & Beschikbaarheid" section of `index.html`.
- The same prices are mirrored in the `VacationRental` JSON-LD `offers` block at the top of `index.html`. Keep both in sync.
- Check-in / check-out times live in three places and must match: visible FAQ, FAQ JSON-LD, and VacationRental JSON-LD (`checkinTime` / `checkoutTime`).
- Reviews auto-sync monthly from Natuurhuisje into `reviews.json` on the `live` branch.
- Brocante agenda (`regio/eten-en-praktisch`): `data/brocantes.json` is filled from Brocabrac by `scripts/fetch-brocantes.mjs`. `.github/workflows/sync-brocantes.yml` refreshes it monthly, straight on `live`, like the reviews. Past dates are hidden by `js/brocantes.js`.
- Kalender (`regio/kalender`): `js/kalender.js` calculates the French public holidays itself. School holidays and yearly events are hand-kept in `data/kalender.json`: check them once or twice a year. Brocantes and tides come from `data/brocantes.json` and `data/getij-*.json`.
- Weersinvloed op het getij (`regio/eb-en-vloed`): `scripts/fetch-opzet.py` reads Météo-France's storm surge, wind and air pressure forecast. `.github/workflows/sync-opzet.yml` runs it four times a day and force-pushes one file to the separate branch `data-getij`; `js/getij-nu.js` (tide page) and `js/kalender.js` read it from there. `js/getij.js` calculates the tide state and hands it to `js/getij-nu.js`, which has its own `?v=` in `scripts/build-regio.py`. Do not merge that branch. Without a forecast under 30 hours old the page just shows the calculated tide.
- Getijdenkaart (`regio/eb-en-vloed`): `js/getij-kaart.js` draws the water over a satellite photo. `images/regio/getijdenkaart-diepte.png` holds, per point, the tide level at which it floods, measured from clear Sentinel-2 passes by `scripts/build-getijdenkaart.py`. The passes used are in `data/getijdenkaart.json`; the caption follows from it. Refreshed once a year in October, because the channels move: the script makes a new map outside the site plus a comparison picture, and it only goes live after the owner's OK. The same yearly check adds missing `data/getij-*.json` years, at least four ahead, with `scripts/build-getij.py`. What each place says per tide is in `PLACES` in the script; the fixed text per place is in `scripts/build-regio.py`. It has its own `?v=` there.
