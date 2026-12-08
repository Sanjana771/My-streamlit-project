"""
End-to-End System Verification Test Suite
Verifies resume parsing (including error cases), NLP skill extraction, database CRUD,
TF-IDF + LSA matching, binary & multi-tier ML prediction, ATS analyzer, roadmap, and batch analytics.
"""

import io
import os
import pickle
import pandas as pd


def run_tests():
    print("=" * 60)
    print("RUNNING END-TO-END SYSTEM VERIFICATION TESTS")
    print("=" * 60)

    # 1. Database test
    from database.db_setup import get_all_jobs, get_job_roles_list, add_job, delete_job

    jobs_df = get_all_jobs()
    assert len(jobs_df) >= 18, f"Expected >=18 jobs, got {len(jobs_df)}"
    print(f"[PASS] Job Database: Loaded {len(jobs_df)} jobs across {len(get_job_roles_list())} roles.")

    # Test validation & CRUD
    ok_empty, _ = add_job("", "TestCo", "0-1", "BLR", "Python", "Desc", "Machine Learning", "Naukri")
    assert not ok_empty, "Empty job title should be rejected."
    ok_add, _ = add_job("Test ML Intern", "TestCo", "0-1", "BLR", "Python, SQL", "Test desc", "Machine Learning", "Naukri")
    assert ok_add, "Valid job insert failed."
    refreshed = get_all_jobs()
    test_id = int(refreshed[refreshed["job_title"] == "Test ML Intern"].iloc[-1]["id"])
    ok_del, _ = delete_job(test_id)
    assert ok_del, "Job deletion failed."
    print("[PASS] Job Database CRUD & validation verified.")

    # 2. Resume parsing & error handling test
    from modules.resume_parser import safe_extract_text, extract_candidate_metadata

    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_resumes", "sanjana_ml_resume.txt")
    with open(sample_path, "rb") as f:
        text, err = safe_extract_text(f, "sanjana_ml_resume.txt")
    assert err == "" and len(text) > 100
    meta = extract_candidate_metadata(text)
    assert meta["email"] == "sanjana.aiml@vvce.ac.in"

    bad_text, bad_err = safe_extract_text(io.BytesIO(b"fake"), "resume.doc")
    assert bad_text == "" and "not supported" in bad_err.lower()

    empty_text, empty_err = safe_extract_text(io.BytesIO(b""), "empty.txt")
    assert empty_text == "" and "empty" in empty_err.lower()
    print("[PASS] Resume Parser & invalid/empty file guards verified.")

    # 3. NLP Skill Extraction & false-positive check
    from modules.nlp_extractor import extract_skills_from_text, group_skills_by_category

    skills = extract_skills_from_text(text)
    assert "Python" in skills and "Machine Learning" in skills
    fp_skills = extract_skills_from_text("Grade c student working in r & d division")
    assert "C" not in fp_skills and "R" not in fp_skills, f"False positive found: {fp_skills}"
    categorized = group_skills_by_category(skills)
    assert len(categorized) >= 3
    print(f"[PASS] NLP Extractor: {len(skills)} standardized skills extracted; single-letter false-positive check passed.")

    # 4. Matcher (Overlap + TF-IDF + LSA)
    from modules.matcher import rank_jobs

    ranked = rank_jobs(text, skills, get_all_jobs())
    assert len(ranked) >= 18
    assert 0.0 <= ranked[0]["overall_match_percentage"] <= 100.0
    print(f"[PASS] Matcher (TF-IDF + LSA): Top job '{ranked[0]['job_title']}' ({ranked[0]['overall_match_percentage']}%).")

    # 5. ATS Analyzer
    from modules.ats_analyzer import analyze_ats_resume

    ats = analyze_ats_resume(text, skills, meta)
    assert 0 <= ats["ats_score"] <= 100 and ats["word_count"] > 50
    print(f"[PASS] ATS Analyzer: Score {ats['ats_score']}/100 ({ats['word_count']} words).")

    # 6. Binary & Multi-Tier ML Models (zero warnings with DataFrame input)
    from models.train_readiness_model import FEATURE_COLS

    model_path = os.path.join(os.path.dirname(__file__), "models", "readiness_model.pkl")
    with open(model_path, "rb") as f:
        payload = pickle.load(f)

    sample_df = pd.DataFrame(
        [
            {
                "skill_match_pct": ranked[0]["overall_match_percentage"],
                "tfidf_sim_pct": ranked[0]["tfidf_similarity_percentage"],
                "cgpa": 8.6,
                "projects_count": 3,
                "internships_count": 1,
                "total_skills_count": len(skills),
                "certifications_count": 2,
                "aptitude_score": 80.0,
                "coding_score": 78.0,
            }
        ]
    )[FEATURE_COLS]

    prob = float(payload["best_model"].predict_proba(sample_df)[0][1])
    tier = int(payload["tier_model"].predict(sample_df)[0])
    print(f"[PASS] ML Models: Binary Readiness = {prob*100:.1f}%, Tier = {payload['tier_labels'][tier]}.")

    # 7. Roadmap Generator
    from modules.roadmap_generator import generate_learning_roadmap

    roadmap = generate_learning_roadmap(ranked[0]["missing_skills"], ranked[0]["job_title"])
    print(f"[PASS] Roadmap Generator: Built {len(roadmap)} ordered learning steps.")

    # 8. Batch Analyzer & CSV Validation
    from modules.batch_analyzer import generate_sample_batch_data, compute_batch_statistics, validate_and_load_batch_csv

    batch_df = generate_sample_batch_data(30, branch="CSE (AI & ML)")
    stats = compute_batch_statistics(batch_df)
    assert stats["total_students"] == 30

    csv_buf = io.StringIO("Name,Skills\nAsha,Python, SQL, Git\n")
    loaded_df, csv_err = validate_and_load_batch_csv(csv_buf)
    assert csv_err == "" and len(loaded_df) == 1
    print(f"[PASS] Batch Analyzer & CSV upload validation: Avg Readiness = {stats['average_readiness']}%.")

    print("=" * 60)
    print("ALL VERIFICATION TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
