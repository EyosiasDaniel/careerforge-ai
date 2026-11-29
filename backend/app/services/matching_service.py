from sklearn.metrics.pairwise import cosine_similarity

from app.services.embedding_service import generate_embeddings


def calculate_match(
    resume_text: str,
    job_description: str
) -> dict:

    embeddings = generate_embeddings([
        resume_text,
        job_description
    ])

    similarity = float(
        cosine_similarity(
            embeddings[0:1],
            embeddings[1:2]
        )[0][0]
    )

    match_score = max(0.0, min(1.0, similarity)) * 100

    return {
        "cosine_similarity": round(similarity, 4),
        "match_score": round(match_score, 2)
    }
