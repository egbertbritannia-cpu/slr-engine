# API Endpoints: Rayyan

Base URL: `https://rayyan.ai` (Enterprise OAuth2 Bearer required; documented in `rayyansys/rayyan-python-sdk` `[doc SRC-005]`).

| Method | Path | Purpose | Notes / Constraints | Source |
|---|---|---|---|---|
| POST | `/oauth/token` | Issue / refresh OAuth2 token | Expired token bug noted in `rayyanR#12` | `[doc SRC-005]`, `[doc SRC-007]` |
| POST | `/oauth/revoke` | Revoke access token | Session termination | `[doc SRC-005]` |
| GET | `/api/v1/user_info` | Fetch authenticated user profile | User id & plan metadata | `[doc SRC-005]` |
| GET / POST | `/api/v1/reviews` | List or create review | `{"review": {...}}` | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}` | Retrieve review details | Returns `is_blind`; `409` if archived on live ops | `[doc SRC-005]`, `[doc SRC-008]` |
| POST | `/api/v1/reviews/{id}/copy` | Clone review | Copies setup | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/archive` | Archive / `/unarchive` review | Blocks edits until unarchived | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/blind` | Toggle blind mode | Non-idempotent flip | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/calculate_ratings` | Train & score ML relevance ratings | Async rating calculation | `[doc SRC-005]` |
| SEARCH | `/api/v1/reviews/{id}/results` | Filter, sort, paginate articles | Non-standard `SEARCH` verb, form-encoded `extra[...]` | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}/articles` | Paginate articles (`start`, `length`) | Simple list | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}/facets` | Fetch facet counts & stages | `facets[stages]=1` | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}/inclusion_counts` | Per-user include/maybe/exclude counts | `?user_id=` | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}/searches/new` | Request AWS S3 presigned upload URL | Step 1 of 3-step import | `[doc SRC-005]` |
| POST / DELETE | `/api/v1/reviews/{id}/searches` | Register or delete uploaded search | `s3_key`, `original_filename` | `[doc SRC-005]` |
| GET / POST / PATCH | `/api/v1/reviews/{id}/duplicates/{article_id}` | Inspect or resolve duplicate | `duplicate_action`, `isDeletedArticle` | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/customize` | Record vote, label, `__EXR__`, or extraction JSON | Unified mutation endpoint | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/bulk_customizations` | Batch apply screening decision | Comma-separated `article_ids` in JSON body | `[doc SRC-005]` |
| POST / DELETE | `/api/v1/reviews/{id}/highlights` | Add or delete (`DELETE /highlight`) keyword highlight | `keyword`, `category` | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/ai_screeners` | Launch ResearchPilot AI screener | `ai_model_name` gated (`400` if disabled) | `[doc SRC-005]` |
| GET/POST/PUT/DEL | `/api/v1/reviews/{id}/criteria` | CRUD inclusion/exclusion criteria | Feeds ResearchPilot | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/stages` | Create stage (`phase`, `type`) & `/import` | Promotes included/maybe refs | `[doc SRC-005]` |
| GET/POST/PUT/DEL | `/api/v1/reviews/{id}/stages/{sid}/questions` | CRUD extraction form questions | Per-stage schema | `[doc SRC-005]` |
| GET/POST/PUT/DEL | `/api/v1/reviews/{id}/samples` | Create or manage random subsets | `sort_key`, `sort_dir` | `[doc SRC-005]` |
| POST | `/api/v1/reviews/{id}/invite` | Invite / `revoke` / `restore` / `update_review_access` | `role_id`, `user_emails` | `[doc SRC-005]` |
| GET | `/api/v1/reviews/{id}/export.{fmt}` | Export `csv`, `ris`, `bib`, or `enw` | `ExportFilters` query flags | `[doc SRC-005]` |
| GET | `/api/v1/fulltexts/{id}` | Retrieve full-text PDF link | Paired with `POST /api/v1/my_library/import` | `[doc SRC-005]` |
| GET/POST/PUT/DEL | `/admin/{teams,reviews,searches,fulltexts}.json` | Enterprise org admin endpoints | `q[key]` Ransack filters | `[doc SRC-005]` |
