# C-002 Research Question Refinement & Smart Config Modal
Product name: Smart Config / Research Question Refinement · Used in: S-005, S-007, S-009 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Question Input & Chatbot | Pre-fills research question across stages (`Smart Search`, `Smart Config`, `Core/Adaptive Smart Tags`, `SMAE`) with iterative clarifying prompts | [doc SRC-001], [doc SRC-004], [doc SRC-005] |
| 2 | Output Preview | Generates 3 Boolean query sizes (`Smart Search`), screening criteria (`Smart Config`), or tag hierarchy (`Core`/`Smart Config`) | [doc SRC-001], [doc SRC-024] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Too Broad | Prompts follow-up demographic/outcome refinement questions | [doc SRC-001], [doc SRC-024] |

## Not tested
- Exact prompt turn limits inside refinement modal (L4 observe-only).
