# Business Rules: Permissions & AI Governance (DistillerSR)

### R-008 User Exclusion & Cross-Project Access Controls
- **Given** `LevelSettings` fields `users_to_exclude` and Account Administrator settings `[doc SRC-001]`, `[doc SRC-005]`
- **When** assigning screening work inside a Level
- **Then** excluded user IDs are prevented from viewing/submitting responses in that Level, while Departmental+ accounts support multiple independent Account Administrators `[doc SRC-001]`, `[doc SRC-005]`.

### R-009 Regulatory Audit Trail (21 CFR Part 11 / EU Annex 11)
- **Given** DistillerSR's regulated compliance mode `[doc SRC-003]`
- **When** any human or AI decision, extraction edit, or form modification occurs
- **Then** the system records immutable user ID, timestamp (`submitted_at`), completion time (`show_completion_time`), and version history (`show_previous_versions`) without overwriting audit lineage `[doc SRC-003]`, `[doc SRC-005]`.

### R-010 DAISY & Smart Screening Autonomous vs Human-in-the-Loop Gating
- **Given** `LevelFormSettings` flags `daisy_exclude_old_levels`, `daisy_submit_response`, `fully_automated_form_attachment`, and `fully_automated_form_reference` `[doc SRC-005]`
- **When** AI screening or SEE is configured on a Level-Form
- **Then** teams choose either human-in-the-loop review (`ai_suggestions`, `ai_evidence` for review) or autonomous DAISY form submission validated by an independent AI check (`[doc SRC-003]`, `[doc SRC-005]`).

### R-011 Zero Customer-Data Model Training Guarantee (NIST AI)
- **Given** DistillerSR's platform AI architecture (`Smart Screening`, `SEE`, `Smart Chat`) `[doc SRC-003]`
- **When** processing customer abstracts or proprietary full texts
- **Then** Vendor states models operate within a secure boundary adhering to NIST AI principles without sharing customer data across tenants (`[doc SRC-003]`, `[doc SRC-004]`).

### R-012 Institutional API & SSO Authentication Gate
- **Given** the OpenAPI v1.5.0 REST API (`POST /auth`) and SAML SSO `[doc SRC-001]`, `[doc SRC-005]`
- **When** Student, Faculty, Research Project, or Departmental tiers attempt programmatic REST integration or SSO login
- **Then** API Integration and SSO remain locked until Institutional (or Corporate/Gov) licensing `[doc SRC-001]`.

### R-013 External LLM Connectivity via MCP
- **Given** `Smart Chat / Agentic AI` on DistillerSR `[doc SRC-003]`
- **When** an enterprise team prefers its own LLM provider over built-in Smart Chat
- **Then** DistillerSR exposes validated literature evidence repositories over **Model Context Protocol (MCP)** (`[doc SRC-003]`).
