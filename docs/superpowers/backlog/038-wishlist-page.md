---
id: 038
title: Wishlist page with deck-name tags
priority: medium
status: in-progress
branch: item/38-wishlist-page-with-deck-name-tags
created: 2026-12-24
---

## Problem

The user tracks wanted cards in an ordinary deck named `wishlist`, tagging each
card with the deck it is meant for. It sits among real decks, shows controls
that make no sense for it, and tag names must be typed by hand, so they drift
from deck names (e.g. `weird guys` vs. the deck "weird little guys").

## Approach

Turn that deck into a dedicated **Wishlist** page. Data stays in `decks`,
`deck_cards` and `deck_card_tags`; reuse the deck page's rendering and logic
rather than copying it.

Rejected: a separate wishlist table with a one-off card move (more code to build
and keep in step), and keeping it as a plain deck with only the new tag options
(no dedicated page).

### Identifying the wishlist

- New migration in `main.py` (next schema version): add
  `decks.is_wishlist INTEGER NOT NULL DEFAULT 0`. Flag the deck whose name is
  `wishlist` (case-insensitive; lowest id if several) and set its `built` to 0.
  If there is none, create a deck named `wishlist` with the flag set.
- Code identifies the wishlist by this flag, never by name.
- `GET /api/decks` still returns it, with `is_wishlist`, so the card detail
  modal can offer it. The deck switcher filters it out.
- The API rejects (400) renaming it, deleting it, marking it built, and setting
  a commander or considering flag on its cards.

### Page

- New "Wishlist" nav button and view.
- Same as the deck page: card count, add-cards palette, quantity changes and
  removal, grid and text views, grouping, sorting, filtering (including
  hide-lands and unowned-only, with the same defaults), content search, preview
  panel with mana curve, keyboard shortcuts, tag palette, detail modal.
- Not on this page: commander, considering, Built, Rename, Delete, deck switcher.
- Export: one copy-to-clipboard button and its `e` shortcut, same format as
  decks. No "+ considering" variant.
- The page header reads "Wishlist".

### Tag options

- When adding a tag to a wishlist card (quick tag palette and detail modal), the
  suggestions are the names of all current non-wishlist decks, **and nothing
  else**. Do not suggest tags already in use.
- Read deck names each time the options are shown, so new decks appear without a
  reload.
- A deck name becomes a tag the same way typed tags are normalized: trimmed,
  lowercased, commas removed.
- Free-typed tags are still allowed.
- Existing wishlist tags stay on their cards untouched. They still display,
  group and filter like any tag.
- Tag suggestions on other pages and decks do not change.

### Deck rename and delete

- Renaming a deck renames matching tags on wishlist cards (old normalized name to
  new). If a card already has the new tag, drop the old one. Skip this if another
  deck still has the old normalized name. Tags on other decks are not touched.
- Deleting a deck leaves wishlist tags in place; it just stops being suggested.

### Other behavior

- Owning a card does not remove it from the wishlist.
- In the card detail modal, the wishlist stays available under "Add to deck".
  Its link under "In decks" opens the Wishlist page, not the Decks page.

## Acceptance criteria

- [ ] After migration, the existing `wishlist` deck's cards, quantities and tags
      appear unchanged on the Wishlist page.
- [ ] Migration creates an empty wishlist on a database that has none, and
      running it twice is harmless.
- [ ] The wishlist is absent from the deck switcher.
- [ ] Rename, delete, built, commander and considering are absent from the page
      and rejected by the API for the wishlist.
- [ ] Grouping, sorting, filtering, search, both views, preview, add, remove and
      export work as on the deck page, by keyboard and mouse.
- [ ] Wishlist tag suggestions are exactly the current non-wishlist deck names,
      and reflect a newly created deck without a reload.
- [ ] A custom tag can still be added.
- [ ] Renaming a deck updates matching wishlist tags; deleting one does not
      remove them.
- [ ] The Decks page behaves as before, including switching between it and the
      Wishlist page without state (filters, focus, cards) leaking across.
- [ ] Python tests cover the migration, API rejections and tag rename.
