"""
NLP Skill Extractor Module
Handles text cleaning, stop-word filtering, boundary-safe phrase matching,
and standardized ESCO/O*NET skill extraction.
"""

import re
from typing import List, Dict
from .skill_taxonomy import (
    SKILL_SYNONYMS,
    CASE_SENSITIVE_ALIASES,
    standardize_skill,
    get_skill_category,
)

# Common English stop words used when preparing plain prose for NLP matching
STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but",
    "by", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for",
    "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself",
    "him", "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself",
    "just", "me", "more", "most", "my", "myself", "no", "nor", "not", "of", "off", "on",
    "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over",
    "own", "same", "she", "should", "so", "some", "such", "than", "that", "the", "their",
    "theirs", "them", "themselves", "then", "there", "these", "they", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "we", "were", "what",
    "when", "where", "which", "while", "who", "whom", "why", "with", "would", "you",
    "your", "yours", "yourself", "yourselves"
}


def clean_text(raw_text: str) -> str:
    """Preprocess text by removing URLs, emails, and normalizing whitespace."""
    if not raw_text:
        return ""
    text = re.sub(r"https?://\S+|www\.\S+", " ", raw_text)
    text = re.sub(r"[\w.\-+]+@[\w.\-]+\.\w+", " ", text)
    text = text.replace("/", " / ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize_and_remove_stopwords(raw_text: str) -> List[str]:
    """Tokenize text into meaningful lowercase tokens without common English stop words."""
    cleaned = clean_text(raw_text).lower()
    tokens = re.findall(r"[a-z0-9+#.]+", cleaned)
    return [tok for tok in tokens if tok not in STOP_WORDS and len(tok) > 1]


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract technical skills from text using longest-first phrase matching,
    boundary checks, and ESCO/O*NET skill taxonomy normalization.
    """
    if not text or not text.strip():
        return []

    original_cleaned = clean_text(text)
    lowered = original_cleaned.lower()
    detected_canonical = set()

    # Match longer phrases first (e.g. "machine learning" before "ml")
    sorted_patterns = sorted(SKILL_SYNONYMS.keys(), key=len, reverse=True)

    for pattern in sorted_patterns:
        escaped_pattern = re.escape(pattern)
        regex = r"(?<![a-zA-Z0-9])" + escaped_pattern + r"(?![a-zA-Z0-9])"

        if pattern in CASE_SENSITIVE_ALIASES:
            # Single-letter languages like C and R must appear in uppercase in the original text
            upper_regex = r"(?<![a-zA-Z0-9])" + re.escape(pattern.upper()) + r"(?![a-zA-Z0-9])"
            if re.search(upper_regex, original_cleaned):
                detected_canonical.add(standardize_skill(pattern))
                lowered = re.sub(regex, " ", lowered, flags=re.IGNORECASE)
        else:
            if re.search(regex, lowered, re.IGNORECASE):
                detected_canonical.add(standardize_skill(pattern))
                lowered = re.sub(regex, " ", lowered, flags=re.IGNORECASE)

    return sorted(detected_canonical)


def group_skills_by_category(skills: List[str]) -> Dict[str, List[str]]:
    """Group a list of extracted canonical skills by their technology category."""
    categorized: Dict[str, List[str]] = {}
    for skill in skills:
        cat = get_skill_category(skill)
        categorized.setdefault(cat, []).append(skill)
    return categorized
