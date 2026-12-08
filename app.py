"""
AI-Powered Placement Readiness & Skill Gap Analyzer
Department of CSE (Artificial Intelligence & Machine Learning)
Vidyavardhaka College of Engineering (VVCE), Mysuru

Mini-Project Team:
- Sanjana B R (4VV25CI414)
- Namith N   (4VV25CI409)
- Rohith S   (4VV25CI412)
"""

import html
import json
import os
import pickle
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database.db_setup import (
    add_job,
    delete_job,
    get_all_jobs,
    get_job_roles_list,
)
from models.train_readiness_model import FEATURE_COLS, train_and_evaluate_models
from modules.ats_analyzer import analyze_ats_resume
from modules.batch_analyzer import (
    compute_batch_statistics,
    generate_sample_batch_data,
    validate_and_load_batch_csv,
)
from modules.matcher import calculate_overall_match, rank_jobs
from modules.nlp_extractor import extract_skills_from_text
from modules.resume_parser import extract_candidate_metadata, safe_extract_text
from modules.roadmap_generator import generate_learning_roadmap
from modules.skill_taxonomy import (
    BRANCH_OPTIONS,
    BRANCH_ROLE_CATEGORIES,
    SKILL_CATEGORIES,
)

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="VVCE | AI Placement Readiness & Skill Gap Analyzer",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# Custom Styling (VVCE Academic Theme)
# ---------------------------------------------------------
st.markdown(
    """
<style>
    .main-header {
        background: linear-gradient(135deg, #0d3b66 0%, #1e5f74 100%);
        color: white;
        padding: 22px 24px;
        border-radius: 12px;
        margin-bottom: 22px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .main-header h1 {
        color: #f4d06f;
        font-size: 25px;
        font-weight: 700;
        margin: 0;
        text-align: center;
        letter-spacing: 0.5px;
    }
    .main-header p {
        color: #e0f2fe;
        font-size: 13.5px;
        margin: 4px 0 0 0;
        text-align: center;
    }
    .sub-banner {
        background-color: #f8fafc;
        border-left: 5px solid #0284c7;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 20px;
        font-size: 14px;
        color: #334155;
    }
    .metric-card {
        background: white;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
        text-align: center;
    }
    .metric-value {
        font-size: 26px;
        font-weight: 700;
        color: #0d3b66;
    }
    .metric-label {
        font-size: 12px;
        color: #64748b;
        text-transform: uppercase;
        font-weight: 600;
        margin-top: 4px;
    }
    .badge-matched {
        background-color: #dcfce7;
        color: #166534;
        padding: 5px 12px;
        border-radius: 16px;
        font-size: 13px;
        font-weight: 600;
        display: inline-block;
        margin: 4px;
        border: 1px solid #86efac;
    }
    .badge-missing {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 5px 12px;
        border-radius: 16px;
        font-size: 13px;
        font-weight: 600;
        display: inline-block;
        margin: 4px;
        border: 1px solid #fca5a5;
    }
    .badge-role {
        background-color: #e0e7ff;
        color: #3730a3;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    .roadmap-card {
        background: #ffffff;
        border-left: 4px solid #3b82f6;
        border-radius: 6px;
        padding: 14px 18px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        border-top: 1px solid #f1f5f9;
        border-right: 1px solid #f1f5f9;
        border-bottom: 1px solid #f1f5f9;
    }
    .vvce-badge {
        background: linear-gradient(135deg, #0d3b66, #1e5f74);
        color: #f4d06f;
        padding: 12px;
        border-radius: 10px;
        text-align: center;
        font-weight: 700;
        border: 2px solid #f4d06f;
        margin-bottom: 12px;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Model & Data Loaders (with auto-recovery if missing)
# ---------------------------------------------------------
@st.cache_resource
def load_ml_artifacts():
    """Load saved ML models and metrics, automatically training if missing or incompatible."""
    base_dir = os.path.dirname(__file__)
    model_path = os.path.join(base_dir, "models", "readiness_model.pkl")
    metrics_path = os.path.join(base_dir, "models", "model_metrics.json")

    payload = None
    metrics = None

    try:
        if os.path.exists(model_path) and os.path.exists(metrics_path):
            with open(model_path, "rb") as f:
                payload = pickle.load(f)
            with open(metrics_path, "r", encoding="utf-8") as f:
                metrics = json.load(f)
            # Ensure bundle matches the latest 9-feature schema
            if payload.get("feature_cols") != FEATURE_COLS or "tier_model" not in payload:
                payload = None
    except Exception:
        payload = None

    if payload is None or metrics is None:
        payload, _ = train_and_evaluate_models()
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

    return payload, metrics


def get_resume_input_widget(key_prefix: str = "main"):
    """Reusable resume input selector supporting team demos, file uploads, and pasted text."""
    resume_source = st.radio(
        "Select Resume Source:",
        [
            "Pre-Loaded Team Resumes (1-Click Demo)",
            "Upload Resume (PDF / DOCX / TXT)",
            "Paste Resume Text",
        ],
        horizontal=True,
        key=f"{key_prefix}_resume_source",
    )

    resume_text = ""
    parse_error = ""

    if resume_source == "Pre-Loaded Team Resumes (1-Click Demo)":
        sample_choice = st.selectbox(
            "Choose Demo Candidate Profile:",
            [
                "Sanjana B R (4VV25CI414 - Machine Learning Profile)",
                "Namith N (4VV25CI409 - Data Analyst & SQL Profile)",
                "Rohith S (4VV25CI412 - Full Stack SDE Profile)",
            ],
            key=f"{key_prefix}_sample_choice",
        )
        sample_dir = os.path.join(os.path.dirname(__file__), "data", "sample_resumes")
        if "Sanjana" in sample_choice:
            file_path = os.path.join(sample_dir, "sanjana_ml_resume.txt")
        elif "Namith" in sample_choice:
            file_path = os.path.join(sample_dir, "namith_data_analyst_resume.txt")
        else:
            file_path = os.path.join(sample_dir, "rohith_software_dev_resume.txt")

        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                resume_text = f.read()
        else:
            parse_error = f"Sample resume file not found at {file_path}."

        if resume_text:
            with st.expander("👁️ View Selected Resume Text", expanded=False):
                st.text_area(
                    "Resume Content",
                    resume_text,
                    height=180,
                    disabled=True,
                    key=f"{key_prefix}_demo_preview",
                )

    elif resume_source == "Upload Resume (PDF / DOCX / TXT)":
        uploaded_file = st.file_uploader(
            "Upload Resume File",
            type=["pdf", "docx", "txt"],
            key=f"{key_prefix}_uploader",
        )
        if uploaded_file is not None:
            with st.spinner("Extracting text from uploaded resume..."):
                resume_text, parse_error = safe_extract_text(uploaded_file, uploaded_file.name)
            if parse_error:
                st.error(f"⚠️ {parse_error}")
            else:
                st.success(f"Extracted {len(resume_text)} characters from **{uploaded_file.name}**.")
                with st.expander("👁️ Preview Extracted Text", expanded=False):
                    st.text_area(
                        "Extracted Content",
                        resume_text,
                        height=180,
                        key=f"{key_prefix}_upload_preview",
                    )
        else:
            st.info("Upload a text-based PDF, DOCX, or TXT resume to analyze.")

    else:
        resume_text = st.text_area(
            "Paste your complete resume text here:",
            height=200,
            placeholder="Paste education, technical skills, projects, and certifications...",
            key=f"{key_prefix}_paste_area",
        )
        if resume_text and len(resume_text.strip()) < 30:
            parse_error = "Please paste at least 30 characters of resume content for accurate analysis."

    return resume_text.strip(), parse_error


# Load artifacts and database
ml_payload, ml_metrics = load_ml_artifacts()
jobs_df = get_all_jobs()

# ---------------------------------------------------------
# Header Banner
# ---------------------------------------------------------
st.markdown(
    """
<div class="main-header">
    <h1>VIDYAVARDHAKA COLLEGE OF ENGINEERING</h1>
    <p>Autonomous Institute, Affiliated to Visvesvaraya Technological University (VTU), Belagavi | Approved by AICTE | Accredited by NBA & NAAC 'A' Grade</p>
    <p><strong>Department of Computer Science & Engineering (Artificial Intelligence & Machine Learning)</strong></p>
    <h2 style="color: #ffffff; font-size: 20px; margin-top: 10px; font-weight: 600;">AI-Powered Placement Readiness & Skill Gap Analyzer</h2>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="vvce-badge">
            <div style="font-size: 20px;">🎓 VVCE MYSURU</div>
            <div style="font-size: 12px; color: #e0f2fe; font-weight: 500;">Dept. of CSE (AI & ML)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### 📌 Navigation")
    menu = st.radio(
        "Select Module:",
        [
            "🎯 Student Skill Gap & Readiness",
            "📝 ATS Resume Optimizer",
            "📊 Placement Cell Batch Analytics",
            "🧠 ML Models & Evaluation",
            "💼 Industry Job Database",
            "🎓 Final Review-3 & Team Guide",
        ],
    )

    st.markdown("---")
    st.markdown("#### 👥 Mini-Project Team (5th Sem)")
    st.markdown(
        """
    - **Sanjana B R** (`4VV25CI414`)
    - **Namith N** (`4VV25CI409`)
    - **Rohith S** (`4VV25CI412`)
    """
    )
    st.markdown("---")
    st.markdown("#### 🎯 UN SDG Alignment")
    st.markdown(
        """
    - **SDG 4**: Quality Education
    - **SDG 8**: Decent Work & Economic Growth
    - **SDG 9**: Industry, Innovation & Infrastructure
    """
    )
    st.caption("Built with Python, Streamlit, Scikit-learn, Plotly & SQLite")


# ==============================================================================
# TAB 1: STUDENT SKILL GAP & PLACEMENT READINESS ANALYZER
# ==============================================================================
if menu == "🎯 Student Skill Gap & Readiness":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>Student Self-Assessment Portal:</strong> Upload or choose a resume, filter by engineering branch,
        select a target role, and evaluate your skill gaps, semantic job match, ATS score, ML placement tier, and personalized learning roadmap.
    </div>
    """,
        unsafe_allow_html=True,
    )

    if jobs_df.empty:
        st.error("Job database is empty. Please add at least one job in the Industry Job Database tab.")
        st.stop()

    col_input1, col_input2 = st.columns([1.2, 0.8])

    with col_input1:
        st.subheader("1. Resume Input")
        resume_text, parse_error = get_resume_input_widget("tab1")

    with col_input2:
        st.subheader("2. Branch, Target Role & Profile")
        selected_branch = st.selectbox("Select Engineering Branch:", BRANCH_OPTIONS)
        allowed_cats = BRANCH_ROLE_CATEGORIES.get(selected_branch, BRANCH_ROLE_CATEGORIES["All Branches"])
        branch_roles = get_job_roles_list(allowed_cats)
        if not branch_roles:
            branch_roles = get_job_roles_list()

        default_idx = branch_roles.index("Machine Learning Engineer") if "Machine Learning Engineer" in branch_roles else 0
        target_role = st.selectbox("Select Target Job Role:", branch_roles, index=default_idx)

        st.markdown("**Academic, Aptitude & Coding Profile (For ML Predictor):**")
        cgpa_val = st.slider("Current CGPA (out of 10.0)", min_value=5.0, max_value=10.0, value=8.4, step=0.1)
        p_col1, p_col2, p_col3 = st.columns(3)
        with p_col1:
            projects_val = st.number_input("Projects", min_value=0, max_value=10, value=3)
        with p_col2:
            internships_val = st.number_input("Internships", min_value=0, max_value=5, value=1)
        with p_col3:
            certifications_val = st.number_input("Certifications", min_value=0, max_value=10, value=2)

        a_col1, a_col2 = st.columns(2)
        with a_col1:
            aptitude_val = st.slider("Aptitude Mock (%)", min_value=20, max_value=100, value=75)
        with a_col2:
            coding_val = st.slider("Coding / DSA (%)", min_value=20, max_value=100, value=72)

        analyze_button = st.button("🚀 Analyze Placement Readiness", type="primary", use_container_width=True)

    # Trigger analysis when valid text is provided
    if analyze_button:
        if parse_error:
            st.error(parse_error)
            st.session_state["tab1_ready"] = False
        elif not resume_text:
            st.warning("Please upload, select, or paste a resume before clicking Analyze.")
            st.session_state["tab1_ready"] = False
        else:
            st.session_state["tab1_ready"] = True

    if resume_text and not parse_error and st.session_state.get("tab1_ready", False):
        with st.spinner("Running NLP skill extraction, TF-IDF + LSA matching, ATS check, and ML predictions..."):
            meta = extract_candidate_metadata(resume_text)
            student_skills = extract_skills_from_text(resume_text)

            matched_role_rows = jobs_df[jobs_df["job_title"] == target_role]
            if matched_role_rows.empty:
                st.error(f"Target role '{target_role}' could not be found in the database.")
                st.stop()

            job_match_row = matched_role_rows.iloc[0].to_dict()
            ranked_jobs = rank_jobs(resume_text, student_skills, jobs_df)
            match_details = next(
                (j for j in ranked_jobs if j["job_title"] == target_role and j["company"] == job_match_row["company"]),
                calculate_overall_match(resume_text, student_skills, job_match_row),
            )

            ats_report = analyze_ats_resume(resume_text, student_skills, meta)

            # ML Predictions (Binary Readiness + Multi-Tier Company Eligibility)
            feature_df = pd.DataFrame(
                [
                    {
                        "skill_match_pct": match_details["overall_match_percentage"],
                        "tfidf_sim_pct": match_details["tfidf_similarity_percentage"],
                        "cgpa": cgpa_val,
                        "projects_count": projects_val,
                        "internships_count": internships_val,
                        "total_skills_count": len(student_skills),
                        "certifications_count": certifications_val,
                        "aptitude_score": aptitude_val,
                        "coding_score": coding_val,
                    }
                ]
            )[FEATURE_COLS]

            best_model = ml_payload["best_model"]
            readiness_prob = float(best_model.predict_proba(feature_df)[0][1])

            tier_model = ml_payload["tier_model"]
            tier_labels = ml_payload["tier_labels"]
            predicted_tier_idx = int(tier_model.predict(feature_df)[0])
            predicted_tier_label = tier_labels.get(predicted_tier_idx, "Tier-3 Service")

            if readiness_prob >= 0.70:
                prediction_label = "Placement Ready (High Probability)"
            elif readiness_prob >= 0.45:
                prediction_label = "Moderately Ready (Targeted Prep Needed)"
            else:
                prediction_label = "Needs Immediate Skill Upgrade"

        st.markdown("---")
        st.subheader("📊 Candidate Evaluation Dashboard")

        # Candidate Quick Info Bar
        info_c1, info_c2, info_c3, info_c4 = st.columns(4)
        with info_c1:
            st.markdown(f"**👤 Candidate:** {html.escape(meta['name'])}")
        with info_c2:
            st.markdown(f"**📧 Email:** {html.escape(meta['email'])}")
        with info_c3:
            st.markdown(f"**🎯 Target Role:** {html.escape(target_role)}")
        with info_c4:
            st.markdown(f"**🛠️ Skills Detected:** {len(student_skills)} ({selected_branch})")

        st.markdown("<br>", unsafe_allow_html=True)

        # Top Metric Cards (5 key scores)
        col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
        with col_m1:
            st.markdown(
                f"""
            <div class="metric-card">
                <div class="metric-value">{match_details['overall_match_percentage']}%</div>
                <div class="metric-label">Overall Match</div>
            </div>""",
                unsafe_allow_html=True,
            )
        with col_m2:
            st.markdown(
                f"""
            <div class="metric-card">
                <div class="metric-value">{match_details['skill_match_percentage']}%</div>
                <div class="metric-label">Skill Overlap</div>
            </div>""",
                unsafe_allow_html=True,
            )
        with col_m3:
            st.markdown(
                f"""
            <div class="metric-card">
                <div class="metric-value">{match_details['semantic_similarity_percentage']}%</div>
                <div class="metric-label">LSA Semantic Match</div>
            </div>""",
                unsafe_allow_html=True,
            )
        with col_m4:
            st.markdown(
                f"""
            <div class="metric-card">
                <div class="metric-value">{round(readiness_prob * 100, 1)}%</div>
                <div class="metric-label">ML Readiness</div>
            </div>""",
                unsafe_allow_html=True,
            )
        with col_m5:
            st.markdown(
                f"""
            <div class="metric-card">
                <div class="metric-value">{ats_report['ats_score']}/100</div>
                <div class="metric-label">ATS Resume Score</div>
            </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # Placement Verdict & Company Tier Callouts
        v_msg1, v_msg2 = st.columns(2)
        with v_msg1:
            if readiness_prob >= 0.70:
                st.success(f"✅ **ML Verdict:** {prediction_label} for **{target_role}**.")
            elif readiness_prob >= 0.45:
                st.warning(f"⚠️ **ML Verdict:** {prediction_label} for **{target_role}**.")
            else:
                st.error(f"❌ **ML Verdict:** {prediction_label} for **{target_role}**.")
        with v_msg2:
            st.info(f"🏢 **Predicted Company Tier:** {predicted_tier_label}")

        # Skill Breakdown
        st.markdown("### 🔍 Skill Gap Analysis")
        col_matched, col_missing = st.columns(2)

        with col_matched:
            st.markdown(f"#### ✅ Matched Skills ({len(match_details['matched_skills'])})")
            if match_details["matched_skills"]:
                badges_html = "".join(
                    f'<span class="badge-matched">✓ {html.escape(skill)}</span>'
                    for skill in match_details["matched_skills"]
                )
                st.markdown(badges_html, unsafe_allow_html=True)
            else:
                st.info("No direct skill matches detected for this role yet.")

        with col_missing:
            st.markdown(f"#### ❌ Missing Skills / Gaps ({len(match_details['missing_skills'])})")
            if match_details["missing_skills"]:
                badges_html = "".join(
                    f'<span class="badge-missing">✗ {html.escape(skill)}</span>'
                    for skill in match_details["missing_skills"]
                )
                st.markdown(badges_html, unsafe_allow_html=True)
            else:
                st.success("Congratulations! You possess 100% of the required skills for this role.")

        st.markdown("<br>", unsafe_allow_html=True)

        # Charts
        st.subheader("📈 Visual Readiness & Competency Distribution")
        v_col1, v_col2 = st.columns(2)

        with v_col1:
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=match_details["overall_match_percentage"],
                    domain={"x": [0, 1], "y": [0, 1]},
                    title={"text": f"Role Fit: {target_role}", "font": {"size": 17, "color": "#0d3b66"}},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#0d3b66"},
                        "bgcolor": "white",
                        "borderwidth": 2,
                        "bordercolor": "#cbd5e1",
                        "steps": [
                            {"range": [0, 50], "color": "#fee2e2"},
                            {"range": [50, 75], "color": "#fef3c7"},
                            {"range": [75, 100], "color": "#dcfce7"},
                        ],
                        "threshold": {"line": {"color": "green", "width": 4}, "thickness": 0.75, "value": 75},
                    },
                )
            )
            fig_gauge.update_layout(height=320, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

        with v_col2:
            categories_count = {
                cat: len(set(student_skills).intersection(set(skills_list)))
                for cat, skills_list in SKILL_CATEGORIES.items()
            }
            radar_df = pd.DataFrame(list(categories_count.items()), columns=["Category", "Skills Count"])
            fig_radar = px.line_polar(
                radar_df,
                r="Skills Count",
                theta="Category",
                line_close=True,
                title="Student Competency Across Tech Domains",
                color_discrete_sequence=["#0284c7"],
            )
            fig_radar.update_traces(fill="toself")
            fig_radar.update_layout(height=320, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_radar, use_container_width=True)

        # Learning Roadmap
        st.markdown("### 🗺️ Step-by-Step Personalized Learning Roadmap")
        roadmap_items = generate_learning_roadmap(match_details["missing_skills"], target_role)
        if roadmap_items:
            total_hours = sum(item["estimated_hours"] for item in roadmap_items)
            st.caption(f"Estimated total upskilling time for missing skills: ~{total_hours} hours.")
            for idx, item in enumerate(roadmap_items, start=1):
                topics_safe = html.escape(", ".join(item["topics"]))
                st.markdown(
                    f"""
                <div class="roadmap-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                        <h4 style="margin: 0; color: #0d3b66;">Step {idx}: Master {html.escape(item['skill'])}</h4>
                        <span class="badge-role">Phase: {html.escape(item['stage'])} (~{item['estimated_hours']} Hours)</span>
                    </div>
                    <p style="margin: 8px 0 4px 0; color: #334155;"><strong>Core Topics:</strong> {topics_safe}</p>
                    <p style="margin: 4px 0; color: #0284c7;"><strong>Recommended Resource:</strong> {html.escape(item['resource'])}</p>
                    <p style="margin: 4px 0; color: #166534;"><strong>Portfolio Mini-Project:</strong> 💡 {html.escape(item['project'])}</p>
                </div>""",
                    unsafe_allow_html=True,
                )
        else:
            st.success("🎉 No missing skills detected! Focus on mock interviews and ATS bullet refinement.")

        # Top Ranked Job Matches
        st.markdown("### 💼 Top Ranked Job Matches (Naukri & LinkedIn Database)")
        for idx, job in enumerate(ranked_jobs[:5], start=1):
            with st.expander(
                f"#{idx} {job['job_title']} at {job['company']} — Overall Match: {job['overall_match_percentage']}%",
                expanded=(idx == 1),
            ):
                jc1, jc2, jc3 = st.columns(3)
                with jc1:
                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Experience:** {job['experience']}")
                with jc2:
                    st.write(f"**Location:** {job['location']}")
                    st.write(f"**Category:** {job['role_category']}")
                with jc3:
                    st.write(f"**Skill Overlap:** {job['skill_match_percentage']}%")
                    st.write(f"**TF-IDF / LSA:** {job['tfidf_similarity_percentage']}% / {job['semantic_similarity_percentage']}%")

                st.markdown(f"**Job Description:** {job['description']}")
                st.markdown(f"**Required Skills:** `{job['required_skills']}`")
                job_matched_str = ", ".join(job["matched_skills"]) if job["matched_skills"] else "None"
                job_missing_str = ", ".join(job["missing_skills"]) if job["missing_skills"] else "None"
                st.markdown(f"**Matched:** :green[{job_matched_str}]")
                st.markdown(f"**To Learn:** :red[{job_missing_str}]")

        # Downloadable Report
        st.markdown("---")
        report_lines = [
            "=" * 72,
            "VIDYAVARDHAKA COLLEGE OF ENGINEERING (VVCE), MYSURU",
            "Department of Computer Science & Engineering (AI & ML)",
            "PLACEMENT READINESS & SKILL GAP ANALYSIS REPORT",
            "=" * 72,
            f"Candidate Name: {meta['name']}",
            f"Email: {meta['email']} | Phone: {meta['phone']}",
            f"Branch: {selected_branch} | Target Role: {target_role}",
            "",
            "ANALYSIS SCORES:",
            f"- Overall Role Match: {match_details['overall_match_percentage']}%",
            f"- Skills Taxonomy Overlap: {match_details['skill_match_percentage']}%",
            f"- TF-IDF Similarity: {match_details['tfidf_similarity_percentage']}%",
            f"- LSA Semantic Match: {match_details['semantic_similarity_percentage']}%",
            f"- ML Placement Probability: {round(readiness_prob * 100, 1)}%",
            f"- Predicted Company Tier: {predicted_tier_label}",
            f"- ATS Resume Score: {ats_report['ats_score']} / 100",
            "",
            f"MATCHED SKILLS ({len(match_details['matched_skills'])}): {', '.join(match_details['matched_skills'])}",
            f"MISSING SKILLS ({len(match_details['missing_skills'])}): {', '.join(match_details['missing_skills'])}",
            "",
            "RECOMMENDED LEARNING ROADMAP:",
        ]
        for idx, item in enumerate(roadmap_items, start=1):
            report_lines.append(
                f"\n{idx}. {item['skill']} ({item['stage']}, ~{item['estimated_hours']} hrs)\n"
                f"   - Topics: {', '.join(item['topics'])}\n"
                f"   - Resource: {item['resource']}\n"
                f"   - Project: {item['project']}"
            )
        report_lines.append("\n" + "=" * 72)

        st.download_button(
            label="📥 Download Placement Readiness Report (TXT)",
            data="\n".join(report_lines),
            file_name=f"VVCE_Placement_Report_{meta['name'].replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )


# ==============================================================================
# TAB 2: ATS RESUME OPTIMIZER
# ==============================================================================
elif menu == "📝 ATS Resume Optimizer":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>ATS Score & Resume Optimizer:</strong> Evaluates formatting, section completeness, strong engineering action verbs,
        and quantifiable project metrics so resumes pass automated recruiter Applicant Tracking Systems (ATS).
    </div>
    """,
        unsafe_allow_html=True,
    )

    resume_text, parse_error = get_resume_input_widget("ats")

    if st.button("🔍 Run ATS Resume Audit", type="primary"):
        if parse_error:
            st.error(parse_error)
        elif not resume_text:
            st.warning("Please upload, select, or paste resume text first.")
        else:
            with st.spinner("Auditing ATS structure, verbs, and measurable metrics..."):
                meta = extract_candidate_metadata(resume_text)
                skills = extract_skills_from_text(resume_text)
                ats = analyze_ats_resume(resume_text, skills, meta)

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.metric("ATS Score", f"{ats['ats_score']} / 100")
            with c2:
                st.metric("Word Count", ats["word_count"])
            with c3:
                st.metric("Action Verbs Found", len(ats["action_verbs_found"]))
            with c4:
                st.metric("Quantified Metrics", ats["quantifiable_metrics_count"])

            st.progress(ats["ats_score"] / 100)

            col_s, col_i = st.columns(2)
            with col_s:
                st.subheader("✅ Section Completeness")
                for sec, present in ats["section_checks"].items():
                    if present:
                        st.success(f"✓ {sec}")
                    else:
                        st.error(f"✗ Missing: {sec}")

                st.subheader("💪 Detected Strengths")
                if ats["strengths"]:
                    for s_item in ats["strengths"]:
                        st.write(f"- {s_item}")
                else:
                    st.info("Add contact links, metrics, and strong verbs to build resume strengths.")

            with col_i:
                st.subheader("🛠️ Priority Improvements")
                if ats["improvements"]:
                    for imp in ats["improvements"]:
                        st.warning(f"• {imp}")
                else:
                    st.success("Great job! No major ATS gaps detected.")

                st.subheader("✍️ Bullet-Point Optimization Tips")
                for tip in ats["bullet_suggestions"]:
                    st.info(tip)


# ==============================================================================
# TAB 3: PLACEMENT CELL BATCH ANALYTICS
# ==============================================================================
elif menu == "📊 Placement Cell Batch Analytics":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>VVCE Placement Cell Batch Analytics:</strong> Analyze batch-wide readiness using simulated multi-branch data
        or upload a real department CSV file (<code>Name, Skills</code> required; <code>USN, Branch, CGPA, Target Role</code> optional).
    </div>
    """,
        unsafe_allow_html=True,
    )

    data_mode = st.radio(
        "Batch Data Source:",
        ["Demo Batch Dataset (VVCE Students)", "Upload Student Batch CSV"],
        horizontal=True,
    )

    batch_df = pd.DataFrame()
    if data_mode == "Demo Batch Dataset (VVCE Students)":
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            batch_branch = st.selectbox("Filter Demo Batch by Branch:", BRANCH_OPTIONS)
        with b_col2:
            batch_size = st.slider("Number of Students:", min_value=20, max_value=120, value=60, step=10)
        batch_df = generate_sample_batch_data(n_students=batch_size, branch=batch_branch)
    else:
        sample_csv = "USN,Name,Branch,CGPA,Target Role,Skills\n4VV25CI414,Sanjana B R,CSE (AI & ML),8.6,Machine Learning Engineer,\"Python, Scikit-learn, Pandas, SQL, Git\"\n4VV25CI409,Namith N,CSE (AI & ML),8.2,Data Analyst Intern / Associate,\"SQL, Power BI, Python, Excel, Tableau\"\n"
        st.download_button(
            "📄 Download Sample Batch CSV Template",
            data=sample_csv,
            file_name="vvce_batch_template.csv",
            mime="text/csv",
        )
        uploaded_csv = st.file_uploader("Upload Batch Student CSV", type=["csv"])
        if uploaded_csv is not None:
            batch_df, csv_err = validate_and_load_batch_csv(uploaded_csv)
            if csv_err:
                st.error(csv_err)
                batch_df = pd.DataFrame()

    if not batch_df.empty:
        batch_stats = compute_batch_statistics(batch_df)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(
                f"""<div class="metric-card"><div class="metric-value">{batch_stats['total_students']}</div>
                <div class="metric-label">Students Evaluated</div></div>""",
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""<div class="metric-card"><div class="metric-value">{batch_stats['average_readiness']}%</div>
                <div class="metric-label">Batch Avg Readiness</div></div>""",
                unsafe_allow_html=True,
            )
        with c3:
            ready_pct = round(
                (batch_stats["status_counts"].get("Ready for Placement", 0) / batch_stats["total_students"]) * 100, 1
            )
            st.markdown(
                f"""<div class="metric-card"><div class="metric-value" style="color: #166534;">{ready_pct}%</div>
                <div class="metric-label">Placement Ready</div></div>""",
                unsafe_allow_html=True,
            )
        with c4:
            prep_pct = round(
                (batch_stats["status_counts"].get("Needs Preparation", 0) / batch_stats["total_students"]) * 100, 1
            )
            st.markdown(
                f"""<div class="metric-card"><div class="metric-value" style="color: #991b1b;">{prep_pct}%</div>
                <div class="metric-label">Needs Training</div></div>""",
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        col_g1, col_g2 = st.columns([1.2, 0.8])

        with col_g1:
            st.subheader("🚨 Top 10 Batch-Wide Skill Deficits")
            gap_df = pd.DataFrame(batch_stats["batch_skill_gaps"][:10])
            fig_bar = px.bar(
                gap_df,
                x="Deficit Rate (%)",
                y="Skill",
                orientation="h",
                text="Deficit Rate (%)",
                color="Deficit Rate (%)",
                color_continuous_scale="Reds",
                title="Percentage of Batch Lacking Crucial Industry Skills",
            )
            fig_bar.update_layout(yaxis=dict(autorange="reversed"), height=380)
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_g2:
            st.subheader("🎯 Target Role Distribution")
            role_df = pd.DataFrame(list(batch_stats["role_counts"].items()), columns=["Role", "Student Count"])
            fig_pie = px.pie(
                role_df,
                names="Role",
                values="Student Count",
                title="Target Roles Across Batch",
                hole=0.4,
            )
            fig_pie.update_layout(height=380)
            st.plotly_chart(fig_pie, use_container_width=True)

        top_deficits = [item["Skill"] for item in batch_stats["batch_skill_gaps"][:3]]
        if len(top_deficits) >= 2:
            st.info(
                f"**Placement Cell Action Plan:** Most students lack **{top_deficits[0]}** and **{top_deficits[1]}**. "
                "Scheduling a 3-day department hands-on workshop is recommended."
            )

        st.subheader("📋 Student Batch Records")
        status_filter = st.multiselect(
            "Filter by Placement Status:",
            ["Ready for Placement", "Moderately Ready", "Needs Preparation"],
            default=["Ready for Placement", "Moderately Ready", "Needs Preparation"],
        )
        filtered_batch = batch_df[batch_df["Placement Status"].isin(status_filter)]
        st.dataframe(filtered_batch, use_container_width=True)
        st.download_button(
            "📥 Export Filtered Batch Analytics (CSV)",
            data=filtered_batch.to_csv(index=False),
            file_name="vvce_batch_readiness_report.csv",
            mime="text/csv",
        )


# ==============================================================================
# TAB 4: MACHINE LEARNING MODELS & EVALUATION
# ==============================================================================
elif menu == "🧠 ML Models & Evaluation":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>Machine Learning Comparative Evaluation:</strong> Compares Logistic Regression, Decision Tree, and Random Forest
        for binary placement readiness plus our Multi-Tier Company Classification model.
    </div>
    """,
        unsafe_allow_html=True,
    )

    if not ml_metrics:
        st.warning("ML metrics file not found. Click below to train models.")
        if st.button("Train Models Now"):
            load_ml_artifacts.clear()
            train_and_evaluate_models()
            st.rerun()
    else:
        best_name = ml_metrics.get("best_model_name", "Logistic Regression")
        tier_metrics = ml_metrics.get("tier_metrics", {})
        c_top1, c_top2 = st.columns(2)
        with c_top1:
            st.success(f"🏆 **Selected Binary Readiness Model:** {best_name}")
        with c_top2:
            st.info(
                f"🏢 **Multi-Tier Company Classifier:** Accuracy **{tier_metrics.get('accuracy', 'N/A')}%** | "
                f"Weighted F1 **{tier_metrics.get('weighted_f1', 'N/A')}%**"
            )

        metrics_data = [
            {
                "Model Algorithm": model_name,
                "Accuracy (%)": m_dict["accuracy"],
                "Precision (%)": m_dict["precision"],
                "Recall (%)": m_dict["recall"],
                "F1-Score (%)": m_dict["f1_score"],
            }
            for model_name, m_dict in ml_metrics["metrics"].items()
        ]
        st.subheader("📊 Comparative Binary Model Performance (80-20 Stratified Split)")
        st.table(pd.DataFrame(metrics_data))

        col_cm1, col_cm2 = st.columns(2)
        with col_cm1:
            st.subheader(f"🧩 Confusion Matrix: {best_name}")
            cm = ml_metrics["metrics"][best_name]["confusion_matrix"]
            cm_labels = ["Needs Prep (0)", "Ready (1)"]
            fig_cm = px.imshow(
                cm,
                text_auto=True,
                x=cm_labels,
                y=cm_labels,
                labels=dict(x="Predicted Label", y="Actual Ground Truth", color="Count"),
                color_continuous_scale="Blues",
            )
            fig_cm.update_layout(height=350)
            st.plotly_chart(fig_cm, use_container_width=True)

        with col_cm2:
            st.subheader("🎯 9 Model Input Features")
            st.markdown(
                """
            1. `skill_match_pct`: Overall job role match score
            2. `tfidf_sim_pct`: Cosine similarity between resume & JD
            3. `cgpa`: Current academic CGPA (0–10)
            4. `projects_count`: Number of technical projects built
            5. `internships_count`: Industry internships completed
            6. `total_skills_count`: Breadth of standardized skills
            7. `certifications_count`: Verified technical certifications
            8. `aptitude_score`: Quantitative & logical mock score (%)
            9. `coding_score`: DSA & programming test score (%)
            """
            )


# ==============================================================================
# TAB 5: INDUSTRY JOB DATABASE
# ==============================================================================
elif menu == "💼 Industry Job Database":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>Cleaned Job Database (Naukri & LinkedIn):</strong> Persisted in SQLite (<code>database/jobs.db</code>) with CSV backup.
        Search across branches, add new campus openings, or remove outdated listings.
    </div>
    """,
        unsafe_allow_html=True,
    )

    f_col1, f_col2, f_col3 = st.columns([1.2, 1, 1])
    with f_col1:
        search_query = st.text_input("Search by Role, Company, or Skill:", placeholder="e.g. Python, Amazon, VLSI...")
    with f_col2:
        cat_filter = st.selectbox("Role Category:", ["All"] + sorted(jobs_df["role_category"].unique().tolist()))
    with f_col3:
        source_filter = st.selectbox("Source Platform:", ["All"] + sorted(jobs_df["source"].unique().tolist()))

    display_df = jobs_df.copy()
    if cat_filter != "All":
        display_df = display_df[display_df["role_category"] == cat_filter]
    if source_filter != "All":
        display_df = display_df[display_df["source"] == source_filter]
    if search_query.strip():
        q = search_query.strip().lower()
        mask = (
            display_df["job_title"].str.lower().str.contains(q, na=False)
            | display_df["company"].str.lower().str.contains(q, na=False)
            | display_df["skills"].str.lower().str.contains(q, na=False)
        )
        display_df = display_df[mask]

    st.caption(f"Showing {len(display_df)} of {len(jobs_df)} job postings.")
    st.dataframe(
        display_df[["id", "job_title", "company", "experience", "location", "skills", "role_category", "source"]],
        use_container_width=True,
    )

    st.download_button(
        "📥 Download Job Database (CSV)",
        data=display_df.to_csv(index=False),
        file_name="vvce_industry_jobs.csv",
        mime="text/csv",
    )

    col_add, col_del = st.columns([1.4, 0.6])
    with col_add:
        with st.expander("➕ Add New Job Requirement"):
            with st.form("add_job_form"):
                new_title = st.text_input("Job Title*", placeholder="e.g. Junior AI Engineer")
                new_company = st.text_input("Company Name*", placeholder="e.g. Microsoft")
                new_exp = st.text_input("Experience Level", "0-1 Years")
                new_loc = st.text_input("Location", "Bengaluru")
                new_skills = st.text_input("Required Skills (Comma separated)*", placeholder="Python, PyTorch, Azure, Git")
                new_cat = st.selectbox(
                    "Role Category",
                    ["Machine Learning", "Data Science", "Data Analytics", "Software Engineering", "Web Development", "Cloud & DevOps", "Cybersecurity", "Embedded & IoT"],
                )
                new_source = st.selectbox("Source", ["Campus Placement Cell", "Naukri", "LinkedIn"])
                new_desc = st.text_area("Job Description", "Entry-level engineering role.")

                if st.form_submit_button("Save Job to Database"):
                    ok, msg = add_job(new_title, new_company, new_exp, new_loc, new_skills, new_desc, new_cat, new_source)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    with col_del:
        with st.expander("🗑️ Delete a Job"):
            if not jobs_df.empty:
                job_choices = {f"#{row['id']} - {row['job_title']} ({row['company']})": row["id"] for _, row in jobs_df.iterrows()}
                chosen_label = st.selectbox("Select job to delete:", list(job_choices.keys()))
                if st.button("Delete Selected Job"):
                    ok, msg = delete_job(job_choices[chosen_label])
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)


# ==============================================================================
# TAB 6: FINAL REVIEW-3 & TEAM GUIDE
# ==============================================================================
elif menu == "🎓 Final Review-3 & Team Guide":
    st.markdown(
        """
    <div class="sub-banner">
        <strong>Vidyavardhaka College of Engineering — Mini-Project Review-3 (Final Review):</strong>
        Complete documentation of implemented modules, tools/frameworks deployed, individual contributions, and viva preparation.
    </div>
    """,
        unsafe_allow_html=True,
    )

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("👥 Team & Contributions")
        st.markdown(
            """
        | Member | USN | Core Responsibilities |
        |---|---|---|
        | **Sanjana B R** | `4VV25CI414` | **NLP, Parsing & ATS Lead:** PDF/DOCX/TXT extraction, ESCO/O*NET multi-branch taxonomy, and ATS Resume Optimizer. |
        | **Namith N** | `4VV25CI409` | **Database & Matching Lead:** SQLite Naukri/LinkedIn job repository with CRUD, TF-IDF + LSA semantic matching, and job ranking. |
        | **Rohith S** | `4VV25CI412` | **ML & Dashboard Lead:** Binary & Multi-Tier ML predictors, Streamlit UI, Plotly visualizations, and Placement Cell batch analytics. |
        """
        )

    with col_t2:
        st.subheader("🛠️ Tools & Frameworks Deployed")
        st.markdown(
            """
        - **Language & Web Framework:** Python 3.12, Streamlit
        - **Database:** SQLite3 (`jobs.db`) + CSV export
        - **NLP & Semantic Matching:** TF-IDF, Cosine Similarity, LSA (`TruncatedSVD`), ESCO/O*NET Taxonomy
        - **Machine Learning:** Scikit-learn Pipelines (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`)
        - **Document Extraction:** `pdfplumber`, `python-docx`
        - **Visualization:** Plotly Express & Graph Objects
        """
        )

    st.markdown("---")
    st.subheader("🎯 Final Review Viva Q&A")

    with st.expander("Q1: Why combine TF-IDF, LSA Semantic Similarity, and ESCO/O*NET Skill Matching?"):
        st.write(
            "ESCO/O*NET standardization resolves exact alias variations (e.g., 'Python3' -> 'Python'). "
            "TF-IDF weights rare technical terms higher than generic prose, and LSA (TruncatedSVD) captures latent semantic relationships across job descriptions without heavy deep-learning server overhead."
        )

    with st.expander("Q2: What was added after Review-2 for the Final 100% implementation?"):
        st.write(
            "1) ATS Resume Score & Bullet Optimizer, 2) Multi-Tier Company Readiness prediction (Tier-1 Dream, Tier-2 Core, Tier-3 Service) incorporating aptitude & coding scores, "
            "3) LSA semantic matching, 4) Multi-branch support (AIML, CSE, ISE, ECE), 5) Placement Cell CSV upload/export, and 6) Full SQLite CRUD with input validation."
        )

    with st.expander("Q3: How does the Placement Cell Batch Analytics tab help VVCE?"):
        st.write(
            "Placement officers and faculty mentors can upload a batch CSV to instantly identify the top missing industry skills across the class and export filtered readiness reports."
        )

    st.success("✅ **100% Final Implementation Complete:** All modules verified and ready for Review-3 evaluation.")
