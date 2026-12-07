# Production barriers: Covidence

Clone target market: see `00-charter.md`.
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Institutional & Cochrane distribution moat | moat | high | F-016 | Multi-year |
| BR-002 | Licensed EPPI-Centre ML & Cochrane RCT classifier | IP / partner | adds lead time | F-005, F-006 | Months |
| BR-003 | Publisher paywalled full-text PDF access | licensing / content | blocks feature | F-008 | External subscriptions |
| BR-004 | Terms of Service anti-competitive reverse-engineering clause | legal / ToS | governs research | F-001 | Immediate |

### BR-001 Institutional library sales and Cochrane partnership moat
- Category: network / distribution moat
- Blocks: F-016
- Gatekeeper: University libraries & Cochrane Collaboration
- Severity: moat
- Market weight: high (students rely on free university licenses; `$339/yr` individual tier causes churn)
- What it takes: Campus-wide procurement contracts and official Cochrane/RevMan interoperability
- Lead time and cost: Multi-year sales cycles `[doc SRC-001]`, `[doc SRC-015]`
- Mitigation: `slr-engine` targets local-first zero-subscription Windows/academic use directly, bypassing institutional paywalls
- Evidence: [doc SRC-001]

### BR-002 Proprietary EPPI-Centre active learning & Cochrane RCT classifier integration
- Category: third-party ML model IP
- Blocks: F-005, F-006
- Gatekeeper: EPPI-Centre / Cochrane
- Severity: adds lead time
- Market weight: medium-high in biomedical RCT reviews
- What it takes: Licensing or clean-room training of an open-weight RCT classifier and active learning ranker
- Lead time and cost: Weeks-months for clean-room training/validation `[doc SRC-008]`, `[doc SRC-009]`
- Mitigation: `slr-engine` already has clean-room TF-IDF/LR active learning (`active_learning.py`) and local Ollama criteria screening (`automation.py`)
- Evidence: [doc SRC-008], [doc SRC-009]

### BR-003 Publisher paywalled PDFs & DRM protection
- Category: publisher copyright & content access
- Blocks: F-008
- Gatekeeper: Elsevier, Springer, Wiley, institutional proxies
- Severity: blocks feature (automated full-text fetch for non-OA papers)
- Market weight: high
- What it takes: Institutional link resolvers / EndNote / Zotero authenticated PDF downloads
- Lead time and cost: Per-user university subscriptions `[doc SRC-005]`
- Mitigation: Support OA fetch (`Unpaywall`/OpenAlex) + clean local PDF folder/Zotero/EndNote batch match
- Evidence: [doc SRC-005]

### BR-004 Covidence Terms of Use prohibition on competitive building
- Category: contractual ToS restriction
- Blocks: F-001
- Gatekeeper: Veritas Health Innovation Ltd
- Severity: moat
- Market weight: governance constraint
- What it takes: Strict clean-room L4 public-source-only analysis; zero account creation or asset copying
- Lead time and cost: Ongoing legal compliance `[doc SRC-002]`
- Mitigation: All findings derived strictly from public docs and academic literature (`[doc SRC-002]`)
- Evidence: [doc SRC-002]
