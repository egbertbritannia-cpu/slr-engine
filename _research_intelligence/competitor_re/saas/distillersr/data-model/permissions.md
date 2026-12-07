# Permissions Matrix: DistillerSR

| Role | Create Projects & Folders | Configure Levels / Forms | Screen & Submit ResponseSets | Adjudicate & QC Audit | API / SSO / Cross-Project | Source |
|---|---|---|---|---|---|---|
| Account Administrator (Multiple on Dept+) | Yes | Yes | Yes | Yes | Institutional+ (`SSO`, `API`) | `[doc SRC-001]`, `[doc SRC-005]` |
| Project Lead / Faculty | Yes (within tier cap) | Yes | Yes | Yes | LitConnect (`Research Project+`) | `[doc SRC-001]` |
| Reviewer (unless in `users_to_exclude`) | No | No | Yes | Limited to assigned Level | Cross-Project Tasks (`Institutional`) | `[doc SRC-001]`, `[doc SRC-005]` |
| DAISY / Smart AI Bot | No | Form-gated (`daisy_*`) | Automated or Draft suggestion | Flagged for independent validation | Admin/Enterprise enabled | `[doc SRC-003]`, `[doc SRC-005]` |
