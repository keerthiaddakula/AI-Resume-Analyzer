from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routes.resume import router as resume_router
from backend.app.routes.job import router as job_router


app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(resume_router, prefix="/resume")
app.include_router(job_router, prefix="/job")


@app.get("/")
def home():
    return {
        "message": "AI Resume Analyzer API is running"
    }