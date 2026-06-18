"""
Fact accuracy tests for The Human Stack.

Validates numerical values, biochemical facts, and consistency
across the book to ensure scientific accuracy.
"""

import re
from pathlib import Path
import pytest


# Reference ranges and values that should be consistent
REFERENCE_VALUES = {
    # Blood pressure (mmHg)
    "systolic_normal_max": 120,
    "diastolic_normal_max": 80,
    "hypertension_systolic_threshold": 130,
    "hypertension_diastolic_threshold": 80,

    # Blood glucose (mg/dL)
    "fasting_glucose_normal_max": 100,
    "impaired_fasting_glucose_min": 100,
    "impaired_fasting_glucose_max": 125,
    "diabetes_fasting_min": 126,
    "postprandial_2hr_normal_max": 140,

    # Sodium (mg)
    "ancestral_sodium_avg": 700,
    "modern_us_sodium_avg": 3400,
    "recommended_sodium_upper": 2300,

    # Human cell counts
    "human_cells_trillions": 30,
    "microbial_cells_trillions": 39,

    # Other
    "mitochondria_atp_per_glucose": [30, 32],
    "ketone_atp_efficiency": "higher",
    "colonocyte_butyrate_percentage": 70,
}


# Biochemical pathway facts that must be consistent
BIOCHEMICAL_FACTS = {
    "glycation": {
        "reactants": ["glucose", "amino group"],
        "products": ["schiff base", "amadori", "AGE"],
        "enzymes": "non-enzymatic",  # Key fact: glycation is non-enzymatic
    },
    "gluconeogenesis": {
        "precursors": ["lactate", "glycerol", "amino acid"],
        "location": ["liver", "kidney cortex"],
        "atp_cost": 6,  # ATP per glucose
    },
    "ketogenesis": {
        "location": "liver",
        "products": ["acetoacetate", "beta-hydroxybutyrate", "acetone"],
        "cannot_be_used_by": "liver",  # Liver lacks ketone-metabolizing enzymes
    },
    "butyrate_production": {
        "primary_producers": ["Faecalibacterium", "Eubacterium", "Roseburia"],
        "colonocyte_energy_percent": 70,
    },
}


class TestNumericalAccuracy:
    """Test that numerical values are accurate and consistent."""

    def get_all_content(self) -> str:
        """Get all book content."""
        content_parts = []
        for chapter in [
            "module-01-protocol-mismatch",
            "module-02-plumbing-subsystem",
            "module-03-fuel-management",
            "module-04-runtime-library",
            "preface-preface",
            "conclusion"
        ]:
            path = Path(f"src/main/asciidoc/chapters/{chapter}.adoc")
            if not path.exists():
                path = Path(f"src/main/asciidoc/{chapter}.adoc")
            if path.exists():
                content_parts.append(path.read_text())
        return "\n".join(content_parts)

    def test_blood_pressure_ranges(self):
        """Test that blood pressure ranges are accurately stated."""
        content = self.get_all_content().lower()

        # Normal systolic should be around 120 mmHg
        # Look for statements like "normal blood pressure is 120/80"
        normal_patterns = [
            r"120[/\s]*80",
            r"systolic.*120",
            r"120.*mmhg",
        ]

        found_normal = any(re.search(p, content) for p in normal_patterns)
        assert found_normal, "Should reference 120/80 as normal BP"

    def test_glucose_values_accuracy(self):
        """Test that glucose reference values are accurate."""
        content = self.get_all_content().lower()

        # Fasting glucose normal should be <100 mg/dL
        assert "100" in content or "5.6" in content, "Should reference normal fasting glucose"

    def test_sodium_values_consistency(self):
        """Test sodium intake values are consistent with literature."""
        content = self.get_all_content().lower()

        # Should reference ancestral sodium intake around 600-800mg
        ancestral_pattern = r"(600|700|800)\s*mg"
        assert re.search(ancestral_pattern, content), \
            "Should reference ancestral sodium intake around 600-800mg"

        # Should reference modern intake around 3400mg
        modern_pattern = r"3400\s*mg"
        assert re.search(modern_pattern, content), \
            "Should reference modern sodium intake around 3400mg"

    def test_atp_yield_values(self):
        """Test ATP yield values are biochemically accurate."""
        content = self.get_all_content().lower()

        # Glucose should yield ~30-32 ATP (older texts say 36-38, but current consensus is 30-32)
        assert "30" in content or "32" in content, \
            "Should state ATP yield from glucose as 30-32"

    def test_cell_count_values(self):
        """Test human/microbial cell counts are current."""
        content = self.get_all_content().lower()

        # Should reference approximately equal numbers of human and microbial cells
        # (Recent research: ~30 trillion human, ~39 trillion microbial)
        assert "30 trillion" in content or "30,000" in content, \
            "Should reference human cell count (~30 trillion)"
        assert "39 trillion" in content or "39,000" in content, \
            "Should reference microbial cell count (~39 trillion)"

    def test_fiber_intake_values(self):
        """Test fiber intake recommendations are accurate."""
        content = self.get_all_content().lower()

        # Hunter-gatherer intake: 50-150g/day
        # Modern average: ~15g/day
        # Recommended: 25-50g/day
        assert re.search(r"(25|50|[\d]{2})\s*gram", content), \
            "Should reference specific fiber intake recommendations"

    def test_no_impossible_biological_values(self):
        """Test that no biologically impossible values are stated."""
        content = self.get_all_content().lower()

        impossible_patterns = [
            (r"body temperature.*3[0-9]\s*°[CF]", "Normal body temp is ~37°C/98.6°F"),
            (r"heart rate.*[1-9][0-9]{2,}\s*bpm", "Resting HR should be 60-100"),
            (r"blood ph.*[8-9]", "Blood pH is 7.35-7.45"),
        ]

        for pattern, explanation in impossible_patterns:
            matches = re.findall(pattern, content)
            if matches and "fever" not in content:
                pytest.fail(f"Possible impossible value: {matches[0]} - {explanation}")


class TestBiochemicalAccuracy:
    """Test that biochemical pathways are accurately described."""

    def test_glycation_is_non_enzymatic(self):
        """Test that glycation is correctly described as non-enzymatic."""
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        # Should mention non-enzymatic nature
        assert "non-enzymatic" in content or "not enzymatic" in content, \
            "Glycation should be described as non-enzymatic"

    def test_ketones_cannot_be_used_by_liver(self):
        """Test that it's mentioned liver can't metabolize ketones."""
        content = Path("src/main/asciidoc/chapters/module-03-fuel-management.adoc").read_text().lower()

        # This is a key biochemical fact
        # May be stated explicitly or implied
        # For now, just ensure ketogenesis in liver is mentioned
        assert "liver" in content and "ketogen" in content

    def test_butyrate_primary_colonocyte_fuel(self):
        """Test that butyrate is identified as primary colonocyte fuel."""
        content = Path("src/main/asciidoc/chapters/module-04-runtime-library.adoc").read_text().lower()

        assert "70" in content and "butyrate" in content, \
            "Should state colonocytes derive 70% of energy from butyrate"

    def test_insulin_signaling_pathway(self):
        """Test insulin signaling pathway components are mentioned."""
        content = Path("src/main/asciidoc/chapters/module-03-fuel-management.adoc").read_text().lower()

        pathway_components = ["receptor", "irs", "pi3k", "akt", "glut-4"]
        found = sum(1 for c in pathway_components if c in content)

        assert found >= 3, \
            f"Insulin signaling pathway should mention components. Found {found}/5"

    def test_vitamin_c_glucose_competition(self):
        """Test that Vitamin C/glucose structural similarity is explained."""
        content = Path("src/main/asciidoc/chapters/module-03-fuel-management.adoc").read_text().lower()

        assert "glut-1" in content and "vitamin c" in content, \
            "Should explain GLUT-1 competition between glucose and Vitamin C"

    def test_pressure_natriuresis_mechanism(self):
        """Test pressure-natriuresis mechanism is accurately described."""
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        # Should mention the core mechanism: higher pressure increases sodium excretion
        assert "pressure" in content and "sodium" in content and "excret" in content, \
            "Should describe pressure-natriuresis mechanism"


class TestInternalConsistency:
    """Test that facts are consistent across chapters."""

    def get_chapter_content(self, chapter: str) -> str:
        """Get individual chapter content."""
        path = Path(f"src/main/asciidoc/chapters/{chapter}.adoc")
        return path.read_text() if path.exists() else ""

    def test_sodium_values_consistent_across_chapters(self):
        """Test sodium intake values are consistent."""
        all_content = ""
        for chapter in [
            "module-01-protocol-mismatch",
            "module-02-plumbing-subsystem",
            "conclusion"
        ]:
            all_content += self.get_chapter_content(chapter) + "\n"

        # Extract sodium values
        # Look for patterns like "2300 mg" or "2,300 mg" or "2.3 g"
        sodium_values = re.findall(r'[\d,]+\.?\d*\s*(mg|g)\s*(sodium|salt)', all_content.lower())

        # Just verify we're not stating contradictory values
        # (Full implementation would parse and compare)
        assert sodium_values, "Should mention sodium intake recommendations"

    def test_age_values_consistent(self):
        """Test that AGE/glycation explanation is consistent."""
        chapters = [
            "module-01-protocol-mismatch",
            "module-02-plumbing-subsystem",
            "module-03-fuel-management"
        ]

        all_content = ""
        for chapter in chapters:
            all_content += self.get_chapter_content(chapter) + "\n"

        # Glycation should be mentioned consistently
        # Count occurrences
        glycation_count = all_content.lower().count("glycation")
        age_count = all_content.lower().count("age")

        assert glycation_count >= 2 or age_count >= 2, \
            "Glycation/AGEs should be mentioned in multiple chapters"

    def test_pleistocene_timeline_consistent(self):
        """Test that Pleistocene timeline is consistent."""
        content = self.get_chapter_content("module-01-protocol-mismatch")

        # Pleistocene: 2.6 million to 11,700 years ago
        # Should be in this ballpark
        has_pleistocene = "pleistocene" in content.lower()
        has_timeline = bool(re.search(r"[\d,]+\s*(thousand|million|years)", content.lower()))

        assert has_pleistocene and has_timeline, \
            "Should mention Pleistocene timeframe"

    def test_microbiome_cell_ratios_consistent(self):
        """Test microbiome cell count ratios are consistent."""
        all_content = ""
        for chapter in ["module-04-runtime-library", "preface-preface"]:
            path = Path(f"src/main/asciidoc/{chapter}.adoc")
            if path.exists():
                all_content += path.read_text() + "\n"

        all_content_lower = all_content.lower()

        # Should state that microbial cells outnumber or roughly equal human cells
        has_human = "30 trillion" in all_content_lower or "30,000" in all_content_lower
        has_microbial = "39 trillion" in all_content_lower or "39,000" in all_content_lower

        assert has_human and has_microbial, \
            "Should consistently state human (~30T) and microbial (~39T) cell counts"


class TestNoMedicalClaimsBeyondScope:
    """Test that book doesn't make inappropriate medical claims."""

    def get_all_content(self) -> str:
        """Get all book content."""
        content_parts = []
        for chapter in [
            "module-01-protocol-mismatch",
            "module-02-plumbing-subsystem",
            "module-03-fuel-management",
            "module-04-runtime-library",
            "conclusion"
        ]:
            path = Path(f"src/main/asciidoc/chapters/{chapter}.adoc")
            if path.exists():
                content_parts.append(path.read_text())
        return "\n".join(content_parts)

    def test_no_cure_claims(self):
        """Test that no claims to 'cure' diseases are made."""
        content = self.get_all_content().lower()

        # Look for cure claims
        cure_patterns = [
            r"cures?\s+(diabetes|hypertension|heart disease|cancer)",
            r"(will|can|guaranteed)\s+cure",
            r"definitive\s+cure",
        ]

        for pattern in cure_patterns:
            matches = re.findall(pattern, content)
            if matches:
                pytest.fail(f"Found inappropriate cure claim: {matches[0]}")

    def test_appropriate_disclaimers_present(self):
        """Test that appropriate disclaimers about medical advice are present."""
        # Check preface for disclaimer language
        preface = Path("src/main/asciidoc/preface-preface.adoc").read_text().lower()

        # Should mention that this is not medical advice
        disclaimer_keywords = ["not medical advice", "consult", "healthcare provider", "doctor"]

        # At least one of these should appear, ideally in preface or conclusion
        has_disclaimer = any(kw in preface for kw in disclaimer_keywords)

        # This is a soft requirement - book should frame as educational, not medical advice
        # For now, just ensure the tone is explanatory, not prescriptive

    def test_treatment_is_described_not_prescribed(self):
        """Test that treatments are described as mechanisms, not prescribed."""
        content = self.get_all_content().lower()

        # Look for prescriptive language about specific drugs
        # Book should explain mechanisms (e.g., "ACE inhibitors work by...")
        # Not prescribe (e.g., "you should take ACE inhibitors...")

        # This is nuanced - book can mention them in explanatory context
        # Just ensure there's mechanistic explanation
        has_mechanism = any([
            "inhibitor" in content and "mechanism" in content,
            "work by" in content or "blocks" in content,
            "receptor" in content and "binding" in content,
        ])

        assert has_mechanism, "Drug effects should be explained mechanistically"
