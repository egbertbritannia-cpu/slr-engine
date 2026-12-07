# E-012: Share & UsageQuota

- **Schema Names**: `SessionShare`, `ProjectShare`, `GetUsageResponse` `[doc SRC-003]`
- **Purpose**: Collaborator ACL grants across Projects/Sessions plus unified monthly/weekly quota state governing execution pauses `[doc SRC-003]` `[doc SRC-012]`.
- **Key Fields**:
  - Share fields: `email` (`string`), `status` (`registered | invited`), `role` (`reader | writer` on Project; string role on Session) `[doc SRC-003]`.
  - Usage fields: `hasUsageRemaining` (`boolean`), `percentUsed` (`number`), `periodStart` (`string`), `periodEnd` (`string`), `extraUsage` (`object`) `[doc SRC-003]`.
- **Relationships**: Controls read/write access on `Project` (`E-008`) & Sessions (`E-003`..`E-005`) and quota gating on all async jobs `[doc SRC-003]`.
