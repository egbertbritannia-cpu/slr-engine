# S-011: Routines Scheduler

- **Route**: `/routines` `[doc SRC-003]` `[doc SRC-018]`
- **Purpose**: Schedule recurring daily or weekly Research Agent digests in an explicit IANA timezone, manage pause/resume/archive states, and inspect historical `RoutineRun` outputs `[doc SRC-003]` `[doc SRC-018]`.
- **Features**: `F-015`, `F-013`
- **Components**: `C-001`, `C-006`, `C-008`
- **Key Elements**:
  - Routine list & status badges (`active`, `paused`, `archived`) backed by `GET /routines` `[doc SRC-003]`.
  - Schedule builder (prompt, frequency `daily`/`weekly`, IANA timezone, linked project/collection) `[doc SRC-003]` `[doc SRC-018]`.
  - Manual `"Run now"` trigger (`POST /routines/{id}/run`) enforcing `409 routine_run_already_pending` concurrency protection, plus run history (`GET /routines/{id}/runs`) `[doc SRC-003]`.
- **Flows**: `FL-006`
- **Rules**: `R-023`, `R-024`

## Not tested
Live email/notification delivery layout for completed Routine digests was not observed under L4 rules.
