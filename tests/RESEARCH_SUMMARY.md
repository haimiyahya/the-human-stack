# Research Summary: Fact Checking and Consistency Validation (2024-2025)

## Summary of Online Research

Based on comprehensive research into state-of-the-art fact checking approaches, here are the key findings:

---

## 1. Main Libraries and Frameworks

### OpenFactCheck
- **Link**: [GitHub](https://github.com/yuxiaw/openfactcheck) | [Documentation](https://openfactcheck.com/) | [PyPI](https://pypi.org/project/openfactcheck/)
- **Description**: A unified framework for factuality evaluation of LLMs
- **Features**: Claim detection, evidence retrieval, and claim verification
- **Status**: Open-source, actively maintained

### Automated Fact-Checking Resources (Cartus)
- **Link**: [GitHub Repository](https://github.com/Cartus/Automated-Fact-Checking-Resources)
- **Description**: NLP framework for automated fact-checking with three-stage pipeline:
  1. Claim detection and extraction
  2. Evidence retrieval
  3. Claim verification

---

## 2. Biomedical-Specific Tools

For health/medical content like "The Human Stack":

### CER (Fact-Checking Biomedical Claims)
- **Link**: [GitHub](https://github.com/PRAISELab-PicusLab/CER)
- **Features**: PubMed-based verification for biomedical claims
- **Specialization**: Expert-curated biomedical fact checking

### BMLibrarian Fact Checker
- **Link**: [GitHub](https://github.com/hherb/bmlibrarian)
- **Features**: Auditing biomedical statements in training datasets
- **Specialization**: Biomedical statement validation

### MedFact
- **Link**: [GitHub](https://github.com/AshleyChenNLP/MedFact)
- **Features**: Evidence-based medical fact-checking
- **Specialization**: Online medical content verification

---

## 3. Contradiction Detection

### ALICE (Automated Logic for Identifying Contradictions in Engineering)
- **Link**: [Springer Article](https://link.springer.com/article/10.1007/s10515-024-00452-x)
- **Features**: Automated contradiction detection for engineering requirements
- **Approach**: Formal logic-based analysis

### Document-Level Self-Contradiction Detection
- **Link**: [EMNLP 2025 Paper](https://aclanthology.org/2025.emnlp-main.67.pdf)
- **Features**: Detects inconsistencies within textual data
- **Approach**: Reinforced reference coverage

### RAVE Framework
- **Link**: [ResearchGate](https://www.researchgate.net/publication/395709292_RAVE_Retrieval_and_Scoring_Aware_Verifiable_Claim_Detection)
- **Features**: Evidence-aware claim detection
- **Innovation**: Combines retrieval with structured signals

---

## 4. Academic Surveys

### Claim Detection Survey (2024)
- **Link**: [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2949719124000141)
- **Title**: "A survey on monolingual, multilingual and cross-lingual research"
- **Focus**: Comprehensive study on claim detection component

---

## Implementation in The Human Stack

Based on this research, I've implemented a state-of-the-art fact checking framework that combines:

1. **Claim Detection** (Stage 1)
   - Pattern-based extraction of numerical claims
   - Recognition of biochemical facts
   - Detection of percentage relationships

2. **Evidence Retrieval** (Stage 2)
   - Reference data matching (YAML-based)
   - Source attribution
   - Confidence scoring

3. **Claim Verification** (Stage 3)
   - Value comparison with tolerance
   - Verification result classification
   - Explanation generation

4. **Contradiction Detection** (Cross-document)
   - Subject-based claim indexing
   - Numerical contradiction detection
   - Cross-chapter consistency checking

---

## Files Created

| File | Description |
|------|-------------|
| `tests/advanced/state_of_the_art_fact_checking.py` | Full 3-stage pipeline implementation |
| `tests/reference/fact_reference.yaml` | Reference values from scientific literature |
| `tests/advanced/fact_validation_with_libraries.py` | Library-specific examples (spaCy, etc.) |

---

## Recommendations

For production use with this book:

1. **Use OpenFactCheck** for general claim verification
2. **Use CER/BMLibrarian** for biomedical-specific claims
3. **Maintain reference YAML** with values from peer-reviewed sources
4. **Run contradiction detection** before each publication
5. **Manual review** for claims flagged as "unsupported"

---

## Sources

- [OpenFactCheck GitHub](https://github.com/yuxiaw/openfactcheck)
- [OpenFactCheck Documentation](https://openfactcheck.com/)
- [CER Biomedical Fact Checking](https://github.com/PRAISELab-PicusLab/CER)
- [BMLibrarian Fact Checker](https://github.com/hherb/bmlibrarian)
- [MedFact](https://github.com/AshleyChenNLP/MedFact)
- [Automated Fact-Checking Resources](https://github.com/Cartus/Automated-Fact-Checking-Resources)
- [Claim Detection Survey](https://www.sciencedirect.com/science/article/pii/S2949719124000141)
- [ALICE Contradiction Detection](https://link.springer.com/article/10.1007/s10515-024-00452-x)
- [Document-Level Contradiction Detection](https://aclanthology.org/2025.emnlp-main.67.pdf)
- [RAVE Framework](https://www.researchgate.net/publication/395709292_RAVE_Retrieval_and_Scoring_Aware_Verifiable_Claim_Detection)
