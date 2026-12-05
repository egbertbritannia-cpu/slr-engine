"""A researcher moves the same RQ through collection, review, indexing and export in the UI."""
import hashlib
import csv
import io
import json
import time
import zipfile
import pymupdf
from playwright.sync_api import expect
from slr_engine.core.store import open_store
from tests.integration.test_acceptance_core import study,QUOTE
from tests.support.processes import available_port,start_test_app


def test_classic_rq_collects_reviews_extracts_and_exports(page,study,fake_services,isolated_data_dir,tmp_path):
    db,project,revision,config=study
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((40,60),QUOTE)
        pdf_bytes=pdf.tobytes()
    quota={'json':{'rate_limit':{'daily_used_usd':0,'daily_remaining_usd':1,'endpoint_costs_usd':{'search':0}}}}
    fake_services.enqueue('GET','/rate-limit',quota)
    fake_services.enqueue('GET','/works',{'json':{'meta':{'count':1,'next_cursor':None},'results':[
        {'id':'W-UI','title':'Synthetic UI heritage benchmark','publication_year':2025,
         'doi':'https://doi.org/10.5555/ui.pipeline','abstract_inverted_index':{'Heritage':[0],'question':[1],'answering':[2]},
         'open_access':{'is_oa':True},'best_oa_location':{'pdf_url':fake_services.url+'/source.pdf'}}]}})
    fake_services.enqueue('GET','/source.pdf',{'raw':pdf_bytes})
    tags={'json':{'models':[{'name':'qwen3.5:4b','digest':'generation-digest'},
        {'name':'nomic-embed-text','digest':'embedding-digest'}]}}
    fake_services.enqueue('GET','/api/tags',*([tags]*50))
    fake_services.enqueue('GET','/api/version',*([{'json':{'version':'runtime'}}]*50))
    fake_services.enqueue('POST','/api/embed',*([{'json':{'embeddings':[[1.0]]}}]*3))
    app=start_test_app(isolated_data_dir,available_port(),{'SLR_OLLAMA_BASE_URL':fake_services.url,'SLR_OPENALEX_BASE_URL':fake_services.url})
    def nav(name):
        page.get_by_role('navigation',name='Giai đoạn nghiên cứu').get_by_role('button',name=name,exact=True).click()
    def wait_row(sql):
        deadline=time.monotonic()+35
        while time.monotonic()<deadline:
            with open_store(isolated_data_dir) as check: row=check.connection.execute(sql).fetchone()
            if row: return row
            time.sleep(.1)
        raise AssertionError('Expected workflow state was not persisted: '+sql)
    def review(quote):
        page.get_by_label('Lý do và tiêu chí',exact=True).fill('Matches the locked synthetic heritage question')
        page.get_by_label('Đoạn dẫn nguyên văn',exact=True).fill(quote)
        page.get_by_label('Người duyệt',exact=True).fill('fixture-primary')
        page.get_by_role('button',name='Lưu quyết định',exact=True).click()
    try:
        page.goto(app.url)
        expect(page.get_by_role('heading',name='Quy trình nghiên cứu')).to_be_visible(timeout=120000)
        nav('Protocol')
        page.get_by_text('Bắt đầu bản sửa từ protocol đã duyệt',exact=True).click()
        page.get_by_role('button',name='Nạp nội dung để sửa',exact=True).click()
        expect(page.get_by_label('Câu hỏi nghiên cứu',exact=True)).to_have_value(config['rq'],timeout=30000)
        nav('Tìm và nhập bài')
        expect(page.get_by_label('Truy vấn OpenAlex',exact=True)).to_have_value(config['search_string'])
        page.get_by_role('button',name='Bắt đầu tìm kiếm',exact=True).click()
        paper=wait_row('SELECT id FROM papers')[0]
        wait_row("SELECT id FROM search_batches WHERE status='complete'")
        nav('Sàng lọc V1')
        review('Heritage question answering')
        wait_row("SELECT id FROM screening_decisions WHERE stage='V1'")
        nav('Toàn văn V2')
        page.get_by_role('button',name='Tải PDF open access',exact=True).click()
        document=wait_row("SELECT id FROM documents WHERE status='parsed'")[0]
        review(QUOTE)
        wait_row("SELECT id FROM screening_decisions WHERE stage='V2' AND label='INCLUDE'")
        page.get_by_text('Lập chỉ mục bằng chứng',exact=True).click()
        page.get_by_role('button',name='Lập chỉ mục PDF',exact=True).click()
        wait_row('SELECT document_id FROM ai_document_indexes WHERE semantic_ready=1')
        nav('Bằng chứng')
        entry={'field':'Metric','value':'Recall','quote':QUOTE,'metric':'Recall','unit':'','dataset':'synthetic','comparator':'','condition':'benchmark'}
        fake_services.enqueue('POST','/api/generate',{'json':{'response':json.dumps({'entries':[entry]})}})
        page.get_by_text('Đề xuất bằng chứng bằng Ollama',exact=True).click()
        page.get_by_role('button',name='Bắt đầu trích xuất',exact=True).click()
        wait_row("SELECT id FROM evidence_proposals WHERE status='needs_review'")
        assert db.connection.execute('SELECT COUNT(*) FROM evidence_values').fetchone()[0]==0
        page.reload()
        nav('Bằng chứng')
        page.get_by_text('Đề xuất bằng chứng bằng Ollama',exact=True).click()
        page.get_by_label('Người duyệt đề xuất bằng chứng',exact=True).fill('fixture-primary')
        page.get_by_text('Xác nhận đề xuất là metric cụ thể',exact=True).click()
        page.get_by_role('button',name='Duyệt đề xuất bằng chứng',exact=True).click()
        evidence=wait_row('SELECT id FROM evidence_values')[0]
        nav('Xuất hồ sơ')
        page.get_by_role('button',name='Tạo snapshot',exact=True).click()
        wait_row('SELECT id FROM snapshots')
        passage=wait_row('SELECT id FROM ai_passages')[0]
        answer={'claims':[{'text':QUOTE,'citations':[{'passage_id':passage,'evidence_id':evidence,'quote':QUOTE}]}]}
        fake_services.enqueue('POST','/api/generate',{'json':{'response':'{"score":3}'}}, {'json':{'response':json.dumps(answer)}})
        nav('Tổng hợp')
        page.get_by_text('Gợi ý tổng hợp và truy vấn phản chứng',exact=True).click()
        page.get_by_text('Quan hệ bằng chứng và câu trả lời AI',exact=True).click()
        page.get_by_label('Câu hỏi tổng hợp có dẫn nguồn',exact=True).fill('What recall was reported?')
        page.get_by_role('button',name='Tạo câu trả lời có dẫn nguồn',exact=True).click()
        wait_row('SELECT id FROM ai_rag_runs')
        assert db.connection.execute('SELECT COUNT(*) FROM claims').fetchone()[0]==0
        page.reload()
        nav('Tổng hợp')
        page.get_by_text('Gợi ý tổng hợp và truy vấn phản chứng',exact=True).click()
        page.get_by_text('Quan hệ bằng chứng và câu trả lời AI',exact=True).click()
        page.get_by_label('Người duyệt nhận định có dẫn nguồn',exact=True).fill('fixture-primary')
        page.get_by_role('button',name='Duyệt nhận định có dẫn nguồn',exact=True).click()
        wait_row('SELECT id FROM claims')
        nav('Xuất hồ sơ')
        previous_snapshot_rowid=db.connection.execute('SELECT MAX(rowid) FROM snapshots').fetchone()[0]
        page.get_by_role('button',name='Tạo snapshot',exact=True).click()
        new_snapshot,created_at=wait_row('SELECT id,created_at FROM snapshots WHERE rowid>'+str(previous_snapshot_rowid)+' ORDER BY rowid DESC LIMIT 1')
        expect(page.get_by_role('combobox',name='Snapshot',exact=True)).to_have_value(created_at,timeout=30000)
        page.get_by_role('button',name='Chuẩn bị hồ sơ',exact=True).click()
        with page.expect_download() as download:
            page.get_by_role('button',name='Tải hồ sơ',exact=True).click()
        artifact=tmp_path/'browser-rq-slr.zip'
        download.value.save_as(artifact)
        with zipfile.ZipFile(artifact) as archive:
            assert archive.testzip() is None
            assert json.loads(archive.read('manifest.json'))['snapshot_id']==new_snapshot
            prisma=json.loads(archive.read('prisma.json'))
            assert prisma['main']['identified']==prisma['included_total']==1
            synthesis=json.loads(archive.read('rq-synthesis.json'))
            assert len(synthesis['claims'])==len(synthesis['links'])==1
            assert synthesis['links'][0]['evidence_id']==evidence
            cells=list(csv.DictReader(io.StringIO(archive.read('evidence.csv').decode('utf-8-sig'))))
            assert len(cells)==1 and cells[0]['paper_id']==paper and cells[0]['Metric']=='Recall'
            origin=json.loads(cells[0]['Metric_source'])
            assert origin['document_id']==document and origin['page']==1 and origin['quote']==QUOTE
            for name,digest in json.loads(archive.read('manifest.json'))['files'].items():
                assert hashlib.sha256(archive.read(name)).hexdigest()==digest
        assert page.locator('[data-testid=stException]').count()==0
        page.screenshot(path=str(tmp_path/'browser-rq-final.png'),full_page=True)
    finally:
        app.close()
