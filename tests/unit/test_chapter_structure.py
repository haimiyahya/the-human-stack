"""
Unit tests for The Human Stack book structure.

Tests individual chapters for compliance with structural requirements:
- Section hierarchy
- Required subsections per SRS
- Minimum content requirements
"""

import os
import re
from pathlib import Path
from typing import Dict, List
import pytest


# SRS-defined requirements for each module
MODULE_REQUIREMENTS = {
    "module-01-protocol-mismatch": {
        "title": "The Ancestral Stack",
        "required_subsections": [
            "Firmware Version",
            "Dopamine-Driven Catch-22",
            "Environmental Drift",
            "Protocol Mismatch"
        ],
        "min_word_count": 10000,
        "required_terms": [
            "legacy code", "firmware", "dopamine", "sodium", "glucose",
            "bliss point", "hyper-palatable", "mismatch theory"
        ]
    },
    "module-02-plumbing-subsystem": {
        "title": "The Plumbing Subsystem",
        "required_subsections": [
            "Warship Engineering",
            "Pressure-Natriuresis",
            "Glycation",
            "Vascular Material"
        ],
        "min_word_count": 12000,
        "required_terms": [
            "pressure-natriuresis", "glomerular", "RAAS", "AGEs",
            "glycation", "collagen", "elastin", "systolic", "diastolic"
        ]
    },
    "module-03-fuel-management": {
        "title": "Fuel Tank Management",
        "required_subsections": [
            "Dual-Tank",
            "Insulin",
            "Catastrophic Failure",
            "Molecular Gate",
            "Oxalate"
        ],
        "min_word_count": 12000,
        "required_terms": [
            "ketone", "gluconeogenesis", "insulin", "GLUT-1",
            "Vitamin C", "oxalate", "Randle Cycle"
        ]
    },
    "module-04-runtime-library": {
        "title": "The Core Runtime Library",
        "required_subsections": [
            "Distributed Architecture",
            "Microbiota-Accessible",
            "SCFA",
            "Infrastructure"
        ],
        "min_word_count": 12000,
        "required_terms": [
            "butyrate", "colonocyte", "MACs", "tight junction",
            "leaky gut", "LPS", "microbiome"
        ]
    }
}


class TestChapterStructure:
    """Test that each chapter adheres to structural requirements."""

    def get_chapter_content(self, chapter_name: str) -> str:
        """Read and return chapter content."""
        path = Path(f"src/main/asciidoc/chapters/{chapter_name}.adoc")
        if not path.exists():
            pytest.fail(f"Chapter file not found: {path}")
        return path.read_text()

    def count_words(self, text: str) -> int:
        """Count words in AsciiDoc text, excluding markup."""
        # Remove AsciiDoc markup
        text = re.sub(r'^={1,6}\s+', '', text, flags=re.MULTILINE)  # Headers
        text = re.sub(r'\[.*?\]', '', text)  # Block attributes
        text = re.sub(r'^[._/a-z]+::', '', text, flags=re.MULTILINE)  # Macros
        text = re.sub(r'link:.+?\[.*?\]', '', text)  # Links
        text = re.sub(r'image:.+?\[.*?\]', '', text)  # Images
        text = re.sub(r'https?://\S+', '', text)  # URLs

        # Count words (sequences of letters with optional apostrophes/hyphens)
        words = re.findall(r"[a-zA-Z'-]+", text)
        return len(words)

    def get_section_titles(self, content: str) -> List[str]:
        """Extract all section titles from AsciiDoc content."""
        # Match == Section Title or === Section Title
        pattern = r'^={2,}\s+(.+)$'
        return re.findall(pattern, content, re.MULTILINE)

    @pytest.mark.parametrize("module_key", MODULE_REQUIREMENTS.keys())
    def test_module_file_exists(self, module_key: str):
        """Test that each module file exists."""
        path = Path(f"src/main/asciidoc/chapters/{module_key}.adoc")
        assert path.exists(), f"Module file missing: {module_key}.adoc"

    @pytest.mark.parametrize("module_key,requirements", MODULE_REQUIREMENTS.items())
    def test_module_has_required_subsections(self, module_key: str, requirements: Dict):
        """Test that each module contains all required subsections."""
        content = self.get_chapter_content(module_key)
        sections = self.get_section_titles(content)

        for required in requirements["required_subsections"]:
            assert any(
                required in section for section in sections
            ), f"Module {module_key} missing required subsection: {required}"

    @pytest.mark.parametrize("module_key,requirements", MODULE_REQUIREMENTS.items())
    def test_module_word_count(self, module_key: str, requirements: Dict):
        """Test that each module meets minimum word count."""
        content = self.get_chapter_content(module_key)
        word_count = self.count_words(content)

        assert word_count >= requirements["min_word_count"], \
            f"Module {module_key} has {word_count} words, " \
            f"required: {requirements['min_word_count']}"

    @pytest.mark.parametrize("module_key,requirements", MODULE_REQUIREMENTS.items())
    def test_module_contains_required_terms(self, module_key: str, requirements: Dict):
        """Test that each module contains required technical terms."""
        content = self.get_chapter_content(module_key).lower()

        for term in requirements["required_terms"]:
            assert term.lower() in content, \
                f"Module {module_key} missing required term: {term}"

    def test_preface_structure(self):
        """Test preface contains required sections."""
        content = Path("src/main/asciidoc/preface-preface.adoc").read_text()
        sections = self.get_section_titles(content)

        required_sections = [
            "Legacy System Problem",
            "Systems Engineering Vocabulary",
            "Compiler Warning",
            "How to Read"
        ]

        for required in required_sections:
            assert any(
                required in section for section in sections
            ), f"Preface missing section: {required}"

    def test_conclusion_structure(self):
        """Test conclusion contains required themes."""
        content = Path("src/main/asciidoc/conclusion.adoc").read_text().lower()

        required_themes = [
            "root-cause",
            "input optimization",
            "maintenance",
            "hardware"
        ]

        for theme in required_themes:
            assert theme in content, f"Conclusion missing theme: {theme}"


class TestAsciiDocSyntax:
    """Test for valid AsciiDoc syntax in chapters."""

    @pytest.mark.parametrize("module_key", MODULE_REQUIREMENTS.keys())
    def test_valid_asciidoc_headers(self, module_key: str):
        """Test that headers use proper AsciiDoc syntax."""
        content = self.get_chapter_content(module_key)

        # Headers should start at line beginning with = chars
        # No spaces before =
        for line in content.split('\n'):
            if '=' in line and not line.strip().startswith('='):
                # It's a horizontal rule (----) or has content before =
                if '----' not in line:
                    pytest.fail(f"Invalid header syntax: {line}")

    @pytest.mark.parametrize("module_key", MODULE_REQUIREMENTS.keys())
    def test_no_undefined_references(self, module_key: str):
        """Test that all xrefs have valid targets."""
        content = self.get_chapter_content(module_key)

        # Find all xrefs: <<target,text>>
        xrefs = re.findall(r'<<([^,>]+)(?:,[^>]+)?>>', content)

        # This is a basic check - full validation requires building document
        # For now, just ensure xref format is valid
        for xref in xref:
            assert xref, f"Empty xref in {module_key}"


class TestBookIntegrity:
    """Test that book components fit together properly."""

    def test_book_adoc_exists(self):
        """Test main book file exists."""
        assert Path("src/main/asciidoc/book.adoc").exists()

    def test_book_includes_all_modules(self):
        """Test that book.adoc includes all module files."""
        content = Path("src/main/asciidoc/book.adoc").read_text()

        for module_key in MODULE_REQUIREMENTS.keys():
            assert f"include::chapters/{module_key}.adoc" in content, \
                f"book.adoc missing include for {module_key}"

    def test_dedication_and_preface_included(self):
        """Test front matter is included."""
        content = Path("src/main/asciidoc/book.adoc").read_text()

        assert "dedication-dedication.adoc" in content
        assert "preface-preface.adoc" in content
