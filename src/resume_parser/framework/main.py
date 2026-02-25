import os
from src.resume_parser.parsers.base import FileParser
from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor
from src.resume_parser.core.datamodels import ResumeData
from src.resume_parser.core.exceptions import ResumeParserError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)


class ResumeParserFramework:
    """
    Main framework class combining a FileParser and ResumeExtractor.

    Provides a single method: parse_resume(file_path) -> ResumeData.

    Example:
        >>> framework = ResumeParserFramework(PDFParser(), extractor)
        >>> data = framework.parse_resume("resume.pdf")
        >>> print(data.to_json())
    """

    def __init__(self, parser: FileParser, extractor: ResumeExtractor) -> None:
        """
        Initialize the framework.

        Args:
            parser:    A concrete FileParser instance.
            extractor: A configured ResumeExtractor instance.
        """
        if not isinstance(parser, FileParser):
            raise TypeError(f"parser must be a FileParser, got {type(parser)}")
        if not isinstance(extractor, ResumeExtractor):
            raise TypeError(f"extractor must be a ResumeExtractor, got {type(extractor)}")

        self._parser = parser
        self._extractor = extractor
        logger.info(
            "ResumeParserFramework ready: parser=%s",
            type(parser).__name__,
        )

    def parse_resume(self, file_path: str) -> ResumeData:
        """
        Parse a resume file and return structured data.

        Args:
            file_path: Path to .pdf or .docx file.

        Returns:
            ResumeData with name, email, skills.

        Raises:
            ResumeParserError: For any parsing or extraction failure.
            FileNotFoundError: If file does not exist.
            ValueError: If file_path is empty.
        """
        if not file_path:
            raise ValueError("file_path cannot be empty.")
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Resume file not found: {file_path}")

        logger.info("parse_resume() called: %s", file_path)

        try:
            text = self._parser.parse(file_path)

            if not text.strip():
                logger.warning("No text extracted from: %s", file_path)
                return ResumeData(name="", email="", skills=[])

            result = self._extractor.extract(text)
            logger.info("parse_resume() success: %s", result.to_json())
            return result

        except ResumeParserError:
            raise
        except Exception as e:
            logger.error("parse_resume() unexpected error: %s", e)
            raise ResumeParserError(f"Unexpected error parsing '{file_path}': {e}") from e
