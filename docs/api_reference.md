# API Reference

## ResumeParserFramework

**Location**: `src/resume_parser/framework/main.py`

Main entrypoint of the framework.

### Constructor
```python
ResumeParserFramework(parser: FileParser, extractor: ResumeExtractor)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `parser` | `FileParser` | Concrete parser (PDFParser or WordParser) |
| `extractor` | `ResumeExtractor` | Configured extractor coordinator |

**Raises**: `TypeError` if wrong types provided.

### Methods

```python
parse_resume(file_path: str) -> ResumeData
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | `str` | Absolute or relative path to `.pdf` or `.docx` |

**Returns**: `ResumeData`

**Raises**:
- `ValueError` — empty file path
- `FileNotFoundError` — file does not exist
- `ResumeParserError` — any internal failure

---

## FrameworkBuilder

**Location**: `src/resume_parser/framework/builder.py`

Named constructors for common framework configurations.

### Methods

```python
FrameworkBuilder.for_pdf(extractors: Optional[Dict] = None) -> ResumeParserFramework
```
Build a framework for PDF files. Uses `LLMSkillsExtractor` (ML) by default.

```python
FrameworkBuilder.for_word(extractors: Optional[Dict] = None) -> ResumeParserFramework
```
Build a framework for Word (.docx) files.

```python
FrameworkBuilder.from_file_path(file_path: str, extractors: Optional[Dict] = None) -> ResumeParserFramework
```
Auto-detect parser from file extension.

```python
FrameworkBuilder.custom(parser: FileParser, extractors: Dict[str, FieldExtractor]) -> ResumeParserFramework
```
Fully explicit wiring with custom parser and extractors.

---

## ResumeData

**Location**: `src/resume_parser/core/datamodels.py`

Immutable frozen dataclass encapsulating extracted fields.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Candidate's full name |
| `email` | `str` | Candidate's email address |
| `skills` | `List[str]` | Extracted skill strings (sorted, lowercase) |

### Methods

```python
to_json() -> dict
```

Returns JSON-compatible dict matching the assignment specification:
```json
{
  "name": "Jane Doe",
  "email": "jane.doe@gmail.com",
  "skills": ["docker", "machine learning", "python", "sql"]
}
```

---

## FileParser (ABC)

**Location**: `src/resume_parser/parsers/base.py`

### Abstract Methods

```python
parse(file_path: str) -> str
```

### Concrete Implementations

#### PDFParser
```python
from src.resume_parser.parsers.pdf import PDFParser
parser = PDFParser()
text = parser.parse("resume.pdf")
```
- Library: `pdfplumber`
- Handles: multi-page, empty pages, corrupted files
- Raises: `FileValidationError`, `ParseError`

#### WordParser
```python
from src.resume_parser.parsers.word import WordParser
parser = WordParser()
text = parser.parse("resume.docx")
```
- Library: `python-docx`
- Handles: paragraphs, tables, empty paragraphs
- Raises: `FileValidationError`, `ParseError`

---

## ParserFactory

**Location**: `src/resume_parser/parsers/factory.py`

```python
ParserFactory.create(file_path: str) -> FileParser
```

| Extension | Returns |
|-----------|---------|
| `.pdf` | `PDFParser` |
| `.docx` | `WordParser` |

**Raises**: `UnsupportedFormatError` for unknown extensions.

**Extending**:
```python
PARSER_REGISTRY[".html"] = HTMLParser
```

---

## FieldExtractor (ABC)

**Location**: `src/resume_parser/extractors/base.py`

### Abstract Methods

```python
extract(text: str) -> Any
```

### Concrete Implementations

#### RegexNameExtractor
```python
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
name = RegexNameExtractor().extract(text)  # -> str
```
- Strategy: Title Case regex on first 5 non-empty lines
- Skips: email lines, URLs, section headers

#### RegexEmailExtractor
```python
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
email = RegexEmailExtractor().extract(text)  # -> str
```
- Strategy: RFC-5322 compliant regex
- Supports: plus-addressing, subdomains, case-insensitive

#### LLMSkillsExtractor (ML ★)
```python
from src.resume_parser.extractors.skills.llm_skills import LLMSkillsExtractor
skills = LLMSkillsExtractor().extract(text)  # -> List[str]
```
- Strategy: spaCy NER (ORG/PRODUCT entities) + keyword hybrid
- Fallback: `KeywordSkillsExtractor` if spaCy unavailable
- Setup: `python -m spacy download en_core_web_sm`

#### KeywordSkillsExtractor
```python
from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
skills = KeywordSkillsExtractor().extract(text)  # -> List[str]
```
- Strategy: 60+ curated tech keywords (unigrams + bigrams)
- Extend: Add to `SKILLS_DB` set

---

## ResumeExtractor

**Location**: `src/resume_parser/coordinator/resume_coordinator.py`

### Constructor
```python
ResumeExtractor(extractors: Dict[str, FieldExtractor])
```

**Required keys**: `"name"`, `"email"`, `"skills"`

**Raises**: `ValueError` if any required key is missing.

### Methods

```python
extract(text: str) -> ResumeData
```

**Raises**: `ExtractionError` if text is empty or extraction fails.

---

## Exceptions

**Location**: `src/resume_parser/core/exceptions.py`

| Exception | When Raised |
|-----------|-------------|
| `ResumeParserError` | Base class — catch all framework errors |
| `FileValidationError` | File not found, empty, wrong extension |
| `ParseError` | pdfplumber/docx extraction failure |
| `ExtractionError` | Field extraction failure or empty text |
| `UnsupportedFormatError` | No parser registered for extension |

### Usage
```python
from src.resume_parser.core.exceptions import ResumeParserError

try:
    data = framework.parse_resume("resume.pdf")
except FileNotFoundError:
    print("File missing")
except ResumeParserError as e:
    print(f"Framework error: {e}")
```

---

## Logging

**Location**: `src/resume_parser/core/logging_config.py`

```python
from src.resume_parser.core.logging_config import get_logger
logger = get_logger(__name__)
```

- Console: `INFO` and above
- File (`resume_parser.log`): `DEBUG` and above, rotating (5 MB x 3 backups)
- Format: `timestamp | LEVEL | module | message`
