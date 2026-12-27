// Maakt een eigen foto klaar voor de blog: rechtop, maximaal 1600 px breed, WebP.
// Gegevens in de foto, zoals de GPS-locatie, gaan er daarbij uit.
//
// Usage: node scripts/blog-foto.mjs <foto.jpg> <naam>   ->  images/blog/<naam>.webp

import path from 'node:path';
import sharp from 'sharp';
import { fileURLToPath } from 'node:url';

const [src, name] = process.argv.slice(2);
if (!src || !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name ?? '')) {
  console.error('Usage: node scripts/blog-foto.mjs <foto.jpg> <naam-met-streepjes>');
  process.exit(1);
}
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const dst = path.join(root, 'images', 'blog', `${name}.webp`);
const { width, height, size } = await sharp(src)
  .rotate()
  .resize({ width: 1600, withoutEnlargement: true })
  .webp({ quality: 78, effort: 6 })
  .toFile(dst);
console.log(`images/blog/${name}.webp  ${width}x${height}  ${Math.round(size / 1024)} KB`);
