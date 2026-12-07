# Rules: Collaboration, Blinding, Privacy & Billing

### R-012 Blinding masks decisions, extracted data, and quality assessments per user configuration
- Given collaborators invited to a project (`S-011`)
- When the user enables `Settings -> Blinding`
- Then they can configure specifically what artifacts (decisions, extracted data, quality assessments) are blinded and for which users, and toggle blinding off later
- Evidence: [doc SRC-011]
- Feature: F-010 · Screen: S-011

### R-013 Study assignment (`Assign to user`) and AI features are gated to `Silvi Plus`
- Given a user on the `Basic` Free tier (`S-001`)
- When attempting AI screening, AI data extraction, or bulk `Assign to user`
- Then those capabilities require a `Silvi Plus` subscription (€19/mo Individual or €55/mo Team) or institutional license
- Evidence: [doc SRC-001], [doc SRC-008], [doc SRC-010], [doc SRC-011]
- Feature: F-001, F-006, F-009, F-010 · Screen: S-001

### R-014 Non-public uploaded PDFs are excluded from telemetry/training collection
- Given a user uploading non-public full-text PDFs to `S-007`
- When Silvi collects platform usage telemetry under GDPR
- Then Silvi's Terms explicitly state it does not collect or use content from non-public full-text articles uploaded by users
- Evidence: [doc SRC-002]
- Feature: F-001, F-007 · Screen: S-007

### R-015 Account deletion retains data for a 3-month reactivation grace window before permanent purge
- Given a user requesting account deletion (`S-001`, `S-002`)
- When deletion is triggered
- Then Silvi retains account data for 3 months for reactivation before permanently deleting all associated data unless legally required otherwise
- Evidence: [doc SRC-002]
- Feature: F-001 · Screen: S-002
