"""
Configuration management module for Databricks project.
"""

import os
from pathlib import Path
from typing import Any, Dict
import yaml


class ConfigManager:
    """
    Manages configuration for different environments.
    """
    
    def __init__(self, environment: str = None):
        """
        Initialize configuration manager.
        
        Args:
            environment: Environment name (dev, prod). If None, reads from ENV variable.
        """
        self.environment = environment or os.getenv('ENVIRONMENT', 'dev')
        self.config_path = Path(__file__).parent.parent.parent / 'configs' / self.environment
        self.config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self):
        """Load configuration from YAML file."""
        config_file = self.config_path / 'config.yaml'
        
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        with open(config_file, 'r') as f:
            self.config = yaml.safe_load(f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports nested keys with dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_databricks_config(self) -> Dict[str, str]:
        """Get Databricks-specific configuration."""
        return self.config.get('databricks', {})
    
    def get_data_paths(self) -> Dict[str, str]:
        """Get data paths configuration."""
        return self.config.get('data_paths', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.config.get('logging', {})
    
    def get_spark_config(self) -> Dict[str, Any]:
        """Get Spark configuration."""
        return self.config.get('spark', {})
