// Re-encode the hero image at tighter WebP compression and add a 400w variant
// for small phones. Reads from images/web_front_image.webp (1400w master) and
// writes images/web_front_image_{400,600,1000,1400}.webp in place.
//
// Usage: node scripts/optimize-hero.mjs

import fs from 'node:fs/promises';
import path from 'node:path';
import sharp from 'sharp';
import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
// Prefer a .bak master if present (avoids Windows file-lock on self-overwrite).
const SRC_BAK = path.join(ROOT, 'images', 'web_front_image.webp.bak');
const SRC_MAIN = path.join(ROOT, 'images', 'web_front_image.webp');
const SRC = await fs.stat(SRC_BAK).then(() => SRC_BAK).catch(() => SRC_MAIN);

const VARIANTS = [
  { width: 400,  out: 'web_front_image_400.webp',  quality: 70 },
  { width: 600,  out: 'web_front_image_600.webp',  quality: 72 },
  { width: 1000, out: 'web_front_image_1000.webp', quality: 74 },
  { width: 1400, out: 'web_front_image.webp',      quality: 76 },
];

async function main() {
  for (const v of VARIANTS) {
    const dst = path.join(ROOT, 'images', v.out);
    const buf = await sharp(SRC)
      .resize({ width: v.width })
      .webp({ quality: v.quality, effort: 6 })
      .toBuffer();
    await fs.writeFile(dst, buf);
    const { size } = await fs.stat(dst);
    console.log(`${v.out.padEnd(32)} ${v.width}w  q${v.quality}  ${Math.round(size / 1024)} KB`);
  }
}

main().catch(err => {
  console.error('optimize failed:', err);
  process.exit(1);
});
