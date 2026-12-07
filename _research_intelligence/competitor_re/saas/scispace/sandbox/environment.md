# Observation Environment — SciSpace

- **Inspection Mode**: L4 Observe-Only (zero account creation, zero login, zero AWS WAF CAPTCHA circumvention).
- **Primary Sources Captured**:
  - Direct capture of `https://scispace.com/pricing` (`SRC-002`).
  - Public search-indexed pages for SLR, Literature Review, Copilot, AI Writer, AI Detector, Agents, Developer API, and Cancellation/Refund policy (`SRC-003`..`SRC-010`).
  - Independent peer-reviewed studies from EuropePMC and OpenAlex (`SRC-011`..`SRC-015`).
  - Verbatim Trustpilot review dataset (`31` deduplicated reviews across 1*, 2*, 3*, 4*, 5* filters) and Hacker News Algolia threads (`SRC-016`, `SRC-017`).
- **Encountered Blockers**: Direct Puppeteer navigation to `scispace.com/terms` hit an AWS WAF CAPTCHA challenge (`STATUS.md`), so contractual/billing analysis relies on search-indexed refund docs (`SRC-009`) and verbatim customer-reported invoices/support quotes (`SRC-016`).
