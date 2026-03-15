from typing import Dict, List

from services.taxonomy_service import get_all_roles, get_role_profile
from modules.skill_normalizer import normalize_skills


CORE_WEIGHT = 3
SECONDARY_WEIGHT = 2
OPTIONAL_WEIGHT = 1
KEYWORD_WEIGHT = 0.5


def _match_count(user_skills: List[str], role_skills: List[str]) -> List[str]:
    user_skill_set = set(user_skills)
    return sorted([skill for skill in role_skills if skill in user_skill_set])


def _count_keyword_bonus(raw_text: str, keywords: List[str]) -> float:
    if not raw_text:
        return 0.0

    text = raw_text.lower()
    score = 0.0

    for keyword in keywords:
        if keyword in text:
            score += KEYWORD_WEIGHT

    return score


def _compute_role_score(user_skills: List[str], raw_text: str, role_profile: Dict) -> Dict:
    core_skills = role_profile.get("core_skills", [])
    secondary_skills = role_profile.get("secondary_skills", [])
    optional_skills = role_profile.get("optional_skills", [])
    keywords = role_profile.get("keywords", [])

    matched_core = _match_count(user_skills, core_skills)
    matched_secondary = _match_count(user_skills, secondary_skills)
    matched_optional = _match_count(user_skills, optional_skills)

    max_score = (
        len(core_skills) * CORE_WEIGHT +
        len(secondary_skills) * SECONDARY_WEIGHT +
        len(optional_skills) * OPTIONAL_WEIGHT +
        len(keywords) * KEYWORD_WEIGHT
    )

    raw_score = (
        len(matched_core) * CORE_WEIGHT +
        len(matched_secondary) * SECONDARY_WEIGHT +
        len(matched_optional) * OPTIONAL_WEIGHT +
        _count_keyword_bonus(raw_text, keywords)
    )

    readiness_score = 0.0
    if max_score > 0:
        readiness_score = round((raw_score / max_score) * 100, 2)

    matched_skills = sorted(set(matched_core + matched_secondary + matched_optional))

    missing_core = [skill for skill in core_skills if skill not in matched_core]
    missing_secondary = [skill for skill in secondary_skills if skill not in matched_secondary]
    missing_optional = [skill for skill in optional_skills if skill not in matched_optional]

    return {
        "role": role_profile["role"],
        "domain": role_profile["domain"],
        "family": role_profile["family"],
        "readiness_score": readiness_score,
        "matched_core_skills": matched_core,
        "matched_secondary_skills": matched_secondary,
        "matched_optional_skills": matched_optional,
        "matched_skills": matched_skills,
        "missing_core_skills": missing_core,
        "missing_secondary_skills": missing_secondary,
        "missing_optional_skills": missing_optional
    }


def match_roles(extracted_skills: List[str], raw_text: str = "", top_k: int = 5) -> List[Dict]:
    user_skills = normalize_skills(extracted_skills)
    roles = get_all_roles()

    scored_roles = []

    for role_name in roles:
        profile = get_role_profile(role_name)
        scored = _compute_role_score(user_skills, raw_text, profile)

        # only keep roles with some signal
        if scored["readiness_score"] > 0:
            scored_roles.append(scored)

    scored_roles.sort(
        key=lambda x: (
            x["readiness_score"],
            len(x["matched_core_skills"]),
            len(x["matched_skills"])
        ),
        reverse=True
    )

    return scored_roles[:top_k]