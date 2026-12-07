# Fixtures: EPPI-Reviewer

All fixture models are clean-room behavioral sketches derived solely from public Help pages and V6.18.x release notes (`[doc SRC-003]`..`[doc SRC-005]`):
- **Coding Tool & Radio-Button Hierarchy Fixture**: Tree of parent/child codes with type (`Include`, `Exclude`, `Selectable`, `Admin`), `is_radio` flag, and sibling mutual-exclusivity rules documented in V6.18.1.0 (`[doc SRC-004]`).
- **Subscription Billing Fixture**: User account (`£10/mo`) + Shareable Review (`£35/mo`) + UK VAT (`20%`) + read-only expiry state (`[doc SRC-001]`).
- **LLM Evaluation Fixture**: Model registry including V6.18.1.0 additions (`GPT 5.6 terra`, `GPT 5.6 luna`, `Claude Fable 5`, `Claude Haiku 4.5`, `Llama 3.3`) + "Evaluate LLM" benchmark flow (`[doc SRC-004]`, `[doc SRC-005]`).
