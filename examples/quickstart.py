import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.resume_parser.framework.builder import FrameworkBuilder


def example_1_word_resume():
    """Example 1: Parse Word resume."""
    print("\n--- Example 1: Word Resume (Praveen_ML_Engineer.docx) ---")

    framework = FrameworkBuilder.for_word()

    result = framework.parse_resume(
        "tests/fixtures/sample_resumes/Praveen_ML_Engineer.docx"
    )
    print(json.dumps(result.to_json(), indent=2))


def example_2_pdf_resume():
    """Example 2: Parse PDF resume."""
    print("\n--- Example 2: PDF Resume (Praveen_ML_Engineer.pdf) ---")

    framework = FrameworkBuilder.for_pdf()

    result = framework.parse_resume(
        "tests/fixtures/sample_resumes/Praveen_ML_Engineer.pdf"
    )
    print(json.dumps(result.to_json(), indent=2))


if __name__ == "__main__":
    example_1_word_resume()
    example_2_pdf_resume()