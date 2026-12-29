
from fastapi import APIRouter
from pydantic import BaseModel

from backend.app.services.job_matcher import match_resume_with_job
from backend.app.services.recommendation import generate_recommendations
from backend.app.services.ats_checker import calculate_ats_score

from backend.app.routes.resume import latest_resume

router = APIRouter()


class JobRequest(BaseModel):
    job_description: str


@router.post("/match")
def match_job(request: JobRequest):

    if not latest_resume:
        return {"message": "Please upload a resume first"}

    # Job matching
    result = match_resume_with_job(
        latest_resume,
        request.job_description
    )

    # Recommendations
    recommendations = generate_recommendations(result)

    result["recommendations"] = recommendations

    # ATS score calculation
    ats_result = calculate_ats_score(
        latest_resume,
        request.job_description
    )

    result["ats_analysis"] = ats_result

    return result
