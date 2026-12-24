# Copy Missing Cards Implementation Plan

**Goal:** One Copy menu on the deck page, adding Missing and Missing + in use.
**Spec:** docs/superpowers/backlog/039-copy-missing-cards.md
**Tech:** vanilla JS; node assert tests.

## Review Focus
- Enter/arrows inside the menu must not reach the deck's card shortcuts.
- Menu must close on page switch, palette opening and outside click.
- Mouse choice in a browser that does not focus buttons on click.

### Task 1: Shortfall logic
- [ ] Failing test `tests/js/missing-cards.test.mjs`, then
      `missingCards(cards, ownedOf, usedElsewhere, countInUse) -> cards` in `static/app.js`; commit.

### Task 2: Menu and keys
- [ ] `#deck-copy-menu` in `static/index.html`; `copyDecklist(mode)` with modes
      `deck|all|missing|inuse`; keys e, Shift+E, m, Shift+M; commit.

### Task 3: Browser check
- [ ] Headless browser against a copied database; walk the acceptance criteria.
