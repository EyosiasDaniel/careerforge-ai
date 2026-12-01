"""Compose independent semantic and dictionary-based analysis results."""
from app.services.matching_service import calculate_match
from app.services.skill_gap_service import analyze_skill_gap


def analyze_career_match(resume_text: str, job_description: str) -> dict:
    skill_gap = analyze_skill_gap(resume_text, job_description)
    semantic_match = calculate_match(resume_text, job_description)
    return {"semantic_match": semantic_match, "skill_gap": skill_gap}
