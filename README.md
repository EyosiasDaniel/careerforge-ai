# careerforge-ai
AI-powered career development platform featuring resume analysis, semantic job matching, skill gap detection, and intelligent interview preparation.

## Day 3: Resume analysis

From the repository root:

```sh
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and use POST /api/v1/resumes/analyze with a PDF file.
The response includes filename, page_count, normalized text, and recognized skills.

```sh
python -m pytest -q
```

The endpoint accepts text-based PDFs up to 5 MiB and 20 pages. Scanned and encrypted PDFs are not supported. PDF extraction uses PyMuPDF; Unicode NFKC normalization and whitespace cleanup precede skill recognition. Skill extraction is dictionary-based and does not infer proficiency or context. Uploaded resumes are not intentionally persisted by the application; the API returns extracted personal text, so use synthetic resumes during development. Before public deployment, add authentication, request-body limits at the proxy, rate limiting and isolated PDF processing.

### Example response

```json
{"filename":"sample.pdf","page_count":1,"text":"Python and SQL","skills":["Python","SQL"]}
```

The parser, text cleaner and skill extractor are separate modules under `backend/app`. The tests generate synthetic PDFs in memory and cover invalid documents, size and page limits, and skill matching. PyMuPDF is dual-licensed under AGPL/commercial terms; review licensing before distributing or operating a proprietary service.

## Day 4: Semantic job matching

POST /api/v1/matching/analyze accepts JSON:

```json
{"resume_text":"Python developer experienced in FastAPI, SQL and machine learning.","job_description":"Seeking a Python engineer with FastAPI and machine learning experience."}
```

The service lazily loads sentence-transformers/all-MiniLM-L6-v2 on CPU, caches the model per process, generates normalized 384-dimensional embeddings and calculates cosine similarity. The first model load requires internet access unless already cached. No API key is required for the public model. Text is processed locally during inference.

The response contains cosine_similarity and match_score (cosine similarity clipped to 0–1 and multiplied by 100). This is not a hiring probability or a validated measure of candidate qualifications. Long inputs may be truncated by the model; chunking is planned. Use synthetic data during development. Do not use this score alone to make employment decisions.

Run python -m pytest -v from backend. Matching unit and API tests mock inference to avoid model downloads. For real inference, use Swagger at /docs with the example above.

## Day 5: Explainable skill gap analysis

POST /api/v1/matching/skill-gap compares recognized technical skill mentions without loading the transformer. POST /api/v1/matching/career-analysis returns both semantic_match and skill_gap using the same request body. The existing /analyze endpoint is unchanged.

```json
{"resume_text":"Python, Java, SQL, FastAPI, Git and Machine Learning","job_description":"Python, SQL, FastAPI, Git, Machine Learning, Docker, AWS and PyTorch"}
```

Expected skill coverage is 62.5 (5 of 8 recognized job skills). Missing mentions are AWS, Docker and PyTorch; Java is an additional resume skill. Coverage is null if no job skills are recognized. The hybrid endpoint reports semantic similarity and skill coverage separately rather than assigning an arbitrary combined weight.

The dictionary recognizes aliases, deduplicates mentions and uses set intersection and difference. It does not verify proficiency, distinguish mandatory from optional skills, handle negation reliably or recognize skills outside the dictionary. Missing mentions do not prove a person lacks a skill. Use the output for applicant self-assessment, not automated hiring decisions.

No new dependencies are required. Run python -m pytest -v from backend; hybrid API tests mock model inference. Verify real inference through Swagger at /docs.
