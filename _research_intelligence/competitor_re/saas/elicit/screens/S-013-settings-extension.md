# S-013: Browser Extension & EZProxy Settings

- **Route**: `/settings` + Chrome/Edge Extension popup `[doc SRC-003]` `[doc SRC-012]` `[doc SRC-024]`
- **Purpose**: Manage personal API keys (`elk_live_*`), EZProxy institutional URLs, Premium PDF parsing toggle, and Browser Extension pairing `[doc SRC-003]` `[doc SRC-012]` `[doc SRC-024]`.
- **Features**: `F-016`, `F-018`, `F-023`
- **Components**: `C-001`, `C-007`, `C-008`
- **Key Elements**:
  - Personal -> Integrations EZProxy URL configuration (`https://ezproxy.example.edu/login?url=`) `[doc SRC-024]`.
  - API Key generator/revoker producing `elk_live_*` Bearer tokens (`Pro+`) `[doc SRC-003]` `[doc SRC-010]`.
  - Premium PDF parsing toggle (heavier OCR/table parser that draws monthly usage credits on every upload) `[doc SRC-012]` `[doc SRC-022]`.
  - Chrome/Edge Extension status popup executing paywalled PDF downloads purely via local browser session cookies `[doc SRC-024]`.
- **Flows**: `FL-002`, `FL-005`
- **Rules**: `R-011`, `R-020`

## Not tested
Live EZProxy redirect traversal across specific publisher portals (`Q-009`) and API key rotation grace windows were not tested.
