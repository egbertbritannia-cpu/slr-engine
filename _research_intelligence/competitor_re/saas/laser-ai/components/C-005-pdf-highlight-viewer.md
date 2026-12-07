# C-005 Side-by-Side PDF Viewer with Flashing Passage Highlights
Product name: PDF Viewer · Used in: S-010, S-012 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Document Canvas | Multi-page PDF renderer with underlined/highlighted evidence spans | [doc SRC-005], [doc SRC-014] |
| 2 | Table Overlay | Detected table bounding boxes, rows, columns, and cells for human-to-DEF mapping | [doc SRC-006], [doc SRC-012] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Focused Highlight | Clicking an AI extraction suggestion scrolls to PDF span and briefly flashes highlight | [doc SRC-014] |

## Not tested
- Underlying PDF rendering library (PDF.js vs custom), zoom controls, and scanned-PDF behavior (L4 observe-only).
