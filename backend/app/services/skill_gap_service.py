"""Compare recognized skill mentions in resumes and job descriptions."""
from app.services.skill_extractor import extract_skills


def analyze_skill_gap(resume_text: str, job_description: str) -> dict:
    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Text must not be empty")

    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_description))
    matching_skills = resume_skills & job_skills
    missing_skills = job_skills - resume_skills
    additional_skills = resume_skills - job_skills

    coverage = (
        len(matching_skills) / len(job_skills) * 100
        if job_skills else None
    )

    return {
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(job_skills),
        "matching_skills": sorted(matching_skills),
        "missing_skills": sorted(missing_skills),
        "additional_skills": sorted(additional_skills),
        "skill_coverage": round(coverage, 2) if coverage is not None else None,
        "total_job_skills": len(job_skills),
        "total_matching_skills": len(matching_skills),
    }
