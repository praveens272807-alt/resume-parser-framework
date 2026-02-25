class ResumeParserError(Exception):
    """Base exception for all Resume Parser errors."""


class FileValidationError(ResumeParserError):
    """Raised when file path validation fails (missing, wrong type, empty)."""


class ParseError(ResumeParserError):
    """Raised when text extraction from a file fails."""


class ExtractionError(ResumeParserError):
    """Raised when field extraction from text fails."""


class UnsupportedFormatError(ResumeParserError):
    """Raised when no parser exists for the given file format."""
