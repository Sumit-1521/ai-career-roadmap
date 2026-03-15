import os
import streamlit as st

from api.onet_api import test_onet
from api.esco_api import test_esco
from api.jobs_api import test_adzuna

from config.settings import DATA_DIR
from utils.helpers import load_json

from modules.resume_parser import parse_resume
from modules.skill_extractor import extract_skills
from modules.skill_normalizer import normalize_skills
from modules.role_matcher import match_roles
from modules.gap_analyzer import analyze_gap
from modules.roadmap_generator import generate_roadmap
from modules.recommender import (
    recommend_resources_for_skills,
    recommend_resources_for_role,
    recommend_companies_for_role,
    recommend_live_jobs
)

st.set_page_config(page_title="AI Career Intelligence Platform", layout="wide")

st.title("AI Career Intelligence Platform")
st.caption("Resume → Skills → Role Match → Skill Gap → Roadmap → Resources → Companies → Jobs")

# Load shared data
skills_master = load_json(os.path.join(DATA_DIR, "skills_master.json")).get("skills", {})

tab1, tab2 = st.tabs(["Setup Check", "Career Analysis"])

# -----------------------------
# TAB 1: Setup / API Check
# -----------------------------
with tab1:
    st.subheader("API Connectivity Check")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Test O*NET"):
            try:
                st.success("O*NET connected")
                st.json(test_onet())
            except Exception as e:
                st.error(f"O*NET error: {e}")

    with col2:
        if st.button("Test ESCO"):
            try:
                st.success("ESCO connected")
                st.json(test_esco())
            except Exception as e:
                st.error(f"ESCO error: {e}")

    with col3:
        if st.button("Test Adzuna"):
            try:
                st.success("Adzuna connected")
                st.json(test_adzuna())
            except Exception as e:
                st.error(f"Adzuna error: {e}")


# -----------------------------
# TAB 2: Main Career Flow
# -----------------------------
with tab2:
    st.subheader("Upload Resume and Discover Career Paths")

    uploaded_file = st.file_uploader("Upload Resume PDF", type=["pdf"])

    if uploaded_file is not None:
        # 1. Parse resume
        parsed_resume = parse_resume(uploaded_file)

        st.markdown("### Resume Summary")
        st.write(f"**Word Count:** {parsed_resume['word_count']}")

        with st.expander("Show Raw Resume Text"):
            st.text(parsed_resume["raw_text"])

        with st.expander("Show Parsed Resume Sections"):
            st.json(parsed_resume["sections"])

        # 2. Extract + normalize skills
        extracted = extract_skills(parsed_resume)
        normalized_skills = normalize_skills(extracted["all_skills"])

        st.markdown("### Extracted Skills")
        st.write(normalized_skills)

        st.markdown("### Categorized Skills")
        st.json(extracted["categorized_skills"])

        # 3. Role matching
        role_matches = match_roles(
            extracted_skills=normalized_skills,
            raw_text=parsed_resume["raw_text"],
            top_k=5
        )

        st.markdown("### Top Career Matches")

        if role_matches:
            for idx, match in enumerate(role_matches, start=1):
                with st.expander(f"{idx}. {match['role']} — {match['readiness_score']}%"):
                    st.write(f"**Domain:** {match['domain']}")
                    st.write(f"**Family:** {match['family']}")
                    st.write("**Matched Skills:**", match["matched_skills"])
                    st.write("**Matched Core Skills:**", match["matched_core_skills"])
                    st.write("**Missing Core Skills:**", match["missing_core_skills"])
                    st.write("**Missing Secondary Skills:**", match["missing_secondary_skills"])
                    st.write("**Missing Optional Skills:**", match["missing_optional_skills"])
        else:
            st.warning("No career matches found. Expand your skills and role database.")

        # 4. Role selection
        if role_matches:
            role_names = [r["role"] for r in role_matches]

            st.markdown("### Choose Target Role and Timeline")

            col_role, col_timeline, col_level = st.columns(3)

            with col_role:
                selected_role = st.selectbox("Target Role", role_names)

            with col_timeline:
                timeline_months = st.selectbox(
                    "Target Timeline (Months)",
                    [1, 2, 3, 4, 6, 9, 12],
                    index=2
                )

            with col_level:
                preferred_level = st.selectbox(
                    "Learning Level Preference",
                    ["beginner", "intermediate", "advanced"],
                    index=0
                )

            # 5. Gap analysis
            if selected_role:
                gap = analyze_gap(normalized_skills, selected_role)

                st.markdown("### Skill Gap Analysis")
                st.write(f"**Selected Role:** {gap['role']}")
                st.write(f"**Readiness Score:** {gap['readiness_score']}%")

                col_a, col_b = st.columns(2)

                with col_a:
                    st.markdown("#### Present Skills")
                    st.write("**Core:**", gap["present_core_skills"])
                    st.write("**Secondary:**", gap["present_secondary_skills"])
                    st.write("**Optional:**", gap["present_optional_skills"])

                with col_b:
                    st.markdown("#### Missing Skills")
                    st.write("**Core:**", gap["missing_core_skills"])
                    st.write("**Secondary:**", gap["missing_secondary_skills"])
                    st.write("**Optional:**", gap["missing_optional_skills"])

                # 6. Roadmap generation
                roadmap_data = generate_roadmap(
                    gap_data=gap,
                    skills_master=skills_master,
                    timeline_months=timeline_months
                )

                st.markdown("### Personalized Learning Roadmap")

                if roadmap_data["roadmap"]:
                    for phase in roadmap_data["roadmap"]:
                        with st.expander(f"{phase['phase']} — {phase['focus']}"):
                            st.write("**Skills to focus on:**", phase["skills"])
                else:
                    st.info("No roadmap needed — looks like you already match this role strongly.")

                st.markdown("### Roadmap Tips")
                for tip in roadmap_data["tips"]:
                    st.write(f"- {tip}")

                # 7. Skill-based resources
                missing_for_resources = (
                    gap["missing_core_skills"]
                    + gap["missing_secondary_skills"]
                    + gap["missing_optional_skills"]
                )

                st.markdown("### Skill-Based Learning Resources")
                skill_resource_recommendations = recommend_resources_for_skills(
                    missing_for_resources,
                    preferred_level=preferred_level
                )

                if skill_resource_recommendations:
                    for skill, resources in skill_resource_recommendations.items():
                        with st.expander(f"Resources for {skill}"):
                            if resources:
                                for res in resources:
                                    st.write(f"**Title:** {res.get('title', 'Unknown')}")
                                    st.write(f"**Type:** {res.get('type', 'Unknown')}")
                                    st.write(f"**Level:** {res.get('level', 'Unknown')}")
                                    st.write(f"**URL:** {res.get('url', '#')}")
                                    st.write("---")
                            else:
                                st.write("No resources found yet.")
                else:
                    st.write("No learning resources available yet.")

                # 8. Role-based resources
                st.markdown("### Role-Based Learning Plan")
                role_resource_recommendations = recommend_resources_for_role(
                    selected_role,
                    preferred_level=preferred_level
                )

                for group_name, skill_map in role_resource_recommendations.items():
                    st.markdown(f"#### {group_name.replace('_', ' ').title()}")

                    if skill_map:
                        for skill, resources in skill_map.items():
                            with st.expander(f"{skill}"):
                                if resources:
                                    for res in resources:
                                        st.write(f"**Title:** {res.get('title', 'Unknown')}")
                                        st.write(f"**Type:** {res.get('type', 'Unknown')}")
                                        st.write(f"**Level:** {res.get('level', 'Unknown')}")
                                        st.write(f"**URL:** {res.get('url', '#')}")
                                        st.write("---")
                                else:
                                    st.write("No resources found.")
                    else:
                        st.write("No skills/resources found in this category.")

                # 9. Recommended companies
                st.markdown("### Recommended Companies")
                companies = recommend_companies_for_role(selected_role)

                if companies:
                    st.write(companies)
                else:
                    st.write("No company recommendations found yet.")

                # 10. Live jobs
                st.markdown("### Live Job Suggestions")
                jobs = recommend_live_jobs(selected_role)

                if jobs:
                    for job in jobs[:5]:
                        with st.expander(f"{job['title']} — {job['company']}"):
                            st.write(f"**Location:** {job['location']}")
                            if job.get("description"):
                                st.write(f"**Description:** {job['description']}")
                            st.write(f"**Apply Link:** {job['url']}")
                else:
                    st.write("No live jobs found right now.")