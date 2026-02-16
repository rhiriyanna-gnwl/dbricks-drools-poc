"""
Pytest configuration and fixtures.
"""

import pytest
from pathlib import Path


@pytest.fixture
def test_data_dir(tmp_path):
    """Provide a temporary directory for test data."""
    data_dir = tmp_path / "test_data"
    data_dir.mkdir()
    return data_dir


@pytest.fixture
def test_log_dir(tmp_path):
    """Provide a temporary directory for test logs."""
    log_dir = tmp_path / "test_logs"
    log_dir.mkdir()
    return log_dir


@pytest.fixture
def sample_config():
    """Provide sample configuration for testing."""
    return {
        'environment': 'test',
        'databricks': {
            'catalog': 'test_catalog',
            'schema': 'test_schema'
        },
        'data_paths': {
            'bronze': '/test/bronze',
            'silver': '/test/silver',
            'gold': '/test/gold'
        }
    }
