# API and Network Surface: Nested Knowledge

L4 observe-only: Nested Knowledge's external interoperability centers on inbound automated search APIs, commercial Embase/RightFind integrations, and file/embed outputs [doc SRC-009], [doc SRC-010], [doc SRC-023], [doc SRC-027], [inf] Q-001.

| Surface | Mechanism | Direction | Notes | Source |
|---|---|---|---|---|
| Built-in Automatic Search APIs | `PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, `OpenAlex` | Inbound (Scheduled) | Supports MeSH query translation (`PubMed`/`Embase`) | [doc SRC-009] |
| Elsevier Embase API | Org-level `API Key` + manual `Institutional Token` | Inbound + Sync | `Embase Sync` enriches missing metadata in bulk | [doc SRC-010] |
| CCC RightFind | Org-level rights sync | Inbound | Auto-populates `Print`, `Digital Use`, `AI/ML Use`, `Reactive Sharing` by ISSN | [doc SRC-023] |
| Unpaywall & Bibliomine | Bulk OA full-text import / `Cermine` + PubMed/CrossRef | Inbound | Pulls OA PDFs from Study Inspector bulk actions | [doc SRC-011], [doc SRC-027] |
| Synthesis Embeds & QR | Public/Protected iframe embeds + QR codes | Outbound | Sunburst/PRISMA embeddable; Dendrogram not embeddable | [doc SRC-012], [doc SRC-016] |
| Exports | Spreadsheet (`CSV`), `RIS`, `PDFs`, `PNG`/`TIFF`/`JPEG` (1200 DPI) | Outbound | Retained read/export access post-cancellation | [doc SRC-012], [doc SRC-022], [doc SRC-027] |
