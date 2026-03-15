from math import ceil
from typing import Dict, List


FOUNDATION_CATEGORIES = {
    "programming",
    "database",
    "statistics",
    "analysis",
    "finance",
    "design",
    "marketing",
    "business",
    "operations"
}


ADVANCED_CATEGORIES = {
    "ai",
    "cloud",
    "development",
    "product_analytics",
    "product_design",
    "visualization",
    "research"
}


def _flatten_gap_skills(gap_data: Dict) -> Dict[str, List[str]]:
    return {
        "core": gap_data.get("missing_core_skills", []),
        "secondary": gap_data.get("missing_secondary_skills", []),
        "optional": gap_data.get("missing_optional_skills", [])
    }


def _dedupe_keep_order(items: List[str]) -> List[str]:
    seen = set()
    output = []
    for item in items:
        if item not in seen:
            output.append(item)
            seen.add(item)
    return output


def _categorize_skill(skill: str, skills_master: Dict[str, dict]) -> str:
    skill_info = skills_master.get(skill, {})
    return skill_info.get("category", "other")


def _prioritize_skills(gap_skills: Dict[str, List[str]], skills_master: Dict[str, dict]) -> List[str]:
    """
    Priority logic:
    1. Missing core skills first
    2. Foundation categories before advanced categories
    3. Missing secondary skills next
    4. Optional skills last
    """
    core = gap_skills["core"]
    secondary = gap_skills["secondary"]
    optional = gap_skills["optional"]

    foundation_core = []
    advanced_core = []
    other_core = []

    for skill in core:
        cat = _categorize_skill(skill, skills_master)
        if cat in FOUNDATION_CATEGORIES:
            foundation_core.append(skill)
        elif cat in ADVANCED_CATEGORIES:
            advanced_core.append(skill)
        else:
            other_core.append(skill)

    foundation_secondary = []
    advanced_secondary = []
    other_secondary = []

    for skill in secondary:
        cat = _categorize_skill(skill, skills_master)
        if cat in FOUNDATION_CATEGORIES:
            foundation_secondary.append(skill)
        elif cat in ADVANCED_CATEGORIES:
            advanced_secondary.append(skill)
        else:
            other_secondary.append(skill)

    ordered = (
        foundation_core
        + other_core
        + advanced_core
        + foundation_secondary
        + other_secondary
        + advanced_secondary
        + optional
    )

    return _dedupe_keep_order(ordered)


def _build_phase_names(total_months: int) -> List[str]:
    if total_months <= 1:
        return ["Week 1", "Week 2", "Week 3", "Week 4"]

    return [f"Month {i}" for i in range(1, total_months + 1)]


def _split_skills_into_phases(skills: List[str], total_months: int) -> Dict[str, List[str]]:
    if not skills:
        return {}

    if total_months <= 1:
        phase_names = ["Week 1", "Week 2", "Week 3", "Week 4"]
    else:
        phase_names = _build_phase_names(total_months)

    num_phases = len(phase_names)
    chunk_size = ceil(len(skills) / num_phases)

    roadmap = {}
    start = 0

    for phase in phase_names:
        end = start + chunk_size
        roadmap[phase] = skills[start:end]
        start = end

    # remove empty phases
    roadmap = {phase: phase_skills for phase, phase_skills in roadmap.items() if phase_skills}
    return roadmap


def _build_phase_focus(skills: List[str], skills_master: Dict[str, dict]) -> str:
    categories = []
    for skill in skills:
        categories.append(_categorize_skill(skill, skills_master))

    if not categories:
        return "General skill building"

    category_counts = {}
    for cat in categories:
        category_counts[cat] = category_counts.get(cat, 0) + 1

    top_category = max(category_counts, key=category_counts.get)

    focus_map = {
        "programming": "Programming fundamentals",
        "database": "Data and query foundations",
        "statistics": "Statistical foundations",
        "analysis": "Analytical thinking and business insights",
        "finance": "Finance and business fundamentals",
        "design": "Design execution and product thinking",
        "marketing": "Marketing fundamentals and campaign thinking",
        "ai": "Machine learning and AI concepts",
        "visualization": "Dashboarding and communication of insights",
        "development": "Application development and deployment",
        "cloud": "Cloud and production readiness",
        "research": "Research methods and experimentation",
        "business": "Business problem solving",
        "operations": "Operational efficiency and execution"
    }

    return focus_map.get(top_category, "General career preparation")


def generate_roadmap(
    gap_data: Dict,
    skills_master: Dict[str, dict],
    timeline_months: int = 3
) -> Dict:
    """
    Generates a roadmap using:
    - missing skills from gap analysis
    - role importance (core > secondary > optional)
    - category priority (foundation > advanced)
    - user-selected timeline
    """
    role_name = gap_data.get("role", "Selected Role")

    gap_skills = _flatten_gap_skills(gap_data)
    ordered_skills = _prioritize_skills(gap_skills, skills_master)
    phase_plan = _split_skills_into_phases(ordered_skills, timeline_months)

    roadmap = []

    for phase_name, phase_skills in phase_plan.items():
        roadmap.append({
            "phase": phase_name,
            "focus": _build_phase_focus(phase_skills, skills_master),
            "skills": phase_skills
        })

    final_tips = []
    if timeline_months <= 2:
        final_tips = [
            "Focus only on core missing skills first.",
            "Prefer quick projects and fast feedback loops.",
            "Do not overload with too many optional tools."
        ]
    elif timeline_months <= 4:
        final_tips = [
            "Balance fundamentals with one portfolio project.",
            "Start mock interviews after the first half of the roadmap.",
            "Prioritize practical implementation over passive course watching."
        ]
    else:
        final_tips = [
            "Build at least 1–2 role-specific projects.",
            "Add interview preparation and portfolio refinement in the final phase.",
            "Track progress monthly and revise weak areas."
        ]

    return {
        "role": role_name,
        "timeline_months": timeline_months,
        "ordered_missing_skills": ordered_skills,
        "roadmap": roadmap,
        "tips": final_tips
    }