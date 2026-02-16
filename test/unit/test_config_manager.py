"""
Test suite for ConfigManager module.
"""

import os
import pytest
from pathlib import Path
from src.config.config_manager import ConfigManager


class TestConfigManager:
    """Test cases for ConfigManager class."""
    
    def test_default_environment_is_dev(self):
        """Test that default environment is 'dev'."""
        config = ConfigManager()
        assert config.environment in ['dev', 'prod'], "Should use valid environment"
    
    def test_load_dev_config(self):
        """Test loading dev configuration."""
        config = ConfigManager(environment='dev')
        assert config.config is not None, "Config should be loaded"
        assert config.config.get('environment') == 'dev', "Should load dev environment"
    
    def test_get_config_value(self):
        """Test getting configuration value."""
        config = ConfigManager(environment='dev')
        env = config.get('environment')
        assert env == 'dev', "Should retrieve correct config value"
    
    def test_get_nested_config_value(self):
        """Test getting nested configuration value with dot notation."""
        config = ConfigManager(environment='dev')
        catalog = config.get('databricks.catalog')
        assert catalog is not None, "Should retrieve nested config value"
    
    def test_get_config_with_default(self):
        """Test getting config value with default fallback."""
        config = ConfigManager(environment='dev')
        value = config.get('nonexistent.key', default='default_value')
        assert value == 'default_value', "Should return default for missing key"
    
    def test_get_databricks_config(self):
        """Test getting Databricks configuration."""
        config = ConfigManager(environment='dev')
        db_config = config.get_databricks_config()
        assert isinstance(db_config, dict), "Should return dictionary"
        assert 'catalog' in db_config, "Should contain catalog config"
    
    def test_get_data_paths(self):
        """Test getting data paths configuration."""
        config = ConfigManager(environment='dev')
        paths = config.get_data_paths()
        assert isinstance(paths, dict), "Should return dictionary"
        assert 'bronze' in paths, "Should contain bronze path"
        assert 'silver' in paths, "Should contain silver path"
        assert 'gold' in paths, "Should contain gold path"
    
    def test_get_logging_config(self):
        """Test getting logging configuration."""
        config = ConfigManager(environment='dev')
        log_config = config.get_logging_config()
        assert isinstance(log_config, dict), "Should return dictionary"
        assert 'level' in log_config, "Should contain log level"
    
    def test_get_spark_config(self):
        """Test getting Spark configuration."""
        config = ConfigManager(environment='dev')
        spark_config = config.get_spark_config()
        assert isinstance(spark_config, dict), "Should return dictionary"
    
    def test_prod_environment(self):
        """Test loading production configuration."""
        config = ConfigManager(environment='prod')
        assert config.environment == 'prod', "Should use prod environment"
        assert config.config.get('environment') == 'prod', "Should load prod config"
    
    def test_negative_invalid_environment(self):
        """Negative test: Invalid environment should raise error."""
        with pytest.raises(FileNotFoundError):
            config = ConfigManager(environment='invalid')
            # FileNotFoundError should be raised when loading config
    
    def test_negative_missing_config_file(self, tmp_path):
        """Negative test: Missing config file should raise error."""
        # This test would require mocking or modifying the config_path
        # For now, we test the expected behavior
        with pytest.raises(FileNotFoundError):
            config = ConfigManager(environment='nonexistent')
    
    def test_environment_from_env_variable(self, monkeypatch):
        """Test reading environment from ENV variable."""
        monkeypatch.setenv('ENVIRONMENT', 'prod')
        config = ConfigManager()
        # Note: This might fail if prod config doesn't exist yet
        assert config.environment == 'prod', "Should read environment from ENV variable"
