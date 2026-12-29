
import re


# --------------------------------------------------
# SECTION HEADINGS
# --------------------------------------------------

SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional summary",
        "career objective",
        "objective",
        "about me",
        "profile summary"
    ],
    "education": [
        "education",
        "academic details",
        "educational qualifications"
    ],
    "experience": [
        "experience",
        "work experience",
        "internship",
        "internships",
        "professional experience"
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects"
    ],
    "technical_skills": [
        "technical skills",
        "technical skill",
        "programming skills",
        "technical expertise",
        "core competencies",
        "skills"
    ],
    "non_technical_skills": [
        "soft skills",
        "non technical skills",
        "non-technical skills",
        "interpersonal skills"
    ],
    "certifications": [
        "certifications",
        "certificates",
        "certification",
        "licenses"
    ],
    "achievements": [
        "achievements",
        "awards",
        "accomplishments"
    ],
    "languages": [
        "languages",
        "language proficiency"
    ],
    "profile": [
        "profiles",
        "professional profiles",
        "social profiles",
        "links",
        "personal links"
    ],
    "hobbies": [
        "hobbies",
        "interests"
    ]
}


def normalize_heading(text):
    text = text.lower().strip()
    text = re.sub(r"[:\-–—]+$", "", text)
    text = re.sub(r"[^a-z0-9 ]", "", text)
    return re.sub(r"\s+", " ", text).strip()


HEADING_MAP = {}

for section, aliases in SECTION_ALIASES.items():
    for alias in aliases:
        HEADING_MAP[normalize_heading(alias)] = section


def clean_line(line):
    line = re.sub(r"\s+", " ", line).strip()
    return line.strip("•●▪◦*- \t")


def identify_heading(line):
    normalized = normalize_heading(line)

    if normalized in HEADING_MAP:
        return HEADING_MAP[normalized]

    if ":" in line:
        heading = normalize_heading(line.split(":", 1)[0])
        if heading in HEADING_MAP:
            return HEADING_MAP[heading]

    return None


def get_heading_remainder(line):
    if ":" not in line:
        return ""

    heading, remainder = line.split(":", 1)

    if normalize_heading(heading) in HEADING_MAP:
        return clean_line(remainder)

    return ""


# --------------------------------------------------
# SECTION EXTRACTION
# --------------------------------------------------

def extract_multiple_sections(text):
    sections = {}
    current_section = "other"

    for line in text.splitlines():
        line = clean_line(line)

        if not line:
            continue

        # Handle combined heading
        combined = normalize_heading(line)

        if combined in [
            "achievements and certifications",
            "certifications and achievements"
        ]:
            current_section = "certifications"
            sections.setdefault("certifications", [])
            sections.setdefault("achievements", [])
            continue

        heading = identify_heading(line)

        if heading:
            current_section = heading
            sections.setdefault(current_section, [])

            remainder = get_heading_remainder(line)

            if remainder:
                sections[current_section].append(remainder)

            continue

        sections.setdefault(current_section, []).append(line)

    result = {}

    for key, value in sections.items():
        result[key] = "\n".join(value).strip()

    return result


# --------------------------------------------------
# DUPLICATE REMOVAL
# --------------------------------------------------

def remove_duplicate_lines(text):
    seen = set()
    result = []

    for line in text.splitlines():
        line = clean_line(line)

        if not line:
            continue

        normalized = re.sub(r"\s+", " ", line).lower()

        if normalized not in seen:
            seen.add(normalized)
            result.append(line)

    return "\n".join(result)


# --------------------------------------------------
# CONTACT DETAILS
# --------------------------------------------------

def extract_email(text):
    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    return match.group(0) if match else ""


def extract_phone(text):
    matches = re.findall(
        r"(?<!\d)(?:\+?\d{1,3}[-.\s]?)?\d{10}(?!\d)",
        text
    )

    for phone in matches:
        digits = re.sub(r"\D", "", phone)

        if len(digits) >= 10:
            return phone.strip()

    return ""


def extract_name(text):
    ignored = {
        "resume",
        "curriculum vitae",
        "contact",
        "profile",
        "summary"
    }

    for line in text.splitlines():
        line = clean_line(line)

        if not line or "@" in line:
            continue

        if re.search(r"\d", line):
            continue

        normalized = normalize_heading(line)

        if normalized in ignored:
            continue

        if len(line.split()) <= 5 and len(line) <= 60:
            if not any(word in normalized for word in [
                "education",
                "experience",
                "skills",
                "projects",
                "certification",
                "achievements"
            ]):
                return line

    return ""


# --------------------------------------------------
# SKILL DATABASE
# --------------------------------------------------

TECHNICAL_SKILLS_LIST = [
    "JavaScript",
    "Python",
    "Java",
    "HTML5",
    "HTML",
    "CSS3",
    "CSS",
    "React.js",
    "React",
    "Node.js",
    "Express.js",
    "MongoDB",
    "Flask",
    "FastAPI",
    "Django",
    "MySQL",
    "SQL",
    "GitHub",
    "Git",
    "VS Code",
    "Data Structures and Algorithms",
    "DSA",
    "Object Oriented Programming",
    "OOP",
    "Problem Solving",
    "DBMS",
    "Operating Systems",
    "DOM Manipulation",
    "Browser Local Storage",
    "NLP",
    "Machine Learning",
    "C++",
    "C"
]


SOFT_SKILLS_LIST = [
    "Communication",
    "Teamwork",
    "Adaptability",
    "Time Management",
    "Leadership",
    "Active Listening",
    "Critical Thinking",
    "Creativity",
    "Collaboration"
]


LANGUAGE_LIST = [
    "English",
    "Telugu",
    "Hindi",
    "Tamil",
    "Kannada",
    "Malayalam",
    "Urdu"
]


def contains_term(text, term):
    pattern = (
        r"(?<![A-Za-z0-9])"
        + re.escape(term)
        + r"(?![A-Za-z0-9])"
    )

    return re.search(pattern, text, re.IGNORECASE) is not None


def find_terms(text, terms):
    found = []

    for term in terms:
        if contains_term(text, term):
            found.append(term)

    return list(dict.fromkeys(found))


def extract_technical_skills(text, sections):
    skill_text = sections.get("technical_skills", "")

    # Also inspect complete resume for skills mentioned elsewhere
    combined_text = skill_text + "\n" + text

    return find_terms(combined_text, TECHNICAL_SKILLS_LIST)


def extract_non_technical_skills(text, sections):
    skill_text = sections.get("non_technical_skills", "")

    if not skill_text:
        skill_text = text

    return find_terms(skill_text, SOFT_SKILLS_LIST)


def extract_languages(text, sections):
    language_text = sections.get("languages", "")

    if not language_text:
        return []

    return find_terms(language_text, LANGUAGE_LIST)


# --------------------------------------------------
# PROFILE LINKS
# --------------------------------------------------

def extract_profile(text, sections):
    profile_text = sections.get("profile", "")
    combined = profile_text + "\n" + text

    patterns = {
        "linkedin": r"(?:https?://)?(?:www\.)?linkedin\.com/[^\s]+",
        "github": r"(?:https?://)?(?:www\.)?github\.com/[^\s]+",
        "leetcode": r"(?:https?://)?(?:www\.)?leetcode\.com/[^\s]+",
        "codechef": r"(?:https?://)?(?:www\.)?codechef\.com/[^\s]+"
    }

    profiles = {}

    for name, pattern in patterns.items():
        match = re.search(pattern, combined, re.IGNORECASE)

        profiles[name] = (
            match.group(0).rstrip(".,)")
            if match else ""
        )

    return profiles


# --------------------------------------------------
# CERTIFICATIONS AND ACHIEVEMENTS
# --------------------------------------------------

def extract_certifications(text, sections):
    content = sections.get("certifications", "")

    lines = [
        clean_line(line)
        for line in content.splitlines()
    ]

    ignored = [
        "profile",
        "profiles",
        "professional profiles",
        "social profiles",
        "links"
    ]

    result = []

    for line in lines:
        if not line:
            continue

        if normalize_heading(line) in ignored:
            continue

        if re.search(
            r"(linkedin\.com|github\.com|leetcode\.com|codechef\.com)",
            line,
            re.IGNORECASE
        ):
            continue

        result.append(line)

    return list(dict.fromkeys(result))


def extract_achievements(text, sections):
    content = sections.get("achievements", "")

    lines = [
        clean_line(line)
        for line in content.splitlines()
    ]

    return list(dict.fromkeys(
        line for line in lines if line
    ))


# --------------------------------------------------
# MAIN RESUME PARSER
# --------------------------------------------------

def parse_resume(text):

    if not text or not text.strip():
        raise ValueError("No readable resume text found.")

    # Extract sections
    sections = extract_multiple_sections(text)

    # Contact information
    name = extract_name(text)
    email = extract_email(text)
    phone = extract_phone(text)

    # Skills
    technical_skills = extract_technical_skills(
        text, sections
    )

    non_technical_skills = extract_non_technical_skills(
        text, sections
    )

    all_skills = list(dict.fromkeys(
        technical_skills + non_technical_skills
    ))

    # Resume sections
    summary = remove_duplicate_lines(
        sections.get("summary", "")
    )

    education = remove_duplicate_lines(
        sections.get("education", "")
    )

    experience = remove_duplicate_lines(
        sections.get("experience", "")
    )

    projects = remove_duplicate_lines(
        sections.get("projects", "")
    )

    # Certifications and achievements
    certifications = extract_certifications(
        text, sections
    )

    achievements = extract_achievements(
        text, sections
    )

    # Languages and profiles
    languages = extract_languages(
        text, sections
    )

    profile = extract_profile(
        text, sections
    )

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": all_skills,
        "education": education,
        "experience": experience,
        "projects": projects,
        "certifications": certifications,
        "languages": languages,
        "technical_skills": technical_skills,
        "summary": summary,
        "achievements": achievements,
        "non_technical_skills": non_technical_skills,
        "profile": profile
    }
