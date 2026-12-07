# Charter: CADIMA
Date: 2026-12-06

| Item | Value |
|---|---|
| Goal | Reverse-engineer CADIMA (v3.0) in strict L4 observe-only mode to map screens, UX flows, inferred data model, business rules, production barriers, and parity against `slr-engine`. |
| Requested by | `slr-engine` competitive intelligence & clean-room upgrade planning (`ORIGINAL_REQUEST.md`) |
| Scope | End-to-end evidence synthesis workflow: account/terms gate, review setup & protocol builder, search logging & RIS upload, duplicate identification, Cohen's kappa pilot consistency check, multi-stage screening (Title/Abstract/Full-Text), study extraction, online/offline Excel data extraction, critical appraisal, PRISMA/XLSX/RIS export, and public Evidence Synthesis Database. |
| Out of scope | Creating accounts, logging in, modifying live or test reviews, animal feeding trials module (`/index.php/area/publicAnimalFeedingTrials`), and proprietary server source code. |
| Clone target market | Local-first Windows academic SLR researchers and university software-engineering / SWT302 teams (`slr-engine` target users). |
| Priorities | P1: Search/RIS/dedup & offline extraction round-trip; P2: Multi-stage screening, kappa consistency & study-vs-article separation; P3: Protocol compiler & PRISMA DOCX/XLSX export; P4: Team roles (`RC`/`RM`); P5: Public registry publishing. |
| Mode | Unattended L4 observe-only (public primary documentation, public HTML/DOM, peer-reviewed evaluations) |
| Environment level | L4 (observe-only; zero authenticated writes, zero account creation) |
| Write authorization | None — strictly read-only public observation (`SPEC.md` §3.3). |
| KB language | English |
| Terms of service | https://www.cadima.info/index.php/site/about and https://www.cadima.info/index.php/area/downloadFile?filename=CADIMA_terms_and_conditions.pdf — Copyright © 2012–2026 Julius Kühn-Institut (JKI); online documents/pages may only be copied/printed for private, scholarly, non-commercial use for information; explicit permission to cite and link (`[doc SRC-003]`, `[doc SRC-005]`). |
