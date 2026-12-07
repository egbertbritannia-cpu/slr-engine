# S-010: Projects Workspace

- **Route**: `/projects/{id}` `[doc SRC-003]` `[doc SRC-019]`
- **Purpose**: Organize multi-session literature work around a shared project, attach context documents (`POST /projects/{id}/files`), generate a synthesized `ProjectSummary`, and manage team RBAC shares `[doc SRC-003]` `[doc SRC-019]` `[inf] Q-007`.
- **Features**: `F-019`, `F-022`
- **Components**: `C-001`, `C-006`, `C-008`
- **Key Elements**:
  - Project Summary card (`GET /projects/{id}/summary`) synthesizing findings across attached sessions `[doc SRC-003]` `[doc SRC-019]`.
  - Project Context Files drawer (`GET/POST/DELETE /projects/{id}/files`) with 30-minute download URLs that retain already-issued links and session references upon file deletion `[doc SRC-003]`.
  - Share manager (`POST/GET /projects/{id}/shares`) assigning `owner`, `writer`, or `reader` roles `[doc SRC-003]`.
- **Flows**: `FL-004`, `FL-005`
- **Rules**: `R-021`, `R-022`

## Not tested
Live authenticated UI controls for attaching or detaching SR sessions inside a Project (`Q-007`) were not observed directly.
