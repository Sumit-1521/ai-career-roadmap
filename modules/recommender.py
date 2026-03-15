import os
from typing import Dict, List

from config.settings import DATA_DIR
from utils.helpers import load_json

# Adzuna support
try:
    from api.jobs_api import search_jobs
except ImportError:
    search_jobs = None

from api.jobs_api import test_adzuna


LEARNING_RESOURCES_PATH = os.path.join(DATA_DIR, "learning_resources.json")
COMPANIES_BY_ROLE_PATH = os.path.join(DATA_DIR, "companies_by_role.json")
ROLE_SKILL_MAP_PATH = os.path.join(DATA_DIR, "role_skill_map.json")


# -----------------------------
# Loaders
# -----------------------------
def get_learning_resources() -> Dict:
    data = load_json(LEARNING_RESOURCES_PATH)
    return data.get("resources", {})


def get_companies_by_role() -> Dict:
    data = load_json(COMPANIES_BY_ROLE_PATH)
    return data.get("companies_by_role", {})


def get_role_skill_map() -> Dict:
    data = load_json(ROLE_SKILL_MAP_PATH)
    return data.get("role_skill_map", {})


# -----------------------------
# Resource ranking helpers
# -----------------------------
def _level_priority(level: str, preferred_level: str) -> int:
    """
    Lower score = higher priority
    """
    level = (level or "").lower().strip()
    preferred_level = (preferred_level or "beginner").lower().strip()

    order = {
        "beginner": 0,
        "intermediate": 1,
        "advanced": 2
    }

    if level == preferred_level:
        return 0

    return order.get(level, 99)


def _type_priority(resource_type: str) -> int:
    """
    Lower score = higher priority
    You can tune this later.
    """
    resource_type = (resource_type or "").lower().strip()

    order = {
        "course": 0,
        "practice": 1,
        "documentation": 2,
        "youtube": 3,
        "tool": 4
    }

    return order.get(resource_type, 99)


def _sort_resources(resources: List[Dict], preferred_level: str = "beginner") -> List[Dict]:
    return sorted(
        resources,
        key=lambda r: (
            _level_priority(r.get("level", ""), preferred_level),
            _type_priority(r.get("type", "")),
            r.get("title", "").lower()
        )
    )


# -----------------------------
# Skill-based recommendations
# -----------------------------
def recommend_resources_for_skills(
    skills: List[str],
    preferred_level: str = "beginner",
    max_per_skill: int = 5
) -> Dict[str, List[Dict]]:
    """
    Returns resources grouped by skill.
    Ranked by preferred level and resource type.
    """
    resource_map = get_learning_resources()
    recommendations = {}

    for skill in skills:
        resources = resource_map.get(skill, [])
        ranked = _sort_resources(resources, preferred_level=preferred_level)
        recommendations[skill] = ranked[:max_per_skill]

    return recommendations


# -----------------------------
# Role-based recommendations
# -----------------------------
def recommend_resources_for_role(
    role_name: str,
    preferred_level: str = "beginner",
    include_optional: bool = True,
    max_per_skill: int = 4
) -> Dict[str, Dict[str, List[Dict]]]:
    """
    Returns a structured role learning plan:
    {
      "core_skills": {skill: [resources...]},
      "secondary_skills": {skill: [resources...]},
      "optional_skills": {skill: [resources...]}
    }
    """
    role_skill_map = get_role_skill_map()
    role_profile = role_skill_map.get(role_name, {})
    resource_map = get_learning_resources()

    core_skills = role_profile.get("core_skills", [])
    secondary_skills = role_profile.get("secondary_skills", [])
    optional_skills = role_profile.get("optional_skills", []) if include_optional else []

    result = {
        "core_skills": {},
        "secondary_skills": {},
        "optional_skills": {}
    }

    for skill in core_skills:
        ranked = _sort_resources(resource_map.get(skill, []), preferred_level)
        result["core_skills"][skill] = ranked[:max_per_skill]

    for skill in secondary_skills:
        ranked = _sort_resources(resource_map.get(skill, []), preferred_level)
        result["secondary_skills"][skill] = ranked[:max_per_skill]

    for skill in optional_skills:
        ranked = _sort_resources(resource_map.get(skill, []), preferred_level)
        result["optional_skills"][skill] = ranked[:max_per_skill]

    return result


# -----------------------------
# Company recommendations
# -----------------------------
def recommend_companies_for_role(role_name: str) -> List[str]:
    company_map = get_companies_by_role()
    return company_map.get(role_name, [])


# -----------------------------
# Live jobs from Adzuna
# -----------------------------
def recommend_live_jobs(query: str) -> List[Dict]:
    """
    If search_jobs(query) exists, use it.
    Otherwise fallback to test_adzuna().
    """
    results = []

    try:
        if search_jobs:
            data = search_jobs(query)
        else:
            data = test_adzuna()

        for job in data.get("results", []):
            title = job.get("title")
            company = job.get("company", {}).get("display_name")
            location = job.get("location", {}).get("display_name")
            redirect_url = job.get("redirect_url")
            description = job.get("description", "")

            results.append({
                "title": title,
                "company": company,
                "location": location,
                "url": redirect_url,
                "description": description[:300] + "..." if description else ""
            })

    except Exception:
        pass

    return results


# -----------------------------
# Combined recommendation pack
# -----------------------------
def build_full_recommendation_pack(
    role_name: str,
    missing_skills: List[str],
    preferred_level: str = "beginner"
) -> Dict:
    """
    Convenience function for app integration.
    Returns:
    - resources for missing skills
    - role-wise structured resources
    - recommended companies
    """
    return {
        "skill_resources": recommend_resources_for_skills(
            missing_skills,
            preferred_level=preferred_level
        ),
        "role_resources": recommend_resources_for_role(
            role_name,
            preferred_level=preferred_level
        ),
        "companies": recommend_companies_for_role(role_name)
    }