from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )


def generate_embeddings(texts: list[str]) -> np.ndarray:
    if not texts or any(not text.strip() for text in texts):
        raise ValueError("Text must not be empty")

    model = get_model()

    return model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )
