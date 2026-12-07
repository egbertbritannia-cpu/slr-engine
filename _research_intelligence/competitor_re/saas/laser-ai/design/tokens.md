# Design Tokens: Laser AI

L4 observe-only: Exact CSS variables were not extracted via `tokens.js` because Laser AI (`app.laser.ai`) requires authentication (`S-001`) [inf] Q-006. Documented UI visual semantics from `help.laser.ai`:

- **Layout pattern**: Left sidebar stage/module rail (`C-001`), multi-pane Focus Mode (`C-003` — 3 columns: context/list, abstract/PDF center, decision/logic right), Reference List table + left Boolean filter drawer (`C-002`) [doc SRC-019], [doc SRC-026].
- **Semantic diff & highlight colors**:
  - SuperDeduper field diff highlights: `green` and `orange` light/dark backgrounds (field vs word-level differences) plus `✔` / `✖` match icons [doc SRC-002].
  - Focus Mode abstract formatting & customizable highlight colors (`Highlight Sets`) [doc SRC-019].
  - Data Extraction PDF provenance: underlined passages + brief flashing focus highlight when clicking an AI suggestion (`v1.8.0`) [doc SRC-005], [doc SRC-014].
- **Typography & density**: Table display density toggles (`compact`, `standard`, `relaxed`) in Extraction Summary [doc SRC-018], plus frozen vs horizontally scrollable columns in Flexible Extraction Analysis [doc SRC-014], [doc SRC-024].
