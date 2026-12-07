# Topic: Living Reviews & Publisher Copyright Boundaries
Features: F-011, F-019, F-024 · Status: L4-doc-reconstructed

## Summary
Laser AI supports ongoing Living Systematic Reviews via incremental RIS batch ingestion and versioned instructions/DEFs while enforcing strict publisher license and FedRAMP/SOC 2 isolation boundaries [doc SRC-002], [doc SRC-008], [doc SRC-009], [doc SRC-014].

## Behavior
1. **Incremental Living Review Updates**: Teams upload new RIS batches to existing projects (`S-005`) and re-run SuperDeduper (`S-006`). To protect in-flight audit integrity, `Mark as duplicate` is disabled for references already serving as primaries in active screening (`R-006`) [doc SRC-002].
2. **Instruction & DEF Versioning**: Updates to screening instructions reprocess only unstarted tasks (`R-010`), while DEF updates (`v1.9.0`) preserve existing group-level arm/outcome links and retain earlier form previews [doc SRC-014].
3. **Security-Isolated PDF Ingestion**: Rather than server-side scraping behind institutional proxies, Laser AI links users out to OpenAlex or Article Galaxy (`S-009`) and requires manual upload back into the FedRAMP LI-SaaS / SOC 2 / ISO 27001 enclave [doc SRC-008].
4. **Copyright & TDM License Tiering**: Documentation explicitly distinguishes copyright exceptions from publisher subscription contracts (`SRC-009`), advising users to disable AI features on articles whose publisher licenses prohibit AI processing while still supporting manual storage and extraction [doc SRC-009].

## Rules
- R-006, R-010, R-015, R-018, R-026

## Not tested
- Automated recurring database search polling vs manual RIS re-import (`Q-005`) (L4 observe-only).
