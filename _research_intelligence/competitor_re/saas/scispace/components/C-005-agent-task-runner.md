# C-005: Research Agent Task Runner & Parallel Tab Bar

- **Used on**: `S-001`, `S-005`, `S-008`, `S-011` `[doc SRC-002]` `[doc SRC-008]` `[doc SRC-010]`
- **Purpose**: Asynchronous streaming/polling task orchestrator running specialized agents (`Deep Research`, `SLR`, `Biomedical`, `Visual`) across up to `8` (`Advanced`) or `16` (`Max`) parallel chats `[doc SRC-002]` `[doc SRC-010]`.
- **State & Data**: Active agent ID, selected model tier (`Lite`/`Pro`/`Expert`/`Max Thinking`), credit burn state, streaming run status (`6a7b3c7a...`) `[doc SRC-002]` `[doc SRC-016]`.

## Not tested
Live task timeout/window-restart failure modes (`6a7b3c7a...`) and concurrency lock limits (`Q-001`) were not measured.
