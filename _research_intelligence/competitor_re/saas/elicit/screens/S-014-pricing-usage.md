# S-014: Pricing, Usage & Quota Pause Banner

- **Route**: `/pricing` + in-app usage modal `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-012]`
- **Purpose**: Compare Basic/Plus/Pro/Scale/Enterprise limits, monitor unified monthly usage pool (`GET /usage`), purchase `$100` extra usage increments, and resume `pausedForInsufficientQuota` sessions `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-012]`.
- **Features**: `F-024`, `F-009`, `F-020`
- **Components**: `C-001`, `C-008`
- **Key Elements**:
  - Tier comparison cards: Basic (`Free`), Plus (`$11/mo` annual, `5` cols), Pro (`$39/mo` annual / `$49` monthly, `20` cols, `5k` SR papers, API/MCP), Scale (`$89/mo` annual / `$229` monthly, `30` cols, figures, team collab), Enterprise (`custom`, `40` cols, dual review, zero-training default) `[doc SRC-002]` `[doc SRC-009]`.
  - Usage gauge (`GET /usage`) showing credits used/remaining and org weekly `spend_limit_reached` reset timestamp (`resetsAt`) `[doc SRC-003]` `[doc SRC-012]`.
  - Resume banner triggering `POST /sessions/{sessionId}/resume` after top-up `[doc SRC-003]`.
- **Flows**: `FL-003`, `FL-006`
- **Rules**: `R-025`, `R-026`

## Not tested
Live Stripe checkout flow for `$100` extra usage packs and org admin weekly spend-cap slider (`Q-003`) were not executed.
