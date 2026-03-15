import io
import re
from typing import Dict, Any

import pdfplumber
import fitz  # PyMuPDF


SECTION_KEYWORDS = {
    "education": ["education", "academic background", "academics"],
    "experience": ["experience", "work experience", "professional experience", "employment"],
    "projects": ["projects", "academic projects", "personal projects"],
    "skills": ["skills", "technical skills", "core competencies", "competencies"],
    "certifications": ["certifications", "certificates", "licenses"],
    "achievements": ["achievements", "awards", "honors"],
    "leadership": ["leadership", "positions of responsibility", "activities", "extracurricular"]
}


def _clean_text(text: str) -> str:
    if not text:
        return ""

    # Normalize line endings and tabs
    text = text.replace("\r", "\n").replace("\t", " ")

    # Collapse repeated spaces
    text = re.sub(r"[ ]{2,}", " ", text)

    # Collapse too many blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def _extract_with_pdfplumber(file_bytes: bytes) -> str:
    text_parts = []

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return "\n".join(text_parts)


def _extract_with_pymupdf(file_bytes: bytes) -> str:
    text_parts = []

    doc = fitz.open(stream=file_bytes, filetype="pdf")
    for page in doc:
        page_text = page.get_text("text")
        if page_text:
            text_parts.append(page_text)

    return "\n".join(text_parts)


def extract_resume_text(uploaded_file) -> str:
    """
    Extract raw text from uploaded PDF.
    Tries pdfplumber first, then PyMuPDF as fallback.
    """
    file_bytes = uploaded_file.read()

    text = ""
    try:
        text = _extract_with_pdfplumber(file_bytes)
    except Exception:
        text = ""

    if not text.strip():
        try:
            text = _extract_with_pymupdf(file_bytes)
        except Exception:
            text = ""

    # Reset pointer so file can be reused later if needed
    uploaded_file.seek(0)

    return _clean_text(text)


def extract_sections(text: str) -> Dict[str, str]:
    """
    Best-effort section splitter.
    It is heuristic-based, so not perfect, but helpful.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    sections = {key: [] for key in SECTION_KEYWORDS.keys()}
    sections["other"] = []

    current_section = "other"

    for line in lines:
        line_lower = line.lower()

        matched_section = None
        for section_name, keywords in SECTION_KEYWORDS.items():
            if any(line_lower == kw for kw in keywords):
                matched_section = section_name
                break

        if matched_section:
            current_section = matched_section
        else:
            sections[current_section].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items() if v}


def parse_resume(uploaded_file) -> Dict[str, Any]:
    """
    Main parser function used by the app.
    Returns:
    {
        "raw_text": ...,
        "sections": {...},
        "word_count": ...
    }
    """
    raw_text = extract_resume_text(uploaded_file)
    sections = extract_sections(raw_text)

    return {
        "raw_text": raw_text,
        "sections": sections,
        "word_count": len(raw_text.split())
    }