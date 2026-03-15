import os
from typing import Dict, List

from config.settings import DATA_DIR
from utils.helpers import load_json
from modules.skill_normalizer import normalize_skill


ROLES_MASTER_PATH = os.path.join(DATA_DIR, "roles_master.json")
ROLE_SKILL_MAP_PATH = os.path.join(DATA_DIR, "role_skill_map.json")
SKILLS_MASTER_PATH = os.path.join(DATA_DIR, "skills_master.json")


def _normalize_skill_list(skills: List[str]) -> List[str]:
    normalized = []
    seen = set()

    for skill in skills:
        norm = normalize_skill(skill)
        if norm and norm not in seen:
            normalized.append(norm)
            seen.add(norm)

    return normalized


def get_roles_master() -> Dict[str, dict]:
    data = load_json(ROLES_MASTER_PATH)
    return data.get("roles", {})


def get_role_skill_map() -> Dict[str, dict]:
    data = load_json(ROLE_SKILL_MAP_PATH)
    role_skill_map = data.get("role_skill_map", {})

    normalized_map = {}

    for role_name, profile in role_skill_map.items():
        normalized_map[role_name] = {
            "core_skills": _normalize_skill_list(profile.get("core_skills", [])),
            "secondary_skills": _normalize_skill_list(profile.get("secondary_skills", [])),
            "optional_skills": _normalize_skill_list(profile.get("optional_skills", [])),
            "keywords": [kw.lower().strip() for kw in profile.get("keywords", [])]
        }

    return normalized_map


def get_skills_master() -> Dict[str, dict]:
    data = load_json(SKILLS_MASTER_PATH)
    skills = data.get("skills", {})

    normalized_skills = {}
    for skill_name, info in skills.items():
        normalized_skills[normalize_skill(skill_name)] = info

    return normalized_skills


def get_all_roles() -> List[str]:
    roles_master = get_roles_master()
    role_skill_map = get_role_skill_map()

    role_names = set(roles_master.keys()) | set(role_skill_map.keys())
    return sorted(role_names)


def get_role_profile(role_name: str) -> Dict:
    roles_master = get_roles_master()
    role_skill_map = get_role_skill_map()

    meta = roles_master.get(role_name, {})
    skill_profile = role_skill_map.get(role_name, {})

    return {
        "role": role_name,
        "domain": meta.get("domain", "unknown"),
        "family": meta.get("family", "unknown"),
        "aliases": meta.get("aliases", []),
        "core_skills": skill_profile.get("core_skills", []),
        "secondary_skills": skill_profile.get("secondary_skills", []),
        "optional_skills": skill_profile.get("optional_skills", []),
        "keywords": skill_profile.get("keywords", [])
    }


def get_role_required_skills(role_name: str) -> Dict[str, List[str]]:
    profile = get_role_profile(role_name)
    return {
        "core_skills": profile.get("core_skills", []),
        "secondary_skills": profile.get("secondary_skills", []),
        "optional_skills": profile.get("optional_skills", [])
    }