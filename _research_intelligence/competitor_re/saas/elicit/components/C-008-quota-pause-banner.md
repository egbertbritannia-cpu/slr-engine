# C-008: Quota Usage Pool & Pause/Resume Banner

- **Used on**: `S-001`, `S-003`, `S-004`, `S-005`, `S-006`, `S-007`, `S-008`, `S-009`, `S-010`, `S-011`, `S-013`, `S-014` `[doc SRC-003]` `[doc SRC-012]`
- **Purpose**: Surfaces unified monthly credit status (`GET /usage`), warns when `Premium PDF parsing` increases credit burn, handles `pausedForInsufficientQuota` (`402 credits_exhausted` / `spend_limit_reached`), and triggers `POST /sessions/{id}/resume` once balance is restored `[doc SRC-003]` `[doc SRC-012]`.
- **State & Data**: `status`, `error.details.reason`, `resetsAt`, `links.resume`, `$100` extra usage purchase state `[doc SRC-002]` `[doc SRC-003]`.

## Not tested
Live `pausedForInsufficientQuota` mid-stage checkpoint granularity inside a 5,000-paper SR run was not observed.
