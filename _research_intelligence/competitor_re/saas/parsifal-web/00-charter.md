# Charter: Parsifal (Web Flow)
Date: 2026-12-06

| Item | Value |
|---|---|
| Goal | Reverse-engineer the live Parsifal web SaaS (`https://parsif.al/`, v2.2.1) in strict L4 observe-only mode — focusing on hosted UX, 3-phase SLR workflow, hosted operational failures, and verbatim user feedback — complementing M1's `vitorfs/parsifal` source teardown. |
| Requested by | `slr-engine` competitive intelligence & clean-room upgrade planning (`ORIGINAL_REQUEST.md`) |
| Scope | Hosted web UX across Landing/Auth, Review Planning (Protocol, PICOC, Keywords/Synonyms, Search String, QA Checklist, Data Extraction Form), Conducting (Search/BibTeX Import, Dedup, Study Selection, QA Scoring, Data Extraction), Reporting (`.docx` & Excel export), Collaboration (`Manage Access`, `Transfer Ownership`), and hosted reliability (`parsif.al` issues). |
| Out of scope | Local self-hosting deployment setup, reading/copying GPL/source code directly into deliverables (clean-room license firewall), creating accounts, or logging into `parsif.al`. |
| Clone target market | Local-first Windows academic SLR researchers and software-engineering / SWT302 student teams (`slr-engine` target users). |
| Priorities | P1: PICOC protocol structuring & typed Data Extraction forms; P2: BibTeX import/paste, dedup & weighted QA cutoff scoring; P3: `.docx`/Excel exports; P4: Co-author invitation & ownership transfer; P5: Hosted stability & data safety gaps to avoid. |
| Mode | Unattended L4 observe-only (`parsif.al` public pages, official help/blog, GitHub public issue tracker, peer-reviewed evaluation) |
| Environment level | L4 (observe-only; zero account creation, zero writes) |
| Write authorization | None — strictly read-only public observation (`SPEC.md` §3.3). |
| KB language | English |
| Terms of service | `https://parsif.al/about/` and `https://github.com/vitorfs/parsifal/issues/49` — No dedicated SaaS Terms URL is published on `parsif.al` (`[doc SRC-001]`, `[inf] Q-001`); hosted service runs `v2.2.1` (`© 2021 Simple Complex`), with user-submitted GitHub issue tracker clarifying open-source licensing (`#49`). |
