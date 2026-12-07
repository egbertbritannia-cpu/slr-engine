# E-008: AgentTaskRun

- **Purpose**: Asynchronous or streaming execution of a specialized Agent (`Deep Research`, `SLR`, `Biomedical`, `Visual`, `Task API`) `[doc SRC-002]` `[doc SRC-008]` `[doc SRC-010]`.
- **Key Fields**:
  - `task_id` (`string`), `agent_type` (`string`), `model_tier` (`Lite | Pro | Expert | Max Thinking`), `status` (`running | completed | stalled | failed`) `[doc SRC-002]` `[doc SRC-016]`.
  - `credits_consumed` (`number`), `api_cost_usd` (`number | null`), `parallel_slot_index` (`integer`) `[doc SRC-002]` `[doc SRC-008]` `[doc SRC-016]`.
- **Relationships**: Draws down `SubscriptionCreditLedger` (`E-011`) and produces `CitationLink` (`E-006`) or `VisualArtifact` (`E-009`) `[doc SRC-002]` `[doc SRC-010]`.
