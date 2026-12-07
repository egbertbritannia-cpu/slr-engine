# S-007: AI Detector & Paraphraser Studio

- **Route**: `/ai-detector` `[doc SRC-007]`
- **Purpose**: Bundled manuscript check suite running AI-text detection alongside academic paraphrasing and `"Humanizer"` rewriting (`Premium+`) `[doc SRC-002]` `[doc SRC-007]`.
- **Features**: `F-018`
- **Components**: `C-001`
- **Key Elements**:
  - Text paste / file upload input returning segment-level AI likelihood flags (`R-017`) `[doc SRC-007]`.
  - Tone-preserving Paraphraser & Humanizer rewriter `[doc SRC-002]` `[doc SRC-007]`.
- **Rules**: `R-017`

## Not tested
Live false-positive rate of the AI Detector (`68f6d37c...` cites parity issues vs GPTZero) was not benchmarked interactively.
