# Environment: Rayyan

| Item | Value | Source |
|---|---|---|
| Mode | L4 Observe-Only | `[doc SRC-002]` |
| Target host | `https://rayyan.ai` (marketing, pricing, ToS, public Help/product pages); REST API base `https://rayyan.ai` | `[doc SRC-001]`, `[doc SRC-005]` |
| Authentication mechanism | OAuth2 bearer + refresh token (`/oauth/token`, `/oauth/revoke`) for Enterprise API; web session for browser workbench | `[doc SRC-005]`, `[doc SRC-007]` |
| Account created | None (strictly prohibited by L4 observe-only rule) | `[doc SRC-002]` |
| Public code inspected | `rayyansys/rayyan-python-sdk` (public GitHub repo) and `rayyansys/rayyan-api-docs` | `[doc SRC-005]`, `[doc SRC-006]` |
| Public user feedback | 85 verbatim reviews (`github-issues`, `peer-reviewed-paper`, `reddit`) | `[doc SRC-009]`, `[doc SRC-012]` |
