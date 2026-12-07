# API and Route Templates: Silvi AI

Silvi hosts a marketing/docs Framer site on `silvi.ai` and a separate authenticated SPA on `app.silvi.ai` (`[doc SRC-001]`). Public endpoints are undocumented beyond auth pages.

| Action | Observed URL | Notes | Evidence |
|---|---|---|---|
| Public marketing & docs | `https://silvi.ai/docs/...` | Static/Framer docs | [doc SRC-005] |
| Auth pages | `https://app.silvi.ai/login`, `/signup` | Web app entrypoint | [doc SRC-001] |
| Workspace APIs | `https://app.silvi.ai/...` | Authenticated XHR/fetch shapes not captured at L4 | [inf] Q-001, [inf] Q-004 |
