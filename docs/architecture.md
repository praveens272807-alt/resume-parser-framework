# Architecture

## Overview

The Resume Parser Framework follows a clean layered architecture where each
component has a single responsibility and communicates through well-defined
interfaces.

```
parse_resume(file_path: str) -> ResumeData
        │
        ▼
┌─────────────────────────────────────────┐
│         ResumeParserFramework           │
│  (Single entrypoint - orchestrates all) │
└────────────┬────────────────────────────┘
             │
      ┌──────┴──────┐
      │             │
      ▼             ▼
┌──────────┐  ┌─────────────────────────────┐
│FileParser│  │      ResumeExtractor         │
│  (ABC)   │  │       (Coordinator)          │
└──────────┘  └──────────────┬──────────────┘
      │                      │
      │          ┌───────────┼───────────┐
      ▼          ▼           ▼           ▼
┌──────────┐  ┌────────┐ ┌───────┐ ┌──────────────┐
│PDFParser │  │  Name  │ │ Email │ │    Skills     │
│WordParser│  │Extract │ │Extract│ │   Extractor   │
└──────────┘  └────────┘ └───────┘ │ (ML/NER ★)   │
                                   └──────────────┘
```

## Components

### 1. FileParser (ABC)
**Location**: `src/resume_parser/parsers/base.py`

Abstract base class that defines the contract for all file parsers.
Provides shared `_validate_file()` logic for path/extension/size checks.

| Class | Format | Library |
|-------|--------|---------|
| `PDFParser` | `.pdf` | `pdfplumber` |
| `WordParser` | `.docx` | `python-docx` |

### 2. FieldExtractor (ABC)
**Location**: `src/resume_parser/extractors/base.py`

Strategy pattern — each extractor handles one field with one algorithm.
Fully swappable without touching any other component.

| Field | Class | Strategy |
|-------|-------|----------|
| name | `RegexNameExtractor` | Regex heuristics (Title Case, first 5 lines) |
| email | `RegexEmailExtractor` | RFC-5322 compliant regex |
| skills | `LLMSkillsExtractor` ★ | spaCy NER + keyword hybrid (ML) |
| skills | `KeywordSkillsExtractor` | Curated 60+ keyword DB (fallback) |

> ★ **ML Requirement**: `LLMSkillsExtractor` uses spaCy Named Entity Recognition
> to detect ORG/PRODUCT entities, cross-referenced against a skills database.
> Falls back gracefully to keyword extraction if spaCy model is unavailable.

### 3. ResumeExtractor (Coordinator)
**Location**: `src/resume_parser/coordinator/resume_coordinator.py`

Orchestrates all field extractors via Dependency Injection.
Accepts a `Dict[str, FieldExtractor]` at construction time — no hard dependencies.

### 4. ResumeParserFramework
**Location**: `src/resume_parser/framework/main.py`

Thin orchestrator combining one `FileParser` + one `ResumeExtractor`.
Provides the single required method: `parse_resume(file_path) -> ResumeData`.

### 5. FrameworkBuilder
**Location**: `src/resume_parser/framework/builder.py`

Builder pattern with named constructors for common configurations:
- `for_pdf()` — PDF with production defaults
- `for_word()` — Word with production defaults
- `from_file_path()` — Auto-detect format
- `custom()` — Fully explicit wiring

### 6. ParserFactory
**Location**: `src/resume_parser/parsers/factory.py`

Factory pattern — maps file extensions to parser classes via `PARSER_REGISTRY`.
Adding a new format requires only one line in the registry.

---

## Design Patterns

| Pattern | Where Used | Purpose |
|---------|-----------|---------|
| **Strategy** | `FieldExtractor` ABC | Swap extraction algorithm per field |
| **Factory** | `ParserFactory` | Auto-create parser from file extension |
| **Builder** | `FrameworkBuilder` | Named constructors hide wiring complexity |
| **Dependency Injection** | `ResumeExtractor.__init__` | Inject extractors at runtime |
| **Template Method** | `FileParser._validate_file` | Shared validation, custom parse logic |

---

## Extensibility

### Adding a New File Format
```python
# 1. Implement FileParser
class HTMLParser(FileParser):
    SUPPORTED_EXTENSIONS = [".html"]
    def parse(self, file_path: str) -> str:
        ...

# 2. Register in factory.py
PARSER_REGISTRY[".html"] = HTMLParser
```

### Adding a New Extractor Strategy
```python
# Implement FieldExtractor
class GeminiSkillsExtractor(FieldExtractor):
    def extract(self, text: str) -> List[str]:
        # Call Gemini API
        ...

# Inject via builder
framework = FrameworkBuilder.custom(
    parser=PDFParser(),
    extractors={
        "name": RegexNameExtractor(),
        "email": RegexEmailExtractor(),
        "skills": GeminiSkillsExtractor(),  # Drop-in swap
    }
)
```

---

## Data Flow

```
File Path
    │
    ▼
FileParser.parse() ─────────────────► Raw Text (str)
                                            │
                                            ▼
                               ResumeExtractor.extract()
                                    │        │        │
                                    ▼        ▼        ▼
                               name ext  email ext  skills ext (ML)
                                    │        │        │
                                    └────────┴────────┘
                                             │
                                             ▼
                                       ResumeData
                                  { name, email, skills }
                                             │
                                             ▼
                                      data.to_json()
                              {"name":"..","email":"..","skills":[]}
```

---

## Error Hierarchy

```
ResumeParserError (base)
├── FileValidationError  — file not found, empty, wrong extension
├── ParseError           — pdfplumber/docx extraction failure
├── ExtractionError      — field extraction failure
└── UnsupportedFormatError — no parser for extension
```

---

## Folder Structure

```
resume-parser-framework/
├── src/resume_parser/
│   ├── core/           # Models, exceptions, logging
│   ├── parsers/        # FileParser ABC + PDF/Word impls + Factory
│   ├── extractors/     # FieldExtractor ABC + name/email/skills
│   ├── coordinator/    # ResumeExtractor (orchestrator)
│   └── framework/      # ResumeParserFramework + Builder
├── tests/
│   ├── unit/           # Isolated per-class tests
│   ├── integration/    # Full pipeline tests
│   └── fixtures/       # Shared mock data
├── examples/           # Quickstart + advanced usage
├── docs/               # This file + API reference
└── scripts/            # Coverage + benchmark runners
```
