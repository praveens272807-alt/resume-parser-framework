from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class ResumeData:
    """
    Encapsulates extracted resume fields.

    Attributes:
        name:   Candidate's full name.
        email:  Candidate's email address.
        skills: List of extracted skills.

    Example:
        >>> data = ResumeData(name="Jane Doe", email="jane@gmail.com", skills=["Python"])
        >>> data.to_json()
        {'name': 'Jane Doe', 'email': 'jane@gmail.com', 'skills': ['Python']}
    """

    name: str
    email: str
    skills: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate field types after construction."""
        if not isinstance(self.name, str):
            raise TypeError(f"name must be str, got {type(self.name)}")
        if not isinstance(self.email, str):
            raise TypeError(f"email must be str, got {type(self.email)}")
        if not isinstance(self.skills, list):
            raise TypeError(f"skills must be list, got {type(self.skills)}")

    def to_json(self) -> dict:
        """
        Serialize to the required JSON-compatible dict.

        Returns:
            dict with keys: name, email, skills.
        """
        return {
            "name": self.name,
            "email": self.email,
            "skills": self.skills,
        }
