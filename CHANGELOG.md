# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Additional SDTM domain transformers (SV, MH, EX, PR, VS, EG, QS, AE, DS)
- Additional ADaM generators (ADAE, ADLB, ADVS, ADCM, ADEX)
- File loaders (CSV, SAS XPT)
- Define.xml generation
- Pinnacle 21 validation integration
- Web UI for configuration

## [1.0.0] - 2026-01-15

### Added
- Initial release of OMOP-CDISC ETL framework
- Core ETL architecture with modular design
- OMOP extractor with support for PostgreSQL, SQL Server, Oracle
- Demographics (DM) transformer with complete implementation
  - Sex, race, ethnicity mappings
  - Age calculation
  - Death flag handling
  - Reference date support
- Laboratory (LB) transformer with:
  - Test categorization (chemistry, hematology, coagulation)
  - LOINC code support
  - Normal range indicators
  - Specimen type handling
  - Unit conversions
- ADSL generator with:
  - Analysis flags (SAFFL, ITTFL, FASFL)
  - Treatment variables
  - Derived dates
  - Baseline demographics
  - Disposition information
- Utility functions module with:
  - Date utilities (ISO 8601, study days, age calculation)
  - SDTM utilities (USUBJID creation, sequence numbers, baseline flags)
  - Validation utilities (required vars, null checks, controlled terms)
  - Data quality utilities (missingness, outliers, distributions)
- Comprehensive documentation:
  - README with architecture overview
  - QUICKSTART guide
  - Detailed mapping guide (50+ pages)
  - PROJECT_STRUCTURE documentation
  - Scientific literature review (20+ papers)
  - Executive summary
  - BibTeX references for academic citations
- Configuration framework:
  - YAML-based configuration
  - Study configuration template
  - Demographics mapping template
  - Extensible for custom mappings
- Example scripts demonstrating:
  - DM transformation
  - LB transformation with filtering
  - ADSL generation
  - Full pipeline execution
  - Domain-specific processing
- Requirements.txt with all dependencies
- MIT License

### Oncology Extension (Breast Cancer)
- OMOP Oncology Extractor with:
  - Breast cancer cohort identification
  - Biomarker extraction (ER, PR, HER2, Ki-67, BRCA1/2)
  - TNM staging extraction
  - Episode data extraction
  - Treatment regimen identification (AC, TCH, FEC patterns)
- Breast Cancer Specific Guide (40+ pages) with:
  - OMOP Oncology Extension details
  - SDTM oncology domains (TU, TR, MI, GF, RS, DD)
  - Molecular subtype definitions
  - Biomarcador mappings
  - Treatment regimen patterns
  - Implementation examples
- Justification and Benefits document:
  - Scientific justification
  - Regulatory justification  
  - Business case with ROI analysis
  - Use cases
  - Risk analysis

### Documentation
- Scientific Literature Review analyzing 20+ peer-reviewed papers
- Executive Summary with evidence-based recommendations
- Complete BibTeX bibliography
- Breast Cancer Specific implementation guide
- Justification and Benefits comprehensive analysis

### GitHub Readiness
- LICENSE (MIT)
- .gitignore configured for Python, data, PHI protection
- CONTRIBUTING.md with development guidelines
- CHANGELOG.md (this file)

## [0.9.0] - 2026-01-10 (Beta)

### Added
- Initial framework design
- Basic OMOP extractor prototype
- DM transformer proof-of-concept
- Configuration structure

### Changed
- Refactored to modular architecture

## [0.1.0] - 2026-01-05 (Alpha)

### Added
- Project initialization
- Basic structure
- Research phase

---

## Version Numbering

This project uses [Semantic Versioning](https://semver.org/):

- **MAJOR** version: Incompatible API changes
- **MINOR** version: Backwards-compatible functionality additions
- **PATCH** version: Backwards-compatible bug fixes

## Change Categories

- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Vulnerability fixes

## Links

- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
- [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
- [Conventional Commits](https://www.conventionalcommits.org/)
