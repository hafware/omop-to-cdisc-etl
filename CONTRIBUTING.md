# Contributing to OMOP-CDISC ETL

Thank you for your interest in contributing to the OMOP-CDISC ETL project! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Community](#community)

## Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behaviors:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behaviors:**
- Trolling, insulting/derogatory comments, and personal attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

## How Can I Contribute?

### Reporting Bugs

**Before submitting a bug report:**
- Check the documentation
- Check existing issues to avoid duplicates
- Collect relevant information (OS, Python version, error messages)

**When submitting:**
- Use a clear, descriptive title
- Provide step-by-step reproduction instructions
- Include actual vs expected behavior
- Add screenshots if applicable
- Include relevant configuration (sanitized of credentials)

**Template:**
```markdown
## Bug Description
[Clear description of the bug]

## Steps to Reproduce
1. 
2. 
3. 

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS: 
- Python Version: 
- OMOP CDM Version: 
- Database: 

## Additional Context
[Any other relevant information]
```

### Suggesting Enhancements

**Before suggesting:**
- Check if the enhancement already exists
- Check if it's in the roadmap
- Consider if it fits project scope

**When suggesting:**
- Use clear, descriptive title
- Provide detailed description
- Explain why this would be useful
- Provide examples if possible

### Contributing Code

We welcome contributions! Areas where help is especially needed:

**High Priority:**
- [ ] Additional SDTM domain transformers (SV, MH, EX, etc.)
- [ ] ADaM dataset generators (ADAE, ADLB, ADVS)
- [ ] Unit tests for existing transformers
- [ ] Integration tests
- [ ] Performance optimizations

**Medium Priority:**
- [ ] Additional vocabulary mappings
- [ ] Support for more databases (MySQL, Snowflake)
- [ ] Validation rule enhancements
- [ ] Documentation improvements
- [ ] Example use cases

**Would Be Nice:**
- [ ] Web UI for configuration
- [ ] Real-time monitoring dashboard
- [ ] Cloud deployment templates
- [ ] Docker compose configurations

### Contributing Documentation

Documentation is crucial! Ways to help:

- Fix typos or unclear explanations
- Add examples and use cases
- Translate documentation to other languages
- Create video tutorials
- Write blog posts about your experience

## Development Setup

### Prerequisites

- Python 3.8+
- PostgreSQL, SQL Server, or Oracle database
- Git
- Virtual environment tool (venv, conda, etc.)

### Setup Steps

1. **Fork the repository**
```bash
# On GitHub, click "Fork" button
```

2. **Clone your fork**
```bash
git clone https://github.com/YOUR_USERNAME/omop-to-cdisc-etl.git
cd omop-to-cdisc-etl
```

3. **Add upstream remote**
```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/omop-to-cdisc-etl.git
```

4. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

5. **Install dependencies**
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies
```

6. **Install pre-commit hooks**
```bash
pre-commit install
```

7. **Run tests to verify setup**
```bash
pytest tests/
```

### Development Workflow

1. **Create a branch**
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

2. **Make your changes**
- Write code
- Add tests
- Update documentation

3. **Run tests**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_transformers.py::test_dm_transformer
```

4. **Run linters**
```bash
# Format code
black src/

# Check style
flake8 src/

# Type checking
mypy src/
```

5. **Commit changes**
```bash
git add .
git commit -m "feat: add new transformer for VS domain"
```

**Commit message format:**
```
<type>: <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat: add MI transformer for microscopic findings

- Implement biomarker mapping (ER, PR, HER2)
- Add Ki-67 support
- Include validation rules

Closes #123
```

6. **Push to your fork**
```bash
git push origin feature/your-feature-name
```

7. **Create Pull Request**
- Go to GitHub
- Click "New Pull Request"
- Fill in template
- Request review

## Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications:

- Line length: 100 characters (not 79)
- Use type hints for all functions
- Docstrings for all public functions (Google style)
- Use f-strings for formatting

**Example:**
```python
def transform_demographics(
    omop_data: pd.DataFrame,
    study_id: str,
    reference_date: Optional[datetime] = None
) -> pd.DataFrame:
    """
    Transform OMOP person data to SDTM DM domain.
    
    Args:
        omop_data: DataFrame with OMOP person table data
        study_id: Study identifier for STUDYID variable
        reference_date: Reference date for age calculation
        
    Returns:
        DataFrame with SDTM DM domain
        
    Raises:
        ValueError: If omop_data is empty
        KeyError: If required columns are missing
        
    Example:
        >>> dm = transform_demographics(person_df, "STUDY001")
        >>> print(dm.columns)
        ['STUDYID', 'DOMAIN', 'USUBJID', 'AGE', 'SEX', ...]
    """
    if omop_data.empty:
        raise ValueError("OMOP data cannot be empty")
    
    # Implementation
    ...
```

### File Structure

```
src/
├── extractors/          # Database extraction
│   ├── __init__.py
│   ├── base_extractor.py
│   └── omop_extractor.py
├── transformers/        # SDTM transformation
│   ├── __init__.py
│   ├── base_transformer.py
│   └── dm_transformer.py
├── generators/          # ADaM generation
│   ├── __init__.py
│   └── adsl_generator.py
├── validators/          # Validation rules
│   ├── __init__.py
│   └── sdtm_validator.py
└── utils/              # Utility functions
    ├── __init__.py
    └── utils.py
```

### Naming Conventions

- Classes: `PascalCase` (e.g., `DMTransformer`)
- Functions: `snake_case` (e.g., `extract_demographics`)
- Constants: `UPPER_CASE` (e.g., `MAX_AGE`)
- Private methods: `_leading_underscore` (e.g., `_validate_data`)

### Error Handling

```python
# Good
try:
    result = process_data(data)
except ValidationError as e:
    logger.error(f"Validation failed: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise ProcessingError("Failed to process data") from e

# Bad
try:
    result = process_data(data)
except:  # Never use bare except
    pass  # Never silently fail
```

## Testing Guidelines

### Test Structure

```
tests/
├── unit/                # Unit tests
│   ├── test_transformers.py
│   └── test_validators.py
├── integration/         # Integration tests
│   └── test_etl_pipeline.py
├── fixtures/           # Test data
│   ├── omop_sample.csv
│   └── expected_sdtm.csv
└── conftest.py         # Pytest configuration
```

### Writing Tests

**Unit Test Example:**
```python
import pytest
from src.transformers.dm_transformer import DMTransformer

class TestDMTransformer:
    @pytest.fixture
    def sample_omop_data(self):
        return pd.DataFrame({
            'person_id': [1, 2],
            'gender_concept_id': [8507, 8532],
            'year_of_birth': [1980, 1975],
            'race_concept_id': [8527, 8515]
        })
    
    def test_transform_creates_required_columns(self, sample_omop_data):
        transformer = DMTransformer('STUDY001')
        result = transformer.transform(sample_omop_data)
        
        required_cols = ['STUDYID', 'DOMAIN', 'USUBJID', 'SUBJID', 
                        'RFSTDTC', 'AGE', 'SEX', 'RACE']
        assert all(col in result.columns for col in required_cols)
    
    def test_sex_mapping(self, sample_omop_data):
        transformer = DMTransformer('STUDY001')
        result = transformer.transform(sample_omop_data)
        
        assert result.loc[0, 'SEX'] == 'M'  # 8507 -> Male
        assert result.loc[1, 'SEX'] == 'F'  # 8532 -> Female
    
    def test_invalid_data_raises_error(self):
        transformer = DMTransformer('STUDY001')
        with pytest.raises(ValueError):
            transformer.transform(pd.DataFrame())
```

### Test Coverage

- Aim for >80% code coverage
- 100% coverage for critical paths
- Test edge cases and error conditions

```bash
# Run with coverage report
pytest --cov=src --cov-report=html tests/

# Open coverage report
open htmlcov/index.html
```

## Documentation

### Docstrings

Use Google-style docstrings:

```python
def function_with_types_in_docstring(param1: int, param2: str) -> bool:
    """
    Summary line (one sentence).
    
    Extended description of function (optional).
    
    Args:
        param1: Description of param1 (type already in signature)
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: Description of when this is raised
        TypeError: Description of when this is raised
        
    Example:
        >>> result = function_with_types_in_docstring(5, "hello")
        >>> print(result)
        True
    """
```

### README Updates

When adding features, update:
- Main README.md with feature description
- Relevant documentation in docs/
- CHANGELOG.md with changes

### Code Comments

```python
# Good comments explain WHY
# Calculate study day with no day 0 per CDISC SDTM IG
if event_date >= reference_date:
    study_day = (event_date - reference_date).days + 1
else:
    study_day = (event_date - reference_date).days

# Bad comments explain WHAT (code should be self-explanatory)
# Add 1 to days
study_day = days + 1
```

## Pull Request Process

### Before Submitting

- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Commit messages follow convention
- [ ] Branch is up to date with main

### PR Template

```markdown
## Description
[Brief description of changes]

## Type of Change
- [ ] Bug fix (non-breaking change fixing an issue)
- [ ] New feature (non-breaking change adding functionality)
- [ ] Breaking change (fix or feature causing existing functionality to not work)
- [ ] Documentation update

## Motivation
[Why is this change needed? What problem does it solve?]

## Changes Made
- 
- 
- 

## Testing
[Describe tests you ran to verify your changes]

## Checklist
- [ ] My code follows the style guidelines
- [ ] I have performed a self-review
- [ ] I have commented my code where needed
- [ ] I have updated the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective
- [ ] New and existing unit tests pass locally

## Screenshots (if applicable)

## Related Issues
Closes #[issue number]
```

### Review Process

1. Maintainer reviews code
2. Automated checks run (tests, linting)
3. Feedback provided via comments
4. You address feedback
5. Maintainer approves
6. Code is merged

**Timeline:** Expect 1-7 days for initial review

## Community

### Communication Channels

- **GitHub Issues:** Bug reports, feature requests
- **GitHub Discussions:** Q&A, general discussion
- **Email:** [project-email@example.com]

### Getting Help

**For technical questions:**
1. Check documentation first
2. Search existing issues
3. Ask in GitHub Discussions
4. Create new issue if needed

**For contributions:**
1. Comment on issue you want to work on
2. Wait for assignment/approval
3. Start working on your branch
4. Submit PR when ready

### Recognition

Contributors are recognized:
- In CONTRIBUTORS.md file
- In release notes
- In project README (for significant contributions)

## Additional Resources

- [OMOP CDM Documentation](https://ohdsi.github.io/CommonDataModel/)
- [CDISC SDTM Implementation Guide](https://www.cdisc.org/standards/foundational/sdtm)
- [OHDSI Forums](https://forums.ohdsi.org/)
- [Python Style Guide (PEP 8)](https://www.python.org/dev/peps/pep-0008/)

## Questions?

Don't hesitate to ask! We're here to help.

**Thank you for contributing to OMOP-CDISC ETL! 🎉**
