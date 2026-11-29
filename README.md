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
