// Tests missingCards, extracted from static/app.js between sentinels.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert/strict';

const here = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(here, '..', '..', 'static', 'app.js'), 'utf8');

const START = '// ── missingCards ──';
const END = '// ── end missingCards ──';
const from = src.indexOf(START);
const to = src.indexOf(END);
assert.ok(from !== -1 && to > from, 'missingCards sentinel comments not found');

const missingCards = new Function(`${src.slice(from, to)}; return missingCards;`)();

const cards = [
  { id: 1, name: 'Forest', quantity: 24 },           // partly owned
  { id: 2, name: 'Sol Ring', quantity: 1 },          // owned, all in use
  { id: 3, name: 'Island', quantity: 3 },            // partly tied up
  { id: 4, name: 'Opt', quantity: 1 },               // owned and free
  { id: 5, name: 'Shock', quantity: 2 },             // not owned
  { id: 6, name: 'Maybe', quantity: 1, is_considering: true },
  { id: 7, name: 'Boss', quantity: 1, is_commander: true },
];
const owned = { 1: 8, 2: 1, 3: 4, 4: 2 };
const used = { 2: 3, 3: 2, 4: 1 };
const summary = inUse => missingCards(cards, id => owned[id] || 0, used, inUse)
  .map(c => [c.name, c.quantity]);

assert.deepEqual(summary(false), [['Forest', 16], ['Shock', 2], ['Boss', 1]]);
assert.deepEqual(summary(true),
  [['Forest', 16], ['Sol Ring', 1], ['Island', 1], ['Shock', 2], ['Boss', 1]]);
assert.equal(cards[0].quantity, 24, 'input cards are not mutated');

console.log('missing-cards: ok');
