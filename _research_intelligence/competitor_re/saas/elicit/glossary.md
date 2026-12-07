# Glossary — Elicit

- **Systematic Review Workflow (`SR`)**: Guided 6-stage review pipeline (`Setup -> Gather -> Abstract Screening -> Full-Text Screening -> Extraction -> Research Report`) `[doc SRC-004]`.
- **Research Report**: Automated multi-step synthesis workflow that searches literature, screens top hits, extracts structured table columns, and writes an inline-cited synthesis (`POST /sessions/reports`) `[doc SRC-003]` `[doc SRC-014]`.
- **Research Agent**: Open-ended conversational and tool-using research workspace supporting Library-first retrieval, file uploads (`POST /files`), Skills, cursor-based event streaming (`GET /sessions/agents/{id}/events`), and downloadable artifacts (`POST /sessions/agents`) `[doc SRC-003]` `[doc SRC-015]`.
- **Routine**: Scheduled daily or weekly recurring Research Agent execution in a target IANA timezone (`POST /routines`), producing `RoutineRun` outputs `[doc SRC-003]` `[doc SRC-018]`.
- **Skill (`SKILL.md`)**: Reusable user-authored or library prompt/instruction bundle invoked inside Research Agent sessions (`PublicAgentSessionSkill`) `[doc SRC-003]` `[doc SRC-017]`.
- **Library & Collection**: Persistent cloud repository of uploaded PDFs, Zotero imports, and saved search papers (`LibrarySource`), grouped into shareable `LibraryCollection` folders with 30-day soft-delete trash `[doc SRC-003]` `[doc SRC-022]`.
- **Project**: Collaborative workspace container (`Project`) holding uploaded context files, attached sessions, summaries (`ProjectSummary`), and role-based shares (`owner`, `writer`, `reader`) `[doc SRC-003]` `[doc SRC-019]`.
- **Premium PDF Parsing**: Opt-in heavier document-parsing pipeline applied on PDF ingest that consumes monthly usage credits `[doc SRC-012]` `[doc SRC-022]`.
- **Elicit Browser Extension**: Chrome/Edge extension that fetches institutional/paywalled PDFs locally using active university/EZProxy browser logins without sending credentials to Elicit `[doc SRC-024]`.
- **MCP Server**: Remote Model Context Protocol endpoint (`https://elicit.com/api/mcp`) with OAuth 2.0 discovery exposing Elicit tools to Claude Desktop and external AI clients `[doc SRC-003]` `[doc SRC-011]`.
- **Quota Pause (`pausedForInsufficientQuota`)**: Non-destructive async suspension state triggered when monthly credits or org weekly spend limits exhaust mid-session, resumable via `POST /sessions/{sessionId}/resume` `[doc SRC-003]`.
