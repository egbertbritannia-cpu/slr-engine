# Charter: Silvi AI
Date: 2026-12-06

| Item | Value |
|---|---|
| Goal | Reverse-engineer Silvi AI (`https://silvi.ai/` and `https://app.silvi.ai/`) in strict L4 observe-only mode to map screens, UX flows, inferred data model, business rules, AI provenance mechanics, production barriers, and parity against `slr-engine`. |
| Requested by | `slr-engine` competitive intelligence & clean-room upgrade planning (`ORIGINAL_REQUEST.md`) |
| Scope | Complete lifecycle: pricing & GDPR terms, onboarding (`Demo Asthma Review`), PubMed/OpenAlex/ERIC/RIS & `Save to Silvi` Chrome extension import, auto-deduplication, bulk & explicit-criteria AI screening, owner-only AI suggestion gating, configurable blinding, embedded PDF viewer + highlighted Text/Numeric/Category AI extraction, RoB2/AMSTAR2/NOS critical appraisal, and in-app Analysis tables/plots/exports. |
| Out of scope | Creating `app.silvi.ai` accounts, logging in, extracting proprietary Framer/SPA JS bundle internals, or using vendor marketing testimonials as user reviews. |
| Clone target market | Local-first Windows academic SLR teams and SWT302 researchers (`slr-engine` target users). |
| Priorities | P1: Highlighted-PDF-grounded AI extraction & explicit-criteria AI screening; P2: OpenAlex/PubMed/ERIC direct import + bulk abstract screening; P3: RoB2/AMSTAR2/NOS signaling-question appraisal; P4: Configurable blinding & task assignment; P5: In-app Analysis tables/plots. |
| Mode | Unattended L4 observe-only (`silvi.ai` public docs, pricing, terms, news, comparison guides) |
| Environment level | L4 (observe-only; zero account creation, zero writes) |
| Write authorization | None — strictly read-only public observation (`SPEC.md` §3.3). |
| KB language | English |
| Terms of service | https://silvi.ai/terms-of-service (§5 Intellectual Property: all content, design, features, and underlying code are IP of Silvi ApS and may not be reproduced, copied, or redistributed without permission; governed by Danish law & GDPR; does not collect/use content from non-public uploaded full-text PDFs `[doc SRC-002]`). |
