#  Resume Parser Framework

A **production-grade, pluggable resume parsing framework** built in Python.
Extracts structured data (name, email, skills) from PDF and Word resumes
using a clean Strategy-pattern architecture with full test coverage.

---

##  Features

-  **Pluggable architecture** — swap parsers and extractors without changing core logic
-  **PDF + Word support** — powered by `pdfplumber` and `python-docx`
-  **Dual skill extraction** — Keyword matching + spaCy NER (LLM extractor)
-  **92 tests, 93% coverage** — unit + integration tests with mocks
-  **Clean separation of concerns** — SOLID principles throughout
-  **Structured logging** — every extraction step is traceable
-  **CI/CD ready** — works with Docker, GitHub Actions

---

##  Architecture

```
resume-parser-framework/
├── src/resume_parser/
│   ├── parsers/              # PDF + Word file parsers
│   │   ├── base.py           # Abstract FileParser
│   │   ├── pdf.py            # PDFParser (pdfplumber)
│   │   ├── word.py           # WordParser (python-docx)
│   │   └── factory.py        # ParserFactory (auto-detects .pdf/.docx)
│   ├── extractors/           # Field extractors (Strategy pattern)
│   │   ├── base.py           # Abstract FieldExtractor
│   │   ├── name/             # RegexNameExtractor
│   │   ├── email/            # RegexEmailExtractor
│   │   └── skills/           # KeywordSkillsExtractor + LLMSkillsExtractor
│   ├── coordinator/          # ResumeExtractor (orchestrates all extractors)
│   ├── framework/            # ResumeParserFramework + FrameworkBuilder
│   └── core/                 # DataModels, Exceptions, Logging
├── tests/
│   ├── fixtures/             # mock_data.py, sample resumes
│   ├── unit/                 # test_parsers, test_extractors, test_framework
│   └── integration/          # test_end2end
├── examples/                 # quickstart.py, advanced_config.py, benchmark.py
└── scripts/                  # generate_coverage.py, benchmark_parsing.py
```

---

##  Quickstart

### 1. Clone & Setup

```bash
git clone https://github.com/praveens272807-alt/resume-parser-framework.git
cd resume-parser-framework

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
pip install -e .
```

### 2. Parse a Resume

```python
from src.resume_parser.framework.builder import FrameworkBuilder

# Parse a Word resume
framework = FrameworkBuilder.for_word()
result = framework.parse_resume("Praveen_ML_Engineer.docx")
print(result.to_json())
```

**Output:**
```json
{
  "name": "Praveen S",
  "email": "praveens272807@gmail.com",
  "skills": [
    "aws", "bert", "docker", "flask", "gpt", "keras",
    "kubernetes", "llm", "machine learning", "mlops",
    "nlp", "pytorch", "python", "scikit-learn",
    "tensorflow", "xgboost"
  ]
}
```

### 3. Parse a PDF Resume

```python
framework = FrameworkBuilder.for_pdf()
result = framework.parse_resume("Praveen_ML_Engineer.pdf")
print(result.to_json())
```

---

##  Pluggable Design

### Use Custom Extractors

```python
from src.resume_parser.framework.builder import FrameworkBuilder
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor

framework = FrameworkBuilder.custom(
    parser=PDFParser(),
    extractors={
        "name":  RegexNameExtractor(),
        "email": RegexEmailExtractor(),
        "skills": KeywordSkillsExtractor(),   # swap with LLMSkillsExtractor anytime
    }
)
result = framework.parse_resume("resume.pdf")
```

### Auto-Detect Format

```python
# Automatically picks PDFParser or WordParser based on file extension
framework = FrameworkBuilder.from_file_path("resume.docx")
```

---

##  Running Tests

```bash
# Full test suite with coverage
pytest tests/ -v --cov=src --cov-report=term-missing

# Unit tests only
pytest tests/unit/ -v

# Integration tests only
pytest tests/integration/ -v

# Generate HTML coverage report
python scripts/generate_coverage.py
open htmlcov/index.html
```

**Results:**
```
92 passed, 1 warning in 0.23s
TOTAL coverage: 93%
```

---

##  Test Coverage

| Module | Coverage |
|--------|----------|
| `regex_name.py` | 100% |
| `regex_email.py` | 100% |
| `keyword_skills.py` | 100% |
| `builder.py` | 100% |
| `factory.py` | 100% |
| `pdf.py` | 100% |
| **Overall** | **93%** |

---

##  Skill Extractors

### KeywordSkillsExtractor
Matches resume text against a curated database of 50+ tech skills.
Uses split-based tokenization to check both unigrams and bigrams reliably.

**Detected skills include:**
`python`, `pytorch`, `tensorflow`, `docker`, `kubernetes`, `aws`, `azure`, `gcp`,
`machine learning`, `deep learning`, `nlp`, `llm`, `gpt`, `bert`, `xgboost`,
`flask`, `django`, `fastapi`, `kafka`, `spark`, `grafana`, `kibana`, `mlops` ...

### LLMSkillsExtractor
Uses spaCy NER to detect technology entities, combined with keyword fallback
for maximum recall on real-world resumes.

---

##  Requirements

```
pdfplumber==0.11.4
python-docx==1.1.2
spacy==3.7.5
pytest==8.3.3
pytest-cov==5.0.0
black
mypy
```

**Python:** 3.9+

---

##  Sample Resume Used

This framework was built and validated against a real ML Engineer resume:

- **Name:** Praveen S
- **Role:** AI / Machine Learning Engineer
- **Experience:** 4 years in AI, MLOps, Python, AWS
- **Skills detected:** 35+ technology skills across ML, Cloud, DevOps, and Data Engineering

---

##  Design Decisions

| Decision | Rationale |
|----------|-----------|
| Strategy pattern for parsers/extractors | Swap implementations without changing core |
| Split-based tokenization in KeywordExtractor | Regex greedy matching caused silent skill drops |
| `{0,30}` in name regex | Supports single-letter surnames (e.g. "Praveen S") |
| Coordinator pattern | Isolates orchestration from extraction logic |
| Mock-based tests | Fast, deterministic, no real file I/O in CI |

---

##  Example Files

| Script | Purpose |
|--------|---------|
| `examples/quickstart.py` | Parse Word + PDF resumes end-to-end |
| `examples/advanced_config.py` | Custom extractors + auto format detection |
| `examples/benchmark.py` | Performance benchmark (avg ms per resume) |

Run any example from project root:
```bash
python examples/quickstart.py
```

---

##  Author

**Praveen S**
AI / Machine Learning Engineer
 praveens272807@gmail.com

---

##  License

MIT License — free to use, modify, and distribute.
