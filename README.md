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

## Day 6: Personalized learning roadmaps

POST /api/v1/recommendations/roadmap accepts:

```json
{"resume_text":"Python, Java, SQL, FastAPI, Git and Machine Learning","job_description":"Python, SQL, FastAPI, Git, Machine Learning, Docker, AWS and PyTorch","hours_per_day":4,"days_per_week":5}
```

Expected ordered steps: Docker (15 hours), PyTorch (35 hours), AWS (30 hours). Total: 80 hours, 20 study days, 4 estimated weeks. Schedule inputs default to 4 hours/day and 5 days/week, with allowed ranges 1–8 hours and 1–7 days.

The six-skill curated catalog supplies recommended prerequisites, topics, difficulty, project exercises and resource links. The engine recursively collects missing prerequisites, then selects ready skills by descending priority (5 * importance + 2 * direct planned dependents - difficulty rank), breaking ties alphabetically. Prerequisites always take precedence. Resume mentions are treated as presumed familiarity, not verified proficiency. The AWS Docker prerequisite is specific to the container deployment learning path, not a universal AWS requirement.

Unsupported recognized missing skills are listed explicitly with partial status; no hours are estimated for them. Other statuses are ready, no_gaps_detected and no_job_skills_detected. The catalog is intentionally limited; estimates and weights are heuristic, not validated mastery times. Skills outside the extractor dictionary cannot be detected. Resource links are curated starting points, not live-verified courses. Cloud exercises may incur charges.

No new dependencies or model inference are required for this endpoint. Run python -m pytest -v from backend and verify the example through Swagger /docs.

## Day 7: Generative AI career advisor

Install updated requirements in the existing virtual environment. Copy .env.example to .env at the repository root (do not overwrite an existing .env). Set OPENAI_API_KEY locally and choose OPENAI_MODEL (default gpt-4o-mini; use an available structured-output model). Never commit credentials. API billing is separate from ChatGPT subscriptions.

POST /api/v1/advisor/analyze accepts the same JSON as the Day 6 roadmap endpoint. The response contains analysis, roadmap and advice (summary, strengths, priority_improvements, project_recommendations, next_steps, cautions). The deterministic metrics are returned unchanged. Only canonical skill labels, numeric metrics and curated roadmap data are sent to OpenAI; raw resume and job text are not sent. Derived data still leaves the application, so obtain user consent before real use. store=False disables response storage for retrieval, not all provider retention.

The Responses API uses a Pydantic structured-output schema, 1500 output tokens, 30-second per-request timeout and at most one retry. Missing configuration or rate limits return 503, timeout 504, other provider errors or incomplete/refused/invalid outputs 502. No provider error details or secrets are returned. Existing endpoints work without an API key. Advice is generated and may be inaccurate; skill mentions do not establish proficiency. Do not use this for hiring decisions.

Run python -m pytest -v from backend; advisor tests mock external inference and semantic matching where appropriate. For a live smoke test use synthetic resume/job text in Swagger /docs after setting credentials. This incurs API usage. Before public deployment add authentication, rate limits, spending controls, consent, monitoring and output safety evaluation. See https://developers.openai.com/api/docs/guides/structured-outputs and https://openai.com/api/pricing/.

## Day 8: AI interview practice

Uses the existing OpenAI configuration and shared structured-output adapter; no new dependencies.

POST /api/v1/interviews/questions accepts resume_text, job_description, difficulty (beginner/intermediate/advanced), question_type (technical/behavioral/mixed), and count (1–5). Only recognized canonical skills and gap metrics are sent to the provider. Returns questions with category, skill and rubric. Mixed sets of two or more must contain both categories.

POST /api/v1/interviews/evaluate accepts question, answer, difficulty, category (technical/behavioral), and consent_to_external_processing: true. Unlike question generation, evaluation sends the supplied question and answer text to OpenAI. Use synthetic data and do not include personal, confidential or proprietary information. Consent is required but does not anonymize text.

The model assigns four formative rubric scores (accuracy, relevance, clarity, completeness), each 0–5. Python validates the range and computes the equal-weight score as 5 times their sum (0–100). Feedback includes strengths, improvements and an illustrative sample answer. This is subjective practice feedback, not a validated hiring assessment or verification of experience. No interview session persistence yet.

Question generation allows 2200 output tokens; evaluation allows 1500. Existing timeout, retry and provider error handling apply. Run python -m pytest -v from backend. Tests mock the LLM. Use Swagger for paid live smoke tests. Public deployment still requires authentication, rate limits, spending controls and privacy safeguards.

## Day 9: Local analysis history

SQLite uses Python's standard library, so no additional dependencies are required. The database is created lazily at backend/careerforge.db (ignored by Git). Set the process environment variable CAREERFORGE_DB_PATH to override the location; the parent directory must exist.

- POST /api/v1/history/analyses: accepts resume_text, job_description and consent_to_storage: true; computes and saves derived analysis, returning a UUID and UTC creation timestamp (201).
- GET /api/v1/history/analyses: lists records newest first, with limit (1–100, default 20) and offset (default 0).
- GET /api/v1/history/analyses/{record_id}: retrieves a saved record.
- DELETE /api/v1/history/analyses/{record_id}: deletes a record (204); unknown IDs return 404.

Raw resume and job text are not persisted. Existing matching endpoints remain stateless. Derived skills and scores may still be personal information. Deletion removes the logical record, not necessarily all disk remnants or backups. This is a single-user local prototype: no authentication, ownership isolation, encryption or migration framework yet. Do not expose these endpoints publicly. Use synthetic data and bind the development server to localhost. Future deployment requires authenticated ownership checks, retention controls and production database migrations.

Run python -m pytest -v from backend. History tests use isolated temporary databases and mocked semantic inference. Live history calls use local embeddings, not paid OpenAI requests.

## Day 10: React dashboard

The frontend uses React, TypeScript and Vite. Use a supported Node.js LTS release (22 or 24) and npm. From the repository root, start the backend in one terminal with the existing virtual environment active:

    python -m uvicorn app.main:app --app-dir backend --reload

In a second terminal:

    cd frontend
    npm install
    npm run build
    npm run dev

On Windows PowerShell use npm.cmd if npm.ps1 is blocked. Open http://127.0.0.1:5173. Vite proxies /api requests to the local FastAPI server, so no CORS changes or browser API keys are needed. Both servers bind to loopback. For production, configure a same-origin reverse proxy; the Vite dev server is not a production server.

Smoke test: load the synthetic example, analyze it, verify matching/missing/additional skills and separate semantic and coverage metrics. Upload a synthetic text-based PDF, verify extracted text, and try an invalid file. Stop the backend and confirm a readable error. Resize the browser to a mobile width. Run npm run build to type-check and bundle. Commit the generated package-lock.json after successful installation to enable reproducible npm ci builds; it is not yet generated.

This initial dashboard uses local resume parsing and semantic/skill analysis only. It does not persist inputs or invoke the paid LLM. Roadmaps, interview coaching and history UI are future work. No authentication or production deployment is included. Use synthetic data.

## Day 11: Advanced frontend workspace

The existing dashboard now includes navigation for learning roadmaps, AI advice, interview practice and saved analysis history. All tools use the resume and job description above; generated results are snapshots. No new dependencies or backend changes. The advisor and interview tools require explicit UI consent and use paid OpenAI requests. Evaluation sends the selected question and answer to OpenAI; use synthetic data. History requires separate storage consent and supports save, list, pagination, view and confirmed deletion. History is local single-user only, not safe for public exposure. The displayed interview rubric is for practice; evaluation uses the backend's general four scoring criteria.

Run npm run build and npm run dev in frontend with FastAPI running. Load the sample, generate a roadmap (80 hours at 4 hours/day, 5 days/week), save/view/delete a history record, and optionally test the paid advisor and interview flows with synthetic inputs. Verify consent disables paid actions, errors are visible and navigation works at mobile widths. Automated frontend tests and production deployment are not included yet.

## Day 12: Portfolio MVP and local container deployment

Architecture: React/TypeScript dashboard → FastAPI REST API → PDF parsing, canonical skill extraction, MiniLM embeddings/cosine similarity, dependency-aware roadmap, optional OpenAI structured advice/interview feedback, and opt-in SQLite history.

The multi-stage Dockerfile builds the frontend and installs the CPU backend in a non-root container. Compose publishes only to localhost and keeps the database and model cache in a named volume. The API key is supplied at runtime from the local environment or Compose .env, never baked into the image. Baseline security headers prevent framing and MIME sniffing, suppress referrer information and discourage caching API responses. These are not a substitute for authentication, authorization, HTTPS, rate limiting, request-size controls, spending limits or a privacy review.

Verification from repository root:
- Activate the Python virtual environment, then run `cd backend` and `python -m pytest -v`.
- From frontend, run `npm install`, `npm run test`, and `npm run build`. API contract tests use mocked fetch and no paid calls. Commit the generated package-lock.json if not already tracked.
- With Docker Desktop running and local development servers stopped, run `docker compose up --build -d`, then `docker compose ps` and `docker compose logs --tail=50`.
- Open http://127.0.0.1:8000/dashboard/ and test the synthetic example. API documentation remains at /docs. First inference may download model weights.
- Stop with `docker compose down`; this preserves the named volume. Removing the volume destroys its saved data and model cache.

The image build and live container smoke test must be verified locally. Dependency resolution requires network access; without a committed npm lock file the image falls back to npm install and is not fully reproducible. The container is a local portfolio demo, not a production deployment. PyMuPDF licensing must be reviewed before distribution. No validated hiring predictions are claimed.
