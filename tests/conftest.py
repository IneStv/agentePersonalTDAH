import pytest
from fastapi.testclient import TestClient
from app.api.app import app as fastapi_app


@pytest.fixture
def client():
    return TestClient(fastapi_app)
