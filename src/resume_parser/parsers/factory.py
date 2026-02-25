import os
from src.resume_parser.parsers.base import FileParser
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.parsers.word import WordParser
from src.resume_parser.core.exceptions import UnsupportedFormatError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)

# Registry maps file extensions to their parser classes.
# Extend here to add new formats (e.g., ".txt": PlainTextParser).
PARSER_REGISTRY: dict[str, type[FileParser]] = {
    ".pdf": PDFParser,
    ".docx": WordParser,
}


class ParserFactory:
    """
    Creates FileParser instances based on file extension.

    Example:
        >>> parser = ParserFactory.create("resume.pdf")
        >>> isinstance(parser, PDFParser)
        True
    """

    @staticmethod
    def create(file_path: str) -> FileParser:
        """
        Instantiate and return the correct parser for the given file.

        Args:
            file_path: Path to the resume file.

        Returns:
            Concrete FileParser instance.

        Raises:
            UnsupportedFormatError: If no parser is registered for the extension.
        """
        if not file_path:
            raise UnsupportedFormatError("File path cannot be empty.")

        _, ext = os.path.splitext(file_path)
        ext_lower = ext.lower()

        if ext_lower not in PARSER_REGISTRY:
            supported = list(PARSER_REGISTRY.keys())
            logger.error("No parser for extension '%s'. Supported: %s", ext_lower, supported)
            raise UnsupportedFormatError(
                f"No parser registered for '{ext_lower}'. Supported formats: {supported}"
            )

        parser_class = PARSER_REGISTRY[ext_lower]
        logger.info("ParserFactory: creating %s for '%s'", parser_class.__name__, file_path)
        return parser_class()
