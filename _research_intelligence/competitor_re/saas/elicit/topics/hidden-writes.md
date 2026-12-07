# Topic: Hidden Writes & Side Effects (`elicit`)

Several user-facing actions in Elicit trigger background storage mutations, quota charges, or durable references that are non-obvious from surface labels `[doc SRC-003]` `[doc SRC-012]` `[doc SRC-022]`:

1. **Premium PDF Parsing Hidden Quota Drain**: Adding papers to `Library` (`S-009`) normally costs zero usage, *except* when `Premium PDF parsing` (`S-013`) is toggled ON—every uploaded PDF silently invokes a heavier parser and deducts credits from the unified monthly pool (`R-020`) `[doc SRC-012]` `[doc SRC-022]`.
2. **Project Context File Deletion Keeps Orphan References Alive**: `DELETE /projects/{projectId}/files/{fileId}` removes the file from future project listing, yet **preserves** references inside existing Agent sessions, other Projects, and already-issued 30-minute signed URLs (`R-022`) `[doc SRC-003]`.
3. **Collection Share Copies Rather Than Symlinks**: Sharing a `LibraryCollection` copies source references into recipient libraries, meaning recipient edits/organization diverge asynchronously (`R-019`) `[doc SRC-003]` `[doc SRC-022]`.
4. **30-Day Soft-Delete Trash**: `DELETE /library/sources/{id}` moves records to a 30-day trash rather than executing immediate physical deletion (`R-019`, `[inf] Q-010`) `[doc SRC-003]` `[doc SRC-022]`.
5. **Polling Writes to Edge Rate-Limiter Buckets**: Read-only polling (`GET /sessions/*`, `GET /usage`) shares the global `100 req/min/IP` Cloudflare counter (`R-025`), so aggressive client polling triggers a **5-minute IP ban** (`429`) across all workflows `[doc SRC-003]`.
6. **Non-Auto-Resuming Quota Pause**: Resolving an exhausted credit balance does **not** automatically resume `pausedForInsufficientQuota` sessions; callers must explicitly invoke `POST /sessions/{sessionId}/resume` (`R-026`) `[doc SRC-003]`.

## Not tested
Live Stripe webhook top-up latency and exact 30-day trash hard-purge cron behavior (`Q-010`) were not observed directly.
