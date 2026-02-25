import pytest
from src.resume_parser.extractors.name.regex_name import RegexNameExtractor
from src.resume_parser.extractors.email.regex_email import RegexEmailExtractor
from src.resume_parser.extractors.skills.keyword_skills import KeywordSkillsExtractor
from src.resume_parser.extractors.skills.llm_skills import LLMSkillsExtractor
from src.resume_parser.coordinator.resume_coordinator import ResumeExtractor
from src.resume_parser.core.datamodels import ResumeData
from src.resume_parser.core.exceptions import ExtractionError
from tests.fixtures.mock_data import (
    SIMPLE_RESUME, FULL_RESUME, RESUME_NO_EMAIL,
    RESUME_NO_NAME, RESUME_NO_SKILLS, RESUME_EMPTY,
    RESUME_WHITESPACE_ONLY, EXPECTED_FULL_NAME, EXPECTED_FULL_EMAIL,
)



class TestRegexNameExtractor:

    def setup_method(self):
        self.ext = RegexNameExtractor()

    def test_extracts_two_word_name(self):
        assert self.ext.extract("Jane Doe\njane@gmail.com") == "Jane Doe"

    def test_extracts_three_word_name(self):
        assert self.ext.extract("John Michael Smith\njohn@test.com") == "John Michael Smith"

    def test_extracts_single_letter_surname(self):
        """Praveen S style - single letter surname must be supported."""
        assert self.ext.extract("Praveen S\npraveens272807@gmail.com") == "Praveen S"

    def test_skips_email_line(self):
        result = self.ext.extract("jane@gmail.com\nJane Doe\nPython")
        assert result == "Jane Doe"

    def test_skips_url_line(self):
        result = self.ext.extract("http://linkedin.com\nAlice Brown\nDocker")
        assert result == "Alice Brown"

    def test_returns_empty_when_no_name(self):
        assert self.ext.extract(RESUME_NO_NAME) == ""

    def test_returns_empty_on_empty_string(self):
        assert self.ext.extract("") == ""

    def test_returns_empty_on_none(self):
        assert self.ext.extract(None) == ""

    def test_returns_empty_on_non_string(self):
        assert self.ext.extract(12345) == ""

    def test_name_with_hyphen(self):
        result = self.ext.extract("Mary-Jane Watson\ncontact@email.com")
        assert "Mary" in result

    def test_lowercase_only_not_matched(self):
        result = self.ext.extract("not a name\nno capitalization\nno match")
        assert result == ""

    def test_name_not_beyond_first_5_lines(self):
        text = "\n".join([
            "line one", "line two", "line three",
            "line four", "line five", "Jane Doe",
        ])
        assert self.ext.extract(text) == ""

    def test_extracts_from_simple_resume(self):
        """Praveen S from SIMPLE_RESUME mock data."""
        result = self.ext.extract(SIMPLE_RESUME)
        assert result == "Praveen S"

    def test_extracts_from_full_resume(self):
        """Praveen S from FULL_RESUME mock data."""
        result = self.ext.extract(FULL_RESUME)
        assert result == EXPECTED_FULL_NAME



class TestRegexEmailExtractor:

    def setup_method(self):
        self.ext = RegexEmailExtractor()

    def test_extracts_standard_email(self):
        """Extract Praveen email from SIMPLE_RESUME."""
        assert self.ext.extract(SIMPLE_RESUME) == "praveens272807@gmail.com"

    def test_extracts_literal_email(self):
        """Direct email extraction works for any email."""
        assert self.ext.extract("jane.doe@gmail.com") == "jane.doe@gmail.com"

    def test_extracts_subdomain_email(self):
        result = self.ext.extract("user@mail.company.co.uk")
        assert result == "user@mail.company.co.uk"

    def test_extracts_plus_address(self):
        result = self.ext.extract("user+tag@example.com")
        assert result == "user+tag@example.com"

    def test_returns_empty_when_no_email(self):
        assert self.ext.extract(RESUME_NO_EMAIL) == ""

    def test_returns_empty_on_empty_input(self):
        assert self.ext.extract("") == ""

    def test_returns_empty_on_none(self):
        assert self.ext.extract(None) == ""

    def test_case_insensitive(self):
        result = self.ext.extract("Contact: USER@GMAIL.COM")
        assert result == "user@gmail.com"

    def test_extracts_first_email_when_multiple(self):
        text = "primary@test.com and secondary@other.com"
        assert self.ext.extract(text) == "primary@test.com"

    def test_extracts_from_full_resume(self):
        assert self.ext.extract(FULL_RESUME) == EXPECTED_FULL_EMAIL

    def test_no_false_positive_on_partial(self):
        result = self.ext.extract("contact @gmail .com badly formatted")
        assert result == ""



class TestKeywordSkillsExtractor:

    def setup_method(self):
        self.ext = KeywordSkillsExtractor()

    def test_extracts_basic_skills(self):
        skills = self.ext.extract(SIMPLE_RESUME)
        assert "python" in skills
        assert "docker" in skills

    def test_extracts_bigram_skills(self):
        skills = self.ext.extract("Experience with machine learning and deep learning")
        assert "machine learning" in skills or "deep learning" in skills

    def test_returns_sorted_list(self):
        skills = self.ext.extract("Docker Python AWS")
        assert skills == sorted(skills)

    def test_deduplicates_skills(self):
        skills = self.ext.extract("Python python PYTHON")
        assert skills.count("python") == 1

    def test_returns_empty_for_no_skills(self):
        assert self.ext.extract(RESUME_NO_SKILLS) == []

    def test_returns_empty_on_empty_string(self):
        assert self.ext.extract("") == []

    def test_returns_empty_on_none(self):
        assert self.ext.extract(None) == []

    def test_case_insensitive_matching(self):
        """Lowercase normalization must work before matching."""
        skills = self.ext.extract("python docker aws")
        assert "python" in skills
        assert "docker" in skills
        assert "aws" in skills

    def test_extracts_from_full_resume(self):
        skills = self.ext.extract(FULL_RESUME)
        assert "python" in skills
        assert "docker" in skills
        assert "aws" in skills
        assert "machine learning" in skills



class TestLLMSkillsExtractor:

    def setup_method(self):
        self.ext = LLMSkillsExtractor()

    def test_extracts_skills_from_full_resume(self):
        skills = self.ext.extract(FULL_RESUME)
        assert isinstance(skills, list)
        assert len(skills) > 0

    def test_returns_empty_on_empty_input(self):
        assert self.ext.extract("") == []

    def test_returns_empty_on_none(self):
        assert self.ext.extract(None) == []

    def test_result_is_sorted_list(self):
        skills = self.ext.extract(SIMPLE_RESUME)
        assert skills == sorted(skills)

    def test_contains_known_skills(self):
        skills = self.ext.extract("Python developer using Docker and AWS")
        for skill in skills:
            assert isinstance(skill, str)



class TestResumeExtractor:

    def setup_method(self):
        self.extractors = {
            "name": RegexNameExtractor(),
            "email": RegexEmailExtractor(),
            "skills": KeywordSkillsExtractor(),
        }

    def test_happy_path_full_resume(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(FULL_RESUME)
        assert isinstance(data, ResumeData)
        assert data.name == EXPECTED_FULL_NAME         
        assert data.email == EXPECTED_FULL_EMAIL       
        assert "python" in data.skills

    def test_happy_path_simple_resume(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(SIMPLE_RESUME)
        assert data.name == "Praveen S"
        assert data.email == "praveens272807@gmail.com"
        assert "python" in data.skills

    def test_graceful_on_missing_name(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(RESUME_NO_NAME)
        assert data.name == ""
        assert isinstance(data.skills, list)

    def test_graceful_on_missing_email(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(RESUME_NO_EMAIL)
        assert data.email == ""

    def test_graceful_on_no_skills(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(RESUME_NO_SKILLS)
        assert data.skills == []

    def test_raises_on_empty_text(self):
        ext = ResumeExtractor(self.extractors)
        with pytest.raises(ExtractionError, match="empty"):
            ext.extract(RESUME_EMPTY)

    def test_raises_on_whitespace_only_text(self):
        ext = ResumeExtractor(self.extractors)
        with pytest.raises(ExtractionError):
            ext.extract(RESUME_WHITESPACE_ONLY)

    def test_raises_on_missing_extractor_key(self):
        with pytest.raises(ValueError, match="Missing extractors"):
            ResumeExtractor({"name": RegexNameExtractor()})

    def test_raises_on_empty_extractors_dict(self):
        with pytest.raises(ValueError, match="Missing extractors"):
            ResumeExtractor({})

    def test_to_json_output_shape(self):
        ext = ResumeExtractor(self.extractors)
        data = ext.extract(SIMPLE_RESUME)
        json_out = data.to_json()
        assert set(json_out.keys()) == {"name", "email", "skills"}
        assert isinstance(json_out["skills"], list)