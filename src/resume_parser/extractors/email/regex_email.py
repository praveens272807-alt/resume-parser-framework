import re
from src.resume_parser.extractors.base import FieldExtractor
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)

# RFC-5322 simplified - covers 99.9% of real-world email addresses
_EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)


class RegexEmailExtractor(FieldExtractor):
    """
    Extracts email address from resume text using regex.

    Strategy:
        Scans the entire text for the first valid email match.
        Returns empty string if none found (graceful degradation).
    """

    def extract(self, text: str) -> str:
        """
        Extract email address.

        Args:
            text: Full resume text.

        Returns:
            Extracted email string, or empty string if not found.
        """
        if not text or not isinstance(text, str):
            logger.debug("RegexEmailExtractor: empty or invalid input")
            return ""

        match = _EMAIL_PATTERN.search(text)
        if match:
            email = match.group().lower().strip()
            logger.info("Email extracted: '%s'", email)
            return email

        logger.warning("Email not found in resume text")
        return ""
