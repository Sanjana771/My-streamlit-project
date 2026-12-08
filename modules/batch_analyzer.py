"""
Batch Placement Analyzer Module
Enables the VVCE Placement Cell, HOD, and Mentors to analyze batch-wide readiness
from generated demo data or an uploaded student batch CSV file.
"""

from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd


def generate_sample_batch_data(n_students: int = 60, branch: str = "All Branches") -> pd.DataFrame:
    """
    Generate a realistic batch dataset of VVCE 5th-semester students,
    filtered or tailored by branch when selected.
    """
    np.random.seed(42)
    base_names = [
        "Sanjana B R", "Namith N", "Rohith S", "Aditya Sharma", "Ananya Hegde",
        "Bhavana Gowda", "Chetan Kumar", "Darshan M", "Divya K", "Gagan Prasad",
        "Harshitha Rao", "Karthik V", "Kavya N", "Manoj K", "Meghana S",
        "Naveen Raj", "Nidhi Shetty", "Pooja Patil", "Prathiksha B", "Rahul Nayak",
        "Rakshith Gowda", "Sahana R", "Sanjay S", "Shashank M", "Sneha Joshi",
        "Suhas Bhat", "Tanvi Desai", "Varun Teja", "Vidya Sagar", "Yashaswini K",
    ]
    names = list(base_names)
    while len(names) < n_students:
        names.append(f"Student_{len(names) + 1}")
    names = names[:n_students]

    branch_codes = {"CSE (AI & ML)": "CI", "CSE": "CS", "ISE": "IS", "ECE": "EC"}
    if branch == "All Branches":
        branches = np.random.choice(["CSE (AI & ML)", "CSE", "ISE", "ECE"], size=n_students, p=[0.4, 0.25, 0.2, 0.15])
    else:
        branches = [branch] * n_students

    usns = [
        f"4VV25{branch_codes.get(branches[i], 'CI')}{401 + i:03d}"
        for i in range(n_students)
    ]

    role_pools = {
        "CSE (AI & ML)": ["Machine Learning Engineer", "Junior Data Scientist", "Data Analyst Intern / Associate", "AI & NLP Engineer"],
        "CSE": ["Software Development Engineer (SDE-1)", "Full Stack Developer (MERN)", "Python Developer", "DevOps & Cloud Engineer Associate"],
        "ISE": ["Full Stack Developer (MERN)", "Cybersecurity Analyst", "Backend Java Engineer", "DevOps & Cloud Engineer Associate"],
        "ECE": ["Embedded Systems & IoT Engineer", "VLSI & Signal Processing Engineer", "Systems Engineer (Campus Recruit)"],
    }

    skill_pools = {
        "CSE (AI & ML)": ["Python", "SQL", "Pandas", "NumPy", "Machine Learning", "Scikit-learn", "HTML", "CSS", "Git", "Power BI", "Data Structures & Algorithms", "DBMS"],
        "CSE": ["Java", "Python", "C++", "Data Structures & Algorithms", "SQL", "DBMS", "React.js", "Node.js", "Git", "Operating Systems", "Docker"],
        "ISE": ["Java", "Python", "JavaScript", "SQL", "React.js", "RESTful APIs", "Cybersecurity", "Linux", "Git", "DBMS", "Computer Networks"],
        "ECE": ["C", "C++", "Python", "Embedded Systems", "IoT", "MATLAB", "Verilog", "Linux", "Arduino / Microcontrollers", "Git"],
    }

    data = []
    for i in range(n_students):
        b = branches[i]
        cgpa = round(float(np.clip(np.random.normal(7.8, 0.88), 5.8, 9.8)), 2)
        target_role = str(np.random.choice(role_pools[b]))
        pool = skill_pools[b]
        k = int(np.random.randint(4, min(11, len(pool) + 1)))
        skills_held = np.random.choice(pool, size=k, replace=False).tolist()

        readiness = int(np.clip(35 + (cgpa - 6.0) * 10 + k * 4 + np.random.randint(-5, 6), 30, 96))
        status = (
            "Ready for Placement"
            if readiness >= 75
            else ("Moderately Ready" if readiness >= 55 else "Needs Preparation")
        )

        data.append(
            {
                "USN": usns[i],
                "Name": names[i],
                "Branch": b,
                "CGPA": cgpa,
                "Target Role": target_role,
                "Skills": ", ".join(skills_held),
                "Readiness Score (%)": readiness,
                "Placement Status": status,
            }
        )

    return pd.DataFrame(data)


def validate_and_load_batch_csv(uploaded_file) -> Tuple[pd.DataFrame, str]:
    """
    Load a user-uploaded batch CSV file, validate required columns,
    and compute Readiness Score / Placement Status if missing.
    """
    try:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        return pd.DataFrame(), f"Could not parse CSV file: {exc}"

    if df.empty:
        return pd.DataFrame(), "The uploaded CSV file has no rows."

    required = {"Name", "Skills"}
    missing_cols = required.difference(set(df.columns))
    if missing_cols:
        return pd.DataFrame(), f"CSV is missing required columns: {', '.join(sorted(missing_cols))}. Required: Name, Skills (optional: USN, Branch, CGPA, Target Role)."

    if "USN" not in df.columns:
        df["USN"] = [f"4VV25CI{401 + i:03d}" for i in range(len(df))]
    if "Branch" not in df.columns:
        df["Branch"] = "CSE (AI & ML)"
    if "CGPA" not in df.columns:
        df["CGPA"] = 7.5
    if "Target Role" not in df.columns:
        df["Target Role"] = "Software Development Engineer (SDE-1)"

    df["CGPA"] = pd.to_numeric(df["CGPA"], errors="coerce").fillna(7.5).clip(0.0, 10.0)
    df["Skills"] = df["Skills"].fillna("").astype(str)

    if "Readiness Score (%)" not in df.columns:
        scores = []
        for _, row in df.iterrows():
            skill_count = len([s for s in row["Skills"].split(",") if s.strip()])
            score = int(np.clip(35 + (float(row["CGPA"]) - 6.0) * 10 + skill_count * 4.5, 25, 97))
            scores.append(score)
        df["Readiness Score (%)"] = scores
    else:
        df["Readiness Score (%)"] = pd.to_numeric(df["Readiness Score (%)"], errors="coerce").fillna(60).clip(0, 100)

    if "Placement Status" not in df.columns:
        df["Placement Status"] = df["Readiness Score (%)"].apply(
            lambda r: "Ready for Placement" if r >= 75 else ("Moderately Ready" if r >= 55 else "Needs Preparation")
        )

    return df, ""


def compute_batch_statistics(batch_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute summary metrics, readiness distribution, and batch-wide skill deficits.
    """
    if batch_df is None or batch_df.empty:
        return {
            "total_students": 0,
            "average_readiness": 0.0,
            "status_counts": {},
            "role_counts": {},
            "batch_skill_gaps": [],
        }

    avg_readiness = round(float(batch_df["Readiness Score (%)"].mean()), 1)
    status_counts = batch_df["Placement Status"].value_counts().to_dict()
    role_counts = batch_df["Target Role"].value_counts().to_dict()

    skill_frequency: Dict[str, int] = {}
    for skills_str in batch_df["Skills"]:
        for s in str(skills_str).split(","):
            s_clean = s.strip()
            if s_clean:
                skill_frequency[s_clean] = skill_frequency.get(s_clean, 0) + 1

    total_students = len(batch_df)
    crucial_industry_skills = [
        "Docker", "AWS", "PyTorch", "Deep Learning", "Natural Language Processing",
        "Scikit-learn", "Power BI", "RESTful APIs", "React.js", "CI/CD",
    ]

    batch_skill_gaps = []
    for skill in crucial_industry_skills:
        students_with_skill = skill_frequency.get(skill, 0)
        gap_percentage = round(((total_students - students_with_skill) / total_students) * 100, 1)
        batch_skill_gaps.append(
            {
                "Skill": skill,
                "Students Possessing": students_with_skill,
                "Deficit Rate (%)": gap_percentage,
            }
        )

    batch_skill_gaps.sort(key=lambda x: x["Deficit Rate (%)"], reverse=True)

    return {
        "total_students": total_students,
        "average_readiness": avg_readiness,
        "status_counts": status_counts,
        "role_counts": role_counts,
        "batch_skill_gaps": batch_skill_gaps,
    }
