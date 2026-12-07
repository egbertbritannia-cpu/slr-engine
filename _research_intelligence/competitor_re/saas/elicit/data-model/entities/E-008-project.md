# E-008: Project

- **Schema Name**: `Project` `[doc SRC-003]`
- **Purpose**: Collaborative workspace uniting uploaded context files, attached research sessions, a synthesized `ProjectSummary`, and role-based collaborator shares `[doc SRC-003]` `[doc SRC-019]`.
- **Key Fields**:
  - `id` (`string`), `name` (`string`), `goal` (`string`), `role` (`owner | writer | reader`) `[doc SRC-003]`.
  - `owner` (`object`), `createdAt` (`string`), `updatedAt` (`string`), `url` (`string`), `links` (`object`) `[doc SRC-003]`.
- **Relationships**: Contains attached sessions (`E-003`, `E-004`, `E-005`), context files (`/projects/{id}/files`), and `ProjectShare` records (`E-012`) `[doc SRC-003]`.
