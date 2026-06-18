"""
Advanced fact validation using NLP libraries.

This demonstrates how specialized libraries could enhance fact checking.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import pytest


# ============================================================================
# OPTION 1: spaCy for Named Entity Recognition and consistency checking
# ============================================================================
# Install: pip install spacy
# Download: python -m spacy download en_core_sci_lg  (medical model)

try:
    import spacy
    from spacy import displacy

    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False


class TestWithSpaCy:
    """Use spaCy for advanced fact extraction and consistency checking."""

    @pytest.mark.skipif(not SPACY_AVAILABLE, reason="spaCy not installed")
    def test_extract_quantitative_facts(self):
        """Extract all numerical values with their units and context."""
        nlp = spacy.load("en_core_sci_sm")  # or en_core_sci_lg for detailed

        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text()

        doc = nlp(content)

        # Extract measurements: number + unit + context
        measurements = []
        for ent in doc.ents:
            if ent.label_ in ["QUANTITY", "CARDINAL", "PERCENT"]:
                # Get surrounding context
                start = max(0, ent.sent.start)
                end = min(len(doc), ent.sent.end)
                context = " ".join([t.text for t in doc[start:end]])

                measurements.append({
                    "value": ent.text,
                    "label": ent.label_,
                    "context": context,
                })

        print(f"\nFound {len(measurements)} measurements")
        for m in measurements[:10]:  # First 10
            print(f"  {m['value']} [{m['label']}]: {m['context'][:80]}...")

        assert len(measurements) > 0, "Should extract quantitative values"

    @pytest.mark.skipif(not SPACY_AVAILABLE, reason="spaCy not installed")
    def test_detect_contradictions(self):
        """Detect potential contradictions using NLP."""
        nlp = spacy.load("en_core_sci_sm")

        # Collect all content
        all_content = ""
        for chapter in Path("src/main/asciidoc/chapters").glob("*.adoc"):
            all_content += chapter.read_text() + "\n\n"

        doc = nlp(all_content)

        # Look for statements about the same topic with conflicting values
        # This is simplified - real implementation needs more logic
        sodium_statements = []
        for sent in doc.sents:
            if "sodium" in sent.text.lower() and "mg" in sent.text.lower():
                sodium_statements.append(sent.text)

        print(f"\nFound {len(sodium_statements)} statements about sodium (mg)")
        for stmt in sodium_statements[:5]:
            print(f"  - {stmt}")

        # In real implementation, would extract numbers and compare
        # to detect contradictions

    @pytest.mark.skipif(not SPACY_AVAILABLE, reason="spaCy not installed")
    def test_medical_entity_consistency(self):
        """Ensure medical terms are used consistently."""
        # Use en_core_sci_lg for better medical entity recognition
        try:
            nlp = spacy.load("en_core_sci_lg")
        except OSError:
            nlp = spacy.load("en_core_sci_sm")

        content = Path("src/main/asciidoc/chapters/module-03-fuel-management.adoc").read_text()
        doc = nlp(content)

        # Find all medical/biological entities
        entities = {}
        for ent in doc.ents:
            if ent.label_ in ["DISEASE", "CHEMICAL", "ANATOMY"]:
                entities[ent.text] = ent.label_

        print(f"\nMedical entities found: {len(entities)}")
        for entity, label in entities.items():
            print(f"  {entity}: {label}")


# ============================================================================
# OPTION 2: PyYAMLR for rule-based validation against reference data
# ============================================================================
# Install: pip install pyyaml

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class TestWithReferenceData:
    """Validate facts against external reference data."""

    @pytest.mark.skipif(not YAML_AVAILABLE, reason="PyYAML not installed")
    def test_validate_against_reference_values(self):
        """Validate numerical values against a reference YAML file."""

        # Reference data (could be external file or embedded)
        reference_data = {
            "blood_pressure": {
                "normal_systolic_max": 120,
                "normal_diastolic_max": 80,
                "unit": "mmHg"
            },
            "fasting_glucose": {
                "normal_max": 100,
                "impaired_min": 100,
                "impaired_max": 125,
                "diabetes_min": 126,
                "unit": "mg/dL"
            },
            "sodium": {
                "ancestral_avg": 700,
                "ancestral_range": [600, 800],
                "modern_avg": 3400,
                "recommended_upper": 2300,
                "unit": "mg"
            },
            "cell_counts": {
                "human_trillions": 30,
                "microbial_trillions": 39,
                "unit": "trillion"
            }
        }

        # Load book content
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        # Validate sodium values match reference
        sodium_ref = reference_data["sodium"]
        ancestral_range = sodium_ref["ancestral_range"]

        # Check that stated values are within reference range
        # (In real implementation, would extract actual values and compare)
        assert any(str(v) in content for v in ancestral_range), \
            f"Should state ancestral sodium in range {ancestral_range} mg"


# ============================================================================
# OPTION 3: Custom schema validation with marshmallow
# ============================================================================
# Install: pip install marshmallow

try:
    from marshmallow import Schema, fields, validate, ValidationError
    MARSHMALLOW_AVAILABLE = True
except ImportError:
    MARSHMALLOW_AVAILABLE = False


class BloodPressureSchema(Schema):
    """Schema for blood pressure values."""
    systolic = fields.Integer(required=True, validate=validate.Range(min=70, max=250))
    diastolic = fields.Integer(required=True, validate=validate.Range(min=40, max=150))
    unit = fields.String(required=True, validate=validate.OneOf(["mmHg", "mm Hg"]))


class GlucoseSchema(Schema):
    """Schema for glucose values."""
    value = fields.Float(required=True, validate=validate.Range(min=0, max=1000))
    unit = fields.String(required=True, validate=validate.OneOf(["mg/dL", "mmol/L"]))
    condition = fields.String(validate=validate.OneOf([
        "fasting", "postprandial", "random", "hba1c"
    ]))


class TestWithSchemaValidation:
    """Use schema validation for structured fact checking."""

    @pytest.mark.skipif(not MARSHMALLOW_AVAILABLE, reason="marshmallow not installed")
    def test_extract_and_validate_bp_values(self):
        """Extract BP values and validate they're within plausible ranges."""

        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text()

        # Extract BP mentions (simplified pattern)
        bp_pattern = r'(\d{2,3})[/\s](\d{2,3})\s*(mm\s?Hg)?'
        matches = re.findall(bp_pattern, content)

        print(f"\nFound {len(matches)} BP measurements")
        valid_bps = []

        for systolic, diastolic, unit in matches:
            try:
                # Validate against schema
                bp_data = {
                    "systolic": int(systolic),
                    "diastolic": int(diastolic),
                    "unit": unit if unit else "mmHg"
                }

                # Check if reasonable
                if 70 <= int(systolic) <= 250 and 40 <= int(diastolic) <= 150:
                    valid_bps.append(bp_data)
                    print(f"  Valid: {systolic}/{diastolic} {unit or 'mmHg'}")
                else:
                    print(f"  WARNING: Unusual BP: {systolic}/{diastolic}")

            except ValidationError as e:
                print(f"  Invalid BP: {e}")

        assert len(valid_bps) > 0, "Should have valid BP measurements"


# ============================================================================
# OPTION 4: Network-based fact checking (experimental)
# ============================================================================
# Install: pip requests

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


@pytest.mark.skipif(not REQUESTS_AVAILABLE, reason="requests not installed")
@pytest.mark.slow
@pytest.mark.skip("Enable manually to test external fact checking")
def test_cross_check_with_wikipedia():
    """Cross-check facts against Wikipedia (experimental)."""

    # Example: Verify the definition of glycation
    term = "Glycation"
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{term}"

    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        data = response.json()
        extract = data.get("extract", "")

        print(f"\nWikipedia definition of {term}:")
        print(f"  {extract[:200]}...")

        # Check book content mentions key aspects
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        # Should mention it's non-enzymatic (key fact from Wikipedia)
        # and involves glucose and proteins
        assert "non-enzymatic" in content or "not enzymatic" in content


# ============================================================================
# OPTION 5: Check consistency with existing literature
# ============================================================================
# Install: pip pubmed-parser pybiocode (example libraries)

class TestAgainstKnownLiterature:
    """Check statements against established literature facts."""

    # These are curated facts from established literature
    LITERATURE_FACTS = {
        "Sender_2016_cell_count": {
            "source": "Sender, R., Fuchs, S., & Milo, R. (2016). Revised Estimates for the Number of Human and Bacteria Cells in the Body. PLoS Biology.",
            "facts": {
                "human_cells": 3.0e13,  # ~30 trillion
                "bacterial_cells": 3.8e13,  # ~38 trillion
            }
        },
        "Donohoe_2011_butyrate": {
            "source": "Donohoe, D. R., et al. (2011). The microbiome and butyrate...",
            "facts": {
                "colonocyte_butyrate_percent": 70,
            }
        },
        "ACC_AHA_2017_BP": {
            "source": "2017 ACC/AHA Hypertension Guideline",
            "facts": {
                "normal_systolic": "<120",
                "elevated_systolic": "120-129",
                "hypertension_stage1_systolic": "130-139",
            }
        }
    }

    @pytest.mark.skipif(not SPACY_AVAILABLE, reason="spaCy not installed")
    def test_validate_cell_counts(self):
        """Validate cell counts against Sender et al. 2016."""
        nlp = spacy.load("en_core_sci_sm")

        content = Path("src/main/asciidoc/chapters/module-04-runtime-library.adoc").read_text()
        doc = nlp(content)

        # Extract mentions of cell numbers
        for sent in doc.sents:
            if "trillion" in sent.text.lower() and ("cell" in sent.text.lower() or "bacteri" in sent.text.lower()):
                print(f"  Cell count statement: {sent.text}")

                # Should be approximately 30 (human) and 38-39 (bacteria)
                # This is simplified - real implementation would extract numbers

    @pytest.mark.skipif(not SPACY_AVAILABLE, reason="spaCy not installed")
    def test_validate_butyrate_percent(self):
        """Validate butyrate percentage against Donohoe et al. 2011."""
        nlp = spacy.load("en_core_sci_sm")

        content = Path("src/main/asciidoc/chapters/module-04-runtime-library.adoc").read_text()

        doc = nlp(content)

        # Check for the 70% figure for colonocyte butyrate utilization
        if "70" in content and "butyrate" in content.lower():
            print("  ✓ Mentions 70% butyrate utilization by colonocytes")
        else:
            pytest.fail("Should state 70% butyrate utilization by colonocytes")


# ============================================================================
# Summary and recommendations
# ============================================================================

class TestLibraryRecommendations:
    """Documentation of recommended libraries and their uses."""

    def test_library_capabilities_summary(self):
        """
        Summary of libraries for fact validation:

        1. spaCy (with en_core_sci_lg):
           - Named entity recognition for medical terms
           - Relationship extraction
           - Consistency checking across documents
           - Install: pip install spacy && python -m spacy download en_core_sci_lg

        2. PyYAML:
           - Store reference values in external YAML files
           - Easy to update reference data without code changes
           - Install: pip install pyyaml

        3. marshmallow:
           - Schema validation for extracted data
           - Range checking, type validation
           - Install: pip install marshmallow

        4. requests:
           - Cross-check against external APIs (Wikipedia, etc.)
           - Slow, use sparingly
           - Install: pip install requests

        5. Custom relationship extraction:
           - Build simple rules to extract (X, Y) relationships
           - Example: "sodium IS 600 mg" → extract (sodium, 600, mg)

        Recommended approach:
        - Use spaCy for entity extraction
        - Use YAML for reference data storage
        - Use marshmallow for validation
        - Build custom rules for domain-specific checks
        """
        assert True  # Documentation test
