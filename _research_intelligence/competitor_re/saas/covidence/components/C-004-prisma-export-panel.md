# C-004 PRISMA Live Counter & Export Drawer
Product name: `covidence-ui-component` · Used in: S-001, S-007 · Status: documented-L4

## Anatomy
Real-time PRISMA stage counter (imported, duplicates removed, screened, full-text assessed, excluded with reasons, included studies vs references) plus async `Prepare file` -> `Download` export job list. `[doc SRC-015]`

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
