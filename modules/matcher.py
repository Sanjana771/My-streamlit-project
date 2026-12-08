"""
Matcher Module
Implements TF-IDF vectorization, lightweight LSA (TruncatedSVD) semantic similarity,
skill taxonomy overlap comparison, and job ranking.
"""

from typing import List, Dict, Any
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
from .skill_taxonomy import standardize_skill


def compute_tfidf_similarity(text1: str, text2: str) -> float:
    """
    Compute cosine similarity between two texts using TF-IDF term weighting.
    Returns a float in [0.0, 1.0].
    """
    if not text1 or not text2 or not text1.strip() or not text2.strip():
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        tfidf_matrix = vectorizer.fit_transform([text1, text2])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(np.clip(sim, 0.0, 1.0))
    except Exception:
        return 0.0


def compute_semantic_lsa_similarity(resume_text: str, job_texts: List[str]) -> List[float]:
    """
    Compute lightweight semantic similarity using TF-IDF + Latent Semantic Analysis (TruncatedSVD).
    This captures related concepts across the job corpus without heavy deep-learning dependencies.
    """
    if not resume_text or not resume_text.strip() or not job_texts:
        return [0.0] * len(job_texts)

    corpus = [resume_text] + [jt if jt else "" for jt in job_texts]
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=2500,
        )
        tfidf = vectorizer.fit_transform(corpus)
        n_features = tfidf.shape[1]
        n_docs = tfidf.shape[0]
        n_components = min(12, n_features - 1, n_docs - 1)

        if n_components >= 2:
            svd = TruncatedSVD(n_components=n_components, random_state=42)
            dense_vectors = svd.fit_transform(tfidf)
            sims = cosine_similarity(dense_vectors[0:1], dense_vectors[1:])[0]
        else:
            sims = cosine_similarity(tfidf[0:1], tfidf[1:])[0]

        return [float(np.clip(s, 0.0, 1.0)) for s in sims]
    except Exception:
        return [0.0] * len(job_texts)


def compare_skills(student_skills: List[str], job_skills_str: str) -> Dict[str, Any]:
    """
    Compare candidate skills against comma-separated required job skills.
    Returns matched skills, missing skills, and skill match percentage.
    """
    student_set = {standardize_skill(s) for s in student_skills if s and s.strip()}
    raw_job_skills = [s.strip() for s in str(job_skills_str).split(",") if s.strip()]
    job_set = {standardize_skill(s) for s in raw_job_skills}

    matched = sorted(student_set.intersection(job_set))
    missing = sorted(job_set.difference(student_set))

    total_required = len(job_set) if job_set else 1
    skill_match_pct = round((len(matched) / total_required) * 100, 1)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "matched_count": len(matched),
        "total_required": len(job_set),
        "skill_match_percentage": skill_match_pct,
    }


def calculate_overall_match(
    resume_text: str,
    student_skills: List[str],
    job_row: Dict[str, Any],
    semantic_sim: float = None,
) -> Dict[str, Any]:
    """
    Combine skill-taxonomy overlap, TF-IDF cosine similarity, and LSA semantic similarity
    to compute a composite job match percentage.
    """
    skill_comp = compare_skills(student_skills, job_row.get("skills", ""))

    job_full_text = f"{job_row.get('job_title', '')} {job_row.get('skills', '')} {job_row.get('description', '')}"
    tfidf_sim = compute_tfidf_similarity(resume_text, job_full_text)
    tfidf_pct = round(tfidf_sim * 100, 1)

    if semantic_sim is None:
        semantic_sim = compute_semantic_lsa_similarity(resume_text, [job_full_text])[0]
    semantic_pct = round(float(np.clip(semantic_sim, 0.0, 1.0)) * 100, 1)

    # Composite weighting: 55% skill overlap + 25% TF-IDF + 20% LSA semantic score
    composite_pct = round(
        (skill_comp["skill_match_percentage"] * 0.55)
        + (tfidf_pct * 0.25)
        + (semantic_pct * 0.20),
        1,
    )
    composite_pct = min(100.0, max(0.0, composite_pct))

    return {
        "job_id": job_row.get("id", 0),
        "job_title": job_row.get("job_title", "Unknown Role"),
        "company": job_row.get("company", "Unknown Company"),
        "location": job_row.get("location", "India"),
        "experience": job_row.get("experience", "Fresher"),
        "role_category": job_row.get("role_category", "Tech"),
        "description": job_row.get("description", ""),
        "required_skills": job_row.get("skills", ""),
        "matched_skills": skill_comp["matched_skills"],
        "missing_skills": skill_comp["missing_skills"],
        "skill_match_percentage": skill_comp["skill_match_percentage"],
        "tfidf_similarity_percentage": tfidf_pct,
        "semantic_similarity_percentage": semantic_pct,
        "overall_match_percentage": composite_pct,
    }


def rank_jobs(resume_text: str, student_skills: List[str], jobs_df) -> List[Dict[str, Any]]:
    """Evaluate and rank all jobs in the DataFrame against the student's profile."""
    if jobs_df is None or jobs_df.empty:
        return []

    job_texts = [
        f"{row.get('job_title', '')} {row.get('skills', '')} {row.get('description', '')}"
        for _, row in jobs_df.iterrows()
    ]
    semantic_scores = compute_semantic_lsa_similarity(resume_text, job_texts)

    results = []
    for idx, (_, row) in enumerate(jobs_df.iterrows()):
        match_info = calculate_overall_match(
            resume_text,
            student_skills,
            row.to_dict(),
            semantic_sim=semantic_scores[idx],
        )
        results.append(match_info)

    results.sort(key=lambda x: x["overall_match_percentage"], reverse=True)
    return results
