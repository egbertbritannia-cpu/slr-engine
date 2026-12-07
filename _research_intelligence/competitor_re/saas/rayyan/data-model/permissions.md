# Permissions Matrix: Rayyan

| Role | Create/Edit Review | Toggle Blind / Archive | Screen & Label | Invite / Revoke Users | Org Team Admin & API | Source |
|---|---|---|---|---|---|---|
| Owner / Admin | Yes | Yes | Yes | Yes | Business/Enterprise only | `[doc SRC-001]`, `[doc SRC-005]` |
| Collaborator | No | No | Yes | No | No | `[doc SRC-005]` |
| Viewer | No | No | Read-only | No | No | `[doc SRC-001]`, `[doc SRC-005]` |
| ResearchPilot AI Reviewer | No | Respects `is_blind` | Isolated AI votes + notes | No | Business/Enterprise gate | `[doc SRC-003]` |
