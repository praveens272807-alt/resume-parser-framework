from typing import Dict, Optional
from src.resume_parser.parsers.base import FileParser
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.parsers.word import WordParser
from src.resume_parser.parsers.factory import ParserFactory
from src.resume_parser.extractors.base import FieldExtractor
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
from src.resume_parser.extractors.skills.llm_skills import LLMSkillsExtractor
from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor
from src.resume_parser.framework.main import ResumeParserFramework
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)


def _default_extractors() -> Dict[str, FieldExtractor]:
    """
    Return the default production extractor configuration.

    - name:   Regex-based (fast, no dependency)
    - email:  Regex-based (RFC-5322 compliant)
    - skills: ML/NER-based via spaCy (satisfies ML requirement)
    """
    return {
        "name": RegexNameExtractor(),
        "email": RegexEmailExtractor(),
        "skills": LLMSkillsExtractor(),  # ML component
    }


class FrameworkBuilder:
    """
    Builds fully configured ResumeParserFramework instances.

    Named constructors:
        - FrameworkBuilder.for_pdf()        -> PDF framework
        - FrameworkBuilder.for_word()       -> Word framework
        - FrameworkBuilder.from_file_path() -> Auto-detect by extension
        - FrameworkBuilder.custom()         -> Fully custom wiring

    Example:
        >>> framework = FrameworkBuilder.for_pdf()
        >>> data = framework.parse_resume("resume.pdf")
    """

    @staticmethod
    def for_pdf(
        extractors: Optional[Dict[str, FieldExtractor]] = None,
    ) -> ResumeParserFramework:
        """
        Build a framework configured for PDF files.

        Args:
            extractors: Optional custom extractors. Defaults to production config.

        Returns:
            ResumeParserFramework with PDFParser.
        """
        logger.info("FrameworkBuilder: building PDF framework")
        return ResumeParserFramework(
            parser=PDFParser(),
            extractor=ResumeExtractor(extractors or _default_extractors()),
        )

    @staticmethod
    def for_word(
        extractors: Optional[Dict[str, FieldExtractor]] = None,
    ) -> ResumeParserFramework:
        """
        Build a framework configured for Word (.docx) files.

        Args:
            extractors: Optional custom extractors. Defaults to production config.

        Returns:
            ResumeParserFramework with WordParser.
        """
        logger.info("FrameworkBuilder: building Word framework")
        return ResumeParserFramework(
            parser=WordParser(),
            extractor=ResumeExtractor(extractors or _default_extractors()),
        )

    @staticmethod
    def from_file_path(
        file_path: str,
        extractors: Optional[Dict[str, FieldExtractor]] = None,
    ) -> ResumeParserFramework:
        """
        Auto-detect parser from file extension and build framework.

        Args:
            file_path:  Path to the resume file (.pdf or .docx).
            extractors: Optional custom extractors.

        Returns:
            ResumeParserFramework with auto-detected parser.

        Raises:
            UnsupportedFormatError: If extension is not supported.
        """
        logger.info("FrameworkBuilder: auto-detecting parser for '%s'", file_path)
        parser = ParserFactory.create(file_path)
        return ResumeParserFramework(
            parser=parser,
            extractor=ResumeExtractor(extractors or _default_extractors()),
        )

    @staticmethod
    def custom(
        parser: FileParser,
        extractors: Dict[str, FieldExtractor],
    ) -> ResumeParserFramework:
        """
        Build a fully custom framework with explicit parser and extractors.

        Args:
            parser:     Any concrete FileParser instance.
            extractors: Dict mapping field name -> FieldExtractor instance.

        Returns:
            ResumeParserFramework with the given configuration.
        """
        logger.info(
            "FrameworkBuilder: custom build with parser=%s, extractors=%s",
            type(parser).__name__,
            list(extractors.keys()),
        )
        return ResumeParserFramework(
            parser=parser,
            extractor=ResumeExtractor(extractors),
        )
