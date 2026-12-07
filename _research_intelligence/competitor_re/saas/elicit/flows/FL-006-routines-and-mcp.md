# FL-006: Scheduled Routines & Remote MCP Automation

- **Goal**: Automate living literature monitoring via daily/weekly scheduled `Routines` (`S-011`) or external AI agent workflows via `https://elicit.com/api/mcp` `[doc SRC-003]` `[doc SRC-011]` `[doc SRC-018]`.
- **Screens**: `S-011` -> `S-008` -> `S-014`
- **Steps**:
  1. On `S-011` (or `POST /routines`), user defines prompt, schedule (`daily`/`weekly`), and explicit IANA timezone (`R-023`) `[doc SRC-003]` `[doc SRC-018]`.
  2. Scheduler fires automated Research Agent runs or manual `POST /routines/{id}/run`; overlapping invocations fail cleanly with `409 routine_run_already_pending` (`R-024`) `[doc SRC-003]`.
  3. External clients (Claude Desktop, CLI) discover OAuth via `https://elicit.com/api/mcp/.well-known/oauth-protected-resource` and call Search/Report/SR/Agent/Library/Project tools (`R-025`) `[doc SRC-003]` `[doc SRC-011]`.
  4. All polling and tool calls share the `100 req/min/IP` burst limit; excess requests trigger a 5-minute IP ban (`429`) (`R-025`) `[doc SRC-003]`.

## Not tested
Live OAuth 2.0 consent popup for Claude Desktop MCP and Routine email digest formatting were not exercised.
