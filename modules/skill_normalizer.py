import os
import re
from typing import List, Dict

from config.settings import DATA_DIR
from utils.helpers import load_json


ALIASES_PATH = os.path.join(DATA_DIR, "skill_aliases.json")


def _normalize_basic(text: str) -> str:
    text = text.lower().strip()
    text = text.replace("&", " and ")
    text = re.sub(r"[-_/]", " ", text)
    text = re.sub(r"[^\w\s.+#]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_aliases() -> Dict[str, str]:
    data = load_json(ALIASES_PATH)
    aliases = data.get("aliases", {})

    normalized_aliases = {}
    for alias, canonical in aliases.items():
        normalized_aliases[_normalize_basic(alias)] = _normalize_basic(canonical)

    return normalized_aliases


def normalize_skill(skill: str, aliases_map: Dict[str, str] = None) -> str:
    if aliases_map is None:
        aliases_map = load_aliases()

    skill_clean = _normalize_basic(skill)

    if skill_clean in aliases_map:
        return aliases_map[skill_clean]

    return skill_clean


def normalize_skills(skills: List[str]) -> List[str]:
    aliases_map = load_aliases()

    normalized = []
    seen = set()

    for skill in skills:
        norm = normalize_skill(skill, aliases_map)
        if norm and norm not in seen:
            normalized.append(norm)
            seen.add(norm)

    return normalized