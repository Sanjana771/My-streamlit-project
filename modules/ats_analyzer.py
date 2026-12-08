"""
ATS Resume Analyzer Module
Audits resume structure, contact completeness, strong action verbs, measurable impact,
and word length to calculate an ATS compatibility score (0-100) with actionable fixes.
"""

import re
from typing import Dict, Any, List

STRONG_ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "configured", "created",
    "deployed", "designed", "developed", "engineered", "evaluated", "extracted",
    "implemented", "improved", "integrated", "launched", "led", "optimized",
    "predicted", "reduced", "solved", "streamlined", "trained", "visualized",
}

WEAK_PHRASES = [
    ("worked on", "Replace 'worked on' with 'Engineered', 'Developed', or 'Implemented'."),
    ("responsible for", "Replace 'responsible for' with an outcome verb like 'Led' or 'Built'."),
    ("helped with", "Replace 'helped with' with 'Collaborated on' or 'Contributed to'."),
    ("did project", "Replace 'did project' with 'Designed and deployed' + measurable result."),
    ("knowledge of", "Show practical proof instead of 'knowledge of' (link a GitHub repo or project)."),
]

REQUIRED_SECTIONS = {
    "Summary / Objective": r"\b(?:objective|summary|profile|about)\b",
    "Education": r"\b(?:education|b\.e|b\.tech|cgpa|university|college|puc|school)\b",
    "Technical Skills": r"\b(?:skills|technologies|tools|programming|frameworks)\b",
    "Projects": r"\b(?:projects|academic projects|key projects|mini-project)\b",
    "Experience / Certifications": r"\b(?:internship|experience|certifications|achievements|hackathons)\b",
}


def analyze_ats_resume(resume_text: str, extracted_skills: List[str], metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluate a resume for Applicant Tracking System (ATS) compatibility and writing quality.
    Returns a 0-100 score, section checklist, strengths, and actionable bullet suggestions.
    """
    if not resume_text or not resume_text.strip():
        return {
            "ats_score": 0,
            "word_count": 0,
            "section_checks": {sec: False for sec in REQUIRED_SECTIONS},
            "action_verbs_found": [],
            "quantifiable_metrics_count": 0,
            "strengths": [],
            "improvements": ["Resume text is empty. Upload a readable resume to run ATS checks."],
            "bullet_suggestions": [],
        }

    text_lower = resume_text.lower()
    words = re.findall(r"\b\w+\b", text_lower)
    word_count = len(words)

    # 1. Contact info check (20 points)
    contact_points = 0
    strengths: List[str] = []
    improvements: List[str] = []

    if metadata.get("email", "Not Found") != "Not Found":
        contact_points += 8
    else:
        improvements.append("Add a professional email address clearly at the top of your resume.")

    if metadata.get("phone", "Not Found") != "Not Found":
        contact_points += 7
    else:
        improvements.append("Include a valid 10-digit contact phone number.")

    if re.search(r"github\.com|linkedin\.com", text_lower):
        contact_points += 5
        strengths.append("Includes portfolio/professional profile link (GitHub or LinkedIn).")
    else:
        improvements.append("Add GitHub and LinkedIn profile URLs so recruiters can inspect your code.")

    # 2. Section completeness check (25 points)
    section_checks: Dict[str, bool] = {}
    present_sections = 0
    for section_name, pattern in REQUIRED_SECTIONS.items():
        found = bool(re.search(pattern, text_lower))
        section_checks[section_name] = found
        if found:
            present_sections += 1
        else:
            improvements.append(f"Missing clear '{section_name}' section header.")
    section_points = round((present_sections / len(REQUIRED_SECTIONS)) * 25)
    if present_sections == len(REQUIRED_SECTIONS):
        strengths.append("All 5 essential ATS resume sections are cleanly structured.")

    # 3. Action verbs & impact (20 points)
    found_verbs = sorted([verb for verb in STRONG_ACTION_VERBS if re.search(rf"\b{verb}\b", text_lower)])
    verb_points = min(20, len(found_verbs) * 4)
    if len(found_verbs) >= 4:
        strengths.append(f"Strong engineering action verbs detected ({', '.join(found_verbs[:5])}).")
    else:
        improvements.append("Use more strong action verbs like 'Engineered', 'Trained', 'Optimized', or 'Deployed'.")

    # 4. Quantifiable metrics (15 points)
    metrics_matches = re.findall(r"\b\d+(?:\.\d+)?%|\b\d{2,}\+|\b\d+(?:\.\d+)?\s*(?:lpa|cgpa|ms|sec|users|records)\b", text_lower)
    metrics_count = len(metrics_matches)
    metric_points = min(15, metrics_count * 5)
    if metrics_count >= 2:
        strengths.append(f"Includes {metrics_count} measurable achievements/metrics (e.g., percentages or scale).")
    else:
        improvements.append("Quantify project outcomes with numbers (e.g., 'Achieved 91% accuracy' or 'Processed 10k+ records').")

    # 5. Skill density & word count balance (20 points)
    skill_points = min(12, len(extracted_skills) * 1.5)
    if 180 <= word_count <= 750:
        length_points = 8
        strengths.append(f"Ideal student resume length ({word_count} words, fits 1-2 pages cleanly).")
    elif 100 <= word_count < 180:
        length_points = 4
        improvements.append(f"Resume is brief ({word_count} words). Elaborate on project architecture and impact.")
    elif word_count > 750:
        length_points = 5
        improvements.append(f"Resume is slightly lengthy ({word_count} words). Aim for concise 1-page formatting for fresher roles.")
    else:
        length_points = 2
        improvements.append("Resume content is too short for reliable ATS screening.")

    # Weak phrase audit
    bullet_suggestions: List[str] = []
    for weak, tip in WEAK_PHRASES:
        if weak in text_lower:
            bullet_suggestions.append(tip)

    if not bullet_suggestions:
        bullet_suggestions.append(
            "Keep each project bullet focused on: [Action Verb] + [Technology Used] + [Measurable Result]."
        )

    total_score = int(min(100, round(contact_points + section_points + verb_points + metric_points + skill_points + length_points)))

    return {
        "ats_score": total_score,
        "word_count": word_count,
        "section_checks": section_checks,
        "action_verbs_found": found_verbs,
        "quantifiable_metrics_count": metrics_count,
        "strengths": strengths,
        "improvements": improvements,
        "bullet_suggestions": bullet_suggestions,
    }
