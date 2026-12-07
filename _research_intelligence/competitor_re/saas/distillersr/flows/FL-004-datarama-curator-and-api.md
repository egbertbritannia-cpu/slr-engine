# FL-004 Datarama Reporting, CuratorCR & External API Flow

```
[S-007] POST /datarama/query {data_filter_query, jmespath, consensus_filter, show_evidence}
   |--> Generate PRISMA flow diagram / scheduled report / saved report
   |--> Push validated data to CuratorCR repository (cur_export_options)
   '-- Optional: External BI / EFSA pystiller / Smart Chat MCP integration
```
Source: `[doc SRC-003]`, `[doc SRC-005]`, `[doc SRC-006]`.

## Step Details
1. Institutional/Corporate API clients authenticate via `POST /auth` and poll paged endpoints (`ep-api-paging`) or run `POST /datarama/query` (`[doc SRC-001]`, `[doc SRC-005]`, `[doc SRC-006]`).
2. Datarama supports full auditability (`show_previous_versions`, `show_date`, `show_completion_time`, `audited`) aligned with FDA 21 CFR Part 11 (`[doc SRC-003]`, `[doc SRC-005]`).

## Not tested
- Pagination page-size limits on `ep-api-paging` and rate limits per tenant (`Q-003`).
