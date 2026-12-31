import pytest
from fastapi.testclient import TestClient

from app.main import app



@pytest.fixture
def client(reset_test_database):
    with TestClient(app) as client:
        yield client
