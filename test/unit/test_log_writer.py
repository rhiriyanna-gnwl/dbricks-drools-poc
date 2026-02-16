"""
Test suite for LogWriter module.
"""

import logging
import pytest
from pathlib import Path
from src.utils.log_writer import LogWriter, get_logger


class TestLogWriter:
    """Test cases for LogWriter class."""
    
    def test_singleton_pattern(self):
        """Test that LogWriter implements singleton pattern."""
        logger1 = LogWriter()
        logger2 = LogWriter()
        assert logger1 is logger2, "LogWriter should be a singleton"
    
    def test_get_logger_returns_instance(self):
        """Test get_logger convenience function."""
        logger = get_logger()
        assert isinstance(logger, LogWriter), "Should return LogWriter instance"
    
    def test_log_directory_creation(self, tmp_path):
        """Test that log directory is created if it doesn't exist."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir))
        assert log_dir.exists(), "Log directory should be created"
    
    def test_debug_logging(self, tmp_path):
        """Test debug level logging."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.DEBUG)
        logger.debug("Debug message")
        
        # Check that log file was created
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_info_logging(self, tmp_path):
        """Test info level logging."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.INFO)
        logger.info("Info message")
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_warning_logging(self, tmp_path):
        """Test warning level logging."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.WARNING)
        logger.warning("Warning message")
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_error_logging(self, tmp_path):
        """Test error level logging."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.ERROR)
        logger.error("Error message")
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_critical_logging(self, tmp_path):
        """Test critical level logging."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.CRITICAL)
        logger.critical("Critical message")
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_error_with_exception(self, tmp_path):
        """Test error logging with exception info."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), log_level=logging.ERROR)
        
        try:
            raise ValueError("Test exception")
        except ValueError:
            logger.error("Error occurred", exc_info=True)
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should be created"
    
    def test_create_span(self, tmp_path):
        """Test span creation for tracing."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir))
        
        with logger.create_span("test_span") as span:
            assert span is not None, "Span should be created"
            logger.info("Message inside span")
    
    def test_log_filename_format(self, tmp_path):
        """Test that log filename includes date."""
        log_dir = tmp_path / "test_logs"
        logger = LogWriter(log_dir=str(log_dir), app_name="test_app")
        logger.info("Test message")
        
        log_files = list(log_dir.glob("test_app_*.log"))
        assert len(log_files) > 0, "Log file with app name should be created"
    
    def test_negative_invalid_log_level(self, tmp_path):
        """Negative test: Invalid log level should still work with default."""
        log_dir = tmp_path / "test_logs"
        # Python's logging accepts any integer, so this tests behavior
        logger = LogWriter(log_dir=str(log_dir), log_level=999)
        logger.info("Test message")
        
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) > 0, "Log file should still be created"
