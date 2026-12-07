# API and Route Templates: Parsifal

Parsifal is a server-rendered Django web application without a public REST API (`[doc SRC-001]`, `[doc SRC-007]`).

| Action | Observed Route | Notes | Evidence |
|---|---|---|---|
| Public pages | `/`, `/about/`, `/help/`, `/blog/` | Static/CMS views | [doc SRC-001] |
| Authentication | `/login/`, `/signup/` | `HTTP 500` regression reported Nov 2026 | [doc SRC-001], [doc SRC-009] |
| Profile settings | `/settings/profile/`, `/settings/picture/` | Picture upload bug `#122` | [doc SRC-007], [doc SRC-009] |
| Review workspace | `/:user/:slug/...` | Exact internal slugs unverified at L4 | [inf] Q-002 |
