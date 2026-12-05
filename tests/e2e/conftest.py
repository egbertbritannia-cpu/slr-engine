"""Browser fixtures for future end-to-end tests."""

import pytest

from tests.support.processes import available_port, start_test_app


@pytest.fixture
def app_url(isolated_data_dir, fake_services):
    app = start_test_app(isolated_data_dir, available_port(), {
        "SLR_OLLAMA_BASE_URL": fake_services.url,
        "SLR_OPENALEX_BASE_URL": fake_services.url,
    })
    try:
        yield app.url
    finally:
        app.close()
