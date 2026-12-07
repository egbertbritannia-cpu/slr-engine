# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | AI screening `Suggestions` filter is strictly restricted to Project Owners (`"If you are not a project owner, you will not see these AI suggestions"`), limiting team AI workflows. | medium | Screening (`S-005`) | [doc SRC-015] |
| B-002 | AI screening, AI data extraction, and study assignment (`Assign to user`) are paywalled behind `Silvi Plus` (€19/mo–€55/mo). | medium | Pricing & AI (`S-001`, `S-005`, `S-007`) | [doc SRC-001], [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| B-003 | Documentation drift: multiple official docs (`deduplication`, `filters`, `risk-of-bias`) carry `"This guide is outdated and will be updated soon"` banners, and `risk-of-bias` doc predates the June 2026 `RoB2`/`AMSTAR2`/`NOS` release. | low | Docs (`S-001`) | [doc SRC-006], [doc SRC-012], [doc SRC-015] |
| B-004 | Missing abstracts or paywalled PDFs require manual DOI click-through, `Edit` paste, or Chrome extension + university proxy fallback. | medium | Import & Full Text (`S-004`, `S-007`) | [doc SRC-013], [doc SRC-014] |
| B-005 | Zero independent public user reviews on G2/Capterra/Trustpilot/Reddit/HN/PMC as of Dec 2026; external independent recall/precision benchmarks are not yet published. | medium | Market validation (`reviews.csv`) | [inf] Q-012 |

## Strengths
- **Click-to-Paragraph Verbatim Grounding (`F-009`, `S-007`)**: Every AI-extracted tag anchors directly to a highlighted paragraph inside the embedded PDF viewer, and researchers must explicitly click `Approve` (`[doc SRC-010]`, `[doc SRC-014]`).
- **Explicit-Criteria AI Screening with Minimal Seed (`F-006`)**: Requires only `1` include + `1` exclude seed plus natural-language descriptions per exclusion criterion (vs `25` in Covidence or `50` in Rayyan), with bulk preview + one-click exception removal (`[doc SRC-008]`, `[doc SRC-014]`).
- **Simultaneous Multi-Abstract `Bulk View` (`F-005`)**: Unlike list-only bulk actions, selecting multiple papers renders all selected abstracts side-by-side with keyword highlighting before bulk Include/Exclude (`[doc SRC-007]`, `[doc SRC-014]`).
- **Direct OpenAlex, PubMed & ERIC Fetch + `Save to Silvi` Browser Extension (`F-003`)**: Eliminates manual file export/upload steps for open databases (`[doc SRC-004]`, `[doc SRC-005]`).
- **Native RoB2 / AMSTAR2 / NOS Critical Appraisal (`F-011`)**: Supports official domain/signaling-question scoring rules with AI rationale + PDF highlight grounding (`[doc SRC-012]`).
