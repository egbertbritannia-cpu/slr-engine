# C-004 Highlight-Anchored PDF Viewer & Tag Sidebar
Product name: `Silvi SPA` · Used in: S-007, S-008, S-009 · Status: draft

## Anatomy
Embedded PDF viewer paired with right tag column; highlighting PDF text pops up the Tags menu (`Enter` to bind), and clicking an AI tag jumps directly to the highlighted paragraph for `Approve`/delete (`[doc SRC-009]`, `[doc SRC-010]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Light minimal workspace with color-coded tag pills | [doc SRC-009] |
| AI Suggestion | Black AI badge in abstract corner; pending `Approve` state in right extraction sidebar | [doc SRC-008], [doc SRC-010] |

## Not tested
- Exact React/design-system tokens and keyboard accessibility inside `app.silvi.ai` (`Q-001`).
