"""Skills extraction strategies - keyword and ML/NER based."""

from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
from src.resume_parser.extractors.skills.llm_skills import LLMSkillsExtractor

__all__ = ["KeywordSkillsExtractor", "LLMSkillsExtractor"]
