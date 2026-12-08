# Roadmap for the Next 50% Implementation (Final Review & Submission)
**Department of CSE (Artificial Intelligence & Machine Learning)**  
**Vidyavardhaka College of Engineering (VVCE), Mysuru**  

---

## 📊 Phase-Wise Progress Comparison

| Parameter | Current 50% Completed (Review-2) | Next 50% Scope (Final Review / Review-3) |
|---|---|---|
| **Text Extraction** | PDF, DOCX, TXT parsing using `pdfplumber` & `python-docx` | OCR Support for scanned image resumes using Tesseract OCR |
| **Skill Matching** | TF-IDF Vectorizer + Cosine Similarity + ESCO/O*NET taxonomy | Semantic Embeddings using **Sentence-BERT (SBERT)** & Vector DB |
| **Job Database** | Static cleaned dataset in SQLite (15+ curated roles) | **Live Job Feed Integration** (Scraping/APIs from LinkedIn & Naukri) |
| **Readiness ML Model** | Binary Classification (Ready vs Needs Preparation) | **Multi-Class Salary Tier Prediction** (Dream >10 LPA, Core 6-10 LPA, Mass) |
| **Career Feedback** | Missing skills list & static learning roadmap | **AI Resume Optimizer & ATS Score Checker** (Auto-rephrase bullet points) |
| **System Scope** | Single department (AIML 5th Sem) | **Multi-Branch Support** (CSE, ISE, ECE) with Role-Based Authentication |

---

## 🚀 The 5 Key Modules for the Next 50%

### Module 1: Semantic Matching using Sentence-BERT (SBERT)
- **Current:** TF-IDF checks word frequencies and n-grams.
- **Next 50%:** Integrate pre-trained `all-MiniLM-L6-v2` transformer models to perform dense semantic embeddings. 
- **Advantage:** Recognizes conceptual equivalence (e.g., *"fine-tuning LLMs with LoRA"* semantically matches *"Generative AI and Model Optimization"* even if exact keywords differ).

### Module 2: AI Resume ATS Checker & Actionable Bullet Point Enhancer
- Analyzes resume formatting, readability, and ATS (Applicant Tracking System) parse-rate score (0-100).
- Suggests action-verb replacements for project descriptions (e.g., transforming *"worked on a machine learning model"* into *"Engineered a Random Forest classifier achieving 92% precision on real-world medical data"*).

### Module 3: Live Job Market Data Integration
- Build automated scrapers and API connectors for active campus hiring alerts from LinkedIn, Naukri, and Internshala.
- Dynamic weekly SQLite updates of trending keywords and newly emerging technologies (e.g., LangChain, Agentic AI).

### Module 4: Multi-Branch Expansion & Secure Role-Based Portals
- Extend taxonomy beyond AIML to **CSE (Cloud/Systems)**, **ISE (Cybersecurity/DevOps)**, and **ECE (Embedded/VLSI)**.
- Implement role-based login:
  - **Student Portal:** Upload resume, track readiness over semesters.
  - **Faculty Mentor Portal:** Monitor assigned student mentee progress.
  - **Placement Officer (TPO) Portal:** Export department readiness reports to Excel/PDF.

### Module 5: Soft-Skills, Aptitude & Multi-Tier Placement Prediction
- Incorporate aptitude test score inputs and GitHub commit frequency into candidate evaluation.
- Train multi-class classifier predicting placement probability across company tiers:
  - **Tier 1 (Dream Companies > 10 LPA)**
  - **Tier 2 (Core Tech 6 - 10 LPA)**
  - **Tier 3 (Service / Mass Recruiters 3.5 - 5 LPA)**

---

## 👥 Work Breakdown for Next 50% (You & Namith)

| Team Member | Module Ownership for Next 50% |
|---|---|
| **You** | • Sentence-BERT (SBERT) dense embedding pipeline integration<br>• ATS Resume Optimization & AI suggestion generator<br>• Multi-branch taxonomy expansion (CSE / ISE / ECE) |
| **Namith N** | • Automated Live Job Scraping / API connectors<br>• Multi-tier ML salary classification model training<br>• Role-based authentication & database migration |
