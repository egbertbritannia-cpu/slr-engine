# Laser AI — Reverse-Engineering Knowledge Base

L4 observe-only behavioral specification of **Laser AI** (`https://www.laser.ai/`, by Evidence Prime Inc.), prepared for clean-room competitive intelligence against `slr-engine`.

## Evidence Tags
- `[doc SRC-###]`: Public primary documentation, pricing, legal/DPA pages, or peer-reviewed validation literature listed in `sources.md`.
- `[obs EV-###]`: Direct browser/CLI capture logged in `evidence/index.csv` (none used in this L4 doc-only study).
- `[inf] Q-###`: Architectural or behavioral inference grounded in documented behavior, paired with an open verification question in `questions.md`.

## Reading Guide
- `00-charter.md` & `STATUS.md`: Scope, L4 constraints, and completion status.
- `recon.md`: High-level architecture, core loop, screens, flows, components, and sizing.
- `inventory/`: Feature tree (`features.md`), screen catalog (`screens.md`), and coverage matrix (`coverage.md`).
- `screens/`, `components/`, `flows/`: Detailed UX specifications (`S-001`..`S-014`, `C-001`..`C-008`, `FL-001`..`FL-006`).
- `rules/`: Given/When/Then behavioral rules (`R-001`..`R-026`).
- `data-model/`: Entities (`E-001`..`E-012`), Mermaid ERD (`erd.mmd`), SQL DDL (`schema.sql`), TypeScript interfaces (`types.ts`), and RBAC (`permissions.md`).
- `topics/`: Cross-cutting analyses including `ai-and-provenance.md`, `living-reviews-and-copyright.md`, and `hidden-writes.md`.
- `clone/`: Production barriers (`barriers.md`), PRD (`prd.md`), parity checklist (`parity.md`), and `slr-engine` implications (`implications.md`).
- `reviews.csv`, `feedback.md`, `fixes.md`, `features.csv`: Public user/evaluation evidence and `slr-engine` parity scoring.
