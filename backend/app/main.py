from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal, ensure_schema_columns
from app.database.seed_data import seed_database
from app.services.ai_service import ai_service
from app.schemas.schemas import HealthResponse

# Routers
from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from app.routes.skills import router as skills_router
from app.routes.assessments import router as assessments_router
from app.routes.projects import router as projects_router
from app.routes.career import router as career_router
from app.routes.analysis import router as analysis_router
from app.routes.roadmap import router as roadmap_router
from app.routes.interview import router as interview_router
from app.routes.dashboard import router as dashboard_router
from app.routes.resources import router as resources_router
from app.routes.colleges import router as colleges_router
from app.routes.resume import router as resume_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_schema_columns()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="StudentPulse AI — Career Readiness, Peer Skill-Swap, Dynamic Assessments & Resume ATS Platform by Byte Force",
    lifespan=lifespan
)

origins = settings.CORS_ORIGINS
allowed_origins = origins if isinstance(origins, list) and origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(profile_router, prefix=settings.API_V1_STR)
app.include_router(skills_router, prefix=settings.API_V1_STR)
app.include_router(assessments_router, prefix=settings.API_V1_STR)
app.include_router(projects_router, prefix=settings.API_V1_STR)
app.include_router(career_router, prefix=settings.API_V1_STR)
app.include_router(analysis_router, prefix=settings.API_V1_STR)
app.include_router(roadmap_router, prefix=settings.API_V1_STR)
app.include_router(interview_router, prefix=settings.API_V1_STR)
app.include_router(dashboard_router, prefix=settings.API_V1_STR)
app.include_router(resources_router, prefix=settings.API_V1_STR)
app.include_router(colleges_router, prefix=settings.API_V1_STR)
app.include_router(resume_router, prefix=settings.API_V1_STR)

@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    ai_status = (
        f"Gemini API Connected ({ai_service.model})"
        if ai_service.is_available
        else "Rule-based Fallback Active"
    )
    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        database="connected",
        ai_status=ai_status
    )

@app.get("/")
def root():
    return {
        "message": "Welcome to StudentPulse AI API",
        "documentation": "/docs",
        "philosophy": "Evidence -> Insight -> Action",
        "team": "Byte Force"
    }

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
