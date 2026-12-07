# API and Network Surface: Laser AI

L4 observe-only notice: Laser AI does not publish an open customer REST API specification on `help.laser.ai` or `www.laser.ai` [inf] Q-001. Interoperability documented in public help articles occurs via:

| Surface | Mechanism | Direction | Notes | Source |
|---|---|---|---|---|
| Bibliographic Import | `.ris` / `.txt` (RIS) upload | Inbound | Batch tracked; batch delete locked post-distribution | [doc SRC-016] |
| External PDF Lookup | Outbound OpenAlex link & Article Galaxy manual workflow | Outbound link + Manual upload | Network-isolated per FedRAMP LI-SaaS / SOC 2 / ISO 27001 boundary | [doc SRC-008] |
| Extraction & Analysis Export | CSV (`Simplified`, `Statistical`, `Flexible Extraction Analysis`) | Outbound | Filterable by QA status, year, reference, form version | [doc SRC-018], [doc SRC-024] |
| Controlled Vocabularies | Import / Export file | Bidirectional | Managed at Org level by Admin/Owner/Data Manager | [doc SRC-021] |
| PRISMA & Reports | SVG / JPG (PRISMA), DOCX / PDF (Reports) | Outbound | Auto-recalculates duplicates from DB counts | [doc SRC-010], [doc SRC-011] |
| Enterprise Custom Integrations | Custom development / API support on Enterprise plans | Custom | Rated in Capterra metadata; unverified endpoint shapes | [doc SRC-027], [inf] Q-001 |
