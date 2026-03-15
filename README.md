# AI Career Intelligence Platform

AI Career Intelligence Platform is an end-to-end web application that helps users transform a resume into a structured career development plan.

The platform allows a user to upload a resume, extract and normalize skills, identify the most relevant career roles, analyze skill gaps for a selected role, generate a personalized roadmap, and recommend learning resources, companies, and live jobs.

## Features

- Resume upload and PDF parsing
- Skill extraction and normalization
- Multi-role career matching
- Skill gap analysis
- Personalized roadmap generation
- Skill-based and role-based learning resources
- Recommended companies by role
- Live job suggestions
- FastAPI backend with HTML, CSS, and JavaScript frontend

## Project Flow

1. User uploads a resume in PDF format  
2. Resume text is parsed and cleaned  
3. Skills are extracted and normalized  
4. Matching career roles are generated  
5. User selects a target role and timeline  
6. Skill gap analysis is computed  
7. A roadmap is created for the selected timeline  
8. Learning resources, company suggestions, and jobs are recommended  

## Tech Stack

### Backend
- Python
- FastAPI

### Frontend
- HTML
- CSS
- JavaScript

### Data / Logic Layer
- Custom JSON-based role, skill, alias, company, and learning resource datasets
- O*NET API
- ESCO API
- Adzuna API

## Project Structure

```text
ai-career-roadmap/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── config/
│   └── settings.py
│
├── data/
│   ├── skills_master.json
│   ├── roles_master.json
│   ├── role_skill_map.json
│   ├── learning_resources.json
│   ├── companies_by_role.json
│   ├── skill_aliases.json
│
├── modules/
│   ├── resume_parser.py
│   ├── skill_extractor.py
│   ├── skill_normalizer.py
│   ├── role_matcher.py
│   ├── gap_analyzer.py
│   ├── roadmap_generator.py
│   ├── recommender.py
│
├── services/
│   ├── taxonomy_service.py
│   ├── jobs_service.py
│   └── cache_service.py
│
├── api/
│   ├── onet_api.py
│   ├── esco_api.py
│   └── jobs_api.py
│
├── cache/
│   ├── roles_cache.json
│   ├── jobs_cache.json
│   └── skills_cache.json
│
├── assets/
│   └── sample_resume.pdf
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── utils/
    └── helpers.py
