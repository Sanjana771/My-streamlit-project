# 5-Minute Final Review (Review-3) Demonstration Script

**Project:** AI-Powered Placement Readiness & Skill Gap Analyzer  
**Department:** CSE (Artificial Intelligence & Machine Learning), VVCE, Mysuru  
**Live App:** `https://my-app-project-hhzxv3u6h99zgqzlkzd9so.streamlit.app/`

---

## Pre-Demo Preparation (30 Seconds Before Starting)
1. Open the deployed Streamlit URL (or run `streamlit run app.py` locally).
2. Keep one sample PDF/DOCX resume ready on your Desktop in case a panelist asks to test a real file upload.
3. Start on **Tab 1: `🎯 Student Skill Gap & Readiness`**.

---

## Minute 0:00 – 0:45 | Introduction, Problem & Tech Stack
**What to Say:**
> *"Good morning/afternoon respected guides and reviewers. Our 5th-semester mini-project is **AI-Powered Placement Readiness & Skill Gap Analyzer**.*
>
> *Engineering students often prepare for placements without knowing which exact skills recruiters look for, while mentors and the placement cell spend hours reviewing resumes manually. Our web application solves both problems.*
>
> *For our **Tech Stack**, the frontend is built with **Streamlit** and **Plotly** charts, and the backend runs on **Python** using **pdfplumber** and **python-docx** for parsing, **Scikit-learn** for TF-IDF, LSA semantic matching, and ML classification, and **SQLite** for storing industry job postings."*

---

## Minute 0:45 – 2:15 | Module 1: Student Skill Gap, ATS & ML Readiness
**What to Click:**
1. Stay on **`🎯 Student Skill Gap & Readiness`**.
2. Select **"Pre-Loaded Team Resumes (1-Click Demo)"** (or upload a PDF resume to show live parsing).
3. Select Branch: **`CSE (AI & ML)`** and Target Role: **`Machine Learning Engineer`**.
4. Point to the academic, aptitude, and coding sliders (`CGPA`, `Projects`, `Aptitude Mock`, `Coding/DSA`).
5. Click **`🚀 Analyze Placement Readiness`**.

**What to Explain on Screen:**
- Point to the **5 top metric cards**: Overall Match, Skill Overlap, LSA Semantic Match, ML Readiness %, and ATS Resume Score.
- Point to the **Predicted Company Tier** banner (Tier-1 Dream / Tier-2 Core / Tier-3 Service).
- Scroll to **Matched Skills (Green)** vs **Missing Skills (Red)**:
  > *"Using our ESCO/O\*NET skill taxonomy, variants like Python3 or sklearn are standardized automatically so students aren't penalized for wording differences."*
- Show the **Gauge Chart** and **Radar Chart**, then scroll to the **Personalized Learning Roadmap** (ordered steps + mini-projects), **Top 5 Ranked Jobs**, and the **Download Report** button.

---

## Minute 2:15 – 3:00 | Module 2: ATS Resume Optimizer
**What to Click:**
1. Switch to **`📝 ATS Resume Optimizer`** in the sidebar.
2. Click **`🔍 Run ATS Resume Audit`**.

**What to Explain:**
> *"Here students get a dedicated 0–100 ATS score. It checks whether all 5 core resume sections exist, detects strong engineering action verbs, counts quantified achievements, and suggests how to rewrite weak project bullets."*

---

## Minute 3:00 – 3:50 | Module 3: Placement Cell Batch Analytics
**What to Click:**
1. Switch to **`📊 Placement Cell Batch Analytics`**.
2. Show the branch dropdown (`All Branches`, `CSE (AI & ML)`, `CSE`, `ISE`, `ECE`) and point out the **"Upload Student Batch CSV"** mode.

**What to Explain:**
> *"This module is built for the VVCE Placement Cell and HOD. They can inspect a batch or upload a real student CSV to immediately spot top missing industry skills across the class—like Docker or Cloud—and export filtered CSV reports."*

---

## Minute 3:50 – 4:35 | Module 4 & 5: ML Evaluation & SQLite Job Database
**What to Click:**
1. Switch to **`🧠 ML Models & Evaluation`**:
   - Show the **Logistic Regression vs Decision Tree vs Random Forest** metrics table (**98.33% accuracy, 99.11% F1-score**) and the **Confusion Matrix**.
   - Highlight the **Multi-Tier Company Classifier** (**86.25% accuracy**).
2. Switch to **`💼 Industry Job Database`**:
   - Filter by category/search, and briefly show the **Add New Job** / **Delete Job** controls backed by SQLite (`jobs.db`).

---

## Minute 4:35 – 5:00 | Summary & Individual Contributions
**What to Click:**
1. Switch to **`🎓 Final Review-3 & Team Guide`**.

**What to Say:**
> *"To summarize, all modules from our synopsis and Review-2 plan are 100% implemented, tested, and deployed live on Streamlit Cloud. We have clearly divided responsibilities across NLP/ATS parsing, SQLite/matching engine, and ML/UI analytics. Thank you—we are ready for your questions."*
