# Business Rules: Permissions & AI Governance (Rayyan)

### R-008 OAuth Token Refresh & Revocation
- **Given** an Enterprise API integration authenticating against `https://rayyan.ai` `[doc SRC-001]`, `[doc SRC-005]`
- **When** access tokens expire
- **Then** clients exchange credentials/refresh tokens at `/oauth/token` and invalidate sessions via `/oauth/revoke`; stale token handling caused failures documented in `rayyanR#12` `[doc SRC-005]`, `[doc SRC-007]`.

### R-009 Feature-Gated AI Screener Model Selection
- **Given** a `POST /reviews/{id}/ai_screeners` request specifying `ai_model_name` (e.g., `"gpt-4.1-mini"`) `[doc SRC-005]`
- **When** the model is not in `LlmBotsLoader::SUPPORTED_MODELS` or the user lacks the `ai_screener_model_change` capability flag
- **Then** Rayyan rejects the request with HTTP `400` `[doc SRC-005]`.

### R-010 ResearchPilot AI Reviewer Blindness & Approval Separation
- **Given** ResearchPilot AI Reviewer or AI Analyzer running inside a blinded review `[doc SRC-003]`
- **When** AI Reviewer screens articles or Auto Extraction proposes answers
- **Then** AI Reviewer acts as an isolated collaborator conforming to `is_blind`, while AI Analyzer and Auto Extraction output non-binding proposals requiring explicit human approval (`review, accept, or delete`) `[doc SRC-003]`.

### R-011 Paywalled Automation & Reporting Gates
- **Given** a user on Free vs Essential vs Advanced vs Business tiers `[doc SRC-001]`
- **When** invoking Systematic Auto-Resolver, PRISMA flow diagrams, programmable shortcuts, Majority-Rule conflicts, RoB frameworks (NOS/MMAT/ROBINS-I), or ResearchPilot modes 1-4
- **Then** access is blocked below Essential (Auto-Resolver, PRISMA, hotkeys), Advanced (NOS/MMAT, Majority Rule, AI PICO), or Business (ResearchPilot, ROBINS-I), while Help Center Mode (mode 5) remains free for all users `[doc SRC-001]`, `[doc SRC-003]`.

### R-012 Workspace Role Partitioning
- **Given** an institutional Business/Enterprise team (`POST /admin/teams.json`) `[doc SRC-001]`, `[doc SRC-005]`
- **When** assigning users to teams and reviews (`invite`, `update_review_access`)
- **Then** members are partitioned by `admin_ids`, `collaborator_ids`, and `viewer_ids` (unlimited viewers on Enterprise, workspace roles on Business) `[doc SRC-001]`, `[doc SRC-005]`.

### R-013 Mandatory 18+ Age & Account Non-Sharing
- **Given** Rayyan Terms of Service Section 1 & Section 2.1 `[doc SRC-002]`
- **When** registering or operating an account
- **Then** users must be at least 18 years old and must not share individual login credentials across multiple reviewers `[doc SRC-002]`.
