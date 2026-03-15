from typing import Dict, List

from services.taxonomy_service import get_role_profile
from modules.skill_normalizer import normalize_skills


def analyze_gap(user_skills: List[str], selected_role: str) -> Dict:
    normalized_user_skills = normalize_skills(user_skills)
    role_profile = get_role_profile(selected_role)

    core_skills = role_profile.get("core_skills", [])
    secondary_skills = role_profile.get("secondary_skills", [])
    optional_skills = role_profile.get("optional_skills", [])

    present_core = [skill for skill in core_skills if skill in normalized_user_skills]
    present_secondary = [skill for skill in secondary_skills if skill in normalized_user_skills]
    present_optional = [skill for skill in optional_skills if skill in normalized_user_skills]

    missing_core = [skill for skill in core_skills if skill not in normalized_user_skills]
    missing_secondary = [skill for skill in secondary_skills if skill not in normalized_user_skills]
    missing_optional = [skill for skill in optional_skills if skill not in normalized_user_skills]

    total_required = len(core_skills) + len(secondary_skills) + len(optional_skills)
    total_present = len(present_core) + len(present_secondary) + len(present_optional)

    readiness_score = 0.0
    if total_required > 0:
        readiness_score = round((total_present / total_required) * 100, 2)

    return {
        "role": selected_role,
        "domain": role_profile.get("domain", "unknown"),
        "family": role_profile.get("family", "unknown"),
        "readiness_score": readiness_score,
        "present_core_skills": present_core,
        "present_secondary_skills": present_secondary,
        "present_optional_skills": present_optional,
        "missing_core_skills": missing_core,
        "missing_secondary_skills": missing_secondary,
        "missing_optional_skills": missing_optional
    }