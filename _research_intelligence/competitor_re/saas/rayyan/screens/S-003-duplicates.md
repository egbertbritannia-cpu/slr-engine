# S-003 Duplicate Detection & Auto-Resolver View

Split screen for inspecting candidate duplicate article clusters and either manually keeping/deleting records or running the Systematic Auto-Resolver on paid plans (`[doc SRC-001]`, `[doc SRC-005]`).

## Visible Controls
- "Detect duplicates" trigger and confidence percentage display `[doc SRC-001]`, `[doc SRC-005]`
- "Auto-resolve duplicates" action (Essential+ paywall gate) `[doc SRC-001]`
- Side-by-side record diff with Keep / Delete / Not Duplicate (`PATCH /duplicates/{article_id}` with `duplicate_action` and `isDeletedArticle`) `[doc SRC-005]`

## Uses Components
- `C-002`

## Not tested
- Exact numeric mapping of `duplicate_action` integer codes in `PATCH /duplicates/{article_id}` (`Q-003`).
