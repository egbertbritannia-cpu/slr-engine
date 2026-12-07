# Permissions: Laser AI

Two-tier RBAC separating Organization custody (`E-001`) from Project execution (`E-003`) [doc SRC-007], [doc SRC-023].

## Organization-Level Matrix

| Action | Owner | Administrator | Library Manager | Data Manager | Member | Source |
|---|---|---|---|---|---|---|
| Manage Owner accounts & org defaults (RIS map, role defs) | Yes | No | No | No | No | [doc SRC-023] |
| Create/remove Members & join any project as Manager | Yes | Yes | No | No | No | [doc SRC-007], [doc SRC-023] |
| Manage Org Templates, Vocabularies & Highlight Sets | Yes | Yes | No | Yes | No | [doc SRC-007], [doc SRC-021], [doc SRC-023] |
| Manage Org Library References & PDFs across all projects | Yes | Yes | Yes (Librarian) | No | No | [doc SRC-007], [doc SRC-023] |
| View only assigned projects | No (all) | No (all) | All (Librarian) | All (Visitor) | Yes | [doc SRC-007] |

## Project-Level Matrix

| Action | Manager | Senior Researcher | Researcher | Librarian | Visitor | Source |
|---|---|---|---|---|---|---|
| Configure stages, instructions, DEFs & team | Yes | No | No | No | No | [doc SRC-007] |
| Edit instruction details & export results | Yes | Yes | No | No | No | [doc SRC-007] |
| View history logs | Yes | No | No | No | No | [doc SRC-007] |
| Claim/execute screening & extraction tasks | Yes | Yes | Yes | No | No | [doc SRC-007] |
| Manage references, attachments & bibliographic data | Yes | Yes (view all) | Assigned only | Yes | No | [doc SRC-007] |
| Read-only progress & results | Yes | Yes | Assigned only | Refs only | Yes | [doc SRC-007] |
