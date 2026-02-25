import pytest
from unittest.mock import patch, MagicMock
from src.resume_parser.framework.builder import FrameworkBuilder
from src.resume_parser.core.datamodels import ResumeData
from tests.fixtures.mock_data import (
    FULL_RESUME, SIMPLE_RESUME,
    EXPECTED_FULL_NAME, EXPECTED_FULL_EMAIL, EXPECTED_FULL_SKILLS_SUBSET,
)


class TestEndToEnd:

    @patch("src.resume_parser.parsers.pdf.pdfplumber")
    def test_pdf_full_pipeline(self, mock_plumber, tmp_path):
        """Full PDF pipeline with Praveen resume content."""
        f = tmp_path / "Praveen_ML_Engineer.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = FULL_RESUME
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page]
        mock_plumber.open.return_value.__enter__.return_value = mock_pdf

        framework = FrameworkBuilder.for_pdf()
        result = framework.parse_resume(str(f))

        assert isinstance(result, ResumeData)
        assert result.name == EXPECTED_FULL_NAME           # "Praveen S"
        assert result.email == EXPECTED_FULL_EMAIL          # "praveens272807@gmail.com"
        assert "python" in result.skills
        assert "aws" in result.skills

    @patch("src.resume_parser.parsers.word.Document")
    def test_word_full_pipeline(self, mock_doc_class, tmp_path):
        """Full Word pipeline with Praveen resume content."""
        f = tmp_path / "Praveen_ML_Engineer.docx"
        f.write_bytes(b"PK fake docx")

        para_texts = FULL_RESUME.split("\n")
        paras = [MagicMock() for _ in para_texts]
        for p, t in zip(paras, para_texts):
            p.text = t

        mock_doc = MagicMock()
        mock_doc.paragraphs = paras
        mock_doc.tables = []
        mock_doc_class.return_value = mock_doc

        framework = FrameworkBuilder.for_word()
        result = framework.parse_resume(str(f))

        assert isinstance(result, ResumeData)
        assert result.name == EXPECTED_FULL_NAME
        assert result.email == EXPECTED_FULL_EMAIL
        assert len(result.skills) > 0

    def test_to_json_output_matches_spec(self, mock_pdf_parser, resume_extractor, tmp_path):
        """JSON output must match assignment spec: name, email, skills."""
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")

        from src.resume_parser.framework.main import ResumeParserFramework
        framework = ResumeParserFramework(mock_pdf_parser, resume_extractor)
        result = framework.parse_resume(str(f))

        json_out = result.to_json()
        assert set(json_out.keys()) == {"name", "email", "skills"}
        assert isinstance(json_out["name"], str)
        assert isinstance(json_out["email"], str)
        assert isinstance(json_out["skills"], list)

    def test_skills_subset_found_in_full_resume(self, mock_pdf_parser, resume_extractor, tmp_path):
        """Core ML skills from Praveen resume must always be extracted."""
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")

        from src.resume_parser.framework.main import ResumeParserFramework
        framework = ResumeParserFramework(mock_pdf_parser, resume_extractor)
        result = framework.parse_resume(str(f))

        for skill in EXPECTED_FULL_SKILLS_SUBSET:
            assert skill in result.skills, f"Expected skill '{skill}' not found in {result.skills}"