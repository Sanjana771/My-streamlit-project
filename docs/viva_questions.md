# 15 Likely Viva Questions & Short Answers

1. **What problem does your project solve?**  
   It helps engineering students see exactly which technical skills they are missing for a target job role, checks their ATS resume quality, predicts placement readiness, and gives the college placement cell batch-wide skill gap insights.

2. **Why did you choose Streamlit for the frontend?**  
   Streamlit lets us build an interactive, data-driven web app directly in Python with fast integration for Scikit-learn ML models and Plotly charts, without maintaining a separate JavaScript backend.

3. **How do you extract text from PDF and DOCX resumes?**  
   We use `pdfplumber` for text-based PDFs and `python-docx` for `.docx` paragraphs and tables. Our parser also validates file types and rejects empty, `.doc`, or scanned image-only PDFs with clear error messages.

4. **What is the role of the ESCO / O\*NET skill taxonomy?**  
   Resumes and job descriptions often write the same skill differently (for example, `Python3`, `py`, `Python Programming`). Our taxonomy maps all aliases to one canonical skill name so matching is fair and accurate.

5. **How did you avoid false skill matches like `"C"` or `"R"` in normal sentences?**  
   In `nlp_extractor.py`, longer multi-word phrases are matched first and masked out, while single-letter aliases (`C`, `R`) are matched case-sensitively in uppercase so words like `"grade c"` do not trigger false positives.

6. **How is the overall job match percentage calculated?**  
   It combines three scores: **55% standardized skill overlap**, **25% TF-IDF cosine similarity**, and **20% LSA semantic similarity**.

7. **Why use TF-IDF instead of simple keyword counting?**  
   Simple counting rewards long, repetitive resumes equally for every word. TF-IDF gives higher weight to rare, technical terms (like `PyTorch` or `Kubernetes`) and down-weights common words, while cosine similarity normalizes for document length.

8. **What is LSA (`TruncatedSVD`) and why did you use it?**  
   Latent Semantic Analysis (LSA) reduces high-dimensional TF-IDF matrices into dense semantic concepts using `TruncatedSVD`. It captures related terms across job descriptions while staying lightweight enough to deploy cleanly on Streamlit Cloud without heavy GPU/PyTorch models.

9. **Which Machine Learning algorithms did you train and compare?**  
   We trained and compared **Logistic Regression**, **Decision Tree**, and **Random Forest** inside Scikit-learn Pipelines on an 80-20 stratified split, evaluating Accuracy, Precision, Recall, F1-Score, and Confusion Matrix.

10. **What features does your ML readiness predictor use?**  
    It uses 9 features: overall skill match %, TF-IDF similarity %, CGPA, project count, internship count, total standardized skills, certification count, aptitude mock score, and coding/DSA score.

11. **What is the difference between your binary model and multi-tier model?**  
    The binary model predicts whether a student is *Placement Ready* vs *Needs Preparation* (**98.33% accuracy**). The multi-tier classifier predicts company tier eligibility: *Tier-1 Dream (>10 LPA)*, *Tier-2 Core (6–10 LPA)*, *Tier-3 Service (3.5–5 LPA)*, or *Upskill Required* (**86.25% accuracy**).

12. **What does the ATS Resume Optimizer check?**  
    It scores a resume from 0 to 100 across contact details (email, phone, GitHub/LinkedIn), 5 standard resume sections, strong engineering action verbs, quantifiable numbers/percentages, and ideal word length.

13. **How is the job database stored and managed?**  
    Job postings are stored in a local **SQLite** database (`database/jobs.db`) and automatically mirrored to `database/jobs_dataset.csv`, supporting search, filtering, adding, and deleting jobs directly from the UI.

14. **How does the Placement Cell Batch Analytics tab work?**  
    Faculty or placement officers can either inspect simulated multi-branch VVCE batches or upload a real student CSV file (`Name`, `Skills`, optional `CGPA`/`Branch`) to visualize batch skill deficits and export filtered CSV reports.

15. **How does this project align with UN Sustainable Development Goals (SDGs)?**  
    It supports **SDG 4 (Quality Education)** via personalized upskilling roadmaps, **SDG 8 (Decent Work & Economic Growth)** by aligning student skills with industry hiring, and **SDG 9 (Industry, Innovation & Infrastructure)** by applying AI/NLP to campus placement automation.
