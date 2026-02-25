import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.resume_parser.framework.builder import FrameworkBuilder
from src.resume_parser.parsers.pdf import PDFParser
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
from src.resume_parser.extractors.skills.llm_skills import LLMSkillsExtractor


def example_custom_extractors():
    print("\n--- Advanced: Custom Extractors ---")
    custom_framework = FrameworkBuilder.custom(
        parser=PDFParser(),
        extractors={
            "name": RegexNameExtractor(),
            "email": RegexEmailExtractor(),
            "skills": KeywordSkillsExtractor(),
        },
    )
    print("Custom framework with KeywordSkillsExtractor ready.")

    auto_framework = FrameworkBuilder.from_file_path("resume.pdf")
    print("Auto-detected PDF framework ready.")


def example_ml_extractor():
    print("\n--- Advanced: ML NER Skills Extractor ---")
    ml_framework = FrameworkBuilder.for_pdf(
        extractors={
            "name": RegexNameExtractor(),
            "email": RegexEmailExtractor(),
            "skills": LLMSkillsExtractor(),
        }
    )
    print("ML framework (spaCy NER + keyword fallback) ready.")


if __name__ == "__main__":
    example_custom_extractors()
    example_ml_extractor()