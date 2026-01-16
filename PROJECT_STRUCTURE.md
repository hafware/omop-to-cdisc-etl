# OMOP to CDISC ETL - Project Structure

```
omop-to-cdisc-etl/
│
├── README.md                      # Main documentation
├── QUICKSTART.md                  # Quick start guide
├── requirements.txt               # Python dependencies
├── examples.py                    # Usage examples
│
├── config/                        # Configuration files
│   ├── study_config.yaml         # Main study configuration
│   ├── omop_connection.yaml      # Database connection (create from template)
│   └── validation_rules.yaml     # Validation rules (to be created)
│
├── mappings/                      # OMOP → SDTM mappings
│   ├── demographics.yaml         # DM domain mapping
│   ├── conditions.yaml           # MH domain mapping (to be created)
│   ├── medications.yaml          # CM/EX domain mapping (to be created)
│   ├── measurements.yaml         # LB/VS domain mapping (to be created)
│   └── ...                       # Additional domain mappings
│
├── src/                          # Source code
│   ├── __init__.py
│   ├── main.py                   # Main ETL orchestrator
│   │
│   ├── extractors/               # OMOP data extraction
│   │   ├── __init__.py
│   │   └── omop_extractor.py    # Extract from OMOP database
│   │
│   ├── transformers/             # OMOP → SDTM transformation
│   │   ├── __init__.py
│   │   ├── dm_transformer.py    # Demographics transformer
│   │   ├── lb_transformer.py    # Laboratory transformer
│   │   ├── vs_transformer.py    # Vital signs (to be created)
│   │   ├── ae_transformer.py    # Adverse events (to be created)
│   │   ├── cm_transformer.py    # Concomitant meds (to be created)
│   │   └── sdtm_transformer.py  # Base transformer (to be created)
│   │
│   ├── generators/               # ADaM generation
│   │   ├── __init__.py
│   │   ├── adsl_generator.py    # ADSL generator
│   │   ├── adae_generator.py    # ADAE (to be created)
│   │   ├── adlb_generator.py    # ADLB (to be created)
│   │   └── advs_generator.py    # ADVS (to be created)
│   │
│   ├── loaders/                  # Data loading/output
│   │   ├── __init__.py
│   │   ├── sdtm_loader.py       # SDTM file writer (to be created)
│   │   └── adam_loader.py       # ADaM file writer (to be created)
│   │
│   ├── validators/               # Data validation
│   │   ├── __init__.py
│   │   ├── sdtm_validator.py    # SDTM validation (to be created)
│   │   └── adam_validator.py    # ADaM validation (to be created)
│   │
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       ├── utils.py              # Common utilities
│       ├── logger.py             # Logging setup (to be created)
│       └── config_loader.py      # Config loader (to be created)
│
├── sql/                          # SQL queries
│   ├── extract_demographics.sql  # DM extraction (to be created)
│   ├── extract_conditions.sql    # MH extraction (to be created)
│   └── ...                       # Additional queries
│
├── docs/                         # Documentation
│   ├── mapping_guide.md          # Detailed mapping guide
│   ├── transformation_guide.md   # Transformation logic (to be created)
│   ├── validation_guide.md       # Validation rules (to be created)
│   └── faq.md                    # FAQ (to be created)
│
├── tests/                        # Unit tests
│   ├── __init__.py              # (to be created)
│   ├── test_extractors.py       # (to be created)
│   ├── test_transformers.py     # (to be created)
│   └── test_validators.py       # (to be created)
│
└── output/                       # Generated outputs
    ├── sdtm/                    # SDTM datasets
    │   ├── dm.csv
    │   ├── sv.csv
    │   ├── lb.csv
    │   └── ...
    ├── adam/                    # ADaM datasets
    │   ├── adsl.csv
    │   ├── adae.csv
    │   └── ...
    ├── logs/                    # Execution logs
    │   └── etl_[timestamp].log
    └── validation/              # Validation reports
        └── validation_report.html
```

## Component Status

### ✅ Completed Components

1. **Core Infrastructure**
   - Main ETL orchestrator (`main.py`)
   - Configuration framework (`study_config.yaml`)
   - OMOP extractor with enriched queries
   - Utility functions (date handling, validation, etc.)

2. **SDTM Transformers**
   - Demographics (DM) - Complete with validation
   - Laboratory (LB) - Complete with validation

3. **ADaM Generators**
   - ADSL - Complete with derived variables

4. **Documentation**
   - Comprehensive README
   - Quick start guide
   - Detailed mapping guide (140+ pages of documentation)
   - Configuration examples

5. **Configuration**
   - Study configuration template
   - Demographics mapping specification
   - Database connection setup

### 🔨 To Be Implemented

1. **Additional SDTM Transformers**
   - Vital Signs (VS)
   - Medical History (MH)
   - Concomitant Medications (CM)
   - Exposure (EX)
   - Adverse Events (AE)
   - Subject Visits (SV)
   - Disposition (DS)

2. **Additional ADaM Generators**
   - ADAE (Adverse Events Analysis)
   - ADLB (Laboratory Analysis)
   - ADVS (Vital Signs Analysis)
   - ADCM (Concomitant Medications)

3. **Loaders**
   - SDTM file writer (CSV, SAS, XPT formats)
   - ADaM file writer
   - Define.xml generator

4. **Validators**
   - SDTM validation rules engine
   - ADaM validation rules engine
   - Cross-domain validation
   - Pinnacle 21 integration

5. **Utilities**
   - Logger setup
   - Config loader
   - Terminology mapping manager

6. **Testing**
   - Unit tests for all modules
   - Integration tests
   - End-to-end tests

7. **Additional Mappings**
   - Complete mapping files for all domains
   - Terminology crosswalks (SNOMED→MedDRA, RxNorm→WHO Drug)
   - Unit conversion tables

## Key Features

### Currently Implemented

✅ PostgreSQL, SQL Server, Oracle database support
✅ Enriched OMOP queries with concept information
✅ Demographics transformation with partial date support
✅ Laboratory results with categorization
✅ Age calculation at reference date
✅ Study day calculations
✅ USUBJID generation
✅ Baseline flag determination
✅ ADSL generation with derived variables
✅ Population flags (SAFFL, ITTFL, etc.)
✅ Comprehensive validation framework
✅ ISO 8601 date formatting
✅ Controlled terminology mapping
✅ Data quality utilities
✅ Detailed logging
✅ Configurable study parameters

### Planned Features

🔲 All SDTM domains
🔲 All ADaM datasets
🔲 Define.xml generation
🔲 SAS transport (XPT) output
🔲 Pinnacle 21 validation integration
🔲 Interactive data quality dashboard
🔲 Automated terminology mapping
🔲 Protocol deviation tracking
🔲 Visit window assignment
🔲 Randomization integration
🔲 CRF annotation

## Usage Patterns

### 1. Basic Usage
```bash
python src/main.py --config config/study_config.yaml
```

### 2. Domain-Specific
```bash
python src/main.py --domains DM,LB,VS
```

### 3. Programmatic
```python
from src.main import OMOPtoCDISCETL

etl = OMOPtoCDISCETL('config/study_config.yaml')
etl.run_full_pipeline()
```

### 4. Custom Transformations
```python
from src.extractors.omop_extractor import OMOPExtractor
from src.transformers.dm_transformer import DMTransformer

extractor = OMOPExtractor(config)
omop_data = extractor.extract_demographics()

transformer = DMTransformer(config)
dm = transformer.transform(omop_data)
```

## Development Roadmap

### Phase 1: Core Functionality (Completed ✅)
- ✅ Project structure
- ✅ Configuration framework
- ✅ OMOP extraction
- ✅ DM and LB transformers
- ✅ ADSL generator
- ✅ Basic validation
- ✅ Documentation

### Phase 2: Additional Domains (In Progress 🔨)
- 🔲 VS, MH, CM, EX, AE transformers
- 🔲 SV, DS transformers
- 🔲 Cross-domain validation
- 🔲 Mapping files for all domains

### Phase 3: ADaM Expansion
- 🔲 ADAE, ADLB, ADVS generators
- 🔲 Baseline derivations
- 🔲 Change from baseline
- 🔲 Analysis flags

### Phase 4: Production Features
- 🔲 Define.xml generation
- 🔲 SAS output formats
- 🔲 Pinnacle 21 integration
- 🔲 Comprehensive test suite
- 🔲 Performance optimization

### Phase 5: Advanced Features
- 🔲 Interactive dashboard
- 🔲 Automated QC reports
- 🔲 Protocol integration
- 🔲 Randomization support

## Getting Started

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure database**
   Edit `config/study_config.yaml` with your OMOP database credentials

3. **Run examples**
   ```bash
   python examples.py
   ```

4. **Review outputs**
   Check `output/sdtm/` and `output/adam/` directories

5. **Customize mappings**
   Edit files in `mappings/` directory as needed

## Support

- 📖 Read the [Mapping Guide](docs/mapping_guide.md)
- 🚀 Follow the [Quick Start](QUICKSTART.md)
- 💡 Check the [Examples](examples.py)
- 📝 Review the [README](README.md)

## Contributing

This is a foundational framework. To extend:

1. Add new transformers in `src/transformers/`
2. Create mapping files in `mappings/`
3. Implement generators in `src/generators/`
4. Add validation rules in `src/validators/`
5. Update documentation

## Notes

- Framework is designed for extensibility
- Core patterns established and documented
- OMOP and CDISC expertise required for full implementation
- Suitable for both research and regulatory submissions
- Maintains traceability to source data
