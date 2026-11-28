"""Dictionary-based technical skill recognition."""
import re
from app.utils.text_cleaner import preprocess_text

SKILLS = {
    "Python": ("python",), "Java": ("java",), "JavaScript": ("javascript", "js"),
    "TypeScript": ("typescript",), "C++": ("c++",), "C#": ("c#",),
    "SQL": ("sql",), "MySQL": ("mysql",), "PostgreSQL": ("postgresql", "postgres"),
    "FastAPI": ("fastapi",), "Spring Boot": ("spring boot",),
    "Git": ("git",), "GitHub": ("github",), "Docker": ("docker",),
    "Kubernetes": ("kubernetes",), "Linux": ("linux",),
    "AWS": ("aws", "amazon web services"), "Azure": ("azure",),
    "Machine Learning": ("machine learning",), "Deep Learning": ("deep learning",),
    "NLP": ("nlp", "natural language processing"), "PyTorch": ("pytorch",),
    "TensorFlow": ("tensorflow",), "scikit-learn": ("scikit-learn", "sklearn"),
    "Pandas": ("pandas",), "NumPy": ("numpy",), "React": ("react", "react.js"),
    "HTML": ("html",), "CSS": ("css",), "LLM": ("llm", "llms", "large language models"),
    "RAG": ("rag", "retrieval augmented generation", "retrieval-augmented generation"),
}


def extract_skills(text: str) -> list[str]:
    text = preprocess_text(text).casefold()
    return sorted(
        name for name, aliases in SKILLS.items()
        if any(re.search(r"(?<![\w+#])" + re.escape(alias) + r"(?![\w+#])", text)
               for alias in aliases)
    )
