from fastapi import FastAPI
from .resume_routes import router as resume_router
from .matching_routes import router as matching_router
from .recommendation_routes import router as recommendation_router

from .advisor_routes import router as advisor_router

from .interview_routes import router as interview_router

from .history_routes import router as history_router

app = FastAPI(
    title="CareerForge AI",
    description="AI-powered career development platform",
    version="0.1.0"
)

app.include_router(resume_router)
app.include_router(matching_router)
app.include_router(recommendation_router)
app.include_router(advisor_router)
app.include_router(interview_router)
app.include_router(history_router)


@app.get("/")
def root():
    return {
        "application": "CareerForge AI",
        "version": "0.1.0",
        "message": "Welcome to CareerForge AI"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "careerforge-backend"
    }
