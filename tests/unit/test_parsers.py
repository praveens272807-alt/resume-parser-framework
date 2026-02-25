import os
import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.parsers.word import WordParser
from src.resume_parser.parsers.factory import ParserFactory
from src.resume_parser.core.exceptions import (
    FileValidationError,
    ParseError,
    UnsupportedFormatError,
)



class TestPDFParser:

    def setup_method(self):
        self.parser = PDFParser()

    # --- Validation edge cases ---

    def test_raises_on_empty_path(self):
        with pytest.raises(FileValidationError, match="non-empty string"):
            self.parser.parse("")

    def test_raises_on_none_path(self):
        with pytest.raises(FileValidationError):
            self.parser.parse(None)

    def test_raises_on_file_not_found(self, tmp_path):
        with pytest.raises(FileValidationError, match="File not found"):
            self.parser.parse(str(tmp_path / "ghost.pdf"))

    def test_raises_on_empty_file(self, tmp_path):
        f = tmp_path / "empty.pdf"
        f.write_bytes(b"")
        with pytest.raises(FileValidationError, match="empty"):
            self.parser.parse(str(f))

    def test_raises_on_wrong_extension(self, tmp_path):
        f = tmp_path / "resume.txt"
        f.write_text("some text")
        with pytest.raises(FileValidationError, match="Unsupported"):
            self.parser.parse(str(f))

    # --- Happy path ---

    @patch("pdfplumber.open")
    def test_parse_single_page_pdf(self, mock_open, tmp_path):
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Jane Doe\njane@gmail.com\nPython"
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page]
        mock_open.return_value.__enter__.return_value = mock_pdf

        result = self.parser.parse(str(f))
        assert "Jane Doe" in result
        assert "Python" in result

    @patch("pdfplumber.open")
    def test_parse_multi_page_pdf(self, mock_open, tmp_path):
        f = tmp_path / "multi.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        page1 = MagicMock()
        page1.extract_text.return_value = "Jane Doe\njane@gmail.com"
        page2 = MagicMock()
        page2.extract_text.return_value = "Skills: Python, Docker"
        mock_pdf = MagicMock()
        mock_pdf.pages = [page1, page2]
        mock_open.return_value.__enter__.return_value = mock_pdf

        result = self.parser.parse(str(f))
        assert "Jane Doe" in result
        assert "Python" in result

    @patch("pdfplumber.open")
    def test_returns_empty_for_no_text_pages(self, mock_open, tmp_path):
        f = tmp_path / "notext.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = None
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page]
        mock_open.return_value.__enter__.return_value = mock_pdf

        result = self.parser.parse(str(f))
        assert result == ""

    @patch("pdfplumber.open")
    def test_returns_empty_for_zero_pages(self, mock_open, tmp_path):
        f = tmp_path / "empty_pages.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        mock_pdf = MagicMock()
        mock_pdf.pages = []
        mock_open.return_value.__enter__.return_value = mock_pdf

        result = self.parser.parse(str(f))
        assert result == ""

    @patch("pdfplumber.open")
    def test_skips_bad_page_continues(self, mock_open, tmp_path):
        """Bad page raises exception but rest of PDF still parsed."""
        f = tmp_path / "badpage.pdf"
        f.write_bytes(b"%PDF-1.4 fake")

        page1 = MagicMock()
        page1.extract_text.side_effect = Exception("Page corrupted")
        page2 = MagicMock()
        page2.extract_text.return_value = "Python Developer"
        mock_pdf = MagicMock()
        mock_pdf.pages = [page1, page2]
        mock_open.return_value.__enter__.return_value = mock_pdf

        result = self.parser.parse(str(f))
        assert "Python Developer" in result

    @patch("pdfplumber.open")
    def test_raises_parse_error_on_corrupt_pdf(self, mock_open, tmp_path):
        f = tmp_path / "corrupt.pdf"
        f.write_bytes(b"%PDF-1.4 fake")
        mock_open.side_effect = Exception("PDF read error")

        with pytest.raises(ParseError, match="Failed to parse PDF"):
            self.parser.parse(str(f))



class TestWordParser:

    def setup_method(self):
        self.parser = WordParser()

    def test_raises_on_empty_path(self):
        with pytest.raises(FileValidationError):
            self.parser.parse("")

    def test_raises_on_file_not_found(self, tmp_path):
        with pytest.raises(FileValidationError, match="File not found"):
            self.parser.parse(str(tmp_path / "ghost.docx"))

    def test_raises_on_empty_file(self, tmp_path):
        f = tmp_path / "empty.docx"
        f.write_bytes(b"")
        with pytest.raises(FileValidationError, match="empty"):
            self.parser.parse(str(f))

    def test_raises_on_wrong_extension(self, tmp_path):
        f = tmp_path / "resume.pdf"
        f.write_bytes(b"fake")
        with pytest.raises(FileValidationError, match="Unsupported"):
            self.parser.parse(str(f))

    @patch("src.resume_parser.parsers.word.Document")
    def test_parse_paragraphs_only(self, mock_doc_class, tmp_path):
        f = tmp_path / "resume.docx"
        f.write_bytes(b"PK fake docx")

        para1 = MagicMock()
        para1.text = "Jane Doe"
        para2 = MagicMock()
        para2.text = "jane@gmail.com"
        para3 = MagicMock()
        para3.text = "Python Developer"

        mock_doc = MagicMock()
        mock_doc.paragraphs = [para1, para2, para3]
        mock_doc.tables = []
        mock_doc_class.return_value = mock_doc

        result = self.parser.parse(str(f))
        assert "Jane Doe" in result
        assert "jane@gmail.com" in result

    @patch("src.resume_parser.parsers.word.Document")
    def test_parse_tables(self, mock_doc_class, tmp_path):
        """Skills in table cells are extracted."""
        f = tmp_path / "resume.docx"
        f.write_bytes(b"PK fake docx")

        cell1 = MagicMock()
        cell1.text = "Python"
        cell2 = MagicMock()
        cell2.text = "Docker"
        row = MagicMock()
        row.cells = [cell1, cell2]
        table = MagicMock()
        table.rows = [row]

        mock_doc = MagicMock()
        mock_doc.paragraphs = []
        mock_doc.tables = [table]
        mock_doc_class.return_value = mock_doc

        result = self.parser.parse(str(f))
        assert "Python" in result
        assert "Docker" in result

    @patch("src.resume_parser.parsers.word.Document")
    def test_skips_empty_paragraphs(self, mock_doc_class, tmp_path):
        f = tmp_path / "resume.docx"
        f.write_bytes(b"PK fake docx")

        para1 = MagicMock()
        para1.text = "   "
        para2 = MagicMock()
        para2.text = "Jane Doe"

        mock_doc = MagicMock()
        mock_doc.paragraphs = [para1, para2]
        mock_doc.tables = []
        mock_doc_class.return_value = mock_doc

        result = self.parser.parse(str(f))
        assert "Jane Doe" in result
        assert result.strip() != ""


class TestParserFactory:

    def test_creates_pdf_parser(self):
        parser = ParserFactory.create("resume.pdf")
        assert isinstance(parser, PDFParser)

    def test_creates_word_parser(self):
        parser = ParserFactory.create("resume.docx")
        assert isinstance(parser, WordParser)

    def test_case_insensitive_extension(self):
        parser = ParserFactory.create("RESUME.PDF")
        assert isinstance(parser, PDFParser)

    def test_raises_on_unsupported_format(self):
        with pytest.raises(UnsupportedFormatError, match="No parser registered"):
            ParserFactory.create("resume.txt")

    def test_raises_on_empty_path(self):
        with pytest.raises(UnsupportedFormatError):
            ParserFactory.create("")

    def test_raises_on_unknown_extension(self):
        with pytest.raises(UnsupportedFormatError):
            ParserFactory.create("resume.odt")
