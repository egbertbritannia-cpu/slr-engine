# Recon: Rayyan

## Product Overview & Positioning
Rayyan (`https://rayyan.ai`, operated by Rayyan Systems, Inc.) began as a free web/mobile title-and-abstract screening tool from QCRI and evolved into a freemium multi-tier systematic review platform claiming 1M+ researchers across 30,000+ institutions (`[doc SRC-001]`, `[doc SRC-002]`). Its architecture combines a Ruby on Rails backend (`rayyan-ruby`, inferred from `LlmBotsLoader::SUPPORTED_MODELS` and `q[key]` Ransack filters in `admin.py` `[doc SRC-005]`), S3 presigned bibliographic upload pipelines (`[doc SRC-005]`), mobile apps (iOS/Android), ResearchPilot GenAI agents (`[doc SRC-003]`), and a dedicated Risk of Bias workspace (`[doc SRC-004]`).

## Pricing & Packaging Gates
1. **Free ($0 forever)**: 3 active reviews, 2 free collaborators, 1 sample, limited mobile access, duplicate detection, AI relevance predictions (ratings), 15+ workbench facets, standard support (`[doc SRC-001]`).
2. **Essential ($4.99/seat/mo annual; $8.33/mo quarterly)**: Adds PRISMA flow diagrams, 5 free reviewers, Systematic Auto-Resolver for duplicates, unlimited mobile access, multi-select & bulk actions, programmable keyboard shortcuts, dark theme (`[doc SRC-001]`).
3. **Advanced ($8.33/seat/mo annual; $13.33/mo quarterly)**: 9 active reviews, 10 reviewers, unlimited samples, AI PICO extraction, NOS & MMAT Risk of Bias, majority-rule conflict resolution, Advanced ratings+, priority support (`[doc SRC-001]`).
4. **Business/Academic ($41.67/license/mo annual, 5-license minimum = $2,500/yr)**: Adds ResearchPilot AI suite, 250 reviewers, 50 org-wide reviews, team management dashboard, workspace roles, ROBINS-I (`[doc SRC-001]`).
5. **Enterprise (Custom)**: Unlimited reviews/viewers, SSO/SAML, full API / `rayyan-python-sdk` access, dedicated support (`[doc SRC-001]`, `[doc SRC-005]`).

## Architectural Signals from Public SDK (`rayyan-python-sdk`)
Inspection of `rayyansys/rayyan-python-sdk` (`[doc SRC-005]`) reveals Rayyan's internal state model:
- **Polymorphic `customize` mutation engine**: Almost all screening votes (`included: 1/0/-1`), custom tags, exclusion reasons (`__EXR__`-prefixed keys, `-1` to remove), and structured stage-level data extraction answers (`__SYSTEM__STAGE__{stage_id}__QUESTION__{question_id}`) flow through `POST /api/v1/reviews/{id}/customize` or `/bulk_customizations` rather than separate REST resources (`[doc SRC-005]`).
- **HTTP `SEARCH` method for large queries**: `ReviewArticles.results()` uses the non-standard HTTP `SEARCH` verb on `/api/v1/reviews/{id}/results` with form-encoded `extra[...]` bracket parameters to bypass URL length limits on huge `article_ids[]` filters (`[doc SRC-005]`).
- **Direct-to-S3 bibliographic ingestion**: Clients call `GET /searches/new` for AWS S3 presigned credentials (`x-amz-credential`, `policy`, `signature`), upload the raw file directly to S3, then register it via `POST /searches` (`[doc SRC-005]`).
- **Mutable Blind Toggle Hazard**: `POST /api/v1/reviews/{id}/blind` is a flip-toggle rather than idempotent PUT, requiring read-before-write (`set_blind` in SDK) and risking race conditions under concurrent calls (`[doc SRC-005]`).
- **Stage-based Promotion**: Full-text screening and data extraction operate by creating typed `stages` (`phase`, `type`) and importing subsets (`mode: "included"` or `"maybe"` or `user_labels`) via `POST /stages/{stage_id}/import` (`[doc SRC-005]`).
