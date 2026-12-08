"""
Placement Readiness ML Model Training Module
Trains and compares Logistic Regression, Decision Tree, and Random Forest models for:
1) Binary Placement Readiness Prediction (Ready vs Needs Preparation)
2) Multi-Tier Company Classification (Tier-1 Dream >10 LPA, Tier-2 Core 6-10 LPA, Tier-3 Service 3.5-5 LPA)
Evaluates Accuracy, Precision, Recall, F1-Score, and Confusion Matrix.
"""

import os
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

MODELS_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(os.path.dirname(MODELS_DIR), "data")
DATASET_PATH = os.path.join(DATA_DIR, "placement_training_data.csv")
MODEL_SAVE_PATH = os.path.join(MODELS_DIR, "readiness_model.pkl")
METRICS_SAVE_PATH = os.path.join(MODELS_DIR, "model_metrics.json")

FEATURE_COLS = [
    "skill_match_pct",
    "tfidf_sim_pct",
    "cgpa",
    "projects_count",
    "internships_count",
    "total_skills_count",
    "certifications_count",
    "aptitude_score",
    "coding_score",
]

TIER_LABELS = {
    0: "Upskill Required (<3.5 LPA Readiness)",
    1: "Tier-3 Service / Mass Recruiter (3.5 - 5 LPA)",
    2: "Tier-2 Core Tech Company (6 - 10 LPA)",
    3: "Tier-1 Dream Product Company (>10 LPA)",
}


def generate_placement_dataset(n_samples: int = 1200) -> pd.DataFrame:
    """
    Generate a realistic campus placement training dataset incorporating technical match,
    academics, projects, internships, certifications, aptitude, and coding scores.
    """
    np.random.seed(42)

    skill_match = np.random.uniform(20, 98, n_samples)
    tfidf_sim = np.random.uniform(15, 92, n_samples)
    cgpa = np.clip(np.random.normal(7.7, 1.05, n_samples), 5.2, 9.9)
    projects = np.random.choice([0, 1, 2, 3, 4, 5], size=n_samples, p=[0.10, 0.25, 0.35, 0.18, 0.08, 0.04])
    internships = np.random.choice([0, 1, 2], size=n_samples, p=[0.52, 0.36, 0.12])
    total_skills = np.random.randint(2, 20, n_samples)
    certifications = np.random.choice([0, 1, 2, 3], size=n_samples, p=[0.38, 0.36, 0.20, 0.06])
    aptitude_score = np.clip(np.random.normal(68, 15, n_samples), 25, 100)
    coding_score = np.clip(np.random.normal(64, 18, n_samples), 15, 100)

    # Composite latent readiness score (0-100 scale)
    composite_index = (
        0.30 * skill_match
        + 0.12 * tfidf_sim
        + 6.5 * (cgpa - 6.0)
        + 3.5 * projects
        + 5.0 * internships
        + 0.7 * total_skills
        + 2.0 * certifications
        + 0.15 * aptitude_score
        + 0.20 * coding_score
    )
    # Add small realistic evaluation variance
    noisy_score = composite_index + np.random.normal(0, 3.0, n_samples)

    placed = (noisy_score >= 58.0).astype(int)

    # Multi-tier company eligibility label
    company_tier = np.zeros(n_samples, dtype=int)
    company_tier[(noisy_score >= 55.0) & (noisy_score < 72.0)] = 1
    company_tier[(noisy_score >= 72.0) & (noisy_score < 88.0)] = 2
    company_tier[noisy_score >= 88.0] = 3

    return pd.DataFrame(
        {
            "skill_match_pct": np.round(skill_match, 1),
            "tfidf_sim_pct": np.round(tfidf_sim, 1),
            "cgpa": np.round(cgpa, 2),
            "projects_count": projects,
            "internships_count": internships,
            "total_skills_count": total_skills,
            "certifications_count": certifications,
            "aptitude_score": np.round(aptitude_score, 1),
            "coding_score": np.round(coding_score, 1),
            "placement_ready": placed,
            "company_tier": company_tier,
        }
    )


def train_and_evaluate_models():
    """Train binary & multi-tier ML models, compare metrics, and persist artifacts."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)

    df = generate_placement_dataset(1200)
    df.to_csv(DATASET_PATH, index=False)

    X = df[FEATURE_COLS]
    y_binary = df["placement_ready"]
    y_tier = df["company_tier"]

    X_train, X_test, y_train, y_test, tier_train, tier_test = train_test_split(
        X, y_binary, y_tier, test_size=0.20, random_state=42, stratify=y_binary
    )

    # Using Pipelines prevents feature-name warnings and simplifies prediction
    models = {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(random_state=42, max_iter=500)),
            ]
        ),
        "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=6),
        "Random Forest": RandomForestClassifier(n_estimators=120, random_state=42, max_depth=8),
    }

    metrics_results = {}
    trained_models = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        cm = confusion_matrix(y_test, y_pred).tolist()

        metrics_results[name] = {
            "accuracy": round(float(acc) * 100, 2),
            "precision": round(float(prec) * 100, 2),
            "recall": round(float(rec) * 100, 2),
            "f1_score": round(float(f1) * 100, 2),
            "confusion_matrix": cm,
        }
        trained_models[name] = model
        print(f"--- {name} ---")
        print(f"Accuracy: {acc*100:.2f}% | Precision: {prec*100:.2f}% | Recall: {rec*100:.2f}% | F1: {f1*100:.2f}%")

    best_name = max(metrics_results.keys(), key=lambda k: metrics_results[k]["f1_score"])
    best_model = trained_models[best_name]

    # Train Multi-Tier Company Readiness Model
    tier_model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    tier_model.fit(X_train, tier_train)
    tier_pred = tier_model.predict(X_test)
    tier_acc = round(float(accuracy_score(tier_test, tier_pred)) * 100, 2)
    tier_f1 = round(float(f1_score(tier_test, tier_pred, average="weighted", zero_division=0)) * 100, 2)
    print(f"\nMulti-Tier Company Classifier Accuracy: {tier_acc}% | Weighted F1: {tier_f1}%")

    save_payload = {
        "best_model_name": best_name,
        "best_model": best_model,
        "tier_model": tier_model,
        "tier_labels": TIER_LABELS,
        "feature_cols": FEATURE_COLS,
        "all_models": trained_models,
    }

    with open(MODEL_SAVE_PATH, "wb") as f:
        pickle.dump(save_payload, f)

    with open(METRICS_SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(
            {
                "best_model_name": best_name,
                "metrics": metrics_results,
                "tier_metrics": {"accuracy": tier_acc, "weighted_f1": tier_f1},
                "feature_names": FEATURE_COLS,
            },
            f,
            indent=4,
        )

    print(f"Saved model bundle to {MODEL_SAVE_PATH}")
    return save_payload, metrics_results


if __name__ == "__main__":
    train_and_evaluate_models()
