# Rules — Library, Projects, Routines, Quota & API (`elicit`)

### R-019: 30-day soft-delete trash on Library sources; copy-on-share collections
- **Given**: A user organizes papers in `LibrarySource` and `LibraryCollection` (`S-009`) `[doc SRC-003]` `[doc SRC-022]`.
- **When**: A collection is shared (`reader`/`writer`/`owner`) or a source is deleted (`DELETE /library/sources/{id}`) `[doc SRC-003]` `[doc SRC-022]`.
- **Then**: Shared collections copy paper references for recipients, and deleted sources enter a 30-day recoverable trash rather than immediate hard purge `[doc SRC-003]` `[doc SRC-022]` `[inf] Q-010`.

### R-020: Standard ingest free; Premium PDF parsing draws usage credits
- **Given**: A user uploads PDFs into their Library (`S-009`) `[doc SRC-012]` `[doc SRC-022]`.
- **When**: `Premium PDF parsing` is toggled ON in Settings (`S-013`) `[doc SRC-012]` `[doc SRC-022]`.
- **Then**: Every newly added PDF is parsed by a heavier vision/table model and deducts credits from the unified monthly pool (`R-025`), whereas standard upload does not consume quota `[doc SRC-012]` `[doc SRC-022]`.

### R-021: Role-based access on Projects and Sessions (`owner`/`writer`/`reader`)
- **Given**: A Project (`S-010`) or Session (`S-007`/`S-008`) is shared via `/shares` or `/shares/public` `[doc SRC-003]`.
- **When**: Collaborators or anonymous public link viewers access the resource `[doc SRC-003]`.
- **Then**: Permissions enforce `owner`, `writer`, or `reader` capabilities, while `/shares/public` grants read-only access without requiring login `[doc SRC-003]`.

### R-022: Project file deletion preserves session snapshots and issued URLs
- **Given**: A context file uploaded to a Project (`POST /projects/{id}/files`) is referenced by an Agent session or downloaded (`GET .../download`) `[doc SRC-003]`.
- **When**: A writer/owner invokes `DELETE /projects/{id}/files/{fileId}` `[doc SRC-003]`.
- **Then**: The file is unlinked from the Project context list, but existing session references, other-project copies, and already-issued 30-minute signed download URLs remain valid `[doc SRC-003]`.

### R-023: Routine timezone scheduling & lifecycle states (`active`/`paused`/`archived`)
- **Given**: A Pro+ user configures a recurring Routine (`POST /routines`) `[doc SRC-003]` `[doc SRC-018]`.
- **When**: Cadence (`daily` or `weekly`) and an IANA timezone are saved `[doc SRC-003]`.
- **Then**: Elicit dispatches scheduled Agent runs in that timezone and supports lossless state transitions across `pause`, `resume`, `archive`, and `restore` `[doc SRC-003]`.

### R-024: Routine single-flight concurrency guard (`409 routine_run_already_pending`)
- **Given**: A Routine already has an active or queued `RoutineRun` `[doc SRC-003]`.
- **When**: A user or API client triggers `POST /routines/{id}/run` `[doc SRC-003]`.
- **Then**: Elicit rejects the overlapping trigger with `409 routine_run_already_pending` rather than queueing duplicate parallel runs `[doc SRC-003]`.

### R-025: Shared 100 req/min/IP Cloudflare edge limit & 5-minute block
- **Given**: An API client or MCP client polls `GET /sessions/*` and issues search/agent calls behind one IP `[doc SRC-003]`.
- **When**: Aggregate traffic exceeds `100 requests/minute/IP` `[doc SRC-003]`.
- **Then**: Cloudflare edge returns HTTP `429` with a flat JSON `CloudflareRateLimitError` (`{"error":"Rate limit exceeded",...}`) and blocks that IP for `5 minutes` `[doc SRC-003]`.

### R-026: Non-destructive quota pause (`pausedForInsufficientQuota`) & explicit resume
- **Given**: Monthly credits exhaust (`credits_exhausted`) or an org member hits an admin weekly limit (`spend_limit_reached`) mid-session `[doc SRC-003]`.
- **When**: A session cannot allocate further inference or a new session starts (`402 insufficient_quota`) `[doc SRC-003]`.
- **Then**: Running sessions transition to `status: "pausedForInsufficientQuota"` with `links.resume`; sessions never auto-resume after `resetsAt` or top-up until an explicit `POST /sessions/{sessionId}/resume` `[doc SRC-003]`.
