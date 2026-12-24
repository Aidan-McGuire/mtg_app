---
id: 039
title: Copy missing cards from the deck page
priority: medium
status: in-progress
branch: item/39-copy-missing-cards-from-the-deck-page
created: 2026-12-24
---

## Problem

The deck page can copy the whole deck (with or without considering cards), but
not just the cards the user still needs to get hold of for it.

## Approach

Replace the two copy buttons (`#deck-copy-btn`, `#deck-copy-all-btn`) with one
**Copy** button that opens a small menu. Two more header buttons were rejected:
they would crowd the header again (see the item 037 regression).

| Menu entry        | Key       | Contents |
|-------------------|-----------|----------|
| Whole deck        | `e`       | as today |
| With considering  | `Shift+E` | as today |
| Missing           | `m`       | cards not owned |
| Missing + in use  | `Shift+M` | the above plus cards whose copies are in other built decks |

### Quantities

Per card, `need` = quantity in this deck, `owned` = collection quantity,
`used` = quantity in other built decks (`deckState.allocatedElsewhere`).

- Missing: `max(0, need - owned)`
- Missing + in use: `max(0, need - max(0, owned - used))`

Only the shortfall is listed: a deck needing 24 Forests with 8 owned lists
`16x Forest`. Cards with a shortfall of 0 are left out. Basic lands get no
special treatment.

Both missing lists cover the whole deck regardless of filters or search, leave
out considering cards, include the commander if short, and use the existing
`Nx Name` format and ordering (commander first, then alphabetical).

### Menu and keys

- The button label carries no single shortcut; each menu entry shows its own.
- All four keys work whether or not the menu is open, under the same guards as
  today's `e` (not while typing or while a palette or modal is open).
- The menu is keyboard operable (up/down, Enter, Escape) and closes on choosing,
  Escape or an outside click.
- Feedback ("Copied ✓", "Nothing to copy", "Copy failed") shows on the Copy
  button.

### Wishlist page

Unchanged: it keeps its single copy button and `e`, with no menu, and `m` /
`Shift+M` do nothing there.

## Acceptance criteria

- [ ] The deck header has one Copy button with the four entries above.
- [ ] `e` and `Shift+E` copy exactly what they did before.
- [ ] `m` and `Shift+M` copy the shortfall quantities defined above, including
      a partly owned card and a card only partly tied up elsewhere.
- [ ] Filters and search do not change what is copied.
- [ ] A deck with nothing missing shows "Nothing to copy".
- [ ] The menu works by keyboard and mouse.
- [ ] The Wishlist page behaves as before.
- [ ] The quantity logic is covered by a test in `tests/js/`.
