# Observation Environment — Elicit

- **Inspection Mode**: L4 Observe-Only (zero account creation, zero authentication tokens created, zero paywall/CAPTCHA bypass).
- **Primary Technical Artifacts Inspected**:
  - Live public OpenAPI 3.1.0 specification (`https://elicit.com/api/v2/openapi.json`, v2.0.0, 48 endpoint paths, 78 JSON schemas) `[doc SRC-003]`.
  - Public Intercom Help Center (`https://support.elicit.com/`, 81 indexed support articles read via HTTP) `[doc SRC-004]`..`[doc SRC-024]`.
  - Public Pricing, Terms of Service, Privacy Policy, and Official GitHub Repositories (`elicit/api-examples`, `elicit/elicit-paper-search-eval`) `[doc SRC-002]` `[doc SRC-025]` `[doc SRC-026]` `[doc SRC-027]`.
  - Independent evaluation papers via EuropePMC & OpenAlex (`PMC12483133`, `10.31222/osf.io/cyu3m_v1`, `10.64898/2026.10.02.26364621`, `10.21203/rs.3.rs-9048478/v1`) `[doc SRC-028]`..`[doc SRC-031]`.
  - Public practitioner reviews via Trustpilot (`elicit.com`) and Hacker News Algolia API `[doc SRC-032]` `[doc SRC-033]`.
- **Unobserved Areas**: Authenticated web React SPA DOM states inside live paid SR/Agent/Routine tabs are inferred from Help Center screenshots/descriptions and OpenAPI response shapes and logged in `questions.md` (`Q-001`..`Q-010`).
