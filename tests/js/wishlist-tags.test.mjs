// Tests wishlistTagOptions, extracted from static/app.js between sentinels.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert/strict';

const here = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(here, '..', '..', 'static', 'app.js'), 'utf8');

const START = '// ── wishlistTagOptions ──';
const END = '// ── end wishlistTagOptions ──';
const from = src.indexOf(START);
const to = src.indexOf(END);
assert.ok(from !== -1 && to > from, 'wishlistTagOptions sentinel comments not found');

const wishlistTagOptions = new Function(`${src.slice(from, to)}; return wishlistTagOptions;`)();

assert.deepEqual(wishlistTagOptions([
  { name: 'weird little guys' },
  { name: 'Karador, Ghost' },
  { name: 'Lazav' },
  { name: 'LAZAV' },
  { name: 'wishlist', is_wishlist: true },
]), ['karador ghost', 'lazav', 'weird little guys']);
assert.deepEqual(wishlistTagOptions([]), []);

console.log('wishlist-tags: ok');
