# Changelog

All notable changes to this project are documented here.

---

## [1.0.0] — 2026-02-25

### Added
- `PDFParser` using `pdfplumber` for multi-page PDF extraction
- `WordParser` using `python-docx` for paragraph + table extraction
- `ParserFactory` with auto file-extension detection
- `RegexNameExtractor` supporting single-letter surnames (e.g. "Praveen S")
- `RegexEmailExtractor` with case-insensitive matching
- `KeywordSkillsExtractor` with split-based tokenization (50+ skills)
- `LLMSkillsExtractor` using spaCy NER + keyword fallback
- `ResumeExtractor` coordinator for orchestrating all extractors
- `ResumeParserFramework` as the main entry point
- `FrameworkBuilder` with `for_pdf()`, `for_word()`, `custom()`, `from_file_path()`
- `ResumeData` datamodel with `to_json()` output
- Custom exceptions: `ResumeParserError`, `ExtractionError`, `ParseError`
- Structured logging with timestamps across all modules
- 92 unit + integration tests (93% coverage)
- `examples/` folder: quickstart, advanced config, benchmark
- `scripts/` folder: coverage generator, benchmark runner

### Fixed
- Regex greedy bigram issue in `KeywordSkillsExtractor` that silently dropped
  skills like `python` and `docker` when adjacent in text
- Single-letter surname support in `RegexNameExtractor` (`{1,30}` → `{0,30}`)
- Python 3.9 compatibility (`requires-python = ">=3.9"` in `pyproject.toml`)
- `src` module resolution via root-level `conftest.py`
