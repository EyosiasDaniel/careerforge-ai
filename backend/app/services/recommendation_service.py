"""Deterministic knowledge-based learning recommendations."""
from math import ceil, isfinite

from app.core.skill_knowledge_base import SKILL_KNOWLEDGE_BASE
from app.services.skill_gap_service import analyze_skill_gap

DIFFICULTY = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}


def generate_roadmap(resume_text: str, job_description: str,
                     hours_per_day: float = 4, days_per_week: int = 5) -> dict:
    if not isfinite(hours_per_day) or not 1 <= hours_per_day <= 8:
        raise ValueError("Study hours must be between 1 and 8")
    if not isinstance(days_per_week, int) or not 1 <= days_per_week <= 7:
        raise ValueError("Study days must be between 1 and 7")

    gap = analyze_skill_gap(resume_text, job_description)
    known = set(gap["resume_skills"])
    missing = set(gap["missing_skills"])
    kb = SKILL_KNOWLEDGE_BASE
    planned = set()
    unsupported = set()
    visiting = set()

    def collect(skill):
        if skill in known or skill in planned:
            return
        if skill in visiting:
            raise ValueError("Cyclic learning prerequisites")
        if skill not in kb:
            unsupported.add(skill)
            return
        visiting.add(skill)
        for prerequisite in kb[skill]["prerequisites"]:
            collect(prerequisite)
        visiting.remove(skill)
        planned.add(skill)

    for skill in sorted(missing):
        collect(skill)

    def priority(skill):
        entry = kb[skill]
        unlocks = sum(skill in kb[other]["prerequisites"] for other in planned)
        return 5 * entry["importance"] + 2 * unlocks - DIFFICULTY[entry["difficulty"]]

    remaining = planned.copy()
    completed = known.copy()
    steps = []
    while remaining:
        ready = [s for s in remaining if set(kb[s]["prerequisites"]) <= completed]
        if not ready:
            raise ValueError("Unresolvable learning prerequisites")
        skill = min(ready, key=lambda s: (-priority(s), s))
        entry = kb[skill]
        steps.append({"order": len(steps) + 1, "skill": skill,
                      "reason": "job_skill" if skill in missing else "prerequisite",
                      "priority_score": priority(skill), **entry})
        completed.add(skill)
        remaining.remove(skill)

    total = sum(step["estimated_hours"] for step in steps)
    return {
        "skill_coverage": gap["skill_coverage"],
        "missing_skills": sorted(missing),
        "unsupported_skills": sorted(unsupported),
        "steps": steps,
        "total_estimated_hours": total,
        "estimated_study_days": ceil(total / hours_per_day),
        "estimated_weeks": round(total / (hours_per_day * days_per_week), 2),
        "hours_per_day": hours_per_day,
        "days_per_week": days_per_week,
        "status": ("no_job_skills_detected" if not gap["job_skills"] else
                   "partial" if unsupported else
                   "no_gaps_detected" if not missing else "ready"),
    }
