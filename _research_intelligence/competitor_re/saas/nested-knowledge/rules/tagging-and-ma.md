# Rules: Tagging, Smart Tags & Meta-Analytical Extraction

### R-015 Tag Hierarchy supports qualitative Standard/Form tags alongside quantitative Data Elements
- Given a Nest's `Tag Hierarchy` (`S-009`)
- When configuring extraction items
- Then nodes support `Standard` tags, `Form-based` questions (`Single Apply`, `Single Select`, `Multiple Select`), `Intervention` arms, and yellow `Data Elements` (`Continuous`, `Dichotomous`, `Categorical`), all toggleable between `Recommend` and auto-`Apply` under `Core Smart Tags`
- Evidence: [doc SRC-024], [doc SRC-027]
- Feature: F-011, F-012 · Screen: S-009

### R-016 Adaptive Smart Tags enforce 250k/50k question caps and support High Fidelity visual mode
- Given an Enterprise Nest in `S-009`
- When generating `Adaptive Smart Tags` (AST)
- Then limits are enforced by total tag questions (`250,000` abstract questions; `50,000` full-text questions), optional `High Fidelity Mode` parses tables/figures/diagrams (1-5+ min/study), and `Apply` writes directly to Synthesis without human review whereas `Recommend` queues suggestions in `Tagging`
- Evidence: [doc SRC-004]
- Feature: F-012 · Screen: S-009

### R-017 Disabling Smart Tags in Nest Settings hides all CST and AST recommendations
- Given `Smart Tags` is toggled off in `S-014` Nest Settings
- When reviewers open `S-009` or `S-010`
- Then `Core` and `Adaptive` generation controls are disabled and existing tag recommendations are hidden from reviewers
- Evidence: [doc SRC-004], [doc SRC-024]
- Feature: F-012 · Screen: S-009

### R-018 Smart MA Extraction operates strictly on full-text tables for fewer than 30 included studies
- Given `MA Extraction` is toggled on in `S-014`
- When triggering `Smart MA Extraction` (`S-010`)
- Then studies must be included at Final Screening, possess uploaded full-text PDFs containing tabular data (text-only numeric values are ignored), and total `< 30` included studies
- Evidence: [doc SRC-005]
- Feature: F-013 · Screen: S-010
