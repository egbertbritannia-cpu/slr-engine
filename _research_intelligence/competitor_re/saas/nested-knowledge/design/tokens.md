# Design Tokens: Nested Knowledge

L4 observe-only: Exact CSS variables were not extracted via `tokens.js` because `nested-knowledge.com` requires login (`S-001`) [inf] Q-006. Documented visual cues from `about.nested-knowledge.com/docs/*`:

- **App shell**: React/Vite SPA (`index-*.js` / `index-*.css`), left Nest menu (`C-001`), top-right 3-bars background job indicator [doc SRC-005], [inf] Q-006.
- **Color semantics**:
  - `Data Elements` (quantitative tags) distinguished as **yellow** tags in Tag Hierarchy (`S-009`) [doc SRC-027].
  - `Duplicate Review` (`S-006`) highlights metadata differences in **red** text; `Study Inspector` negated filters turn **red** with `-` [doc SRC-006], [doc SRC-019].
  - `Critical Appraisal` (`S-013`) renders **Stoplight** (traffic-light) domain/study grids [doc SRC-013].
- **Interactive visualizations**: Sunburst & Dendrogram qualitative hierarchies (`C-007`), NMA Odds Ratio matrix & Forest/SUCRA/Funnel plots, PRISMA 2009/2020 diagrams up to 1200 DPI [doc SRC-012], [doc SRC-016], [doc SRC-018].
