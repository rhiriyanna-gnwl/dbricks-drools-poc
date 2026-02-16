# Databricks Drools POC

A Databricks data engineering project implementing a medallion architecture (Bronze → Silver → Gold) for drools proof of concept.

## Project Structure

```
dbricks-drools-poc/
├── src/                          # Source code modules
│   ├── config/                   # Configuration management
│   ├── transformations/          # Data transformation logic
│   └── utils/                    # Utility modules (LogWriter, etc.)
├── notebooks/                    # Databricks notebooks
│   ├── bronze/                   # Bronze layer notebooks
│   ├── silver/                   # Silver layer notebooks
│   └── gold/                     # Gold layer notebooks
├── sql/                          # SQL scripts
│   ├── ddl/                      # Data Definition Language scripts
│   └── dml/                      # Data Manipulation Language scripts
├── configs/                      # Environment-specific configurations
│   ├── dev/                      # Development configuration
│   └── prod/                     # Production configuration
├── test/                         # Test suite
│   ├── unit/                     # Unit tests
│   └── integration/              # Integration tests
├── log/                          # Application logs
├── data/                         # Input/output data files
├── report/                       # Generated reports
├── documentation/                # Project documentation
├── databricks.yml                # Databricks Asset Bundle configuration
├── requirements.txt              # Python dependencies
└── pyproject.toml                # Project metadata and tool configuration
```

## Tech Stack

- **Platform:** Databricks on AWS
- **Languages:** Python 3.10+, PySpark, SQL
- **Framework:** Databricks Asset Bundles (DAB)
- **Testing:** pytest, chispa (for PySpark)
- **Logging:** OpenTelemetry format

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Databricks CLI (v0.200.0 or higher for OAuth support)
- Access to Databricks workspace
- Modern web browser (for OAuth authentication)

### Setup

1. **Create and activate virtual environment:**
   ```bash
   python -m venv .pyvenv
   source .pyvenv/bin/activate  # On Windows: .pyvenv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Databricks CLI (OAuth U2M):**
   ```bash
   # Authenticate using OAuth User-to-Machine flow
   databricks auth login --host https://your-workspace.databricks.com
   
   # This will:
   # 1. Open your browser for authentication
   # 2. Store credentials securely in ~/.databrickscfg
   # 3. No tokens needed!
   
   # Verify authentication
   databricks workspace ls
   ```
   
   📖 **See [DATABRICKS_AUTH_U2M.md](documentation/DATABRICKS_AUTH_U2M.md) for detailed authentication guide**

4. **Set environment variables:**
   ```bash
   export ENVIRONMENT=dev
   export DATABRICKS_HOST=https://your-workspace.databricks.com
   ```

### Running Tests

```bash
# Run all tests
pytest test/

# Run with coverage
pytest --cov=src test/

# Run unit tests only
pytest test/unit/ -v

# Run integration tests only
pytest test/integration/ -v
```

### Deployment

```bash
# Validate bundle configuration
databricks bundle validate

# Deploy to dev environment
databricks bundle deploy -t dev

# Deploy to production
databricks bundle deploy -t prod
```

## Development Workflow

1. **Write Code:** Develop reusable Python modules in `src/`
2. **Create Notebooks:** Use notebooks in `notebooks/` for orchestration only
3. **Write Tests:** Add test cases in `test/` for all new functionality
4. **Run Tests:** Execute `pytest` locally to validate changes
5. **Deploy:** Use Databricks bundles to deploy to target environment

## Logging

All modules use the centralized `LogWriter` class for consistent logging:

```python
from src.utils.log_writer import get_logger

logger = get_logger()
logger.info("Processing started")
logger.error("An error occurred", exc_info=True)
```

Logs are stored in the `log/` directory with daily rotation in OpenTelemetry format.

## Configuration

Environment-specific configurations are stored in `configs/`:
- `configs/dev/config.yaml` - Development settings
- `configs/prod/config.yaml` - Production settings

Access configuration in code:

```python
from src.config.config_manager import ConfigManager

config = ConfigManager()
catalog = config.get('databricks.catalog')
```

## Data Architecture

### Medallion Layers

1. **Bronze Layer:** Raw data ingestion with minimal transformations
2. **Silver Layer:** Cleaned, validated, and deduplicated data
3. **Gold Layer:** Business-level aggregations and metrics

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Run tests locally
5. Submit a pull request

## Code Standards

- Follow PEP 8 style guide
- Use type hints for all functions
- Maximum line length: 100 characters
- Use `black` for formatting
- Use `ruff` for linting
- Document all public APIs with docstrings

## Authentication

This project uses **OAuth U2M (User-to-Machine) authentication** for Databricks CLI.

**Quick Commands:**
```bash
# Login
databricks auth login --host https://your-workspace.databricks.com

# Verify
databricks workspace ls

# View profiles
databricks auth profiles

# Logout
databricks auth logout
```

For detailed authentication documentation, see [DATABRICKS_AUTH_U2M.md](documentation/DATABRICKS_AUTH_U2M.md)

## License

Internal project - All rights reserved
