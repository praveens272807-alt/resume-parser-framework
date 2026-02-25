import re
from typing import List
from src.resume_parser.extractors.base import FieldExtractor
from src.resume_parser.core.logging_config import get_logger

logger = get_logger(__name__)

# Curated production skill set - expanded to match ML/AI/Cloud resumes
SKILLS_DB: set = {
    # Languages
    "python", "java", "javascript", "typescript", "scala", "r", "sql", "spark",
    # ML / AI
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "keras", "huggingface",
    "llm", "gpt", "bert", "transformers", "xgboost", "yolo",
    "random forest", "svm", "knn", "lstm", "cnn", "rnn",
    "generative ai", "vertex ai", "openai", "mlflow",
    # Data
    "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
    "pyspark", "kafka", "spark streaming",
    # Databases
    "postgresql", "mysql", "mongodb", "snowflake", "redshift",
    "dynamodb", "hbase", "cassandra",
    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "jenkins", "github actions", "ci/cd", "airflow", "databricks",
    "aws lambda", "aws ec2", "aws s3", "aws emr", "aws glue",
    "aws sagemaker", "aws eks",
    # Web
    "flask", "django", "fastapi", "rest", "graphql", "spring boot",
    # Monitoring / Tools
    "grafana", "kibana", "splunk", "tableau", "git", "jira",
    "mlops", "agile",
}


class KeywordSkillsExtractor(FieldExtractor):
    """
    Extracts skills by matching against a curated keyword database.

    Strategy:
        1. Normalize text to lowercase.
        2. Split into word tokens (strip punctuation from each token).
        3. Check every unigram and every consecutive bigram against SKILLS_DB.
        4. Deduplicate and sort results for consistency.

    Design Note:
        Split-based tokenization is used instead of a greedy regex to avoid
        inadvertently merging adjacent skill names (e.g. "python docker")
        into a single token that matches neither individually.
    """

    def extract(self, text: str) -> List[str]:
        """
        Extract skills via keyword matching.

        Args:
            text: Full resume text.

        Returns:
            Sorted deduplicated list of matched skill strings.
        """
        if not text or not isinstance(text, str):
            logger.debug("KeywordSkillsExtractor: empty or invalid input")
            return []

        # Normalize to lowercase and split into tokens
        normalized = text.lower()
        # Split on whitespace/punctuation but keep alphanumeric + .+-#/
        raw_tokens = re.split(r"[\s,;:()\[\]{}<>\"']+", normalized)
        # Strip any remaining leading/trailing punctuation from each token
        tokens = [t.strip(".,!?-_") for t in raw_tokens if t.strip(".,!?-_")]

        found: set = set()

        # Check unigrams
        for token in tokens:
            if token in SKILLS_DB:
                found.add(token)

        # Check bigrams (two consecutive tokens)
        for i in range(len(tokens) - 1):
            bigram = tokens[i] + " " + tokens[i + 1]
            if bigram in SKILLS_DB:
                found.add(bigram)

        result = sorted(found)
        logger.info("KeywordSkills extracted %d skills: %s", len(result), result)
        return result