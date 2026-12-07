# Hidden Writes & Background Side Effects: EPPI-Reviewer

1. **Auto-Unassign Sibling Side Effect on Radio Codes (`V6.18.1.0`)**: Ticking a radio-button code automatically clears any previously ticked sibling radio-button code under the same parent (`[doc SRC-004]`). Bulk-assigning radio codes is blocked specifically because concurrent auto-unassigns across coders would corrupt multi-user state (`[doc SRC-004]`).
2. **Quasi-Real-Time Server Commit**: Every click commits to central SQL Server almost immediately without an explicit Save button (`[doc SRC-002]`).
3. **Azure SQL Managed Instance Disk-IO Stalls (2024-25)**: Heavy background deduplication and automated backups saturated Managed Instance disk IO, causing 14-20 minute slowdowns until EPPI-Centre migrated back to dedicated SQL VMs (`[doc SRC-006]`).

## Not tested
- Exact conflict resolution priority if two coders tick different sibling radio codes simultaneously (`Q-001`).
