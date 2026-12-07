# S-005: Research Agents Gallery & Parallel Chats

- **Route**: `/agents` `[doc SRC-010]`
- **Purpose**: Specialized agent hub (Deep Research, Systematic Research, Biomedical Agent, Peer Review Support) supporting `8` (`Advanced`) or `16` (`Max`) concurrent agent chat threads `[doc SRC-002]` `[doc SRC-010]`.
- **Features**: `F-009`, `F-010`, `F-011`, `F-012`, `F-016`
- **Components**: `C-001`, `C-005`, `C-006`
- **Key Elements**:
  - Agent gallery cards (`Deep Research`, `SLR`, `Biomedical`, `Peer Review`) `[doc SRC-010]`.
  - Multi-tab parallel agent execution (`C-005`) governed by plan model quotas and credit balance (`R-011`, `R-012`, `R-013`) `[doc SRC-002]` `[doc SRC-016]`.
  - Citation-verified synthesis output (`Advanced+`) with inline `C-006` source chips (`R-014`) `[doc SRC-002]`.
- **Flows**: `FL-003`
- **Rules**: `R-010`, `R-011`, `R-012`, `R-013`, `R-014`

## Not tested
Live parallel agent credit burn across 8–16 simultaneous tabs (`Q-001`) and window timeout/restart errors (`6a7b3c7a...`) were not executed.
