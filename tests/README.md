# Testing Guide for "The Human Stack"

This document describes the comprehensive testing strategy for the book.

## Overview

The book is treated as a software project with automated tests covering:

- **Unit Tests**: Individual chapter structure, style compliance, and fact accuracy
- **Integration Tests**: Document build, cross-references, and output generation
- **Quality Tests**: SRS compliance and content completeness

## Test Structure

```
tests/
├── unit/
│   ├── test_chapter_structure.py    # Chapter structure and content requirements
│   ├── test_style_compliance.py      # SRS style rules (no generic advice, engineering vocabulary)
│   └── test_fact_accuracy.py         # Numerical values and biochemical facts
└── integration/
    └── test_build_output.py          # Document build and cross-references
```

## Running Tests

### Quick Test (Fast Only)
```bash
pytest -m "not slow"
```

### All Tests
```bash
pytest
```

### With Coverage
```bash
pytest --cov=src/main/asciidoc --cov-report=html
```

### Using Make
```bash
make test              # Fast tests only
make test-all          # All tests
make test-coverage     # With coverage report
```

## Test Categories

### 1. Structure Tests (`test_chapter_structure.py`)

Validates each module:
- File exists
- Contains required subsections
- Meets minimum word count
- Contains required technical terms
- SRS pillar coverage

### 2. Style Compliance Tests (`test_style_compliance.py`)

Enforces SRS style rules:
- **Rule 1**: No generic health advice phrases
- **Rule 2**: Systems engineering vocabulary used
- **Rule 3**: Technical terms used correctly
- **Rule 4**: Quantitative specificity

### 3. Fact Accuracy Tests (`test_fact_accuracy.py`)

Validates:
- Numerical values match scientific consensus
- Biochemical pathways described correctly
- Internal consistency across chapters
- No inappropriate medical claims

### 4. Integration Tests (`test_build_output.py`)

Validates complete document:
- Builds with asciidoctor
- Cross-references are valid
- External links work (slow test)
- TOC generation
- SRS compliance

## Reference Values Checked

| Parameter | Expected Range | Source |
|-----------|---------------|--------|
| Normal systolic BP | ≤120 mmHg | ACC/AHA 2017 |
| Normal fasting glucose | <100 mg/dL | ADA |
| Ancestral sodium intake | 600-800 mg/day | Est. from hunter-gatherer data |
| Human cells | ~30 trillion | Sender et al. 2016 |
| Microbial cells | ~39 trillion | Sender et al. 2016 |
| Colonocyte butyrate fuel | ~70% | Donohoe et al. 2011 |

## Adding New Tests

To add a new test:

1. Create a new test file in `tests/unit/` or `tests/integration/`
2. Prefix test functions with `test_`
3. Use `pytest.mark.skipif` for conditional tests
4. Use `pytest.mark.slow` for long-running tests

Example:
```python
import pytest

@pytest.mark.slow
def test_external_links():
    # Check all external links
    pass
```

## Continuous Integration

For CI/CD:

```yaml
# .github/workflows/test.yml example
- run: pytest -m "not slow"
- run: pytest --cov --cov-report=xml
```
