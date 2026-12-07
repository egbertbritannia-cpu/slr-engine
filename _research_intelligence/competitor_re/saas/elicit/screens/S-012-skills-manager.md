# S-012: Skills Manager

- **Route**: `/skills` `[doc SRC-017]`
- **Purpose**: Create, inspect, and attach reusable `SKILL.md` instruction packages to standardize Research Agent extraction, screening, or critique behavior across sessions `[doc SRC-003]` `[doc SRC-017]`.
- **Features**: `F-014`, `F-013`
- **Components**: `C-001`, `C-006`
- **Key Elements**:
  - Skill catalog showing built-in and user-created Skills (`PublicAgentSessionSkill` metadata) `[doc SRC-003]` `[doc SRC-017]`.
  - Markdown/instruction editor (`SKILL.md` schema) and session attachment selector inside `S-008` `[doc SRC-017]`.
- **Flows**: `FL-004`
- **Rules**: `R-017`

## Not tested
Live Skill sharing scopes across Enterprise workspaces and syntax validation messages were not exercised.
