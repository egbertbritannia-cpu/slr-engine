# Topic: AI, Active Learning & Provenance Mechanics
Features: F-006, F-009, F-011 · Status: draft

## Summary
Silvi AI demonstrates two strong human-gated provenance patterns directly aligned with `slr-engine`'s core invariants:
1. **Explicit-Criteria AI Screening (`F-006`, `R-004`–`R-006`)**: Requires `>=1` include + `>=1` exclude seed plus natural-language descriptions per exclusion criterion, surfacing predictions as non-binding `Suggestions` requiring explicit owner `Use AI decisions` bulk approval (`[doc SRC-008]`, `[doc SRC-014]`, `[doc SRC-015]`).
2. **Paragraph-Jump PDF Grounding (`F-009`, `R-010`)**: `Let AI extract` proposes values for `Text`/`Numeric`/`Category` tags; clicking any extracted value jumps straight to the highlighted source paragraph in the PDF viewer before the human clicks `Approve` (`[doc SRC-010]`, `[doc SRC-014]`).
3. **Critical Appraisal AI (`F-011`, `R-011`)**: `RoB2`, `AMSTAR2`, and `NOS` signaling questions receive 1-click AI suggestions paired with rationale and highlighted PDF passages, gated by human approval (`[doc SRC-012]`).

## Not tested
- Underlying LLM vendor/prompt templates (`Q-003`), PDF OCR accuracy on scanned documents (`Q-008`), and independent recall/precision benchmarks (`Q-012`).
