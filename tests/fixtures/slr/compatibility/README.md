# Frozen ai.17 compatibility workspace

Created before module migration from runtime commit `39e700552e51214370028800d04b00c635ba8389`.

Contains synthetic data only: one approved protocol, one pending OpenAlex page and one frozen snapshot. No API keys, real papers or PDF files. Hash and expected IDs/schema/content are in expected.json.

Generated with core.store/create_project, workflow.protocol/save_draft/approve_protocol, workflow.discovery/start_openalex_search, workflow.snapshot/create_snapshot and core.backup/backup. Generator preserved in the local structure acceptance evidence. Do not regenerate this fixture with the reorganized implementation.
