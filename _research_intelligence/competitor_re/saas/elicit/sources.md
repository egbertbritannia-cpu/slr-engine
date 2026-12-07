# Sources

All claims in this dossier are restricted to **L4 Observe-Only** public primary and secondary sources. Zero accounts were created, zero login/paywall boundaries were bypassed, and zero unverified claims are presented as fact.

| ID | Type | URL / Reference | Captured | Notes |
| --- | --- | --- | --- | --- |
| SRC-001 | Vendor Product | https://elicit.com/ | 2026-12-06 | Elicit homepage and workflow positioning (Ought / Elicit Research Inc.) |
| SRC-002 | Pricing & Limits | https://elicit.com/pricing | 2026-12-06 | Basic, Plus ($11/mo annual), Pro ($39/$49), Scale ($89/$229), Enterprise tiers; paper & column caps; $100 extra usage increments |
| SRC-003 | OpenAPI 3.1 Spec | https://elicit.com/api/v2/openapi.json | 2026-12-06 | Elicit API v2.0.0 OpenAPI 3.1.0 specification (48 paths, 78 schemas, error envelopes, rate & quota semantics) via docs.elicit.com |
| SRC-004 | Official Docs | https://support.elicit.com/en/articles/14759154-systematic-reviews-in-elicit | 2026-12-06 | Systematic Reviews 6-stage workflow (Setup, Gather, Abstract Screen, Full-Text Screen, Extract, Report) |
| SRC-005 | Official Docs | https://support.elicit.com/en/articles/14759157-full-text-screening-in-elicit-systematic-reviews | 2026-12-06 | Full-text screening stage, separate criteria definition, quote-backed criterion evaluation |
| SRC-006 | Official Docs | https://support.elicit.com/en/articles/14758182-advanced-search-gathering-for-systematic-reviews | 2026-12-06 | Multi-tab Gather workflow (Question Search, Keyword/Boolean Search, ClinicalTrials.gov, Library/RIS/BibTeX upload) |
| SRC-007 | Official Docs | https://support.elicit.com/en/articles/14744247-smart-de-duplication-in-your-library | 2026-12-06 | Smart deduplication via Elicit ID, DOI, and semantic/title similarity |
| SRC-008 | Official Docs | https://support.elicit.com/en/articles/14757979-elicit-s-reliability-does-elicit-run-the-same-risk-of-hallucination-as-other-ai-tools | 2026-12-06 | Reliability design: citation grounding, direct quotes, source hyperlinks, process supervision |
| SRC-009 | Official Docs | https://support.elicit.com/en/articles/14758043-privacy-for-uploaded-papers | 2026-12-06 | Privacy and retention rules for uploaded PDFs; Enterprise zero-training default |
| SRC-010 | Official Docs | https://support.elicit.com/en/articles/14757400-elicit-s-api | 2026-12-06 | API availability (Pro+), search, reports, systematic reviews, and agent endpoints |
| SRC-011 | Official Docs | https://support.elicit.com/en/articles/14757404-use-elicit-via-mcp-server | 2026-12-06 | Remote MCP server (`https://elicit.com/api/mcp`) and OAuth 2.0 discovery |
| SRC-012 | Official Docs | https://support.elicit.com/en/articles/15646622-usage-limits-in-elicit | 2026-12-06 | Unified monthly usage credit pool; Premium PDF parsing usage draw |
| SRC-013 | Official Docs | https://support.elicit.com/en/articles/14823097-changelog | 2026-12-06 | Feature timeline covering SR workflow, Research Agent, Routines, Skills, API v2 |
| SRC-014 | Official Docs | https://support.elicit.com/en/articles/14756862-get-a-research-report-to-generate-in-depth-answers-automatically-in-elicit | 2026-12-06 | Standalone Research Reports workflow and source caps |
| SRC-015 | Official Docs | https://support.elicit.com/en/articles/14756886-elicit-s-research-agent | 2026-12-06 | Interactive Research Agent sessions, artifacts, files, and Library-first retrieval |
| SRC-016 | Official Docs | https://support.elicit.com/en/articles/14758189-export-your-data-from-elicit | 2026-12-06 | Export formats: CSV, XLSX, RIS, BIB, PDF, DOCX, TXT |
| SRC-017 | Official Docs | https://support.elicit.com/en/articles/16647708-skills-in-elicit | 2026-12-06 | Reusable agent instruction packages (`SKILL.md` / `PublicAgentSessionSkill`) |
| SRC-018 | Official Docs | https://support.elicit.com/en/articles/17220392-routines-in-elicit | 2026-12-06 | Scheduled daily/weekly recurring Research Agent runs in user timezone |
| SRC-019 | Official Docs | https://support.elicit.com/en/articles/15805744-elicit-projects | 2026-12-06 | Shared research Projects, uploaded context files, project summaries, RBAC |
| SRC-020 | Official Docs | https://support.elicit.com/en/articles/14757928-elicit-s-limitations | 2026-12-06 | Vendor-disclosed limitations on corpus coverage, non-determinism, and quantitative synthesis |
| SRC-021 | Official Docs | https://support.elicit.com/en/articles/14758040-elicit-s-source-for-papers | 2026-12-06 | ~138M deduplicated paper corpus sourced from Semantic Scholar (200M+), OpenAlex (243M), PubMed (33M+), ClinicalTrials.gov (545k); weekly refresh |
| SRC-022 | Official Docs | https://support.elicit.com/en/articles/14757550-elicit-s-library | 2026-12-06 | Paper Library, Zotero import, collections, tags, 30-day trash retention |
| SRC-023 | Official Docs | https://support.elicit.com/en/articles/14757916-why-does-elicit-provide-a-different-answer-when-i-ask-the-same-question-again | 2026-12-06 | LLM stochasticity, rolling model updates, and intentional query randomization |
| SRC-024 | Official Docs | https://support.elicit.com/en/articles/14759113-elicit-browser-extension | 2026-12-06 | Chrome/Edge Browser Extension for local institutional PDF fetch and EZProxy (+30pp full-text yield) |
| SRC-025 | Legal | https://elicit.com/operations/terms | 2026-12-06 | Elicit Terms of Service (updated 2023-09-12) |
| SRC-026 | Legal | https://elicit.com/operations/privacy | 2026-12-06 | Elicit Privacy Policy |
| SRC-027 | Vendor Repo & Eval | https://github.com/elicit/api-examples | 2026-12-06 | Official API examples (CLI/Slack/MCP/Claude skill) & BioASQ 5,486-question retrieval benchmark (`elicit/elicit-paper-search-eval`) |
| SRC-028 | Peer-Reviewed Paper | https://europepmc.org/article/PMC/PMC12483133 | 2026-12-06 | Independent 4-case SLR comparison (`doi:10.1002/cesm.70050`): Elicit Pro sensitivity 39.5% vs 94.5% traditional; precision 41.8% vs 7.55% |
| SRC-029 | Peer-Reviewed Preprint | https://doi.org/10.31222/osf.io/cyu3m_v1 | 2026-12-06 | 3-SLR comparative benchmark (Elicit sensitivity 33.3%, annotation accuracy 69.1%, RoB kappa=0.04, no meta-analysis) |
| SRC-030 | Peer-Reviewed Preprint | https://doi.org/10.64898/2026.10.02.26364621 | 2026-12-06 | Adjunct SLR replication: 158/5,285 search overlap, 85% helpful extraction info with sentence citations, 3.16h end-to-end |
| SRC-031 | Peer-Reviewed Preprint | https://doi.org/10.21203/rs.3.rs-9048478/v1 | 2026-12-06 | Rapid policy evidence synthesis evaluation using Elicit Pro |
| SRC-032 | Public Reviews | https://www.trustpilot.com/review/elicit.com | 2026-12-06 | 3 verbatim Trustpilot reviews (`6b0222cf...`, `6afed275...`, `6ae5dcae...`) |
| SRC-033 | Public Forum | https://news.ycombinator.com/item?id=34156055 | 2026-12-06 | Verbatim Hacker News practitioner observations (`34156055`, `34612875`, `35547593`, `38654072`, `40378104`, `46647648`) |
