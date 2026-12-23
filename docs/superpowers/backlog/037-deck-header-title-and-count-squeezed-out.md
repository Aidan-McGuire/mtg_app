---
id: 037
title: Deck page header must always show the deck name and card count
priority: high
status: in-progress
branch: item/37-deck-page-header-must-always-show-the-deck-name-and-card-count
created: 2026-12-23
---

## Problem

On the deck page (`#view-decks`), the header row (`.deck-editor-hdr` in
`static/style.css`, markup in `static/index.html` lines ~60-84) no longer
shows the deck name or the total card count (`#deck-editor-name`, filled by
`renderDeckContent()` in `static/app.js` as `` `${deck.name} (${total})` ``).
The text is still in the DOM; it has been squeezed to zero width.

Cause: the header is a single non-wrapping flex row with two children.
`.deck-editor-acts` has `flex-shrink: 0`, so it never gives up space.
`.deck-editor-title` has `min-width: 0` and `.deck-editor-name` has
`overflow: hidden; text-overflow: ellipsis`, so the title shrinks to
nothing instead. Item 036 (commit `ca6a04e`) added two long-labelled buttons
to the actions group, "Copy deck (e)" and "Copy + considering (⇧E)". With the
existing Add, Built, Rename, Delete, group-by select, category/filter
controls and Grid/Text toggle, the actions group now takes the whole row on
typical window widths. The "⇅ Switch" button is in the title group and is
squeezed with the name.

## Approach

CSS/markup only, in `static/style.css` and (if needed) `static/index.html`.
No JS or backend changes. Keep every existing control and element id, and
keep all current keyboard shortcuts and behaviour.

1. Make the header a wrapping two-row layout so the title is never
   starved:
   - `.deck-editor-hdr`: add `flex-wrap: wrap`.
   - `.deck-editor-title`: give it a guaranteed share of the row, e.g.
     `flex: 1 1 240px; min-width: 240px;` (keeps `display:flex`, gap, and
     the Switch button beside the name). Use `min-width` rather than
     relying on `min-width: 0`.
   - `.deck-editor-acts`: add `flex-wrap: wrap` and drop `flex-shrink: 0`
     in favour of `flex: 0 1 auto`, with `justify-content: flex-end`, so
     that on narrow widths the action buttons wrap onto a second line
     under the title instead of pushing it out.
2. `.deck-editor-name` keeps `white-space: nowrap; overflow: hidden;
   text-overflow: ellipsis` so a very long deck name still truncates, but
   it must always have non-zero width. The count must stay visible, so the
   truncation should apply to the name only. To do this, render the count in
   its own element: in `renderDeckContent()` (`static/app.js` ~line 2290)
   set `#deck-editor-name` to the deck name only, and add a sibling
   `<span id="deck-editor-count" class="deck-editor-count">` (in
   `index.html`, directly after `#deck-editor-name`) holding `(${total})`
   with `flex-shrink: 0; white-space: nowrap`. This is a small JS change
   and is the only one allowed. Check that nothing else reads
   `#deck-editor-name`'s text content (grep for `deck-editor-name`) and
   update any that does.
3. Check at widths 1100px, 1400px and 1800px, and with the longest deck name
   in the DB, that the name and count are visible and no control overlaps
   another. The Squirrel Girl deck (id 14, ~99 cards) is a good test deck.

## Acceptance criteria

- [ ] On the deck page the deck name and the total card count (non-considering
      cards, as computed today) are visible at window widths of 1100px,
      1400px and 1800px.
- [ ] A very long deck name is truncated with an ellipsis, but the count
      stays fully visible beside it.
- [ ] When the window is too narrow for everything on one row, the action
      buttons wrap onto a second row rather than overlapping or hiding the
      title.
- [ ] All header controls (Switch, Add, both Copy buttons, Built, Rename,
      Delete, group-by, category/filter controls, Grid/Text toggle) remain
      present, visible and clickable, and their keyboard shortcuts still work.
- [ ] The count still updates when cards are added, removed or moved to or
      from "considering", and when switching decks.
- [ ] Verified in the browser at the three widths above; no console errors.
