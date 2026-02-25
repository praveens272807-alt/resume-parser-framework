from typing import Dict
from src.resume_parser.extractors.base import FieldExtractor
from src.resume_parser.core.datamodels import ResumeData
from src.resume_parser.core.exceptions import ExtractionError
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)

# Required extractor keys
REQUIRED_FIELDS = {"name", "email", "skills"}


class ResumeExtractor:
    """
    Orchestrates extraction of all resume fields.

    Accepts a dict mapping field names to FieldExtractor instances,
    runs each extractor on the parsed text, and returns a ResumeData object.

    Example:
        >>> extractor = ResumeExtractor({
        ...     "name": RegexNameExtractor(),
        ...     "email": RegexEmailExtractor(),
        ...     "skills": LLMSkillsExtractor(),
        ... })
        >>> data = extractor.extract("Jane Doe\\njane@gmail.com\\nPython")
    """

    def __init__(self, extractors: Dict[str, FieldExtractor]) -> None:
        """
        Initialize with a dict of field extractors.

        Args:
            extractors: Maps field name -> FieldExtractor instance.

        Raises:
            ValueError: If required fields are missing from extractors dict.
        """
        missing = REQUIRED_FIELDS - extractors.keys()
        if missing:
            raise ValueError(f"Missing extractors for fields: {missing}")

        self._extractors = extractors
        logger.info(
            "ResumeExtractor initialized with extractors: %s",
            list(extractors.keys()),
        )

    def extract(self, text: str) -> ResumeData:
        """
        Run all field extractors and return a ResumeData instance.

        Args:
            text: Full resume text from a FileParser.

        Returns:
            ResumeData with extracted name, email, skills.

        Raises:
            ExtractionError: If text is invalid or extraction fails.
        """
        if not text or not isinstance(text, str) or not text.strip():
            logger.error("ResumeExtractor.extract() called with empty text")
            raise ExtractionError("Cannot extract from empty or invalid text.")

        logger.info("Starting field extraction on %d chars", len(text))

        try:
            name: str = self._extractors["name"].extract(text) or ""
            email: str = self._extractors["email"].extract(text) or ""
            skills: list = self._extractors["skills"].extract(text) or []

            logger.info(
                "Extraction complete: name='%s', email='%s', skills=%d",
                name, email, len(skills),
            )

            return ResumeData(name=name, email=email, skills=skills)

        except ExtractionError:
            raise
        except Exception as e:
            logger.error("Unexpected extraction error: %s", e)
            raise ExtractionError(f"Extraction failed: {e}") from e
