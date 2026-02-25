import re
from src.resume_parser.extractors.base import FieldExtractor
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)

# Matches "Praveen S", "John Smith", "John Michael Smith"
# {0,30} allows single-letter surnames like "Praveen S"
_NAME_PATTERN = re.compile(
    r"^([A-Z][a-zA-Z\'\-]{1,30}(?:\s+[A-Z][a-zA-Z\'\-]{0,30}){1,3})$"
)

# Skip lines that are clearly not names
_SKIP_KEYWORDS = {
    "@", "http", "linkedin", "github", "phone", "tel:", "mobile",
    "email", "address", "summary", "objective", "resume", "cv",
    "+1", "+91",
}


class RegexNameExtractor(FieldExtractor):
    """
    Extracts candidate name from the first few lines using regex.

    Strategy:
        Scan the first 5 non-empty lines. Skip lines containing
        skip-keywords (email, URLs, phone numbers etc.).
        Return the first line that matches a Title Case name pattern.
        Supports single-letter surnames (e.g. "Praveen S").
    """

    def extract(self, text: str) -> str:
        """
        Extract candidate name.

        Args:
            text: Full resume text.

        Returns:
            Extracted name string, or empty string if not found.
        """
        if not text or not isinstance(text, str):
            logger.debug("RegexNameExtractor: empty or invalid input")
            return ""

        non_empty_lines = [
            line.strip() for line in text.splitlines() if line.strip()
        ]

        for line in non_empty_lines[:5]:
            lower_line = line.lower()
            if any(kw in lower_line for kw in _SKIP_KEYWORDS):
                logger.debug("Skipping non-name line: %s", line)
                continue

            match = _NAME_PATTERN.match(line)
            if match:
                name = match.group(1).strip()
                logger.info("Name extracted: '%s'", name)
                return name

        logger.warning("Name not found in first 5 lines")
        return ""