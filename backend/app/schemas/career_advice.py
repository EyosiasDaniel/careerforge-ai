from pydantic import BaseModel, ConfigDict


class CareerAdvice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str
    strengths: list[str]
    priority_improvements: list[str]
    project_recommendations: list[str]
    next_steps: list[str]
    cautions: list[str]
