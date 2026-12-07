# C-001 Reference Allocation & Tag Bar

## Purpose
Manages bibliographic reference metadata, custom tags (`TagResponse`), labels, and Reference Allocation Filters controlling which uploaded references enter each Level queue. `[doc SRC-005]`, `[doc SRC-010]`

## Behavior
- Supports arbitrary `PUT/PATCH/DELETE` mutations on `/references/{refid}/tags` and `/references/{refid}/labels`. `[doc SRC-005]`
- Reddit users reported confusion when uploaded reference totals differed from items queued for review due to Reference Allocation Filters or duplicate handling defaults. `[doc SRC-010]`

## Used By
- `S-001`, `S-002`

## Not tested
- Exact default Reference Allocation Filter state on newly created academic projects (`Q-002`).
