# S-003: PDF Copilot & Math Snipper

- **Route**: `/copilot` `[doc SRC-005]`
- **Purpose**: Side-by-side interactive PDF viewer allowing users to highlight passages or draw bounding boxes around math equations, algorithms, and tables for instant multilingual explanation `[doc SRC-005]` `[doc SRC-017]`.
- **Features**: `F-006`, `F-007`, `F-008`
- **Components**: `C-001`, `C-003`, `C-006`, `C-008`
- **Key Elements**:
  - Split-pane PDF canvas + AI chat sidebar (`C-003`) `[doc SRC-005]` `[doc SRC-017]`.
  - Bounding-box **math/table snip tool** explaining equations and tables (`R-008`, `[inf] Q-006`) `[doc SRC-005]` `[doc SRC-017]`.
  - Paywalled full-text fallback prompt (`C-008`) directing users to connect their institutional university library (`R-009`) `[doc SRC-016]`.
- **Flows**: `FL-002`
- **Rules**: `R-007`, `R-008`, `R-009`

## Not tested
Live equation LaTeX rendering accuracy (`Q-006`) and large scanned PDF latency were not tested under L4 rules.
