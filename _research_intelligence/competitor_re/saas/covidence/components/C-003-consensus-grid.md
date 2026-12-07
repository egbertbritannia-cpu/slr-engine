# C-003 Consensus Comparison Grid
Product name: `covidence-ui-component` · Used in: S-006 · Status: documented-L4

## Anatomy
Side-by-side Reviewer 1 vs Reviewer 2 vs Consensus column layout that auto-populates identical answers and highlights blank/disagreeing cells in red for adjudication. `[doc SRC-014]`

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
