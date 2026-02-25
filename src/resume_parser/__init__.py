__version__ = "1.0.0"
__author__ = "Resume Parser Framework"

from src.resume_parser.core.datamodels import ResumeData
from src.resume_parser.framework.main import ResumeParserFramework
from src.resume_parser.framework.builder import FrameworkBuilder

__all__ = [
    "ResumeData",
    "ResumeParserFramework",
    "FrameworkBuilder",
]
