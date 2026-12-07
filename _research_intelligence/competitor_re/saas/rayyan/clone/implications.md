# Product Implications for `slr-engine`

1. **Never inject unrequested default keywords**: Rayyan's default Include/Exclude keyword list annoyed evaluators in PMC6958795 (`[doc SRC-009]`). `slr-engine` should derive optional highlights strictly from the locked `protocol_versions` PICO terms.
2. **Adopt `SEARCH`/JSON body semantics locally via SQLite filters, avoid toggle hazards**: Rayyan's non-idempotent `POST /blind` caused race hazards documented in `rayyan-python-sdk` (`[doc SRC-005]`); `slr-engine` should always keep explicit target states (`blind=True/False`) and transactional SQLite updates.
3. **Zero paywalls on speed & reporting primitives**: Rayyan's most complained-about paywalls lock away PRISMA diagrams, hotkeys, bulk actions, and auto-dedup (`[doc SRC-001]`, `[doc SRC-013]`). Shipping all four free in `slr-engine` maximizes researcher switching value.
