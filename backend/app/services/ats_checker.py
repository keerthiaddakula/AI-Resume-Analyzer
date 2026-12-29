
import re


STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "is", "are",
    "was", "were", "be", "been", "being", "to", "of", "in",
    "on", "at", "for", "with", "by", "from", "as", "it",
    "this", "that", "will", "can", "could", "should", "would",
    "we", "you", "they", "our", "your", "their", "have", "has",
    "had", "do", "does", "did", "using", "use", "work", "working"
}


KNOWN_SKILLS = {
    "python", "java", "javascript", "typescript", "c", "c++",
    "c#", "html", "html5", "css", "css3", "react", "angular",
    "vue", "node.js", "express.js", "mongodb", "mysql", "sql",
    "postgresql", "fastapi", "flask", "django", "spring boot",
    "machine learning", "deep learning", "artificial intelligence",
    "nlp", "data science", "data analysis", "pandas", "numpy",
    "tensorflow", "pytorch", "scikit-learn", "git", "github",
    "docker", "kubernetes", "aws", "azure", "linux",
    "data structures", "algorithms", "object oriented programming",
    "oop", "dbms", "operating systems", "problem solving",
    "communication", "teamwork", "leadership", "adaptability",
    "time management", "active listening", "communication skills",
    "team management", "rest api", "api", "bootstrap",
    "tailwind css", "power bi", "excel", "tableau"
}


def normalize_text(text):
    """Normalize text for consistent matching."""
    if not text:
        return ""

    text = str(text).lower()

    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("/", " ")
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def has_content(value):
    """Check whether a field contains meaningful content."""
    if value is None:
        return False

    if isinstance(value, (list, tuple, set)):
        return any(has_content(item) for item in value)

    value = str(value).strip().lower()

    return value not in {
        "",
        "none",
        "null",
        "not provided",
        "not available",
        "n/a",
        "na"
    }


def contains_phrase(text, phrase):
    """Check phrase without matching inside unrelated words."""
    text = normalize_text(text)
    phrase = normalize_text(phrase)

    if not text or not phrase:
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"

    return re.search(pattern, text) is not None


def build_resume_text(resume_data):
    """Convert parsed resume data into searchable text."""
    if not isinstance(resume_data, dict):
        return str(resume_data or "")

    text_parts = []

    for key, value in resume_data.items():
        if value is None:
            continue

        if isinstance(value, dict):
            text_parts.append(str(value))
        elif isinstance(value, (list, tuple, set)):
            text_parts.extend(str(item) for item in value)
        else:
            text_parts.append(str(value))

    return normalize_text(" ".join(text_parts))


def extract_job_keywords(job_description):
    """Extract useful keywords from a job description."""
    text = normalize_text(job_description)

    if not text:
        return []

    keywords = []

    # First identify known technical and professional skills.
    for skill in KNOWN_SKILLS:
        if contains_phrase(text, skill):
            keywords.append(skill)

    # Then identify remaining useful individual words.
    words = re.findall(r"[a-z][a-z0-9+#.-]*", text)

    for word in words:
        if len(word) > 2 and word not in STOP_WORDS:
            if word not in keywords:
                keywords.append(word)

    return keywords


def calculate_keyword_match(resume_text, job_description):
    """Calculate keyword matching between resume and job description."""
    resume_text = normalize_text(resume_text)
    keywords = extract_job_keywords(job_description)

    if not keywords:
        return {
            "keyword_score": 0,
            "matched_keywords": [],
            "missing_keywords": []
        }

    matched_keywords = []
    missing_keywords = []

    for keyword in keywords:
        if contains_phrase(resume_text, keyword):
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)

    score = round(
        (len(matched_keywords) / len(keywords)) * 100,
        2
    )

    return {
        "keyword_score": score,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords
    }


def calculate_ats_score(resume_data, job_description=""):
    """
    Calculate heuristic ATS score.

    Returns:
        ats_score
        ats_rating
        score_breakdown
        contact_checks
        section_checks
        matched_keywords
        missing_keywords
        suggestions
    """

    if not isinstance(resume_data, dict):
        resume_data = {}

    resume_text = build_resume_text(resume_data)

    # -----------------------------
    # 1. CONTACT INFORMATION: 20
    # -----------------------------

    email = resume_data.get("email")
    phone = resume_data.get("phone")
    name = resume_data.get("name")

    contact_checks = {
        "name": has_content(name),
        "email": has_content(email),
        "phone": has_content(phone)
    }

    contact_score = sum(contact_checks.values()) * (20 / 3)
    contact_score = round(contact_score, 2)

    # -----------------------------
    # 2. RESUME SECTIONS: 30
    # -----------------------------

    section_fields = {
        "summary": ["summary", "objective", "profile"],
        "education": ["education"],
        "experience": ["experience", "internships", "work_experience"],
        "skills": ["skills", "technical_skills", "non_technical_skills"],
        "projects": ["projects"],
        "certifications": ["certifications", "achievements"]
    }

    section_checks = {}

    for section, possible_keys in section_fields.items():
        section_checks[section] = any(
            has_content(resume_data.get(key))
            for key in possible_keys
        )

    available_sections = sum(section_checks.values())
    total_sections = len(section_checks)

    section_score = round(
        (available_sections / total_sections) * 30,
        2
    )

    # -----------------------------
    # 3. JOB KEYWORD MATCH: 30
    # -----------------------------

    if has_content(job_description):
        keyword_result = calculate_keyword_match(
            resume_text,
            job_description
        )

        keyword_score = round(
            keyword_result["keyword_score"] * 0.30,
            2
        )

        matched_keywords = keyword_result["matched_keywords"]
        missing_keywords = keyword_result["missing_keywords"]

    else:
        # Without a job description, evaluate known skills.
        matched_keywords = [
            skill for skill in KNOWN_SKILLS
            if contains_phrase(resume_text, skill)
        ]

        missing_keywords = []

        keyword_score = min(
            30,
            round((len(matched_keywords) / 10) * 30, 2)
        )

    # -----------------------------
    # 4. CONTENT QUALITY: 20
    # -----------------------------

    content_score = 0
    content_suggestions = []

    word_count = len(resume_text.split())

    if word_count >= 100:
        content_score += 5
    else:
        content_suggestions.append(
            "Add more relevant details to your resume."
        )

    if has_content(resume_data.get("summary")):
        content_score += 5
    else:
        content_suggestions.append(
            "Add a professional summary."
        )

    if has_content(resume_data.get("projects")):
        content_score += 5
    else:
        content_suggestions.append(
            "Include relevant academic or personal projects."
        )

    if has_content(resume_data.get("experience")):
        content_score += 5
    else:
        content_suggestions.append(
            "Add internship, work experience, or practical training."
        )

    # -----------------------------
    # 5. TOTAL ATS SCORE
    # -----------------------------

    ats_score = round(
        contact_score +
        section_score +
        keyword_score +
        content_score
    )

    ats_score = max(0, min(100, ats_score))

    # -----------------------------
    # 6. ATS RATING
    # -----------------------------

    if ats_score >= 85:
        ats_rating = "Excellent"
    elif ats_score >= 70:
        ats_rating = "Good"
    elif ats_score >= 50:
        ats_rating = "Average"
    elif ats_score >= 30:
        ats_rating = "Needs Improvement"
    else:
        ats_rating = "Poor"

    # -----------------------------
    # 7. IMPROVEMENT SUGGESTIONS
    # -----------------------------

    suggestions = []

    if not contact_checks["name"]:
        suggestions.append("Add your full name.")

    if not contact_checks["email"]:
        suggestions.append("Add a valid email address.")

    if not contact_checks["phone"]:
        suggestions.append("Add your contact number.")

    for section, available in section_checks.items():
        if not available:
            suggestions.append(
                f"Add a clear {section.replace('_', ' ')} section."
            )

    if missing_keywords:
        suggestions.append(
            "Include relevant job keywords where they accurately "
            "describe your skills and experience."
        )

    suggestions.extend(content_suggestions)

    if not suggestions:
        suggestions.append(
            "Your resume has good basic ATS coverage. "
            "Keep your information accurate and up to date."
        )

    # -----------------------------
    # 8. FINAL RESULT
    # -----------------------------

    return {
        "ats_score": ats_score,
        "ats_rating": ats_rating,

        "score_breakdown": {
            "contact_information": contact_score,
            "sections": section_score,
            "keywords": keyword_score,
            "content_quality": content_score
        },

        "contact_checks": contact_checks,
        "section_checks": section_checks,

        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,

        "suggestions": suggestions
    }
