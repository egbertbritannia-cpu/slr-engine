# S-005 ResearchPilot AI Assistant Panel

Drawer/modal suite hosting Rayyan's 5 GenAI modes, gated to Business/Academic and Enterprise plans except Help Center Mode (`[doc SRC-001]`, `[doc SRC-003]`).

## Visible Controls
- **AI Reviewer**: Toggle AI agent as virtual team member adhering to `is_blind`, status tracker (`Pending -> In Progress -> Finished`), model selector (`ai_model_name`, e.g., `gpt-4.1-mini`, gated by `ai_screener_model_change` flag) `[doc SRC-003]`, `[doc SRC-005]`
- **AI Analyzer**: On-demand Include/Exclude suggestion card with rationale note and Accept / Delete buttons `[doc SRC-003]`
- **Chat with Your Data**: Corpus loader (all or filtered), relevance threshold slider (`0` to `1`), Q&A mode settings, session reset `[doc SRC-003]`
- **Help Center Mode**: Free multilingual Q&A bot linking to Rayyan Help Center articles `[doc SRC-003]`

## Uses Components
- `C-003`

## Not tested
- Exact token/article caps per billing cycle and full enumeration of `LlmBotsLoader::SUPPORTED_MODELS` (`Q-004`).
