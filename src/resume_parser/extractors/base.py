from abc import ABC, abstractmethod
from typing import Any


class FieldExtractor(ABC):
    """
    Abstract base class for all field extractors.

    Each subclass implements one extraction strategy for one field.
    The extract() method receives the full resume text and returns
    the extracted value.
    """

    @abstractmethod
    def extract(self, text: str) -> Any:
        """
        Extract a specific field from resume text.

        Args:
            text: Full plain text of the resume.

        Returns:
            Extracted field value (str or List[str] depending on field).

        Raises:
            ExtractionError: If extraction fails unexpectedly.
        """
