# Wishlist Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans.

**Goal:** Turn the `wishlist` deck into its own page with deck-name tag options.

**Architecture:** `decks.is_wishlist` marks the deck. The Wishlist nav button
shows the existing `#view-decks` DOM with a `wishlist-mode` class that hides
deck-only controls; all rendering and mutation code is shared.

**Tech Stack:** FastAPI, SQLite, vanilla JS, pytest, node assert tests.

**Spec:** docs/superpowers/backlog/038-wishlist-page.md

## Global Constraints
- Identify the wishlist by flag, never by name.
- Tag from deck name: commas removed, trimmed, lowercased.
- Existing tags and other pages' tag suggestions are unchanged.

## Review Focus
- Switching Wishlist/Decks while a load is in flight: the later choice wins.
- Keyboard shortcuts for hidden controls (d, c, Shift+E) do nothing on Wishlist.
- Rename that only changes case or commas: tags untouched.
- Two decks normalizing to one tag: rename leaves tags alone.
- Card already tagged with the new name: no unique-constraint error.

---

### Task 1: Migration and API
**Files:** `main.py`, `app.py`, `tests/test_wishlist.py`, `tests/conftest.py`, `tests/test_migrate.py`
**Produces:** `GET /api/decks` and `GET /api/cards/{id}/decks` rows carry `is_wishlist: bool`;
`deck_name_tag(name: str) -> str` in `app.py`.
- [ ] Failing tests: migration flags/creates one wishlist; 400s; rename cases above.
- [ ] Schema v8; reject rename/delete/built/commander/considering; retag on rename.
- [ ] `python3 -m pytest -q` passes; commit.

### Task 2: Frontend
**Files:** `static/index.html`, `static/app.js`, `static/style.css`, `tests/js/wishlist-tags.test.mjs`
**Produces:** `wishlistTagOptions(decks) -> string[]` (sorted, unique, non-wishlist).
- [ ] Failing JS test for `wishlistTagOptions`.
- [ ] Nav button, wishlist mode, shortcut guards, switcher filter, stale-load guard,
      tag suggestions (palette and modal), modal "In decks" link.
- [ ] JS tests pass; commit.

### Task 3: Browser check
- [ ] Run on a spare port against a copy of the database; walk the acceptance criteria.
