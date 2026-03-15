import os
import tempfile

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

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

app = FastAPI(title="AI Career Intelligence Platform")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

skills_master = load_json(os.path.join(DATA_DIR, "skills_master.json")).get("skills", {})


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/analyze-initial")
async def analyze_initial_resume(
    resume: UploadFile = File(...)
):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await resume.read())
            temp_path = tmp.name

        class TempUploadWrapper:
            def __init__(self, path):
                self.path = path
                self.file = open(path, "rb")

            def read(self):
                return self.file.read()

            def seek(self, pos):
                self.file.seek(pos)

            def close(self):
                self.file.close()

        wrapped_file = TempUploadWrapper(temp_path)

        parsed_resume = parse_resume(wrapped_file)
        wrapped_file.close()

        extracted = extract_skills(parsed_resume)
        normalized_skills = normalize_skills(extracted["all_skills"])

        role_matches = match_roles(
            extracted_skills=normalized_skills,
            raw_text=parsed_resume["raw_text"],
            top_k=5
        )

        if os.path.exists(temp_path):
            os.remove(temp_path)

        return JSONResponse({
            "success": True,
            "resume_summary": {
                "word_count": parsed_resume["word_count"],
                "sections": parsed_resume["sections"]
            },
            "raw_text": parsed_resume["raw_text"],
            "skills": {
                "all_skills": normalized_skills,
                "categorized_skills": extracted["categorized_skills"]
            },
            "role_matches": role_matches
        })

    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)


@app.post("/generate-plan")
async def generate_plan(
    all_skills_json: str = Form(...),
    raw_text: str = Form(...),
    selected_role: str = Form(...),
    timeline_months: int = Form(...),
    preferred_level: str = Form(...)
):
    try:
        import json

        normalized_skills = json.loads(all_skills_json)

        gap = analyze_gap(normalized_skills, selected_role)

        roadmap_data = generate_roadmap(
            gap_data=gap,
            skills_master=skills_master,
            timeline_months=timeline_months
        )

        missing_for_resources = (
            gap.get("missing_core_skills", [])
            + gap.get("missing_secondary_skills", [])
            + gap.get("missing_optional_skills", [])
        )

        skill_resources = recommend_resources_for_skills(
            missing_for_resources,
            preferred_level=preferred_level
        )

        role_resources = recommend_resources_for_role(
            selected_role,
            preferred_level=preferred_level
        )

        companies = recommend_companies_for_role(selected_role)
        jobs = recommend_live_jobs(selected_role)

        return JSONResponse({
            "success": True,
            "selected_role": selected_role,
            "gap": gap,
            "roadmap": roadmap_data,
            "skill_resources": skill_resources,
            "role_resources": role_resources,
            "companies": companies,
            "jobs": jobs
        })

    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)