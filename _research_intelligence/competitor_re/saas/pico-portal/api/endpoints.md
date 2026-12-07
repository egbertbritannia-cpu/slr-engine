# API and Route Templates: PICO Portal

PICO Portal runs its authenticated app on `picoportal.net` (ASP.NET MVC/Razor `[inf] Q-001`), while `picoportal.org` serves static/markdown docs (`*.md`) (`[doc SRC-001]`).

| Action | Observed URL | Notes | Evidence |
|---|---|---|---|
| Markdown docs mirror | `https://picoportal.org/features.md`, `/pricing.md` | Public markdown endpoints | [doc SRC-001], [doc SRC-002] |
| Auth & Individual billing | `https://picoportal.net/Account/Login`, `/iq/Billing/GetAllProducts?isTLRView=True` | Live `.net` entrypoints | [doc SRC-001], [doc SRC-002] |
| Workspace endpoints | `https://picoportal.net/...` | Authenticated endpoints not probed at L4 | [inf] Q-001 |
