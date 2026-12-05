"""Shared fixtures; these create isolated state only when tests are run."""

import pytest

from tests.support.fake_services import FakeServices


@pytest.fixture
def isolated_data_dir(tmp_path, monkeypatch):
    data_dir = tmp_path / "Dữ liệu thử nghiệm có dấu"
    data_dir.mkdir()
    (data_dir / ".slr-test-isolated").write_text("synthetic test data", encoding="utf-8")
    monkeypatch.setenv("SLR_ENGINE_DATA", str(data_dir))
    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    return data_dir


@pytest.fixture
def fake_services(isolated_data_dir, monkeypatch):
    server = FakeServices().start()
    monkeypatch.setenv("SLR_OLLAMA_BASE_URL", server.url)
    monkeypatch.setenv("SLR_OPENALEX_BASE_URL", server.url)
    try:
        yield server
    finally:
        server.close()
