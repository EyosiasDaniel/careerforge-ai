"""Normalize extracted text for downstream NLP."""
import unicodedata


def preprocess_text(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).split())
