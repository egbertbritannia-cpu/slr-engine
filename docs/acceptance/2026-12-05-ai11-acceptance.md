# Biên bản nghiệm thu AI · bản thực tế ai.16 · 05/12/2026

Tên tệp giữ theo M7 của kế hoạch ai.11. **Bản được kiểm là `slr-engine-0.1.0-ai.16.zip`**, SHA-256 `4b0bcad08a18ddb1c1ae4f7ac804f80156f8140596a8aaf7ca93a112ba32762c`. Không chuyển kết luận này sang ZIP cũ.

**Phán quyết:** đạt nghiệm thu chức năng trên dữ liệu tổng hợp và vận hành Windows cho quy trình có người duyệt từng giai đoạn. RQ pilot trên bài thật đã tới hồ sơ xuất và đã kiểm định nguồn/số liệu. **Không nghiệm thu khả năng tự động tạo SLR để công bố hoặc chất lượng AI trên holdout thật.** Kế hoạch M7 quy định rõ phần chất lượng thật chỉ đo khi có tập bài gán nhãn; người dùng hiện chưa có tập đó và đã chọn tiếp tục bằng dữ liệu tổng hợp.

Người thực hiện: Codex/acceptance-agent (AI). Rà soát riêng trước đó: acceptance_audit (AI). Không ký thay người nghiên cứu. Kiểm định bổ sung các quyết định counter-search mới là tự rà soát vì dịch vụ agent độc lập báo hết credit. Không giả lập thêm reviewer để vượt cổng.

## Phiên bản và lệnh chạy

Worktree `D:/project/slr-engine/.venv/worktrees/slr-test-tooling`, nhánh `slr-test-tooling`, HEAD `848c076485ebb7c2aeaa821bb57894f5e2958a06`. Worktree có thay đổi chưa commit, nên HEAD không đủ định danh bản thử; đối chiếu nội dung ZIP và hash tệp là bằng chứng bổ sung bắt buộc.

Python 3.11.16; pytest 9.2.0; Playwright 1.65.3; Chromium 159.0.8154.6 (revision 1255); Streamlit 1.68.0; Windows build 26340. `requirements.lock` và phiên bản được ghi trong `package-check-final.json`. 51 tệp runtime Python/CSS khớp byte giữa src đang thử, ZIP, bản giải nén và site-packages của môi trường cài sạch. `setup.ps1`, `start.ps1`, lockfile và pyproject khớp. Một số script chỉ phục vụ nghiệm thu đã thay đổi sau ZIP; chúng không được tính là mã runtime hoặc hướng dẫn khởi động bản cài.

Lệnh cuối tại worktree, với PYTHONPATH trỏ src, Chromium đã cài và TEMP/TMP trỏ thư mục thử riêng:

```powershell
D:/project/slr-engine/.venv/Scripts/python.exe -m pytest tests/test_project.py tests/integration tests/e2e -q --browser chromium --tracing retain-on-failure --output artifacts/test-runs/20261205/final-browser --junitxml=artifacts/test-runs/20261205/acceptance-final.xml --basetemp <thư mục GUID mới trong D:/project/slr-engine/tmp>
```

**61 passed, 1 deselected, 2 warnings trong 122,85 giây.** Ca live được loại có chủ đích khỏi offline; kiểm live riêng đã đạt và bản cài ai.16 cũng chạy kiểm live bằng interpreter của chính nó. Không có test thất bại trong lượt cuối. Hai cảnh báo thuộc định dạng record_property/JUnit và fixture của plugin pytest; không ảnh hưởng dữ liệu sản phẩm trong lượt thử. Một lượt trước bị môi trường Windows thiếu tài nguyên và không tạo XML; không tính lượt đó là đạt.

## Đối chiếu M0–M7

Đường dẫn bằng chứng bên dưới tính từ `artifacts/test-runs/20261205/`, trừ các tệp test và báo cáo được ghi rõ. Mỗi dòng là phán quyết của AI trong phạm vi nghiệm thu, không phải chữ ký khoa học của người dùng.

| Mã ca | Đáp án/điều kiện | Kết quả quan sát | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| M0-ID | ZIP đúng hash và mã đã thử | 51 tệp runtime khớp bốn vị trí; script phát hành/lockfile khớp | Đạt | `package-check-final.json`, ZIP và `.sha256` |
| M1-BASE | Toàn bộ hồi quy không lỗi | 61 đạt, 1 live tách riêng | Đạt | `acceptance-final.xml`, `acceptance-final.log` |
| M1-GOLD | Đáp án khóa trước tác vụ; hai lớp và ba split riêng | `workflow-gold.json` có train/replay/holdout, hai lớp mỗi split; chỉ ánh xạ ID trước freeze; hash không đổi sau đo | Đạt | `test_ai_measured_workflow.py`, `measured-workflow-report.json` |
| M2-SOURCES | Phân trang hai nguồn, hai record một DOI, fallback PDF | Hai batch complete; một paper/hai source records; PDF hỏng ghi lỗi rồi lấy từ Unpaywall; thiếu DOI không tạo PDF giả | Đạt | `test_ai_acquisition.py` (4 ca) |
| M2-RETRY | 429/replay không nhân bản | Semantic Scholar cùng cursor có một search_page; OpenAlex có ca 429 riêng; fulltext fallback có log | Đạt | `test_ai_acquisition.py`, `test_acceptance_core.py` |
| M2-RESUME | Dừng sau handler lưu, chưa xác nhận job; một kết quả sau mở lại | Process thử bị dừng đúng marker, reclaim/replay không nhân bản; UI/worker đóng và mở lại khi reviewing, chưa có claim tự duyệt | Đạt | `test_recovery.py`, `test_classic_ai_workflow.py` |
| M2-ROLES | Protocol, discovery, screening, extraction, critic, synthesis lưu đầu vào/phiên bản và chờ duyệt | Protocol lỗi/đề xuất lưu failed/reviewing; V1 có pilot trước full; V2 không ghi đè quyết định; extraction needs_review; critic pending và replay một finding; RAG reviewing | Đạt | `test_ai_roles.py`, `test_acceptance_core.py`, `test_ai_extraction_workflow.py`, `test_classic_ai_workflow.py` |
| M2-MIGRATE | Mở dữ liệu schema 18 hai lần bằng bản mới | Dựng DB bằng mã main schema18 thật; lên19; dự án và frozen content/hash không đổi | Đạt | `schema18-upgrade.json`, `check_schema18_upgrade.py` |
| M3-AL | Một lớp giữ thứ tự, hai lớp không mất bài; holdout không học | Hàng chờ giữ đủ unread; decision_ids thực tế loại nhãn holdout; thuật toán tfidf-logistic-v1 khi đủ hai lớp | Đạt | `test_ai_active_learning.py`, `holdout-training-check.json` |
| M3-SPLITS | Trùng bài/bí danh không đi qua split | Từ chối cùng ID và alias đã gộp; lưu phiên bản nhãn mới không sửa manifest cũ | Đạt | `test_ai_eval_sets.py` (3 ca) |
| M3-RETRIEVE | Từ khóa/ngữ nghĩa/kết hợp cùng snapshot; đổi embedding vẫn giữ lịch sử | Các kênh đo riêng; snapshot cũ giữ digest/các đoạn; lỗi embedding dùng từ khóa | Đạt | `test_ai_retrieval.py`, `measured-workflow-report.json` |
| M3-RERANK | Giữ tập ứng viên, thứ tự theo điểm; timeout dự phòng | Điểm cố định đổi thứ tự đúng; timeout giữ thứ tự ban đầu và lý do | Đạt | `test_ai_reranking.py` |
| M4-GROUND | Chống ID bịa, quote đúng trang và qua ranh giới đoạn | ID bịa bị invalid_output; quote qua offset1100–1320 được nối đúng ở snapshot mới/cũ; PDF đổi làm evidence cũ cần xem lại | Đạt | `test_ai_rag.py`, `test_acceptance_core.py` |
| M4-CLASSIC | Duyệt, mở trang, đóng/mở lại, lưu đánh giá qua UI | RAG qua worker và form; đúng một trace sau restart; chưa duyệt không có claim; trang nguồn mở được | Đạt | `test_classic_ai_workflow.py`, `acceptance-final.xml` |
| M4-BROWSER-RQ | Cùng RQ đi qua thu thập/trích xuất/truy xuất trên trình duyệt | Đọc RQ đã khóa; bấm tìm OpenAlex, tải PDF, duyệt V1/V2, index, trích xuất, duyệt ô, tạo RAG, duyệt claim và tải ZIP nháp. Đối chiếu1 bài/1 ô/1 liên kết, CSV/page/quote và mọi hash | Đạt | `test_classic_rq_pipeline.py`, `browser-rq-slr.zip`, `browser-rq-final.png` |
| M4-GRAPH | Pending không chính thức; approved có, revoked bỏ ở hồ sơ mới và giữ lịch sử | Thao tác approve/revoke qua UI; hai snapshot và ZIP relations đúng; lịch sử còn | Đạt | `test_ai_graph.py`, `test_classic_ai_workflow.py` |
| M4-RQ-SYN | Từ RQ đến export với đáp án độc lập | 3 record,2 giữ,1 loại,8 ô; PRISMA, CSV, claim links và mọi hash đối chiếu | Đạt | `test_ai_end_to_end.py`, `synthetic-final-slr.zip` |
| M5-CALC | passed/failed/unmeasured, recall@K=0,5 và mẫu số | Fixtures lịch sử kiểm công thức và ngưỡng; đầu ra screening lỗi làm failed | Đạt | `test_ai_evaluation.py` (4 ca); không dùng làm bằng chứng chất lượng mô hình |
| M5-JOBS | Đo bằng entry point thật sau freeze, không sửa snapshot để báo đạt | 2 nhãn pilot,2 holdout;1 truy vấn/2 đoạn gold;1 ô;1 nhận định. Recall@1=0,5; MRR trước/sau=1; screening recall/precision=1; extraction=1; support=1; active recall@budget=1. synthetic_only | Đạt | `test_ai_measured_workflow.py`, `measured-workflow-report.json`; fixtures HTTP cố định, không phải Ollama thật |
| M5-EXPORT | Báo cáo JSON/CSV khớp phép đo và mẫu số | Xuất snapshot mới của lượt đo thật trong bộ tổng hợp; mọi giá trị CSV khớp metric JSON, mẫu số và reference hash khớp báo cáo đã lưu | Đạt | `evaluation-export-check.json`, `synthetic-measured-report-export.zip` |
| M6-INSTALL | Giải nén/cài đúng ZIP trong đường dẫn có dấu và khoảng trắng | `D:/project/slr-engine/tmp/Cài sạch ai16`; setup nguyên bản thành công; pip check không lỗi | Đạt | `clean-ai16-setup-network.log` tại tmp, `package-check-final.json` |
| M6-REOPEN | Dùng venv riêng; tạo dự án, đóng UI/worker, mở lại | Ảnh sau restart thấy đúng dự án cũ; không tạo dự án mới trong lượt reopen-only | Đạt | `clean-ai16-app.png`, `clean-ai16-reopened.png` |
| M6-OLLAMA | Model thật index/sinh/mở trang/mở lại DB | Interpreter và store từ site-packages bản ai16;1 passage/1 claim đúng nguyên văn; PNG highlight đúng; trace còn sau reopen | Đạt | `installed-live-result.json`, `installed-live-page.png`, `installed-live.log`, `models.json` |
| M6-API | Truy vấn thật nhỏ mỗi nguồn và PDF có xuất xứ | Semantic Scholar23/23; OpenAlex counter82/82; IOP/arXiv/Zenodo PDF parse được. Ghi riêng429/403 và cursor401 ở truy vấn rộng | Đạt với giới hạn nguồn đã ghi | `semantic-live-retry.json`, `openalex-counter.json`, `real-pdf-attempts.json`, `cached-source-provenance.json` |
| M7-RQ-REAL | RQ thật đến hồ sơ cuối và kiểm nguồn | 105 record nguồn,100 paper sau xử lý,93 loại V1,3 nhận,4 unavailable;52 tệp manifest/30 ô/12 liên kết được đối chiếu | Đạt trong phạm vi pilot | `real-rq-validation.json`, `real-rq-final-slr.zip`, [báo cáo RQ](2026-12-05-real-rq-pilot.md) |
| M7-BACKUP | Lưu được toàn bộ workspace nghiên cứu | Backup/restore vào thư mục mới, hash ba PDF đúng; snapshot giữ nguyên | Đạt | `real-rq-workspace-backup.zip`, `real-rq-backup-check.json` |
| M7-QUALITY-REAL | Chỉ kết luận chất lượng AI khi có holdout thật khóa trước đo | Chưa có bộ nhãn thật; không báo đạt. Chẩn đoán RAG pilot chỉ1/5 câu được trích dẫn gắn kèm hỗ trợ;0 câu tự duyệt vào SLR cuối | Chưa đo theo điều kiện của M7; không phải ca chức năng bị bỏ qua | `real-rag-quality.json`, `real-rag-result.json` |

## Lỗi đã sửa và kiểm lại

- Đường dẫn Windows dài làm lưu PDF/backup lỗi: chuẩn hóa extended path, kiểm bytes sau restore ở đường dẫn dài.
- Snapshot thiếu văn bản trang làm RAG/Graph không nối được bằng chứng: thêm pages và phục hồi snapshot cũ bằng offset đoạn đã đóng băng; kiểm chống khoảng trống/overlap mâu thuẫn.
- Nhận diện model bỏ tag `:latest`: chuẩn hóa tên mặc định nhưng giữ chính xác tag được chỉ định; live Ollama chạy lại đạt.
- Sinh RAG/rerank tốn thời gian suy luận ẩn: cấu hình `think=false`, cập nhật prompt hash; lượt live mới đạt.
- Form bằng chứng/đánh giá và expander Streamlit mất trạng thái khi rerun: key theo paper/revision và form submit; kiểm UI duyệt và feedback đạt.
- Cài editable dưới thư mục Unicode lỗi setuptools: setup dùng `pip install . --no-deps` sau lockfile; start bật headless để tránh hỏi onboarding. Cài sạch ZIP cuối đạt.
- Tách schema/lifecycle, parser protocol UI và bỏ mã không dùng đã được kiểm lại bằng bộ61 ca; không suy kết quả này thành chứng minh mọi nhánh có thể xảy ra đều đúng.

## Quyết định phạm vi và rủi ro còn lại

1. Thay mục tiêu gói ai.11 bằng ai.16 vì mã có thay đổi và sửa lỗi sau ai.11/ai.12. Giá phải trả nếu dùng nhầm bản: các kết quả sửa lỗi không còn áp dụng; phải kiểm lại gói khác.
2. Giữ phép đánh giá chất lượng thật ở trạng thái chưa đo đúng M7; không gọi bộ đáp án tổng hợp là nhãn nghiên cứu thật. Người dùng đã cho phép dữ liệu tổng hợp. Giới hạn: chưa thể kết luận hiệu quả học thuật hoặc mức giảm thời gian trên đề tài mới.
3. Không dùng đề xuất RAG chỉ vì ID/quote hợp lệ về cấu trúc. Bản SLR thử dùng ba nhận định từ bằng chứng đã rà soát và ghi rõ AI-only. Giới hạn: vẫn cần nhà nghiên cứu kiểm nội dung trước sử dụng công bố.

Hai cảnh báo test được hoãn xử lý: cấu hình JUnit/record_property và deprecation của fixture plugin. Không có lỗi runtime chưa sửa được phát hiện trong bộ nghiệm thu cuối. Hạn chế truy cập nguồn và chất lượng mô hình được ghi riêng, không che bằng trạng thái đạt chức năng.

Không có thay đổi được tự merge/push vào main. Mã, log, ZIP phát hành và hồ sơ nằm trong worktree đã được người dùng chọn. Kế hoạch nghiệm thu được kết thúc bằng biên bản này trong phạm vi đã nêu; phần nghiên cứu thật độc lập là điều kiện đầu vào cho lần nghiệm thu chất lượng sau.
