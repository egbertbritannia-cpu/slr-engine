# S-008 CuratorCR & Smart Chat / MCP Workspace

Cross-study evidence repository (`CuratorCR`) and agentic LLM interface (`Smart Chat`) enabling evidence reuse across reviews and external LLM integration via Model Context Protocol (`MCP`) (`[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`).

## Visible Controls
- Connected CuratorCR repository browser (`GET /projects/{id}/curator-repositories`) `[doc SRC-005]`
- Validate & push extracted records/PDFs (`cur_export_options`, `repository` in `DataramaRequest`) `[doc SRC-001]`, `[doc SRC-005]`
- Smart Chat Q&A over validated evidence repository + MCP endpoint bridge `[doc SRC-003]`

## Uses Components
- `C-003`

## Not tested
- Published MCP server tool names and CuratorCR conflict merge rules (`Q-004`).
