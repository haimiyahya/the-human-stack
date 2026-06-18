.PHONY: help test test-unit test-integration test-all test-coverage lint clean build build-html build-pdf

# Default target
help:
	@echo "The Human Stack - Book Testing and Build System"
	@echo ""
	@echo "Available targets:"
	@echo "  test           - Run all tests (fast tests only)"
	@echo "  test-unit      - Run unit tests only"
	@echo "  test-integration - Run integration tests only"
	@echo "  test-all       - Run all tests including slow tests"
	@echo "  test-coverage  - Run tests with coverage report"
	@echo "  lint           - Run linting on AsciiDoc files"
	@echo "  clean          - Remove build artifacts"
	@echo "  build          - Build all output formats"
	@echo "  build-html     - Build HTML output"
	@echo "  build-pdf      - Build PDF output"

# Test targets
test:
	pytest -m "not slow" -v

test-unit:
	pytest tests/unit -v

test-integration:
	pytest tests/integration -v

test-all:
	pytest -v

test-coverage:
	pytest --cov=src/main/asciidoc --cov-report=html --cov-report=term

# Linting targets (basic AsciiDoc checks)
lint:
	@echo "Checking for common AsciiDoc issues..."
	@# Check for undefined attributes (unterminated)
	@grep -rn '{' src/main/asciidoc/ | grep -v '}}' | grep -v '//' || true
	@# Check for unterminated bold/italic
	@grep -rn '\*[A-Za-z]' src/main/asciidoc/ | grep -v '\*\*' | grep -v '\*' | head -10 || true

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# Build targets
build: build-html build-pdf

build-html:
	@mkdir -p build
	asciidoctor -b html5 -D build -a toc src/main/asciidoc/book.adoc
	@echo "HTML output: build/book.html"

build-pdf:
	@mkdir -p build
	asciidoctor-pdf -D build src/main/asciidoc/book.adoc
	@echo "PDF output: build/book.pdf"

# Quick word count check
wc:
	@echo "Word counts by chapter:"
	@for file in src/main/asciidoc/chapters/*.adoc; do \
		echo -n "$$(basename $$file): "; \
		cat $$file | wc -w; \
	done
