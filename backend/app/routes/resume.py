from fastapi import APIRouter, UploadFile, File
from pathlib import Path

from backend.app.services.pdf_reader import extract_text_from_pdf
from backend.app.services.text_cleaner import clean_text
from backend.app.services.resume_parser import parse_resume

router = APIRouter()

latest_resume = {}

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    resume_text = extract_text_from_pdf(file_path)
    cleaned_text = clean_text(resume_text)

    resume_data = parse_resume(cleaned_text)

    latest_resume.clear()
    latest_resume.update(resume_data)

    return {
        "filename": file.filename,
        "message": "Resume uploaded and analyzed successfully",
        "resume": resume_data
    }