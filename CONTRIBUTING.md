# Contributing

Thank you for your interest in contributing!

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/resume-parser-framework.git
cd resume-parser-framework
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
pip install -e .
```

## Running Tests

```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

## Code Style

```bash
black src/ tests/ examples/    # auto-format
mypy src/                      # type check
```

## Adding a New Extractor

1. Create `src/resume_parser/extractors/<field>/<name>.py`
2. Inherit from `FieldExtractor` and implement `extract(text: str)`
3. Register it in `FrameworkBuilder` or pass via `custom()`
4. Add unit tests in `tests/unit/test_extractors.py`

## Adding a New Parser

1. Create `src/resume_parser/parsers/<name>.py`
2. Inherit from `FileParser` and implement `parse(file_path: str) -> str`
3. Register extension in `ParserFactory`
4. Add unit tests in `tests/unit/test_parsers.py`
