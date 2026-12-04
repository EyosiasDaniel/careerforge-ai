"""Compose local analysis with minimized external model context."""
from app.services.career_analysis_service import analyze_career_match
from app.services.recommendation_service import generate_roadmap
from app.services.llm_service import generate_advice


def advise_career(resume_text: str, job_description: str,
                  hours_per_day: float = 4, days_per_week: int = 5) -> dict:
    analysis = analyze_career_match(resume_text, job_description)
    roadmap = generate_roadmap(resume_text, job_description, hours_per_day, days_per_week)
    # Only canonical skill labels, curated catalog data and numeric metrics.
    # Never pass original user text, filenames or contact information.
    context = {"analysis": analysis, "roadmap": roadmap}
    advice = generate_advice(context)
    return {**context, "advice": advice}
