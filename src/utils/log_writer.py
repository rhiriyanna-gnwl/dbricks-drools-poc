"""
LogWriter Module - Master class for handling all logging operations.

This module implements logging using OpenTelemetry format with daily log rotation.
All modules should import and use this class for consistent logging across the application.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter


class LogWriter:
    """
    Master logging class that handles all logging operations for the application.
    
    Features:
    - Daily log rotation
    - OpenTelemetry format
    - Configurable log levels
    - Trace context integration
    """
    
    _instance: Optional['LogWriter'] = None
    _logger: Optional[logging.Logger] = None
    
    def __new__(cls):
        """Implement singleton pattern to ensure single logger instance."""
        if cls._instance is None:
            cls._instance = super(LogWriter, cls).__new__(cls)
        return cls._instance
    
    def __init__(
        self,
        log_dir: str = "Log",
        log_level: int = logging.INFO,
        app_name: str = "dbricks-drools-poc"
    ):
        """
        Initialize the LogWriter.
        
        Args:
            log_dir: Directory to store log files
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            app_name: Application name for log file naming
        """
        if self._logger is not None:
            return
            
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.app_name = app_name
        self.log_level = log_level
        
        # Setup OpenTelemetry tracing
        self._setup_tracing()
        
        # Setup logging
        self._setup_logger()
    
    def _setup_tracing(self):
        """Configure OpenTelemetry tracing."""
        trace.set_tracer_provider(TracerProvider())
        tracer_provider = trace.get_tracer_provider()
        
        # Add console exporter for development
        span_processor = BatchSpanProcessor(ConsoleSpanExporter())
        tracer_provider.add_span_processor(span_processor)
        
        self.tracer = trace.get_tracer(__name__)
    
    def _setup_logger(self):
        """Configure the logger with daily rotation."""
        # Create logger
        self._logger = logging.getLogger(self.app_name)
        self._logger.setLevel(self.log_level)
        
        # Clear existing handlers
        self._logger.handlers.clear()
        
        # Create log file name with current date
        log_filename = self._get_log_filename()
        log_path = self.log_dir / log_filename
        
        # Create file handler
        file_handler = logging.FileHandler(log_path, mode='a')
        file_handler.setLevel(self.log_level)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.log_level)
        
        # Create formatter (OpenTelemetry compatible)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - '
            'trace_id=%(otelTraceID)s span_id=%(otelSpanID)s - '
            '%(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add custom filter to include trace context
        file_handler.addFilter(self._add_trace_context)
        console_handler.addFilter(self._add_trace_context)
        
        # Set formatter
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
    
    def _get_log_filename(self) -> str:
        """Generate log filename with current date."""
        current_date = datetime.now().strftime("%Y-%m-%d")
        return f"{self.app_name}_{current_date}.log"
    
    @staticmethod
    def _add_trace_context(record):
        """Add OpenTelemetry trace context to log records."""
        span = trace.get_current_span()
        if span:
            ctx = span.get_span_context()
            record.otelTraceID = format(ctx.trace_id, '032x')
            record.otelSpanID = format(ctx.span_id, '016x')
        else:
            record.otelTraceID = '0' * 32
            record.otelSpanID = '0' * 16
        return True
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self._logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self._logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self._logger.warning(message, extra=kwargs)
    
    def error(self, message: str, exc_info: bool = False, **kwargs):
        """Log error message."""
        self._logger.error(message, exc_info=exc_info, extra=kwargs)
    
    def critical(self, message: str, exc_info: bool = False, **kwargs):
        """Log critical message."""
        self._logger.critical(message, exc_info=exc_info, extra=kwargs)
    
    def create_span(self, span_name: str):
        """
        Create a new OpenTelemetry span for tracing.
        
        Args:
            span_name: Name of the span
            
        Returns:
            Context manager for the span
        """
        return self.tracer.start_as_current_span(span_name)


# Convenience function to get logger instance
def get_logger(
    log_dir: str = "log",
    log_level: int = logging.INFO,
    app_name: str = "dbricks-drools-poc"
) -> LogWriter:
    """
    Get or create LogWriter instance.
    
    Args:
        log_dir: Directory to store log files
        log_level: Logging level
        app_name: Application name
        
    Returns:
        LogWriter instance
    """
    return LogWriter(log_dir=log_dir, log_level=log_level, app_name=app_name)
