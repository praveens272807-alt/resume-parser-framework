import sys
import os
import time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tests.fixtures.mock_data import FULL_RESUME


def benchmark_extraction(runs: int = 500) -> None:
    from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
    from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
    from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
    from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor

    extractor = ResumeExtractor({
        "name": RegexNameExtractor(),
        "email": RegexEmailExtractor(),
        "skills": KeywordSkillsExtractor(),
    })

    start = time.perf_counter()
    for _ in range(runs):
        extractor.extract(FULL_RESUME)
    elapsed = time.perf_counter() - start

    print(f"\n📊 Benchmark Results:")
    print(f"   Runs:    {runs}")
    print(f"   Total:   {elapsed:.4f}s")
    print(f"   Average: {(elapsed / runs) * 1000:.3f}ms per resume")


if __name__ == "__main__":
    benchmark_extraction(runs=500)