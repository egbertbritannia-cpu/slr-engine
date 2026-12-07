# S-009 PDF Management & Auto-Matching Hub
Features: F-011, F-012 · URL: `/projects/:id/pdfs` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Manages full-text PDF retrieval links (external OpenAlex OA & Article Galaxy email/browser fetch), batch PDF upload, automated filename-based PDF-to-reference matching (`AuthorName-Year-Title.pdf`, <=60 pages, text-based), manual matching resolution, and AI-generated references from unindexed PDFs [doc SRC-008], [doc SRC-012], [doc SRC-025].

## Entry points
- Project Dashboard (`S-004`) PDF panel, Reference details view, or Full-Text stage dashboard (`S-010`).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | External Retrieval Links | `Open PDF` (OpenAlex external tab), publisher purchase link, Article Galaxy request link | - | [doc SRC-008] |
| 2 | Batch Upload & Matcher | Drag-and-drop multi-PDF uploader, auto-match queue (`AuthorName-Year-Title.pdf`), manual link/replace controls | - | [doc SRC-012], [doc SRC-025] |
| 3 | AI-Generated Ref Queue | Draft bibliographic metadata extracted from orphan PDFs awaiting individual user approval | - | [doc SRC-012] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Typical | Upload properly named text PDFs | Matched files linked to references in deterministic order | [doc SRC-014], [doc SRC-025] |
| Error / Unmatched | PDF >60 pages, scanned image PDF, or non-matching filename | Unmatched status requiring manual matching | [doc SRC-025] |

## Rules
- R-015, R-016 [doc SRC-008], [doc SRC-025].

## Not tested
- Maximum batch upload file count/size and scanned-PDF OCR fallback (L4 observe-only).
