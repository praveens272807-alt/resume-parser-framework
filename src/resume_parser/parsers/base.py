import os
from abc import ABC, abstractmethod
from src.resume_parser.core.exceptions import FileValidationError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)


class FileParser(ABC):
    """
    Abstract base class for all file parsers.

    Subclasses must implement:
        - parse(file_path: str) -> str
        - SUPPORTED_EXTENSIONS: list[str]
    """

    SUPPORTED_EXTENSIONS: list[str] = []

    @abstractmethod
    def parse(self, file_path: str) -> str:
        """
        Extract plain text from the given file.

        Args:
            file_path: Absolute or relative path to the file.

        Returns:
            Extracted text as a single string.

        Raises:
            FileValidationError: If path is invalid, empty, or wrong format.
            ParseError: If text extraction fails.
        """

    def _validate_file(self, file_path: str) -> None:
        """
        Validate file existence, type, and extension.

        Args:
            file_path: Path to validate.

        Raises:
            FileValidationError: On any validation failure.
        """
        if not file_path or not isinstance(file_path, str):
            raise FileValidationError("File path must be a non-empty string.")

        abs_path = os.path.abspath(file_path)

        if not os.path.exists(abs_path):
            logger.error("File not found: %s", abs_path)
            raise FileValidationError(f"File not found: {abs_path}")

        if not os.path.isfile(abs_path):
            logger.error("Path is not a file: %s", abs_path)
            raise FileValidationError(f"Not a regular file: {abs_path}")

        if os.path.getsize(abs_path) == 0:
            logger.warning("File is empty: %s", abs_path)
            raise FileValidationError(f"File is empty: {abs_path}")

        _, ext = os.path.splitext(file_path)
        if ext.lower() not in self.SUPPORTED_EXTENSIONS:
            logger.error("Unsupported extension '%s' for %s", ext, type(self).__name__)
            raise FileValidationError(
                f"Unsupported format '{ext}'. Expected: {self.SUPPORTED_EXTENSIONS}"
            )

        logger.debug("File validated: %s (%d bytes)", abs_path, os.path.getsize(abs_path))
