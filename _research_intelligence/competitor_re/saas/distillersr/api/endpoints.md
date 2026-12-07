# API Endpoints: DistillerSR (OpenAPI 3.1.0, v1.5.0)

Authoritative public OpenAPI YAML (`https://v1serv-prod.evidencepartners.com/api/v1/openapi`, `34` paths `[doc SRC-005]`). Institutional tier required for production API access (`[doc SRC-001]`).

| Method | Path | Purpose | Schema / Notes | Source |
|---|---|---|---|---|
| POST | `/auth` | Authenticate session | Returns token | `[doc SRC-005]` |
| POST | `/logout` | Terminate API session | - | `[doc SRC-005]` |
| GET | `/projects` | List accessible projects | `Projects` | `[doc SRC-005]` |
| GET | `/projects/{id}` | Get project summary | `Project` | `[doc SRC-005]` |
| GET | `/projects/{id}/bibliographic-formats` | List import/export formats | Used by `LevelFormSettings.biblio_format_id` | `[doc SRC-005]` |
| GET | `/projects/{id}/curator-repositories` | List linked CuratorCR repos | Cross-review reuse | `[doc SRC-005]` |
| GET | `/projects/{id}/levels` | List project levels | Ordered workflow stages | `[doc SRC-005]` |
| GET | `/projects/{id}/levels/{levelId}` | Inspect `LevelSettings` | Quorum, QC, ReRank, PICO, AI flags | `[doc SRC-005]` |
| GET | `/projects/{id}/levels/{levelId}/forms` | List forms in a level | - | `[doc SRC-005]` |
| GET | `/projects/{id}/levels/{levelId}/forms/{formId}` | Inspect `LevelFormSettings` | `parent_form_id`, `is_repeatable`, `daisy_*` | `[doc SRC-005]` |
| GET | `/projects/{id}/levels/{levelId}/forms/{formId}/response-set-template` | Fetch form submission template | `ResponseSetSubmissionTemplate` | `[doc SRC-005]` |
| POST | `/projects/{id}/levels/{levelId}/forms/{formId}/references` | Search refs by response status | `ReferenceResponseStatusSearchRequest` + `ep-api-paging` | `[doc SRC-005]` |
| POST | `/projects/{id}/levels/{levelId}/form-status` | Bulk form status for refids | `FormStatusForReferencesRequest` | `[doc SRC-005]` |
| GET | `/projects/{id}/reference-fields` | List bibliographic fields | - | `[doc SRC-005]` |
| GET | `/projects/{id}/references` | Paginated project references | `References` (`ep-api-paging`) | `[doc SRC-005]` |
| GET | `/projects/{id}/references/{refid}` | Get single reference | `Reference` | `[doc SRC-005]` |
| GET/PUT/PATCH/DEL | `/projects/{id}/references/{refid}/tags` | Read/mutate bibliographic tags | `TagResponse`, `TagDeleteRequest` | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/labels` | List or create labels | Also `/labels/{labelid}` `GET/PUT/DELETE` | `[doc SRC-005]` |
| GET/PUT/PATCH/DEL | `/projects/{id}/references/{refid}/labels` | Manage labels on a reference | - | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/references/{refid}/attachments` | List or upload PDF attachments | `Attachment` (`GET /attachments/{aid}`) | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/forms` | List or create form | Also `GET /forms/{formid}` | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/forms/{formid}/questions` | List/create questions | Also `GET/PUT /questions/{questionid}` | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/forms/{formid}/questions/{qid}/answers` | List/create answer options | Also `GET/PUT/DELETE /answers/{answerid}` | `[doc SRC-005]` |
| GET/POST | `/projects/{id}/reports/datarama` | Saved project reports | Also `PUT /datarama/{reportid}`, `GET /datarama/users` | `[doc SRC-005]` |
| GET | `/datarama/savedreports` | Global saved reports | - | `[doc SRC-005]` |
| POST | `/datarama/query` | Execute custom Datarama query | `DataramaRequest` (57 fields) | `[doc SRC-005]` |
| POST | `/datarama/import` | Import JSON/structured data | Departmental+ | `[doc SRC-001]`, `[doc SRC-005]` |
