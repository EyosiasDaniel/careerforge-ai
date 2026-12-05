from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from app.matching_routes import MatchRequest

Difficulty = Literal["beginner", "intermediate", "advanced"]
QuestionType = Literal["technical", "behavioral", "mixed"]


class InterviewRequest(MatchRequest):
    difficulty: Difficulty = "intermediate"
    question_type: QuestionType = "mixed"
    count: int = Field(default=3, ge=1, le=5)


class InterviewQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str
    category: Literal["technical", "behavioral"]
    skill: str
    rubric: list[str]


class InterviewQuestions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    questions: list[InterviewQuestion]


class EvaluationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    answer: str = Field(min_length=1, max_length=6000)
    difficulty: Difficulty = "intermediate"
    category: Literal["technical", "behavioral"] = "technical"
    consent_to_external_processing: Literal[True]


class InterviewFeedback(BaseModel):
    model_config = ConfigDict(extra="forbid")
    accuracy: int
    relevance: int
    clarity: int
    completeness: int
    strengths: list[str]
    improvements: list[str]
    sample_answer: str


class EvaluationResponse(BaseModel):
    feedback: InterviewFeedback
    score: float
