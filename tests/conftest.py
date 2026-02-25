import pytest
from unittest.mock import MagicMock
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.parsers.word import WordParser
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor
from src.resume_parser.framework.main import ResumeParserFramework
from tests.fixtures.mock_data import FULL_RESUME, SIMPLE_RESUME



@pytest.fixture
def simple_resume_text() -> str:
    """Minimal valid resume text - Praveen format."""
    return SIMPLE_RESUME


@pytest.fixture
def multiline_resume_text() -> str:
    """Multi-section resume text - full ML engineer format."""
    return FULL_RESUME


@pytest.fixture
def resume_no_skills_text() -> str:
    return "Praveen S\npraveens272807@gmail.com\nGeneral professional experience."


@pytest.fixture
def resume_no_email_text() -> str:
    return "Praveen S\nAI Machine Learning Engineer\nPython Docker AWS"


@pytest.fixture
def resume_no_name_text() -> str:
    return (
        "praveens272807@gmail.com\n"
        "https://github.com/praveen\n"
        "linkedin.com/in/praveen\n"
        "Python Machine Learning AWS Docker\n"
        "Senior ML Engineer with 4 years experience"
    )


# ---------------------------------------------------------------------------
# Extractor fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def default_extractors() -> dict:
    return {
        "name": RegexNameExtractor(),
        "email": RegexEmailExtractor(),
        "skills": KeywordSkillsExtractor(),
    }


@pytest.fixture
def resume_extractor(default_extractors) -> ResumeExtractor:
    return ResumeExtractor(default_extractors)



@pytest.fixture
def mock_pdf_parser() -> MagicMock:
    """Mock PDFParser returning Praveen resume text."""
    parser = MagicMock(spec=PDFParser)
    parser.parse.return_value = FULL_RESUME
    return parser


@pytest.fixture
def mock_word_parser() -> MagicMock:
    """Mock WordParser returning Praveen resume text."""
    parser = MagicMock(spec=WordParser)
    parser.parse.return_value = FULL_RESUME
    return parser


@pytest.fixture
def pdf_framework(mock_pdf_parser, resume_extractor) -> ResumeParserFramework:
    return ResumeParserFramework(parser=mock_pdf_parser, extractor=resume_extractor)


@pytest.fixture
def word_framework(mock_word_parser, resume_extractor) -> ResumeParserFramework:
    return ResumeParserFramework(parser=mock_word_parser, extractor=resume_extractor)