# Topic: Living Reviews, Nest Versioning & Usage Rights
Features: F-001, F-003, F-020, F-023 · Status: L4-doc-reconstructed

## Summary
Nested Knowledge solves the tension between continuous living updates and publication reproducibility via scheduled API searches (`S-005`), `Nest Versions` (`S-014`), and an organization-level `Usage Rights` copyright compliance matrix (`S-003`) [doc SRC-008], [doc SRC-009], [doc SRC-023].

## Behavior
1. **Living Search Pipeline**: Scheduled searches (`PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, `OpenAlex`, org `Embase`) automatically pull new records, deduplicate against the Nest, queue new items in Screening, and email Owners/Admins [doc SRC-009], [doc SRC-010].
2. **Version Pinning (`R-025`)**: Admins save point-in-time `Nest Versions` and can pin `Synthesis` (`S-013`) to a specific historical version while `AutoLit` keeps ingesting and screening new papers, or click `Restore Copy` to fork a frozen Nest [doc SRC-008].
3. **Granular Publisher `Usage Rights` (`R-026`)**: Separates `Abstract` rights (per search engine: `Unrestricted`/`Grant`/`Deny`) from `Full Text` rights (per journal ISSN: `Print`, `Digital Use`, `AI/ML Use`, `Reactive Share`, synced via CCC RightFind or uploaded CSV). Enabling Full-Text enforcement blocks AI on both `Deny` and uncatalogued (`Unknown`) ISSNs [doc SRC-023].

## Rules
- R-001, R-002, R-003, R-025, R-026

## Not tested
- Exact UX when `Usage Rights` enforcement is enabled mid-project (`Q-007`) (L4 observe-only).
