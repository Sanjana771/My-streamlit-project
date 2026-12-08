# AI-Powered Placement Readiness & Skill Gap Analyzer

**Department of Computer Science & Engineering (Artificial Intelligence & Machine Learning)**  
**Vidyavardhaka College of Engineering (VVCE), Mysuru**  
*Autonomous Institute, Affiliated to VTU, Belagavi | Approved by AICTE | Accredited by NBA & NAAC 'A' Grade*

Live Demo: https://my-app-project-hhzxv3u6h99zgqzlkzd9so.streamlit.app/

---

## Project Overview
Campus placements are one of the most important milestones for engineering undergraduates, yet students often prepare without knowing how their current skills compare against real industry job requirements. Manual resume reviews by faculty mentors and the placement cell are also time-consuming.

**AI-Powered Placement Readiness & Skill Gap Analyzer** automates resume screening, skill gap detection, ATS quality auditing, job matching, placement tier prediction, and learning roadmap generation in one interactive Streamlit web application.

---

## Key Features
1. **Multi-Format Resume Parsing:** Extracts text and candidate contact metadata from **PDF**, **DOCX**, and **TXT** resumes, with clear error handling for empty, invalid, or scanned files.
2. **NLP Skill Extraction & ESCO/O\*NET Taxonomy:** Standardizes skill aliases (e.g., `Python3` -> `Python`, `sklearn` -> `Scikit-learn`) across 6 technical domains and prevents single-letter false positives.
3. **Hybrid Job Matching (Overlap + TF-IDF + LSA):** Ranks 18 industry roles from Naukri/LinkedIn datasets stored in SQLite (`jobs.db`) using skill overlap, TF-IDF cosine similarity, and lightweight LSA (`TruncatedSVD`) semantic matching.
4. **Binary & Multi-Tier ML Readiness Prediction:** Uses Scikit-learn Pipelines (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`) plus a Multi-Tier Company Classifier predicting eligibility across **Tier-1 Dream (>10 LPA)**, **Tier-2 Core (6–10 LPA)**, and **Tier-3 Service (3.5–5 LPA)** roles using academics, skills, aptitude, and coding scores.
5. **ATS Resume Optimizer:** Scores resumes (0–100) on contact info, essential sections, strong action verbs, quantifiable metrics, and word length, with concrete improvement suggestions.
6. **Multi-Branch Support:** Supports **CSE (AI & ML)**, **CSE**, **ISE**, and **ECE** tracks with tailored role filtering.
7. **Personalized Learning Roadmap:** Orders missing skills from foundational to advanced with topics, free resources, estimated study hours, and portfolio mini-projects.
8. **Placement Cell Batch Analytics:** Allows faculty and placement officers to inspect batch-wide skill deficits via demo batches or uploaded student CSVs and export filtered reports.

---

## Tech Stack
- **Language:** Python 3.12
- **Frontend:** Streamlit (`streamlit==1.32.0`), Custom CSS, Plotly (`plotly==5.22.0`)
- **NLP & Matching:** Scikit-learn `TfidfVectorizer`, `TruncatedSVD` (LSA), `cosine_similarity`, RegEx + ESCO/O\*NET dictionary
- **Machine Learning:** Scikit-learn (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`, `StandardScaler`)
- **Document Parsing:** `pdfplumber==0.11.10`, `python-docx==1.2.0`
- **Database & Data:** SQLite3 (`database/jobs.db`), CSV (`database/jobs_dataset.csv`), Pandas, NumPy

---

## Project Structure
```text
placement-readiness-analyzer/
├── app.py                         # Main Streamlit web application
├── requirements.txt               # Pinned dependencies for Streamlit Cloud
├── test_system.py                 # Automated end-to-end verification tests
├── run.bat                        # Windows one-click launcher
├── README.md                      # Project overview and setup guide
├── database/
│   ├── db_setup.py                # SQLite schema, seeding, and CRUD helpers
│   ├── jobs.db                    # SQLite job postings database
│   └── jobs_dataset.csv           # CSV backup of job postings
├── models/
│   ├── train_readiness_model.py   # Binary & Multi-Tier ML training pipeline
│   ├── readiness_model.pkl        # Serialized ML models
│   └── model_metrics.json         # Evaluation metrics & confusion matrices
├── modules/
│   ├── resume_parser.py           # PDF/DOCX/TXT extraction & metadata parser
│   ├── skill_taxonomy.py          # ESCO/O*NET skill mapping & branch filters
│   ├── nlp_extractor.py           # Text cleaning & standardized skill extraction
│   ├── matcher.py                 # Skill overlap, TF-IDF & LSA matching engine
│   ├── ats_analyzer.py            # ATS score & bullet-point audit
│   ├── roadmap_generator.py       # Step-by-step upskilling roadmap builder
│   └── batch_analyzer.py          # Batch CSV loader & placement cell analytics
├── data/
│   ├── placement_training_data.csv
│   └── sample_resumes/
└── docs/
    ├── module_explanation.md      # Simple explanation of every file/module
    ├── demo_script.md             # 5-minute Final Review demonstration script
    ├── viva_questions.md          # 15 likely viva questions with short answers
    └── contribution.md            # Individual contribution template
```

---

## Setup & How to Run Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database & Train ML Models (Optional — Pre-built & Auto-Recovers)
```bash
python database/db_setup.py
python models/train_readiness_model.py
```

### 3. Run the Streamlit Application
```bash
streamlit run app.py
```
*(On Windows with Anaconda, you can also double-click `run.bat` or run `"C:\ProgramData\anaconda3\python.exe" -m streamlit run app.py`.)*

### 4. Run Automated Tests
```bash
python test_system.py
```

---

## Team Members (5th Semester CSE - AI & ML, VVCE)
- **Sanjana B R** (`4VV25CI414`)
- **Namith N** (`4VV25CI409`)
- **Rohith S** (`4VV25CI412`)
