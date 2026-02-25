import pdfplumber
from src.resume_parser.parsers.base import FileParser
from src.resume_parser.core.exceptions import ParseError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)


class PDFParser(FileParser):
    """
    Parses PDF resumes using pdfplumber.

    Handles:
        - Multi-page PDFs
        - Pages with no extractable text (warns and skips)
        - Corrupted/unreadable PDF files
    """

    SUPPORTED_EXTENSIONS = [".pdf"]

    def parse(self, file_path: str) -> str:
        """
        Extract text from all pages of a PDF.

        Args:
            file_path: Path to the .pdf file.

        Returns:
            Combined text from all pages.

        Raises:
            FileValidationError: If the file is invalid.
            ParseError: If pdfplumber fails to open or read the file.
        """
        self._validate_file(file_path)
        logger.info("Parsing PDF: %s", file_path)

        try:
            with pdfplumber.open(file_path) as pdf:
                if not pdf.pages:
                    logger.warning("PDF has no pages: %s", file_path)
                    return ""

                page_texts = []
                for i, page in enumerate(pdf.pages):
                    try:
                        text = page.extract_text()
                        if text and text.strip():
                            page_texts.append(text.strip())
                            logger.debug("Page %d: extracted %d chars", i + 1, len(text))
                        else:
                            logger.warning("Page %d: no text extracted", i + 1)
                    except Exception as page_err:
                        logger.warning("Page %d failed: %s", i + 1, page_err)
                        continue

                full_text = "\n\n".join(page_texts)
                logger.info(
                    "PDF parsed: %d pages, %d chars total",
                    len(pdf.pages),
                    len(full_text),
                )
                return full_text

        except Exception as e:
            logger.error("PDFParser failed on '%s': %s", file_path, e)
            raise ParseError(f"Failed to parse PDF '{file_path}': {e}") from e
