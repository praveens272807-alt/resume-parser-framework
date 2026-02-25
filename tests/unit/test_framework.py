import os
import pytest
from unittest.mock import MagicMock, patch
from src.resume_parser.framework.main import ResumeParserFramework
from src.resume_parser.framework.builder import FrameworkBuilder
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.parsers.word import WordParser
from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor
from src.resume_parser.core.datamodels import ResumeData
from src.resume_parser.core.exceptions import ResumeParserError


class TestResumeParserFramework:

    def test_happy_path_returns_resume_data(self, pdf_framework, tmp_path):
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")
        result = pdf_framework.parse_resume(str(f))
        assert isinstance(result, ResumeData)

    def test_raises_on_empty_file_path(self, pdf_framework):
        with pytest.raises(ValueError, match="cannot be empty"):
            pdf_framework.parse_resume("")

    def test_raises_on_file_not_found(self, pdf_framework):
        with pytest.raises(FileNotFoundError, match="not found"):
            pdf_framework.parse_resume("/nonexistent/resume.pdf")

    def test_returns_empty_resume_data_on_no_text(self, resume_extractor, tmp_path):
        f = tmp_path / "blank.pdf"
        f.write_bytes(b"fake")
        mock_parser = MagicMock(spec=PDFParser)
        mock_parser.parse.return_value = ""
        framework = ResumeParserFramework(mock_parser, resume_extractor)
        result = framework.parse_resume(str(f))
        assert result.name == ""
        assert result.email == ""
        assert result.skills == []

    def test_raises_type_error_on_wrong_parser(self, resume_extractor):
        with pytest.raises(TypeError, match="FileParser"):
            ResumeParserFramework(parser="not_a_parser", extractor=resume_extractor)

    def test_raises_type_error_on_wrong_extractor(self):
        with pytest.raises(TypeError, match="ResumeExtractor"):
            ResumeParserFramework(parser=PDFParser(), extractor="not_an_extractor")

    def test_pdf_framework_calls_parser(self, pdf_framework, tmp_path):
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")
        pdf_framework.parse_resume(str(f))
        pdf_framework._parser.parse.assert_called_once_with(str(f))

    def test_word_framework_returns_resume_data(self, word_framework, tmp_path):
        f = tmp_path / "resume.docx"
        f.write_bytes(b"fake")
        result = word_framework.parse_resume(str(f))
        assert isinstance(result, ResumeData)
        # Mock returns FULL_RESUME which has "Praveen S" as name
        assert result.name == "Praveen S"

    def test_pdf_framework_extracts_praveen_email(self, pdf_framework, tmp_path):
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")
        result = pdf_framework.parse_resume(str(f))
        assert result.email == "praveens272807@gmail.com"


class TestFrameworkBuilder:

    def test_for_pdf_returns_framework(self):
        fw = FrameworkBuilder.for_pdf()
        assert isinstance(fw, ResumeParserFramework)
        assert isinstance(fw._parser, PDFParser)

    def test_for_word_returns_framework(self):
        fw = FrameworkBuilder.for_word()
        assert isinstance(fw, ResumeParserFramework)
        assert isinstance(fw._parser, WordParser)

    def test_from_file_path_pdf(self):
        fw = FrameworkBuilder.from_file_path("resume.pdf")
        assert isinstance(fw._parser, PDFParser)

    def test_from_file_path_docx(self):
        fw = FrameworkBuilder.from_file_path("resume.docx")
        assert isinstance(fw._parser, WordParser)

    def test_custom_builder(self):
        from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
        from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
        from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
        fw = FrameworkBuilder.custom(
            parser=PDFParser(),
            extractors={
                "name": RegexNameExtractor(),
                "email": RegexEmailExtractor(),
                "skills": KeywordSkillsExtractor(),
            },
        )
        assert isinstance(fw, ResumeParserFramework)

    def test_for_pdf_accepts_custom_extractors(self):
        from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
        from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
        from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
        fw = FrameworkBuilder.for_pdf(
            extractors={
                "name": RegexNameExtractor(),
                "email": RegexEmailExtractor(),
                "skills": KeywordSkillsExtractor(),
            }
        )
        assert isinstance(fw, ResumeParserFramework)