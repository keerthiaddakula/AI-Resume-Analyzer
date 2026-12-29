
import re


COMMON_SKILLS = [
    "python", "java", "javascript", "html", "css",
    "sql", "aws", "git", "react", "machine learning",
    "c++", "c", "excel", "power bi", "data analysis",
    "django", "flask", "fastapi", "mysql", "mongodb",
    "node.js", "nlp", "streamlit", "pdf processing",
    "tensorflow", "pytorch", "bootstrap", "php",
    "postgresql", "linux", "docker", "communication",
    "leadership", "problem solving"
]


STOP_WORDS = {
    "the", "and", "for", "with", "from", "that",
    "this", "your", "have", "will", "are", "you",
    "our", "their", "they", "job", "role", "work",
    "years", "year", "experience", "knowledge",
    "skills", "ability", "good", "strong",
    "using", "used", "including", "related",
    "required", "preferred", "candidate"
}


def normalize_text(text):
    if isinstance(text, list):
        text = " ".join(str(item) for item in text)

    elif isinstance(text, dict):
        text = " ".join(str(value) for value in text.values())

    return re.sub(
        r"\s+",
        " ",
        str(text).lower()
    ).strip()


def contains_term(text, term):
    pattern = (
        r"(?<![a-zA-Z0-9+#])"
        + re.escape(term)
        + r"(?![a-zA-Z0-9+#])"
    )

    return bool(re.search(pattern, text, re.I))


def extract_required_skills(job_text):
    required = []

    for skill in COMMON_SKILLS:
        if contains_term(job_text, skill):
            required.append(skill)

    return required


def build_resume_text(resume_data):
    fields = [
        "skills",
        "technical_skills",
        "education",
        "experience",
        "projects",
        "certifications",
        "languages"
    ]

    parts = []

    for field in fields:
        value = resume_data.get(field, "")

        if value:
            parts.append(normalize_text(value))

    return " ".join(parts)


def extract_project_text(project):
    if isinstance(project, dict):
        name = project.get("name", "")
        details = project.get("details", [])

        if not isinstance(details, list):
            details = [str(details)]

        return normalize_text(
            " ".join(
                [str(name)]
                + [str(item) for item in details]
            )
        )

    return normalize_text(project)


def extract_education_terms(text):
    text = normalize_text(text)

    categories = {
        "bachelor": [
            "bachelor", "b.tech", "btech", "b.e.",
            "undergraduate", "degree"
        ],
        "master": [
            "master", "m.tech", "mtech", "mba",
            "postgraduate", "m.sc", "mca"
        ],
        "diploma": ["diploma"],
        "intermediate": [
            "intermediate", "class xii", "class 12",
            "12th", "higher secondary"
        ],
        "school": [
            "ssc", "class x", "class 10", "10th",
            "secondary school"
        ]
    }

    found = set()

    for category, keywords in categories.items():
        if any(
            contains_term(text, keyword)
            for keyword in keywords
        ):
            found.add(category)

    return found


def extract_keywords(text):
    words = re.findall(
        r"[a-zA-Z+#.]+",
        normalize_text(text)
    )

    return {
        word for word in words
        if len(word) > 3 and word not in STOP_WORDS
    }


def match_resume_with_job(resume_data, job_description):

    job_text = normalize_text(job_description)

    resume_text = build_resume_text(resume_data)

    # 1. SKILL MATCHING

    required_skills = extract_required_skills(job_text)

    matched_skills = []
    missing_skills = []

    for skill in required_skills:

        if contains_term(resume_text, skill):
            matched_skills.append(skill.title())

        else:
            missing_skills.append(skill.title())

    if required_skills:
        skill_score = round(
            len(matched_skills)
            / len(required_skills)
            * 100
        )
    else:
        skill_score = 0

    # 2. EDUCATION MATCHING

    education_match = []

    job_education = extract_education_terms(job_text)

    resume_education = resume_data.get("education", [])

    for education in resume_education:

        education_text = normalize_text(education)

        resume_education_terms = extract_education_terms(
            education_text
        )

        if job_education.intersection(
            resume_education_terms
        ):
            education_match.append(education)

    # 3. PROJECT MATCHING

    project_match = []

    job_keywords = extract_keywords(job_text)

    for project in resume_data.get("projects", []):

        project_text = extract_project_text(project)

        project_keywords = extract_keywords(
            project_text
        )

        common_keywords = job_keywords.intersection(
            project_keywords
        )

        if len(common_keywords) >= 2:

            if isinstance(project, dict):
                project_name = project.get(
                    "name",
                    "Project"
                )
            else:
                project_name = str(project)

            project_match.append(project_name)

    # 4. CERTIFICATION MATCHING

    certification_match = []

    for certification in resume_data.get(
        "certifications",
        []
    ):

        certification_text = normalize_text(
            certification
        )

        certification_keywords = extract_keywords(
            certification_text
        )

        if (
            certification_text in job_text
            or (
                len(certification_keywords) >= 2
                and len(
                    certification_keywords.intersection(
                        job_keywords
                    )
                ) >= 2
            )
        ):
            certification_match.append(certification)

    # 5. FINAL MATCH SCORE

    match_score = skill_score

    return {
        "match_score": match_score,
        "skill_score": skill_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "education_match": education_match,
        "project_match": project_match,
        "certification_match": certification_match
    }
