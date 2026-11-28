"""Compatibility facade for the resume analysis pipeline."""
from app.services.pdf_parser import parse_pdf as parse_document
from app.services.skill_extractor import SKILLS, extract_skills
from app.utils.text_cleaner import preprocess_text


def parse_pdf(data: bytes) -> tuple[str, int]:
    parsed = parse_document(data)
    return preprocess_text(parsed.text), parsed.pages
