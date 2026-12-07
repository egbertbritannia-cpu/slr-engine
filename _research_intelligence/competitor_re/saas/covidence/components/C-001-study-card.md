# C-001 Study Card & Highlighted Abstract
Product name: `covidence-ui-component` · Used in: S-002, S-003, S-004, S-005 · Status: documented-L4

## Anatomy
Displays citation title, authors, year, journal, abstract with green inclusion / red exclusion keyword highlights, `Yes`/`No`/`Maybe` vote buttons, tags, and `View history` trigger. `[doc SRC-003]` `[doc SRC-010]`

## Variants
- Compact list row vs expanded screening/extraction view. `[doc SRC-003]`

## States
- Default, In progress, Unavailable (locked by another reviewer in Extraction 1), Completed, Consensus needed. `[doc SRC-014]`

## Measurements and tokens
- Resizable divider width in split-pane extraction view (`S-006`). `[doc SRC-014]`

## Behavior
- Auto-advances or updates counts upon vote/save; Extraction 2 requires explicit `Save` and irreversible `Send for Consensus`. `[doc SRC-014]`

## Not tested
- Exact pixel dimensions, color hex tokens, ARIA roles, and hover/focus states inside `app.covidence.org` (L4 observe-only).
