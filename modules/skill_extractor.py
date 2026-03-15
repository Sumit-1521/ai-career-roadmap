import os
import re
from typing import Dict, List, Set

from config.settings import DATA_DIR
from utils.helpers import load_json
from modules.skill_normalizer import normalize_skill, load_aliases


SKILLS_MASTER_PATH = os.path.join(DATA_DIR, "skills_master.json")


def _normalize_text(text: str) -> str:
    text = text.lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[-_/]", " ", text)
    text = re.sub(r"[^\w\s.+#]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_skills_master() -> Dict[str, dict]:
    data = load_json(SKILLS_MASTER_PATH)
    return data.get("skills", {})


def build_skill_vocabulary() -> Set[str]:
    """
    Builds a vocabulary containing canonical skill names and aliases.
    """
    skills_master = load_skills_master()
    aliases_map = load_aliases()

    vocab = set()

    for canonical_skill in skills_master.keys():
        vocab.add(_normalize_text(canonical_skill))

    for alias in aliases_map.keys():
        vocab.add(_normalize_text(alias))

    return vocab


def generate_ngrams(text: str, max_n: int = 4) -> List[str]:
    """
    Convert text into 1-gram to 4-gram phrases.
    Helps detect skills like:
    - machine learning
    - financial modeling
    - product strategy
    - social media marketing
    """
    words = text.split()
    ngrams = []

    for n in range(1, max_n + 1):
        for i in range(len(words) - n + 1):
            phrase = " ".join(words[i:i + n])
            ngrams.append(phrase)

    return ngrams


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract skills from resume text using:
    - canonical skills from skills_master.json
    - aliases from skill_aliases.json
    - n-gram matching
    """
    normalized_text = _normalize_text(text)
    ngrams = generate_ngrams(normalized_text, max_n=4)

    vocab = build_skill_vocabulary()
    found_skills = set()

    for phrase in ngrams:
        if phrase in vocab:
            found_skills.add(phrase)

    normalized_found = set()
    for skill in found_skills:
        normalized_found.add(normalize_skill(skill))

    return sorted(normalized_found)


def categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
    """
    Groups extracted skills by category from skills_master.json
    Example categories:
    programming, finance, design, marketing, ai, analysis, etc.
    """
    skills_master = load_skills_master()

    categorized = {}

    for skill in skills:
        skill_info = skills_master.get(skill, {})
        category = skill_info.get("category", "other")

        if category not in categorized:
            categorized[category] = []

        categorized[category].append(skill)

    # sort each category
    for category in categorized:
        categorized[category] = sorted(list(set(categorized[category])))

    return categorized


def extract_skills(parsed_resume: dict) -> Dict[str, List[str]]:
    """
    Main function used by app.
    Input: parsed_resume dict from resume_parser.parse_resume()
    Output:
    {
        "all_skills": [...],
        "categorized_skills": {
            "programming": [...],
            "finance": [...],
            ...
        }
    }
    """
    raw_text = parsed_resume.get("raw_text", "")
    all_skills = extract_skills_from_text(raw_text)
    categorized_skills = categorize_skills(all_skills)

    return {
        "all_skills": all_skills,
        "categorized_skills": categorized_skills
    }