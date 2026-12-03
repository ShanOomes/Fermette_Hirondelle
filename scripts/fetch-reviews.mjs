// Fetch the 6 newest Natuurhuisje reviews and write reviews.json.
// Usage: node scripts/fetch-reviews.mjs

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HOUSE_ID = '24590';
const API_URL = `https://www.natuurhuisje.nl/api/houses/${HOUSE_ID}/reviews?skip=0&limit=20`;
const MAX_REVIEWS = 6;
const OUT_FILE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'reviews.json');

const MONTHS_NL = [
  'januari', 'februari', 'maart', 'april', 'mei', 'juni',
  'juli', 'augustus', 'september', 'oktober', 'november', 'december',
];

function formatPeriodNL(arrival, departure) {
  // "2026-07-18" + "2026-07-25" -> "18 – 25 juli 2026"
  // Different months/years fall back to the long form.
  if (!arrival) return '';
  const a = new Date(arrival + 'T00:00:00Z');
  const d = departure ? new Date(departure + 'T00:00:00Z') : null;
  const fmt = (x) => `${x.getUTCDate()} ${MONTHS_NL[x.getUTCMonth()]} ${x.getUTCFullYear()}`;
  if (!d) return fmt(a);
  if (a.getUTCFullYear() === d.getUTCFullYear() && a.getUTCMonth() === d.getUTCMonth()) {
    return `${a.getUTCDate()} – ${d.getUTCDate()} ${MONTHS_NL[a.getUTCMonth()]} ${a.getUTCFullYear()}`;
  }
  if (a.getUTCFullYear() === d.getUTCFullYear()) {
    return `${a.getUTCDate()} ${MONTHS_NL[a.getUTCMonth()]} – ${d.getUTCDate()} ${MONTHS_NL[d.getUTCMonth()]} ${a.getUTCFullYear()}`;
  }
  return `${fmt(a)} – ${fmt(d)}`;
}

function to5Stars(overall10) {
  const n = Number(overall10);
  if (!Number.isFinite(n)) return 5;
  return Math.max(1, Math.min(5, Math.round(n / 2)));
}

async function main() {
  const res = await fetch(API_URL, {
    headers: {
      'Accept': 'application/json',
      'Accept-Language': 'nl-NL,nl;q=0.9',
      'User-Agent':
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
    },
  });
  if (!res.ok) throw new Error(`API returned HTTP ${res.status}`);

  const body = await res.json();
  const all = body?.data?.reviews;
  if (!Array.isArray(all) || all.length === 0) {
    throw new Error('No reviews in API response — response shape may have changed.');
  }

  // API returns newest-first. Take the 6 newest.
  // houseComment is meant as a short headline, natureComment as the body — but
  // guests often only fill one of them. Use whichever is shorter as the title
  // (if plausibly a headline), and the other as the body.
  const reviews = all.slice(0, MAX_REVIEWS).map(r => {
    const overall = r.houseRating;
    const house = (r.houseComment || '').trim();
    const nature = (r.natureComment || '').replace(/\s+\n/g, '\n').trim();

    let title = house;
    let text = nature;
    if (!text && house) {
      text = house;
      title = '';
    } else if (nature && house && house.length > 120 && house.length > nature.length) {
      // houseComment was used as the full review; swap.
      title = nature.length < 80 ? nature : '';
      text = house;
    }
    if (title.length > 120) title = ''; // too long to be a headline

    return {
      name: r.initials || 'Gast',
      period: formatPeriodNL(r.arrivalDate, r.departureDate),
      stars: to5Stars(overall),
      score: `${overall}/10`,
      title,
      text,
    };
  });

  await fs.writeFile(OUT_FILE, JSON.stringify(reviews, null, 2) + '\n', 'utf8');
  console.log(`Wrote ${reviews.length} of ${body.data.total} reviews to ${OUT_FILE}`);
}

main().catch(err => {
  console.error('fetch-reviews failed:', err);
  process.exit(1);
});
