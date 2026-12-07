# S-001 Reviews Dashboard & Team Console

Primary landing screen after OAuth/session login where researchers manage active reviews (capped by plan tier: 3 Free, 9 Advanced, 50 Business, Unlimited Enterprise), archive completed reviews, copy configurations, and administer institutional teams (`[doc SRC-001]`, `[doc SRC-005]`).

## Visible Controls
- Active / Archived review tabs (`POST /reviews/{id}/archive`, `unarchive`) `[doc SRC-005]`
- Create Review modal (`POST /api/v1/reviews`) & Copy Review (`POST /api/v1/reviews/{id}/copy`) `[doc SRC-005]`
- Collaborator invitation modal with `role_id`, `user_emails`, and optional `user_reason` (`POST /invite`, `revoke`, `restore`) `[doc SRC-005]`
- Organization Team Admin panel (`GET /admin/teams.json`, `capacity`, `admin_ids`, `collaborator_ids`, `viewer_ids`) `[doc SRC-005]`

## Uses Components
- `C-001`

## Not tested
- Live pixel layout of Business dashboard team capacity bars and archived review 409 banner (`Q-001`).
