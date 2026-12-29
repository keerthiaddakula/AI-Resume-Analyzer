
from pypdf import PdfReader
import re


def clean_extracted_text(text):
    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text)

    cleaned_lines = []

    for line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def score_extracted_text(text):
    """
    Estimate which extraction mode produced more useful resume text.
    """
    if not text:
        return 0

    score = min(len(text), 5000) / 100

    important_terms = [
        "email", "education", "experience", "skills",
        "projects", "certifications", "internship",
        "python", "java", "linkedin", "github"
    ]

    lower_text = text.lower()

    for term in important_terms:
        if term in lower_text:
            score += 5

    score += min(len(text.splitlines()), 100) / 5

    return score


def extract_text_from_pdf(file_path):
    try:
        reader = PdfReader(str(file_path))

        if reader.is_encrypted:
            raise ValueError("PDF is password protected.")

        extracted_pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            layout_text = ""
            normal_text = ""

            try:
                layout_text = page.extract_text(
                    extraction_mode="layout"
                ) or ""
            except Exception:
                layout_text = ""

            try:
                normal_text = page.extract_text() or ""
            except Exception:
                normal_text = ""

            layout_text = clean_extracted_text(layout_text)
            normal_text = clean_extracted_text(normal_text)

            # Choose the extraction result that appears more useful.
            if score_extracted_text(normal_text) > score_extracted_text(layout_text):
                page_text = normal_text
            else:
                page_text = layout_text

            if page_text:
                extracted_pages.append(page_text)

        final_text = "\n\n".join(extracted_pages).strip()

        if not final_text:
            raise ValueError(
                "No readable text found. This PDF may be scanned "
                "or contain image-only pages. OCR may be required."
            )

        return final_text

    except Exception as error:
        raise ValueError(
            f"Unable to extract text from PDF: {error}"
        ) from error
