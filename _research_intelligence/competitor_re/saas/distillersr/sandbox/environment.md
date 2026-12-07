# Environment: DistillerSR

| Item | Value | Source |
|---|---|---|
| Mode | L4 Observe-Only | `[doc SRC-004]` |
| Target host | `https://www.distillersr.com` (public pages/ToS/pricing) and `https://v1serv-prod.evidencepartners.com/api/v1/openapi` (public OpenAPI 3.1.0 YAML spec) | `[doc SRC-003]`, `[doc SRC-005]` |
| Authentication mechanism | `POST /auth` bearer session + `POST /logout` (Institutional tier required for API Integration; SSO on Institutional) | `[doc SRC-001]`, `[doc SRC-005]` |
| Account created | None (strictly prohibited under L4 observe-only rule) | `[doc SRC-004]` |
| Public API specification | OpenAPI `3.1.0`, `v1.5.0`, `34` endpoint paths, `28` JSON schemas | `[doc SRC-005]` |
| Public user feedback | 35 verbatim reviews (`peer-reviewed-paper`, `reddit`) | `[doc SRC-008]`, `[doc SRC-010]` |
