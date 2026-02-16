# Development Guide

## Getting Started

This guide will help you set up your development environment and understand the development workflow.

## Environment Setup

### 1. Python Virtual Environment

```bash
# Create virtual environment
python -m venv .pyvenv

# Activate virtual environment
source .pyvenv/bin/activate  # Linux/Mac
# OR
.pyvenv\Scripts\activate  # Windows
```

### 2. Install Dependencies

```bash
# Install all dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -e ".[dev]"
```

### 3. Configure Databricks CLI (OAuth U2M Authentication)

```bash
# Authenticate using OAuth User-to-Machine flow
databricks auth login --host https://your-workspace.databricks.com

# This will:
# 1. Open your browser for OAuth authentication
# 2. Prompt you to log in to Databricks
# 3. Store credentials securely in ~/.databrickscfg
# 4. No personal access tokens required!

# Verify authentication
databricks workspace ls

# View your authentication profiles
databricks auth profiles
```

**Benefits of OAuth U2M:**
- More secure than personal access tokens
- Automatic token refresh
- Centralized credential management
- Complies with enterprise security policies

📖 **For detailed authentication guide, troubleshooting, and CI/CD integration, see [DATABRICKS_AUTH_U2M.md](DATABRICKS_AUTH_U2M.md)**

### 4. Set Environment Variables

Create a `.env` file in the project root:

```bash
ENVIRONMENT=dev
DATABRICKS_HOST=https://your-workspace.databricks.com
# Note: No DATABRICKS_TOKEN needed with OAuth U2M!
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Write Code

#### Module Development (`src/`)

Create reusable Python modules in `src/`:

```python
# src/transformations/my_transform.py
from pyspark.sql import DataFrame
from src.utils.log_writer import get_logger

logger = get_logger()

def transform_data(df: DataFrame) -> DataFrame:
    """
    Transform data with business logic.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Transformed DataFrame
    """
    logger.info("Starting transformation")
    
    # Your transformation logic here
    result = df.filter(df.column_name.isNotNull())
    
    logger.info(f"Transformation complete. Rows: {result.count()}")
    return result
```

#### Notebook Development (`notebooks/`)

Keep notebooks thin - use them for orchestration:

```python
# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze Layer Ingestion

# COMMAND ----------
# Import modules
from src.transformations.bronze_layer import ingest_raw_data
from src.utils.log_writer import get_logger

logger = get_logger()

# COMMAND ----------
# Define parameters
dbutils.widgets.text("source_path", "/mnt/raw/data")
dbutils.widgets.text("target_table", "bronze.raw_data")

source_path = dbutils.widgets.get("source_path")
target_table = dbutils.widgets.get("target_table")

# COMMAND ----------
# Execute transformation
try:
    logger.info(f"Starting ingestion from {source_path}")
    ingest_raw_data(spark, source_path, target_table)
    logger.info("Ingestion completed successfully")
except Exception as e:
    logger.error(f"Ingestion failed: {str(e)}", exc_info=True)
    raise
```

### 3. Write Tests

#### Unit Test Example

```python
# test/unit/test_my_transform.py
import pytest
from chispa.dataframe_comparer import assert_df_equality
from pyspark.sql import SparkSession
from src.transformations.my_transform import transform_data


class TestMyTransform:
    """Test cases for my_transform module."""
    
    @pytest.fixture
    def spark(self):
        """Create Spark session for testing."""
        return SparkSession.builder \
            .master("local[1]") \
            .appName("test") \
            .getOrCreate()
    
    def test_transform_data_filters_nulls(self, spark):
        """Test that null values are filtered out."""
        # Arrange
        input_data = [
            ("value1",),
            (None,),
            ("value2",)
        ]
        input_df = spark.createDataFrame(input_data, ["column_name"])
        
        expected_data = [
            ("value1",),
            ("value2",)
        ]
        expected_df = spark.createDataFrame(expected_data, ["column_name"])
        
        # Act
        result_df = transform_data(input_df)
        
        # Assert
        assert_df_equality(result_df, expected_df)
    
    def test_negative_empty_dataframe(self, spark):
        """Negative test: Handle empty DataFrame."""
        # Arrange
        input_df = spark.createDataFrame([], "column_name STRING")
        
        # Act
        result_df = transform_data(input_df)
        
        # Assert
        assert result_df.count() == 0
```

### 4. Run Tests Locally

```bash
# Run all tests
pytest test/

# Run with coverage report
pytest --cov=src --cov-report=html test/

# Run specific test file
pytest test/unit/test_my_transform.py -v

# Run tests matching pattern
pytest test/ -k "test_transform" -v
```

### 5. Code Quality Checks

```bash
# Format code with black
black src/ test/

# Lint with ruff
ruff check src/ test/

# Type checking (if using mypy)
mypy src/
```

### 6. Validate Databricks Bundle

```bash
# Validate configuration
databricks bundle validate

# Deploy to dev environment
databricks bundle deploy -t dev
```

## Code Style Guidelines

### Python Style

- Follow PEP 8
- Maximum line length: 100 characters
- Use type hints for all functions
- Write docstrings for all public APIs

### Example:

```python
from typing import List, Dict, Any
from pyspark.sql import DataFrame


def process_records(
    df: DataFrame,
    columns: List[str],
    config: Dict[str, Any]
) -> DataFrame:
    """
    Process records according to configuration.
    
    Args:
        df: Input DataFrame to process
        columns: List of column names to include
        config: Configuration dictionary with processing parameters
        
    Returns:
        Processed DataFrame
        
    Raises:
        ValueError: If required columns are missing
    """
    # Implementation here
    pass
```

### SQL Style

- Uppercase SQL keywords
- Use fully qualified table names
- Comment complex logic

```sql
-- Calculate daily metrics
SELECT
    date_col,
    COUNT(*) AS record_count,
    SUM(amount) AS total_amount
FROM catalog.schema.table
WHERE date_col >= '2024-01-01'
    AND status = 'active'
GROUP BY date_col
ORDER BY date_col DESC;
```

## Logging Best Practices

```python
from src.utils.log_writer import get_logger

logger = get_logger()

# Use appropriate log levels
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred", exc_info=True)
logger.critical("Critical failure")

# Use spans for tracing
with logger.create_span("transform_operation"):
    # Your code here
    result = transform_data(df)
```

## Configuration Management

```python
from src.config.config_manager import ConfigManager

config = ConfigManager()

# Get configuration values
catalog = config.get('databricks.catalog')
bronze_path = config.get('data_paths.bronze')

# Get with default
timeout = config.get('timeout', default=300)
```

## Debugging Tips

### Local Development

1. Use PySpark locally with `master("local[*]")`
2. Use small sample datasets
3. Enable DEBUG logging level

### Databricks Debugging

1. Use `display()` to visualize DataFrames
2. Check Spark UI for job details
3. Review logs in Databricks Job Runs
4. Use `explain()` to understand query plans

## Common Patterns

### Error Handling

```python
try:
    result = risky_operation()
except SpecificException as e:
    logger.error(f"Operation failed: {str(e)}", exc_info=True)
    # Handle or re-raise
    raise
finally:
    # Cleanup code
    pass
```

### Configuration-Driven Code

```python
config = ConfigManager()

# Don't hardcode values
# BAD: table_name = "bronze.raw_data"
# GOOD:
catalog = config.get('databricks.catalog')
schema = config.get('databricks.schema')
table_name = f"{catalog}.{schema}.raw_data"
```

## Troubleshooting

### Common Issues

1. **Import errors:** Ensure virtual environment is activated
2. **Databricks CLI errors:** Check authentication configuration
3. **Test failures:** Verify test data and expectations
4. **Deployment issues:** Validate databricks.yml configuration

### Getting Help

- Check project documentation in `documentation/`
- Review existing code examples in `src/`
- Consult team members
- Check Databricks documentation

## Next Steps

- Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Review [DATABRICKS_AUTH_U2M.md](DATABRICKS_AUTH_U2M.md) for authentication details
- Check [README.md](../README.md) for deployment instructions
- Explore example notebooks in `notebooks/`
