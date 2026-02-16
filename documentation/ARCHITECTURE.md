# Project Architecture

## Overview

This document describes the architecture of the dbricks-drools-poc Databricks project.

## System Architecture

### High-Level Architecture

```
┌─────────────────┐
│   Data Sources  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Bronze Layer   │  ← Raw data ingestion
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Silver Layer   │  ← Cleaned & validated
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Gold Layer    │  ← Business metrics
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Consumers     │
└─────────────────┘
```

## Medallion Architecture

### Bronze Layer
- **Purpose:** Raw data ingestion
- **Transformations:** Minimal (schema enforcement, data typing)
- **Format:** Delta Lake tables
- **Characteristics:**
  - Append-only pattern
  - Full history retained
  - Source system metadata captured

### Silver Layer
- **Purpose:** Data quality and integration
- **Transformations:**
  - Data cleansing
  - Deduplication
  - Data validation
  - Standardization
- **Format:** Delta Lake tables
- **Characteristics:**
  - Validated schema
  - Business keys enforced
  - Change Data Capture (CDC) applied

### Gold Layer
- **Purpose:** Business-level aggregations
- **Transformations:**
  - Aggregations
  - Business metrics calculation
  - Dimensional modeling
- **Format:** Delta Lake tables / Views
- **Characteristics:**
  - Optimized for query performance
  - Business-friendly naming
  - Pre-aggregated metrics

## Module Architecture

### Source Modules (`src/`)

```
src/
├── config/
│   └── config_manager.py      # Configuration management
├── transformations/
│   ├── bronze_layer.py        # Bronze transformations
│   ├── silver_layer.py        # Silver transformations
│   └── gold_layer.py          # Gold transformations
└── utils/
    ├── log_writer.py          # Centralized logging
    └── spark_utils.py         # Spark helper functions
```

### Notebook Orchestration (`notebooks/`)

Notebooks are thin orchestration layers that:
1. Import modules from `src/`
2. Set up Spark context
3. Execute transformations
4. Handle error cases
5. Log execution status

## Data Flow

1. **Ingestion:** Source data → Bronze tables
2. **Transformation:** Bronze → Silver (quality checks)
3. **Aggregation:** Silver → Gold (business metrics)
4. **Consumption:** Gold → Analytics/Reports

## Logging Architecture

### OpenTelemetry Format

All logs follow OpenTelemetry format with:
- Trace ID for request correlation
- Span ID for operation tracking
- Structured logging fields
- Daily log rotation

### Log Flow

```
Application Code
      ↓
  LogWriter
      ↓
Log File (log/app_YYYY-MM-DD.log)
```

## Configuration Management

### Environment-Based Configuration

```
configs/
├── dev/
│   └── config.yaml
└── prod/
    └── config.yaml
```

### Configuration Priority

1. Environment variables (highest)
2. Config files
3. Default values (lowest)

## Testing Strategy

### Unit Tests
- Test individual functions
- Mock external dependencies
- Fast execution
- Located in `test/unit/`

### Integration Tests
- Test end-to-end workflows
- Use sample datasets
- Validate data quality
- Located in `test/integration/`

## Deployment Architecture

### Databricks Asset Bundles (DAB)

```
databricks.yml
      ↓
  ┌───┴───┐
  │       │
 dev    prod
```

### Deployment Process

1. Validate bundle: `databricks bundle validate`
2. Deploy to target: `databricks bundle deploy -t <env>`
3. Execute workflows via Databricks Jobs

## Security Considerations

- Secrets stored in Databricks Secret Scopes
- No credentials in code/config files
- Unity Catalog for data governance
- Fine-grained access control (FGAC)

## Performance Optimization

- Delta Lake for ACID transactions
- Z-ordering for query optimization
- Partition pruning
- Adaptive Query Execution (AQE)
- Caching for frequently accessed data

## Monitoring & Observability

- OpenTelemetry tracing
- Structured logging
- Databricks job metrics
- Data quality metrics

## Future Enhancements

1. **Streaming Support:** Add structured streaming for real-time processing
2. **ML Integration:** Integrate ML models in Gold layer
3. **Data Quality Framework:** Automated DQ checks
4. **CI/CD Pipeline:** Automated testing and deployment
