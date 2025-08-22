import os
import sys
import tempfile
from pathlib import Path
from typing import Generator, Any, Dict
from unittest.mock import MagicMock, Mock

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def temp_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a temporary file for testing."""
    temp_file = temp_dir / "test_file.txt"
    temp_file.write_text("test content")
    yield temp_file


@pytest.fixture
def mock_config() -> Dict[str, Any]:
    """Provide a mock configuration dictionary."""
    return {
        "debug": True,
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "test_db",
            "user": "test_user",
            "password": "test_password"
        },
        "api": {
            "base_url": "https://api.example.com",
            "timeout": 30,
            "retry_count": 3
        },
        "logging": {
            "level": "DEBUG",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        }
    }


@pytest.fixture
def mock_database_connection():
    """Mock database connection for testing."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchall.return_value = []
    mock_cursor.fetchone.return_value = None
    
    return mock_conn


@pytest.fixture
def mock_api_client():
    """Mock API client for testing."""
    mock_client = Mock()
    mock_client.get.return_value = {"status": "success", "data": []}
    mock_client.post.return_value = {"status": "created", "id": 123}
    mock_client.put.return_value = {"status": "updated"}
    mock_client.delete.return_value = {"status": "deleted"}
    
    return mock_client


@pytest.fixture
def sample_data() -> Dict[str, Any]:
    """Provide sample data for testing."""
    return {
        "users": [
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
            {"id": 2, "name": "Bob", "email": "bob@example.com"},
            {"id": 3, "name": "Charlie", "email": "charlie@example.com"}
        ],
        "products": [
            {"id": 101, "name": "Product A", "price": 29.99},
            {"id": 102, "name": "Product B", "price": 49.99},
            {"id": 103, "name": "Product C", "price": 99.99}
        ],
        "orders": [
            {"id": 1001, "user_id": 1, "product_id": 101, "quantity": 2},
            {"id": 1002, "user_id": 2, "product_id": 102, "quantity": 1}
        ]
    }


@pytest.fixture
def mock_file_system(temp_dir: Path) -> Dict[str, Path]:
    """Create a mock file system structure for testing."""
    structure = {
        "config": temp_dir / "config",
        "data": temp_dir / "data",
        "logs": temp_dir / "logs",
        "output": temp_dir / "output"
    }
    
    for directory in structure.values():
        directory.mkdir(parents=True, exist_ok=True)
    
    config_file = structure["config"] / "app.yaml"
    config_file.write_text("app_name: test_app\nversion: 1.0.0")
    
    data_file = structure["data"] / "sample.json"
    data_file.write_text('{"key": "value"}')
    
    return structure


@pytest.fixture
def mock_environment_variables(monkeypatch):
    """Set up mock environment variables for testing."""
    env_vars = {
        "APP_ENV": "test",
        "DATABASE_URL": "postgresql://test:test@localhost/test_db",
        "API_KEY": "test_api_key_12345",
        "SECRET_KEY": "test_secret_key_67890",
        "DEBUG": "true",
        "LOG_LEVEL": "DEBUG"
    }
    
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    
    return env_vars


@pytest.fixture(autouse=True)
def reset_singletons():
    """Reset any singleton instances between tests."""
    yield


@pytest.fixture
def mock_datetime(monkeypatch):
    """Mock datetime for consistent testing."""
    import datetime
    mock_date = datetime.datetime(2024, 1, 1, 12, 0, 0)
    
    class MockDatetime:
        @classmethod
        def now(cls, tz=None):
            return mock_date
        
        @classmethod
        def utcnow(cls):
            return mock_date
    
    monkeypatch.setattr(datetime, "datetime", MockDatetime)
    return mock_date


@pytest.fixture
def capture_logs():
    """Capture log messages for testing."""
    import logging
    from io import StringIO
    
    log_capture = StringIO()
    handler = logging.StreamHandler(log_capture)
    handler.setLevel(logging.DEBUG)
    
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    root_logger.setLevel(logging.DEBUG)
    
    yield log_capture
    
    root_logger.removeHandler(handler)


@pytest.fixture
def mock_requests(monkeypatch):
    """Mock requests library for HTTP testing."""
    class MockResponse:
        def __init__(self, json_data=None, status_code=200, text=""):
            self.json_data = json_data
            self.status_code = status_code
            self.text = text
            self.headers = {"content-type": "application/json"}
        
        def json(self):
            return self.json_data or {}
        
        def raise_for_status(self):
            if self.status_code >= 400:
                raise Exception(f"HTTP Error {self.status_code}")
    
    def mock_get(url, **kwargs):
        return MockResponse({"url": url, "method": "GET"}, 200)
    
    def mock_post(url, **kwargs):
        return MockResponse({"url": url, "method": "POST"}, 201)
    
    mock_requests_module = Mock()
    mock_requests_module.get = mock_get
    mock_requests_module.post = mock_post
    mock_requests_module.put = Mock(return_value=MockResponse({"method": "PUT"}, 200))
    mock_requests_module.delete = Mock(return_value=MockResponse({"method": "DELETE"}, 204))
    
    monkeypatch.setattr("requests.get", mock_get)
    monkeypatch.setattr("requests.post", mock_post)
    
    return mock_requests_module