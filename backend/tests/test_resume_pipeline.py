import pymupdf
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.resume import parse_pdf, extract_skills, preprocess_text

client = TestClient(app)
URL = "/api/v1/resumes/analyze"


def pdf_bytes(text="Python, JavaScript, C++, SQL and Docker", pages=1):
    with pymupdf.open() as doc:
        for _ in range(pages):
            page = doc.new_page()
            if text:
                page.insert_text((72, 72), text)
        return doc.tobytes()


def test_normalization():
    assert preprocess_text("Ｐｙｔｈｏｎ\n  SQL") == "Python SQL"


def test_skill_boundaries():
    assert extract_skills("JavaScript C++ C# GitHub Python python") == [
        "C#", "C++", "GitHub", "JavaScript", "Python"
    ]


def test_parse_multiple_pages():
    text, pages = parse_pdf(pdf_bytes(pages=2))
    assert pages == 2
    assert text.count("Python") == 2


@pytest.mark.parametrize("data", [b"", b"not pdf", b"%PDF-broken"])
def test_invalid_pdf(data):
    with pytest.raises(ValueError):
        parse_pdf(data)


def test_blank_pdf():
    with pytest.raises(ValueError):
        parse_pdf(pdf_bytes(""))


def test_page_limit():
    with pytest.raises(ValueError):
        parse_pdf(pdf_bytes(pages=21))


def test_upload():
    response = client.post(URL, files={"file": ("resume.pdf", pdf_bytes(), "application/pdf")})
    assert response.status_code == 200
    result = response.json()
    assert result["page_count"] == 1
    assert result["filename"] == "resume.pdf"
    assert "Python" in result["skills"]


@pytest.mark.parametrize("name,data,status", [
    ("resume.txt", b"test", 415),
    ("resume.pdf", b"invalid", 422),
    ("resume.pdf", b"x" * (5 * 1024 * 1024 + 1), 413),
])
def test_upload_rejection(name, data, status):
    assert client.post(URL, files={"file": (name, data)}).status_code == status
