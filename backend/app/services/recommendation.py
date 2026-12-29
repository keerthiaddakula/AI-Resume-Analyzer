def generate_recommendations(match_result):
    recommendations = []

    missing_skills = match_result.get("missing_skills", [])

    for skill in missing_skills:
        recommendations.append(
            f"Consider learning {skill} to improve your job match."
        )

    if not match_result.get("education_match"):
        recommendations.append(
            "Make sure your relevant educational qualification is highlighted."
        )

    if not match_result.get("project_match"):
        recommendations.append(
            "Add relevant projects that demonstrate your technical skills."
        )

    if not match_result.get("certification_match"):
        recommendations.append(
            "Consider adding relevant certifications to strengthen your profile."
        )

    if not recommendations:
        recommendations.append(
            "Your resume is well aligned with this job description."
        )

    return recommendations