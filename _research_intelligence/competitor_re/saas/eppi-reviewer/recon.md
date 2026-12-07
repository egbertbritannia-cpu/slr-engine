# Recon: EPPI-Reviewer

## Product Overview & Positioning
EPPI-Reviewer is developed and operated as a not-for-profit service by the EPPI-Centre at the UCL Institute of Education, London (`[doc SRC-001]`). Unlike lightweight screening tools (Rayyan, Covidence), EPPI-Reviewer is an end-to-end research workbench spanning living OpenAlex search surveillance, deduplication, hierarchical coding & line-by-line PDF qualitative synthesis, active learning Priority Screening + statistical Stopping Criteria, LLM automated coding, built-in **R meta-analysis**, and interactive **Evidence Gap Maps (`EPPI-Mapper` / `EPPI Visualiser`)** (`[doc SRC-003]`, `[doc SRC-004]`, `[doc SRC-011]`).

## Pricing & Modular Metering
- **User Subscription (£10/month + 20% UK VAT)**: Grants platform access and **unlimited non-shareable (single-user) reviews** (`[doc SRC-001]`).
- **Shareable Review Subscription (£35/month per review + 20% UK VAT)**: Required whenever >1 user collaborates in a review; every collaborator must hold an active £10/mo account (`[doc SRC-001]`).
- **Expiration & Invoicing**: Expired accounts/reviews revert immediately to **read-only access** (preserved in Account Manager until extended); invoiced purchases require `£100` minimum and add a `£25` admin surcharge under `£500`; 1-month free trial available (`[doc SRC-001]`, `[doc SRC-003]`).

## Architecture & Operational Insights (Clean-Room Public Summary)
- **Web Stack Evolution**: Evolved from Silverlight (`ER4`, which caused severe browser friction `[doc SRC-009]`) to Angular `EPPI-Reviewer Web` (`ER6` / `ER-Web-API`) backed by .NET/CSLA business objects and dual SQL Server databases (`Reviewer` + `ReviewerAdmin`), plus `Account Manager`, `EPPI-Mapper`, and `EPPI Visualiser` (`[doc SRC-008]`).
- **Azure SQL Performance Postmortem**: In 2023-2025, migrating to `Azure SQL Managed Instance` caused severe disk-IO throttling during deduplication and automated backups (plus clustered 14-20 min stalls), forcing a rollback to dedicated SQL Virtual Machines (`[doc SRC-006]`).
- **API Rate-Limiting & EU Data Residency**: V6.18.1.0 (July 2026) introduced rate-limiting across EPPI-Reviewer and EPPI Visualiser APIs (`[doc SRC-004]`), while Security docs commit all primary and double-encrypted backup data strictly to Azure West Europe (Netherlands) and North Europe (Ireland) (`[doc SRC-002]`).
