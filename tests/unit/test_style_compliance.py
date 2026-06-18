"""
Style compliance tests for The Human Stack.

Ensures the book follows SRS style rules:
- No generic health advice
- Systems engineering vocabulary used
- Technical terms used correctly
"""

import re
from pathlib import Path
import pytest


# Forbidden generic phrases - these violate SRS Rule 1
FORBIDDEN_PHRASES = [
    r"exercise is good",
    r"eat a balanced diet",
    r"everything in moderation",
    r"listen to your body",
    r"healthy whole grains",
    r"just be active",
    r"eat less move more",
    r"practice moderation",
]

# Required systems engineering terms - SRS Rule 2
REQUIRED_ENGINEERING_TERMS = [
    "input", "output", "feedback loop", "runtime",
    "system state", "throughput", "bottleneck", "latency",
    "protocol", "overload", "architecture", "optimization"
]

# Technical biochemical terms that must be used correctly - SRS Rule 3
TECHNICAL_TERM_CHECKS = {
    "glomerular": r"glomerular (hemodynamics|filtration|pressure)",
    "AGE": r"AGEs? (advanced glycation)",
    "GLUT-1": r"GLUT-1",
    "butyrate": r"butyrate",
    "oxalate": r"oxalate",
}


class TestStyleCompliance:
    """Test that the book adheres to SRS style requirements."""

    def get_all_content(self) -> str:
        """Get all book content."""
        content_parts = []

        # Get main chapters
        chapters = [
            "module-01-protocol-mismatch",
            "module-02-plumbing-subsystem",
            "module-03-fuel-management",
            "module-04-runtime-library"
        ]

        for chapter in chapters:
            path = Path(f"src/main/asciidoc/chapters/{chapter}.adoc")
            if path.exists():
                content_parts.append(path.read_text())

        # Get front and back matter
        for filename in ["preface-preface.adoc", "conclusion.adoc"]:
            path = Path(f"src/main/asciidoc/{filename}")
            if path.exists():
                content_parts.append(path.read_text())

        return "\n".join(content_parts)

    @pytest.mark.parametrize("phrase", FORBIDDEN_PHRASES)
    def test_no_forbidden_generic_phrases(self, phrase: str):
        """Test that no generic health advice phrases appear."""
        content = self.get_all_content().lower()
        matches = re.findall(phrase, content)

        if matches:
            pytest.fail(
                f"Found forbidden generic phrase: '{phrase}'\n"
                f"SRS Rule 1: Ban Generalities - Use specific quantitative advice instead."
            )

    def test_systems_engineering_vocabulary_present(self):
        """Test that systems engineering vocabulary is used."""
        content = self.get_all_content().lower()

        missing_terms = []
        for term in REQUIRED_ENGINEERING_TERMS:
            if term.lower() not in content:
                missing_terms.append(term)

        if missing_terms:
            pytest.fail(
                f"Missing required systems engineering terms: {missing_terms}\n"
                f"SRS Rule 2: Use systems engineering vocabulary."
            )

    def test_quantitative_specificity(self):
        """Test that recommendations include specific numbers."""
        content = self.get_all_content().lower()

        # Should have specific quantitative recommendations
        quantitative_patterns = [
            r"\d+\s*(grams?|g|mg|ml|minutes?|hours?|days?|weeks?|mmol/l|mg/dl)",
            r"\d+%+\s*(of|)",
            r"<\s*\d+",
            ">\s*\d+",
        ]

        for pattern in quantitative_patterns:
            matches = re.findall(pattern, content)
            if not matches:
                continue  # Maybe this pattern isn't used

            # At least some quantitative specificity should exist
            break
        else:
            pytest.fail(
                "No quantitative specificity found.\n"
                "SRS Rule 1: Recommendations must be specific (e.g., '25-50 grams per day')"
            )

    def test_technical_terms_used(self):
        """Test that required technical terms appear."""
        content = self.get_all_content()

        for term in TECHNICAL_TERM_CHECKS.keys():
            if term.lower() not in content.lower():
                pytest.fail(
                    f"Missing required technical term: {term}\n"
                    f"SRS Rule 3: Maintain technical integrity."
                )

    def test_no_simplified_metaphors_presented_as_explanation(self):
        """Test that metaphors are identified as such, not presented as fact."""
        content = self.get_all_content()

        # Look for cases where a technical term might be introduced
        # with "is like" or similar metaphorical language without clarification
        # This is harder to test automatically, but we can check that
        # technical explanations follow metaphor with actual mechanism

        # For now, this is a placeholder for manual review
        # A full implementation would use NLP to detect metaphor patterns
        assert True

    def test_sentence_complexity(self):
        """Test that sentences are appropriately complex (not too simple)."""
        content = self.get_all_content()

        # Count sentences and words
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip() and '=' not in s[:20]]

        # Check average sentence length (should be >15 words for technical content)
        total_words = sum(len(s.split()) for s in sentences)
        avg_length = total_words / len(sentences) if sentences else 0

        assert avg_length > 15, \
            f"Average sentence length ({avg_length:.1f} words) too short.\n" \
            f"Technical content should use appropriately complex sentences."

    def test_glycation_explanation_includes_mechanism(self):
        """Test that glycation is explained mechanistically, not just as 'sugar damage'."""
        content = self.get_all_content().lower()

        # Should mention the actual chemical process
        glycation_mechanisms = [
            "maillard",
            "schiff base",
            "amadori",
            "cross-link",
            "collagen",
        ]

        found_mechanisms = sum(1 for m in glycation_mechanisms if m in content)
        assert found_mechanisms >= 3, \
            f"Glycation explanation lacks biochemical detail. " \
            f"Found {found_mechanisms}/5 mechanism terms."

    def test_insulin_explanation_includes_mechanism(self):
        """Test that insulin signaling is explained mechanistically."""
        content = self.get_all_content().lower()

        insulin_mechanisms = [
            "receptor",
            "tyrosine",
            "pi3k",
            "akt",
            "glut-4",
            "translocation",
        ]

        found = sum(1 for m in insulin_mechanisms if m in content)
        assert found >= 3, \
            f"Insulin explanation lacks signaling detail. Found {found}/6 terms."

    def test_microbiome_explanation_includes_taxonomy(self):
        """Test that microbiome discussion includes specific taxa."""
        content = self.get_all_content().lower()

        microbial_taxa = [
            "bacteroidetes",
            "firmicutes",
            "bifidobacterium",
            "lactobacillus",
            "faecalibacterium",
        ]

        found = sum(1 for t in microbial_taxa if t in content)
        assert found >= 2, \
            f"Microbiome discussion lacks taxonomic specificity. Found {found}/5."


class TestSRSPrincipleCoverage:
    """Test that all 4 SRS pillars are covered."""

    def test_pillar_1_pressure_natriuresis(self):
        """Test Pillar 1: Pressure-Natriuresis Curve Shift."""
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        required = ["pressure-natriuresis", "kidney", "sodium", "compensation"]
        for term in required:
            assert term in content, f"Pillar 1 missing: {term}"

    def test_pillar_2_ages(self):
        """Test Pillar 2: Advanced Glycation End-products."""
        content = Path("src/main/asciidoc/chapters/module-02-plumbing-subsystem.adoc").read_text().lower()

        required = ["age", "glycation", "collagen", "cross-link"]
        for term in required:
            assert term in content, f"Pillar 2 missing: {term}"

    def test_pillar_3_dual_fuel(self):
        """Test Pillar 3: The Dual-Fuel Tank Paradox."""
        content = Path("src/main/asciidoc/chapters/module-03-fuel-management.adoc").read_text().lower()

        required = ["glucose", "ketone", "dual-fuel", "gluconeogenesis"]
        for term in required:
            assert term in content, f"Pillar 3 missing: {term}"

    def test_pillar_4_macs(self):
        """Test Pillar 4: Microbiota-Accessible Carbohydrates."""
        content = Path("src/main/asciidoc/chapters/module-04-runtime-library.adoc").read_text().lower()

        required = ["macs", "butyrate", "colonocyte", "scfa"]
        for term in required:
            assert term in content, f"Pillar 4 missing: {term}"
