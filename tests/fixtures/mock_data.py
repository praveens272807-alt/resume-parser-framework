SIMPLE_RESUME = (
    "Praveen S\n"
    "praveens272807@gmail.com\n"
    "Skills: Python, Machine Learning, Docker, AWS, SQL"
)

FULL_RESUME = (
    "Praveen S\n"
    "praveens272807@gmail.com\n"
    "+1(647) 367-4959\n\n"
    "PROFESSIONAL SUMMARY\n"
    "Around 4 years of experience in AI, MLOps, Python, and AWS Cloud solutions.\n\n"
    "TECHNICAL SKILLS\n"
    "Python, TensorFlow, PyTorch, scikit-learn, Keras, XGBoost, NLP, LLM, GPT, BERT\n"
    "Docker, Kubernetes, AWS, GCP, Azure, Spark, Kafka, Databricks, MLflow\n"
    "PostgreSQL, MongoDB, Snowflake, Redshift, MySQL\n"
    "Flask, Django, FastAPI, REST, GraphQL\n"
    "Grafana, Kibana, Tableau, Jenkins, Git, JIRA\n\n"
    "EXPERIENCE\n"
    "Machine Learning Engineer | Data 360 | Dec 2024 - Present\n"
    "- Built LLM modules using Hugging Face transformers and OpenAI GPT-4\n"
    "- Deployed models on AWS EC2, EKS, S3 using Docker and Kubernetes\n"
    "- Built machine learning pipelines with PyTorch and scikit-learn\n\n"
    "EDUCATION\n"
    "P.G in Information Technology | Conestoga College\n"
    "B.Tech Computer Science | SRM University"
)

RESUME_NO_EMAIL = (
    "Praveen S\n"
    "AI Machine Learning Engineer\n"
    "Python Docker AWS Kubernetes Machine Learning"
)

RESUME_NO_NAME = (
    "praveens272807@gmail.com\n"
    "https://github.com/praveen\n"
    "Python, Machine Learning, Docker, AWS"
)

RESUME_NO_SKILLS = (
    "Praveen S\n"
    "praveens272807@gmail.com\n"
    "General professional with diverse experience."
)

RESUME_EMPTY = ""

RESUME_WHITESPACE_ONLY = "   \n\n\t  "



EXPECTED_SIMPLE = {
    "name": "Praveen S",
    "email": "praveens272807@gmail.com",
    "skills": ["aws", "docker", "machine learning", "python", "sql"],
}

EXPECTED_FULL_NAME = "Praveen S"
EXPECTED_FULL_EMAIL = "praveens272807@gmail.com"

EXPECTED_FULL_SKILLS_SUBSET = {
    "python", "pytorch", "docker", "aws",
    "flask", "kubernetes", "machine learning", "keras",
}