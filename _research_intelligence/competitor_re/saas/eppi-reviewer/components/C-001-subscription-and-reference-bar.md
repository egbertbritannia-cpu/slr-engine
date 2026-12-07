# C-001 Subscription Guard & Reference List Bar

## Purpose
Enforces Account Manager subscription/read-only state and powers bulk selection, reference grouping, and import/dedup actions in the main workspace. `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-004]`

## Behavior
- Degrades the entire review UI to read-only mode when either the user's £10/mo account or the £35/mo shareable review subscription expires. `[doc SRC-001]`
- Blocks bulk-assignment actions whenever a selected target code is configured as a V6.18.1.0 radio-button code, displaying an explanatory notification (while still permitting bulk un-assign). `[doc SRC-004]`

## Used By
- `S-001`, `S-002`

## Not tested
- Exact batch size limit for bulk un-assign operations (`Q-002`).
