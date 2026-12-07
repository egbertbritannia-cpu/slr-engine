# Topic: AI, Active Learning & Provenance Mechanics
Features: F-006, F-010, F-011, F-014 · Status: draft

## Summary
1. **`ARCTIC` Priority Screening (`F-006`)**: Reorders unscreened records dynamically (`Likely Includes First`) using project description, search criteria, and human decisions (`[doc SRC-005]`, `[doc SRC-006]`). Validated in Johns Hopkins / KDIGO 2024 (95% estimated recall stop -> `0.98` sensitivity, `[doc SRC-004]`), though reviewers in `PMC13821834` criticized its black-box ordering (`[doc SRC-013]`).
2. **Support-Gated `Ask AI` (`F-010`)**: Users configure `Enable AI Query` prompts per RoB/Extraction question, **then must contact Support with their project number** to run the batch; outputs export separately under `AI Responses` (`[doc SRC-010]`, `[doc SRC-011]`).
3. **`Study Selection AI` (`F-011`)**: Generates draft manuscript narrative summarizing PRISMA 2020 screening counts (`[doc SRC-011]`).

## Not tested
- Underlying `ARCTIC` ML architecture (`Q-003`) and `Ask AI` LLM verbatim quote verification enforcement (`Q-007`).
