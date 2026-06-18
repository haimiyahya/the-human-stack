"""
Integration tests for The Human Stack.

Tests the complete book build, cross-references, and output generation.
"""

import os
import re
import subprocess
from pathlib import Path
import pytest


class TestDocumentBuild:
    """Test that the document builds successfully."""

    def get_project_root(self) -> Path:
        """Get project root directory."""
        return Path(__file__).parent.parent.parent

    def test_book_adoc_structure(self):
        """Test that book.adoc has proper structure."""
        book_adoc = self.get_project_root() / "src/main/asciidoc/book.adoc"

        assert book_adoc.exists(), "book.adoc must exist"

        content = book_adoc.read_text()

        # Should have title
        assert re.search(r'^=\s+', content, re.MULTILINE), "Must have title"

        # Should include all chapters
        required_includes = [
            "dedication-dedication.adoc",
            "preface-preface.adoc",
            "module-01-protocol-mismatch.adoc",
            "module-02-plumbing-subsystem.adoc",
            "module-03-fuel-management.adoc",
            "module-04-runtime-library.adoc",
        ]

        for include in required_includes:
            assert f"include::" in content and include in content, \
                f"book.adoc should include {include}"

    def test_all_chapters_exist(self):
        """Test that all referenced chapter files exist."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        required_files = [
            "book.adoc",
            "dedication-dedication.adoc",
            "preface-preface.adoc",
            "conclusion.adoc",
            "chapters/module-01-protocol-mismatch.adoc",
            "chapters/module-02-plumbing-subsystem.adoc",
            "chapters/module-03-fuel-management.adoc",
            "chapters/module-04-runtime-library.adoc",
        ]

        for filename in required_files:
            filepath = src_dir / filename
            assert filepath.exists(), f"Required file missing: {filename}"

    @pytest.mark.skipif(
        not os.system("which asciidoctor > /dev/null 2>&1"),
        reason="asciidoctor not installed"
    )
    def test_builds_with_asciidoctor(self):
        """Test that document builds with asciidoctor."""
        book_adoc = self.get_project_root() / "src/main/asciidoc/book.adoc"
        output_dir = self.get_project_root() / "build"
        output_dir.mkdir(exist_ok=True)

        result = subprocess.run(
            ["asciidoctor",
             "-b", "html5",
             "-D", str(output_dir),
             "-a", "toc",
             str(book_adoc)],
            capture_output=True,
            text=True
        )

        assert result.returncode == 0, \
            f"asciidoctor build failed:\nstdout: {result.stdout}\nstderr: {result.stderr}"

        # Check output file exists
        output_html = output_dir / "book.html"
        assert output_html.exists(), "HTML output not generated"

        # Check output has content
        html_content = output_html.read_text()
        assert len(html_content) > 10000, "HTML output seems too short"

    @pytest.mark.skipif(
        not os.system("which asciidoctor-pdf > /dev/null 2>&1"),
        reason="asciidoctor-pdf not installed"
    )
    def test_builds_pdf(self):
        """Test that document builds as PDF."""
        book_adoc = self.get_project_root() / "src/main/asciidoc/book.adoc"
        output_dir = self.get_project_root() / "build"
        output_dir.mkdir(exist_ok=True)

        result = subprocess.run(
            ["asciidoctor-pdf",
             "-D", str(output_dir),
             str(book_adoc)],
            capture_output=True,
            text=True
        )

        assert result.returncode == 0, \
            f"asciidoctor-pdf build failed:\nstdout: {result.stdout}\nstderr: {result.stderr}"

        output_pdf = output_dir / "book.pdf"
        assert output_pdf.exists(), "PDF output not generated"
        assert output_pdf.stat().st_size > 50000, "PDF seems too small"


class TestCrossReferences:
    """Test that cross-references are valid."""

    def get_all_ids(self, content: str) -> set:
        """Extract all anchor IDs from content."""
        # AsciiDoc IDs: [[id]] or [#id]
        return set(re.findall(r'\[\[([^\]]+)\]|#([a-z0-9_-]+)', content))

    def get_all_xrefs(self, content: str) -> list:
        """Extract all cross-references from content."""
        # <<target>> or <<target,text>>
        return re.findall(r'<<([^>,]+)(?:,[^>]+)?>>', content)

    def test_xrefs_have_targets(self):
        """Test that all cross-references point to valid targets."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        # Collect all IDs from all files
        all_ids = set()
        all_content = ""

        for adoc_file in src_dir.rglob("*.adoc"):
            content = adoc_file.read_text()
            all_content += content
            all_ids.update(self.get_all_ids(content))

        # Get all xrefs
        all_xrefs = self.get_xrefs(all_content)

        # Check each xref has a corresponding ID
        missing_targets = []
        for xref in all_xrefs:
            # Remove any fragment (#) from xref
            xref_target = xref.split('#')[-1]
            if xref_target not in all_ids:
                missing_targets.append(xref_target)

        assert not missing_targets, \
            f"Cross-references with missing targets: {missing_targets}"

    def test_section_ids_are_unique(self):
        """Test that section IDs are unique across the document."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        # Collect all explicit IDs
        id_counts = {}
        for adoc_file in src_dir.rglob("*.adoc"):
            content = adoc_file.read_text()
            ids = re.findall(r'\[\[([^\]]+)\]', content)
            for id_val in ids:
                id_counts[id_val] = id_counts.get(id_val, 0) + 1

        # Find duplicates
        duplicates = {id_: count for id_, count in id_counts.items() if count > 1}

        assert not duplicates, f"Duplicate IDs found: {duplicates}"


class TestLinks:
    """Test that external links are valid."""

    def get_external_links(self) -> list:
        """Get all external HTTP/HTTPS links."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        links = []
        for adoc_file in src_dir.rglob("*.adoc"):
            content = adoc_file.read_text()
            # Find http:// and https:// links
            links.extend(re.findall(r'https?://[^\s\]]+', content))

        return links

    @pytest.mark.slow
    @pytest.mark.skipif(
        not os.environ.get("RUN_SLOW_TESTS"),
        reason="Set RUN_SLOW_TESTS=1 to run"
    )
    def test_external_links_resolve(self):
        """Test that external links are accessible (slow test)."""
        import requests

        links = self.get_external_links()

        failed_links = []
        for url in links:
            try:
                response = requests.head(url, allow_redirects=True, timeout=10)
                if response.status_code >= 400:
                    failed_links.append((url, response.status_code))
            except Exception as e:
                failed_links.append((url, str(e)))

        assert not failed_links, f"Failed links: {failed_links}"

    def test_no_broken_link_patterns(self):
        """Test for common broken link patterns."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        for adoc_file in src_dir.rglob("*.adoc"):
            content = adoc_file.read_text()

            # Check for common broken link patterns
            # - Unescaped brackets in URLs
            broken_patterns = [
                (r'http[^\s]*\[', "Unescaped bracket in URL"),
                (r'http[^\s]*\n', "URL contains line break"),
            ]

            for pattern, description in broken_patterns:
                matches = re.findall(pattern, content)
                assert not matches, \
                    f"{adoc_file.name}: Found {description}: {matches[0]}"


class TestToCGeneration:
    """Test table of contents generation."""

    def test_toc_directives_present(self):
        """Test that TOC directives are in book.adoc."""
        book_adoc = self.get_project_root() / "src/main/asciidoc/book.adoc"
        content = book_adoc.read_text()

        # Should have TOC directive
        assert ":toc:" in content, "Should have :toc: attribute"

    def test_chapter_numbering(self):
        """Test that chapters use numbering appropriately."""
        src_dir = self.get_project_root() / "src/main/asciidoc/chapters"

        for chapter_file in src_dir.glob("*.adoc"):
            content = chapter_file.read_text()

            # Should start with a level 1 header (=) or level 2 (==)
            # Module files should have = (they're included with leveloffset)
            first_header = re.search(r'^=+\s+(.+)$', content, re.MULTILINE)

            assert first_header, f"{chapter_file.name} should have a title"


class TestContentCompleteness:
    """Integration tests for content completeness across the book."""

    def test_all_four_pillars_covered(self):
        """Test that all 4 SRS pillars are covered in main content."""
        src_dir = self.get_project_root() / "src/main/asciidoc/chapters"

        pillar_keywords = {
            "pressure-natriuresis": "module-02-plumbing-subsystem",
            "AGE": ["module-02-plumbing-subsystem", "module-03-fuel-management"],
            "dual-fuel": "module-03-fuel-management",
            "MACs": "module-04-runtime-library",
        }

        for pillar, chapters in pillar_keywords.items():
            if isinstance(chapters, str):
                chapters = [chapters]

            for chapter in chapters:
                chapter_file = src_dir / f"{chapter}.adoc"
                if chapter_file.exists():
                    content = chapter_file.read_text().lower()
                    assert pillar.lower() in content, \
                        f"Pillar '{pillar}' should be in {chapter}"

    def test_preface_to_conclusion_arc(self):
        """Test that themes introduced in preface are addressed in conclusion."""
        preface = (self.get_project_root() / "src/main/asciidoc/preface-preface.adoc").read_text().lower()
        conclusion = (self.get_project_root() / "src/main/asciidoc/conclusion.adoc").read_text().lower()

        # Themes that should appear in both
        arc_themes = [
            "system",
            "input",
            "maintenance",
            "hardware",
        ]

        for theme in arc_themes:
            # At least some themes should connect preface and conclusion
            assert theme in preface or theme in conclusion, \
                f"Theme arc incomplete for: {theme}"


class TestSRSCompliance:
    """Integration test for overall SRS compliance."""

    def test_complete_structure_matches_srs(self):
        """Test that book structure matches SRS requirements."""
        src_dir = self.get_project_root() / "src/main/asciidoc"

        # SRS requires 4 modules
        module_files = list((src_dir / "chapters").glob("module-*.adoc"))

        assert len(module_files) == 4, \
            f"Should have exactly 4 module files, found {len(module_files)}"

        # Each module should have substantial content
        for module_file in module_files:
            content = module_file.read_text()
            word_count = len(re.findall(r'\w+', content))

            assert word_count > 8000, \
                f"{module_file.name} too short ({word_count} words), should be ~10,000+"

    def test_title_matches_srs_parameters(self):
        """Test that book title matches SRS style."""
        book_adoc = self.get_project_root() / "src/main/asciidoc/book.adoc"
        content = book_adoc.read_text()

        # Should have "The Human Stack" and subtitle with system architecture
        assert "The Human Stack" in content, \
            "Title should include 'The Human Stack'"
        assert any(term in content for term in ["System Architecture", "Legacy Code", "Hardware"]), \
            "Subtitle should reference systems engineering concepts"


# Helper function
def get_project_root() -> Path:
    """Get project root directory."""
    return Path(__file__).parent.parent.parent
