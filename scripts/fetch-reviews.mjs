// Fetch the 6 newest Natuurhuisje reviews and write reviews.json.
// Usage: node scripts/fetch-reviews.mjs

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HOUSE_ID = '24590';
// limit=9999 returns every review in one call — needed for an accurate aggregate score.
const API_URL = `https://www.natuurhuisje.nl/api/houses/${HOUSE_ID}/reviews?skip=0&limit=9999`;
const MAX_REVIEWS = 6;
// Reviews with a houseRating below this are omitted from BOTH the displayed
// gallery AND the aggregate score/count.
const MIN_DISPLAY_RATING = 7;
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT_FILE = path.join(ROOT, 'reviews.json');
const INDEX_FILE = path.join(ROOT, 'index.html');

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

  // API returns newest-first. Skip reviews below MIN_DISPLAY_RATING, then take the newest 6.
  // houseComment is meant as a short headline, natureComment as the body — but
  // guests often only fill one of them. Use whichever is shorter as the title
  // (if plausibly a headline), and the other as the body.
  const displayable = all.filter(r => Number(r.houseRating) >= MIN_DISPLAY_RATING);
  const reviews = displayable.slice(0, MAX_REVIEWS).map(r => {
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

  // Aggregate score: average of houseRating across displayable reviews only
  // (rating >= MIN_DISPLAY_RATING), rounded to one decimal.
  const ratings = displayable.map(r => Number(r.houseRating)).filter(Number.isFinite);
  const avg = ratings.reduce((a, b) => a + b, 0) / Math.max(1, ratings.length);
  const avgRounded = Math.round(avg * 10) / 10;
  const aggregate = {
    score: avgRounded.toFixed(1),      // "8.5"
    count: ratings.length,
    stars: to5Stars(avgRounded),
  };

  const out = { aggregate, reviews };
  await fs.writeFile(OUT_FILE, JSON.stringify(out, null, 2) + '\n', 'utf8');
  console.log(`Wrote aggregate ${aggregate.score}/10 (${aggregate.count}) + ${reviews.length} reviews to ${OUT_FILE}`);

  await syncIndexAggregate(aggregate);
}

// Keep the hardcoded AggregateRating in index.html's VacationRental JSON-LD
// in sync with reviews.json so Google sees the same numbers visitors see.
async function syncIndexAggregate(aggregate) {
  const html = await fs.readFile(INDEX_FILE, 'utf8');
  const re = /("aggregateRating"\s*:\s*\{\s*"@type"\s*:\s*"AggregateRating",)([\s\S]*?)(\})/;
  const match = html.match(re);
  if (!match) {
    console.warn('AggregateRating block not found in index.html — skipping HTML sync.');
    return;
  }
  const replacement =
    `${match[1]}\n` +
    `      "ratingValue": "${aggregate.score}",\n` +
    `      "bestRating": "10",\n` +
    `      "worstRating": "1",\n` +
    `      "ratingCount": "${aggregate.count}"\n` +
    `    ${match[3]}`;
  const updated = html.replace(re, replacement);
  if (updated === html) {
    console.log('index.html AggregateRating already up to date.');
    return;
  }
  await fs.writeFile(INDEX_FILE, updated, 'utf8');
  console.log(`Updated index.html AggregateRating to ${aggregate.score}/10 (${aggregate.count}).`);
}

main().catch(err => {
  console.error('fetch-reviews failed:', err);
  process.exit(1);
});
