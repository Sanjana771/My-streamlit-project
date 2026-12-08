# Module-by-Module Explanation (Simple Guide)

This document explains what every file and folder in the **AI-Powered Placement Readiness & Skill Gap Analyzer** project does in plain, easy-to-remember language for your Final Review.

---

## 1. Main Application & Setup Files

- **`app.py`**:
  - This is the main Streamlit web application. It builds the sidebar navigation, VVCE banner, all 6 dashboard pages, input sliders, Plotly charts, and downloadable reports.
  - It connects all backend modules together and includes error checks and automatic ML model recovery if model files are missing.
- **`requirements.txt`**:
  - Lists the exact pinned Python package versions (`streamlit`, `scikit-learn`, `pandas`, `numpy`, `plotly`, `pdfplumber`, `python-docx`) so Streamlit Cloud installs the exact environment cleanly.
- **`test_system.py`**:
  - Runs automated end-to-end tests on every module (database CRUD, PDF/DOCX/TXT error handling, NLP extraction, TF-IDF + LSA matching, ATS scoring, ML models, roadmap, and batch CSV validation).
- **`run.bat`**:
  - A Windows shortcut script that detects Anaconda/system Python and launches `streamlit run app.py` with one click.

---

## 2. `modules/` — Core AI, NLP, and Analytics Modules

- **`modules/resume_parser.py`**:
  - Reads uploaded **PDF** (`pdfplumber`), **DOCX** (`python-docx`), and **TXT** resumes and extracts clean plain text.
  - Rejects empty files, unsupported `.doc` files, or scanned image PDFs with helpful messages.
  - Extracts candidate metadata such as name, email, phone number, VTU USN, and CGPA using regular expressions.
- **`modules/skill_taxonomy.py`**:
  - Acts like a skill dictionary inspired by **ESCO** and **O\*NET** standards.
  - Converts different spellings of the same skill into one standard name (for example, `"python3"` and `"py"` become `"Python"`, `"sklearn"` becomes `"Scikit-learn"`).
  - Organizes skills into 6 technical categories and maps engineering branches (**CSE AI & ML**, **CSE**, **ISE**, **ECE**) to relevant job categories.
- **`modules/nlp_extractor.py`**:
  - Cleans raw resume text (removes URLs, emails, extra spaces), filters stop words, and scans longest phrases first (so `"Machine Learning"` is matched before `"ML"`).
  - Uses case-sensitive checks for single-letter skills like `C` and `R` to prevent false matches on normal English text.
- **`modules/matcher.py`**:
  - Compares a student's resume against jobs in the database using three signals:
    1. **Skill Overlap (55%)**: exact percentage of required job skills found in the student's resume.
    2. **TF-IDF Cosine Similarity (25%)**: compares important technical words between the resume and job description.
    3. **LSA Semantic Similarity (20%)**: uses `TruncatedSVD` to understand related concepts across job descriptions.
  - Ranks all jobs from highest to lowest match percentage.
- **`modules/ats_analyzer.py`**:
  - Audits the resume like a recruiter's Applicant Tracking System (ATS) and gives a score out of **100**.
  - Checks contact links (email, phone, GitHub/LinkedIn), 5 standard resume sections, strong engineering action verbs, quantifiable numbers/percentages, and word count.
- **`modules/roadmap_generator.py`**:
  - Takes the student's **missing skills** and builds an ordered step-by-step study plan (foundations first, advanced topics later).
  - Provides core topics, recommended free resources, estimated hours, and a hands-on mini-project for each missing skill.
- **`modules/batch_analyzer.py`**:
  - Powers the **Placement Cell Batch Analytics** tab.
  - Generates multi-branch demo batch data or validates a real uploaded student CSV file, calculates average readiness, and finds the top missing skills across the entire class.

---

## 3. `database/` — Job Data Storage

- **`database/db_setup.py`**:
  - Creates the SQLite database (`jobs.db`) and seeds 18 cleaned industry job postings (Naukri/LinkedIn style) across AIML, CSE, ISE, and ECE roles.
  - Provides safe functions (`add_job`, `delete_job`, `get_all_jobs`) and keeps `jobs_dataset.csv` synchronized automatically.
- **`database/jobs.db`** & **`database/jobs_dataset.csv`**:
  - Persistent SQLite database file and CSV backup of all job postings.

---

## 4. `models/` — Machine Learning Training & Artifacts

- **`models/train_readiness_model.py`**:
  - Generates 1,200 realistic student placement records (`data/placement_training_data.csv`) with 9 features (match score, TF-IDF similarity, CGPA, projects, internships, skill count, certifications, aptitude score, coding score).
  - Trains and compares **Logistic Regression**, **Decision Tree**, and **Random Forest** for binary placement readiness, plus a **Multi-Tier Company Classifier** (Tier-1 Dream >10 LPA, Tier-2 Core 6–10 LPA, Tier-3 Service 3.5–5 LPA).
- **`models/readiness_model.pkl`** & **`models/model_metrics.json`**:
  - Saved Scikit-learn Pipelines and evaluation metrics (Accuracy, Precision, Recall, F1-Score, Confusion Matrix).
