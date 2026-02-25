from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from src.resume_parser.parsers.base import FileParser
from src.resume_parser.core.exceptions import ParseError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)


class WordParser(FileParser):
    """
    Parses Word (.docx) resumes using python-docx.

    Handles:
        - Paragraphs and inline runs
        - Tables (skills grids, column layouts)
        - Corrupted/invalid .docx files
    """

    SUPPORTED_EXTENSIONS = [".docx"]

    def parse(self, file_path: str) -> str:
        """
        Extract text from a .docx file.

        Args:
            file_path: Path to the .docx file.

        Returns:
            Combined text from all paragraphs and table cells.

        Raises:
            FileValidationError: If the file is invalid.
            ParseError: If python-docx cannot read the file.
        """
        self._validate_file(file_path)
        logger.info("Parsing Word doc: %s", file_path)

        try:
            doc = Document(file_path)
            text_parts = []

            # Extract paragraphs
            for para in doc.paragraphs:
                stripped = para.text.strip()
                if stripped:
                    text_parts.append(stripped)

            # Extract table cells (many resumes use tables for layout)
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        stripped = cell.text.strip()
                        if stripped:
                            text_parts.append(stripped)

            full_text = "\n".join(text_parts)
            logger.info(
                "Word doc parsed: %d paragraphs, %d tables, %d chars",
                len(doc.paragraphs),
                len(doc.tables),
                len(full_text),
            )
            return full_text

        except PackageNotFoundError as e:
            logger.error("Invalid .docx file '%s': %s", file_path, e)
            raise ParseError(f"Invalid or corrupted .docx file: {file_path}") from e
        except Exception as e:
            logger.error("WordParser failed on '%s': %s", file_path, e)
            raise ParseError(f"Failed to parse Word file '{file_path}': {e}") from e
