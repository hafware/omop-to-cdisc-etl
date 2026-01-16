# Quick Start Guide - OMOP to CDISC ETL

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database Connection

Edit `config/study_config.yaml`:

```yaml
omop_database:
  type: "postgresql"
  host: "your-database-host"
  port: 5432
  database: "omop_cdm"
  username: "your-username"
  password: "your-password"
  schema: "cdm_v5"
```

### 3. Configure Study Details

Update study information in `config/study_config.yaml`:

```yaml
study_info:
  study_id: "YOUR_STUDY_ID"
  study_name: "Your Study Name"
  sponsor: "Your Organization"
  reference_date: "2024-01-01"  # For age calculation
```

## Usage

### Run Full ETL Pipeline

```bash
python src/main.py --config config/study_config.yaml
```

This will:
1. Extract all OMOP tables
2. Transform to SDTM domains
3. Generate ADaM datasets
4. Validate outputs

### Run Specific Domains

```bash
# Generate only Demographics
python src/main.py --domains DM

# Generate multiple domains
python src/main.py --domains DM,VS,LB,AE
```

### Run Examples

```bash
python examples.py
```

This demonstrates:
- Demographics extraction
- Laboratory results transformation
- ADSL generation
- Custom transformations

## Output Structure

```
output/
├── sdtm/
│   ├── dm.csv       # Demographics
│   ├── sv.csv       # Subject Visits
│   ├── lb.csv       # Laboratory Results
│   ├── vs.csv       # Vital Signs
│   └── ...
├── adam/
│   ├── adsl.csv     # Subject-Level Analysis
│   ├── adae.csv     # Adverse Events Analysis
│   ├── adlb.csv     # Laboratory Analysis
│   └── ...
└── logs/
    └── etl_[timestamp].log
```

## SDTM Domains Generated

- **DM** - Demographics
- **SV** - Subject Visits
- **MH** - Medical History
- **CM** - Concomitant Medications
- **EX** - Exposure (Study Treatment)
- **PR** - Procedures
- **LB** - Laboratory Results
- **VS** - Vital Signs
- **AE** - Adverse Events
- **DS** - Disposition

## ADaM Datasets Generated

- **ADSL** - Subject-Level Analysis Dataset
- **ADAE** - Adverse Events Analysis
- **ADLB** - Laboratory Analysis
- **ADVS** - Vital Signs Analysis

## Common Issues

### Database Connection Errors

**Problem:** Cannot connect to OMOP database

**Solution:**
1. Verify credentials in `config/study_config.yaml`
2. Check database is accessible from your network
3. Ensure correct database driver is installed:
   - PostgreSQL: `pip install psycopg2-binary`
   - SQL Server: `pip install pyodbc`
   - Oracle: `pip install cx_Oracle`

### Missing OMOP Tables

**Problem:** Error extracting OMOP tables

**Solution:**
1. Verify your OMOP CDM version (should be 5.4)
2. Check schema name in configuration
3. Ensure tables exist: `SELECT * FROM information_schema.tables WHERE table_schema = 'cdm_v5'`

### Terminology Mapping Issues

**Problem:** Unmapped codes or terminology conflicts

**Solution:**
1. Review mapping files in `mappings/` directory
2. Add custom mappings as needed
3. Check OMOP vocabulary tables are populated

### Memory Issues

**Problem:** Out of memory with large datasets

**Solution:**
1. Enable chunking in `config/study_config.yaml`:
   ```yaml
   processing:
     chunk_size: 10000
     use_low_memory: true
   ```
2. Process domains separately
3. Filter to specific person_ids

## Customization

### Add Custom Mapping

1. Create mapping file in `mappings/`:
```yaml
# mappings/custom_domain.yaml
domain: XX
variables:
  XXTEST:
    source: measurement.measurement_concept_id
    mapping:
      12345: "TEST1"
      67890: "TEST2"
```

2. Update `config/study_config.yaml`:
```yaml
sdtm:
  domains:
    - XX  # Add your domain
```

### Modify Transformations

Edit transformer files in `src/transformers/`:
```python
# src/transformers/my_transformer.py
class MyTransformer:
    def transform(self, omop_data):
        # Your custom logic
        pass
```

## Validation

### Run Validation Only

```bash
python src/main.py --validate-only
```

### Check Output Quality

```python
from src.validators.sdtm_validator import SDTMValidator

validator = SDTMValidator(config)
results = validator.validate_domain('DM', dm_dataframe)

if results['valid']:
    print("✓ All checks passed")
else:
    print(f"Found {results['issue_count']} issues:")
    for issue in results['issues']:
        print(f"  - {issue}")
```

## Support

- **Documentation**: See `docs/` directory
- **Mapping Guide**: `docs/mapping_guide.md`
- **Examples**: `examples.py`
- **Issues**: Check logs in `output/logs/`

## Next Steps

1. **Review Output**: Check generated SDTM/ADaM files
2. **Validate**: Run formal validation (Pinnacle 21 if available)
3. **Customize**: Adjust mappings for your specific needs
4. **Document**: Keep track of mapping decisions
5. **Iterate**: Refine based on validation results

## Tips

- Start with small subset of data (use `person_ids_file`)
- Validate each domain before proceeding to next
- Keep detailed logs of transformation decisions
- Review CDISC IG for specific requirements
- Test with known good data first

## Resources

- OMOP CDM: https://ohdsi.github.io/CommonDataModel/
- CDISC SDTM: https://www.cdisc.org/standards/foundational/sdtm
- CDISC ADaM: https://www.cdisc.org/standards/foundational/adam
- OHDSI Forums: https://forums.ohdsi.org/
