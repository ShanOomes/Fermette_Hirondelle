// Haal de komende brocantes rond het huis op bij Brocabrac (met hun toestemming)
// en schrijf ze naar data/brocantes.json. js/brocantes.js toont de eerstvolgende.
// Gebruik: node scripts/fetch-brocantes.mjs

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = 'https://brocabrac.fr';
const DEPARTMENTS = ['80', '76', '62']; // Somme, Seine-Maritime, Pas-de-Calais
const HOUSE = { lat: 50.086, lon: 1.715 }; // Bouillancourt (Moyenneville)
const MAX_KM = 50;             // hemelsbreed
const MAX_PAGES = 30;          // per departement, als noodrem
const PAUSE_MS = 1500;         // rustig aan met hun server
const CATEGORIES = new Set(['vide-grenier', 'brocante', 'foire à tout', 'marché aux puces']);
const OUT_FILE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data', 'brocantes.json');

const sleep = ms => new Promise(r => setTimeout(r, ms));
const ENTITIES = { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', nbsp: ' ' };
const decode = s => s
  .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(Number(d)))
  .replace(/&([a-z]+);/gi, (m, n) => ENTITIES[n] ?? m);
const clean = s => decode(String(s ?? '')).replace(/\s+/g, ' ').trim();

function distanceKm(lat, lon) {
  const rad = Math.PI / 180;
  const h = Math.sin((lat - HOUSE.lat) * rad / 2) ** 2
    + Math.cos(lat * rad) * Math.cos(HOUSE.lat * rad) * Math.sin((lon - HOUSE.lon) * rad / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
}

async function getPage(url) {
  const res = await fetch(url, { headers: { 'User-Agent': 'vakantiehuishirondelle.nl brocante-agenda' } });
  if (!res.ok) throw new Error(`${url} gaf HTTP ${res.status}`);
  return res.text();
}

// Elke brocante staat als schema.org-Event (JSON-LD) in de pagina, gevolgd door de categorie.
export function parsePage(html) {
  const events = [];
  for (const chunk of html.split(/data-event-id="/).slice(1)) {
    const ld = chunk.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/);
    if (!ld) continue;
    let e;
    try { e = JSON.parse(ld[1]); } catch { continue; }
    if (e['@type'] !== 'Event') continue;
    const cat = chunk.match(/<span class="cat">([\s\S]*?)<\/span>/);
    const size = chunk.match(/<span class="dots" title="([^"]*)"/);
    events.push({ e, category: clean(cat?.[1]), size: clean(size?.[1]) });
  }
  const next = html.match(/<link rel="next" href="([^"]+)"/);
  return { events, next: next ? new URL(decode(next[1]), SITE).href : null };
}

export function toRow({ e, category, size }) {
  if (!CATEGORIES.has(category.toLowerCase())) return null;
  if (/Cancelled|Postponed/.test(e.eventStatus ?? '')) return null;
  const { latitude, longitude } = e.location?.geo ?? {};
  if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) return null;
  const km = distanceKm(latitude, longitude);
  if (km > MAX_KM) return null;
  if (!/^\d{4}-\d{2}-\d{2}/.test(e.startDate ?? '') || !String(e.url).startsWith(SITE + '/')) return null;

  // Titels bij Brocabrac staan in kleine letters: "brocante courir à abbeville".
  const plaats = clean(e.location.address?.addressLocality);
  const naam = clean(e.name).replaceAll(plaats.toLowerCase(), plaats);

  const row = {
    datum: e.startDate.slice(0, 10),
    plaats,
    naam,
    soort: category,
    km: Math.round(km),
    url: e.url,
  };
  const hhmm = s => s?.match(/T(\d{2}):(\d{2})/)?.slice(1).join(':').replace(/^0/, '');
  const from = hhmm(e.startDate), to = hhmm(e.endDate);
  if (from && to && from !== to && from !== '0:00') row.tijd = `${from}–${to}`;
  const kramen = size
    .replace(/^Moins de (\d+)$/i, 'minder dan $1')
    .replace(/^De (\d+) à (\d+)$/i, '$1–$2')
    .replace(/^Plus de (\d+)$/i, 'meer dan $1');
  if (/\d/.test(kramen)) row.kramen = kramen;
  return row;
}

async function main() {
  const rows = new Map();
  const seen = {};
  for (const dep of DEPARTMENTS) {
    let url = `${SITE}/${dep}/`;
    for (let i = 0; url && i < MAX_PAGES; i++) {
      const { events, next } = parsePage(await getPage(url));
      for (const ev of events) {
        seen[ev.category] = (seen[ev.category] ?? 0) + 1;
        const row = toRow(ev);
        if (row) rows.set(`${row.datum} ${row.url}`, row);
      }
      if (i === 0 && !events.length) throw new Error(`Geen brocantes gevonden op ${url}; is de pagina veranderd?`);
      url = next;
      await sleep(PAUSE_MS);
    }
  }
  if (!rows.size) throw new Error('Geen brocantes in de buurt gevonden; data/brocantes.json blijft zoals hij is.');

  const brocantes = [...rows.values()].sort((a, b) => a.datum.localeCompare(b.datum) || a.km - b.km);
  const out = { gecontroleerd: new Date().toISOString().slice(0, 10), bron: `${SITE}/`, brocantes };
  await fs.writeFile(OUT_FILE, JSON.stringify(out, null, 1) + '\n', 'utf8');
  console.log('Categorieën gezien:', JSON.stringify(seen));
  console.log(`${brocantes.length} brocantes binnen ${MAX_KM} km, t/m ${brocantes.at(-1).datum}.`);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main().catch(err => { console.error('fetch-brocantes mislukt:', err.message); process.exit(1); });
}
