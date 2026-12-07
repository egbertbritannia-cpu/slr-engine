# API and Route Templates: CADIMA

CADIMA is a server-rendered PHP Yii v1.1 MVC web application rather than a public REST API product (`[doc SRC-001]`, `[doc SRC-006]`).

| Action | Public / Observed Route | Notes | Evidence |
|---|---|---|---|
| Public synthesis registry | `GET /index.php/area/evidenceSynthesisDatabase` | Supports `EvidenceSynthesis_page` & `EvidenceSynthesis_sort` | [doc SRC-004] |
| Official FAQ & About | `GET /index.php/service/faq`, `GET /index.php/site/about` | Public support/legal pages | [doc SRC-002], [doc SRC-003] |
| Terms & paper PDF downloads | `GET /index.php/area/downloadFile?filename=CADIMA_terms_and_conditions.pdf` | File download controller | [doc SRC-004], [doc SRC-005] |
| Auth & review workspace routes | `POST /index.php/site/...` | Exact authenticated route names unverified at L4 | [inf] Q-002 |
