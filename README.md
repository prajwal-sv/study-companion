# AI Study Companion

AI Study Companion is a web app for studying from your own notes. Upload PDFs, ask questions grounded in those documents, practice with generated quizzes, track topic mastery, and get a proposed study plan.

The application has a **Next.js frontend**, a **FastAPI backend**, **PostgreSQL with pgvector** for user data and vector search, **Redis** for rate limits and cached answers, and an OpenAI-compatible LLM API for generation and embeddings.

<!-- EVAL-START -->
## Eval results

| Metric | Score | Minimum |
|---|---|---|
| hit_rate | 91% | 80% |
| citation_correctness | 91% | 80% |
| faithfulness | 82% | 80% |
| quiz_validity | 100% | 80% |

### Chunk size comparison

| Chunk size (words) | Hit rate |
|---|---|
| 150 | 91% |
| 300 | 91% |
<!-- EVAL-END -->

## Contents

- [What the app does](#what-the-app-does)
- [How it is built](#how-it-is-built)
- [Repository layout](#repository-layout)
- [Run it locally](#run-it-locally)
- [Configuration](#configuration)
- [Features and data flow](#features-and-data-flow)
- [HTTP API](#http-api)
- [Database model](#database-model)
- [Tests and evaluations](#tests-and-evaluations)
- [Known limitations and deployment notes](#known-limitations-and-deployment-notes)

## What the app does

1. A learner creates an account and signs in.
2. They upload PDF study material to the Library.
3. The backend extracts selectable text, splits it into overlapping chunks, creates embeddings, and stores the vectors.
4. Chat, Quiz, and Planner retrieve only the signed-in user's chunks and use them as source material.
5. Quiz attempts update topic mastery. The Dashboard summarizes scores and study streaks.
6. Users can export account data, remove individual PDFs, sign out, or request account deletion.

The sidebar is populated from the backend's enabled feature list, so adding a registered feature can add navigation without hard-coding it in the shell.

## How it is built

```text
Browser (Next.js / React)
  ├─ Account and feature pages
  ├─ TanStack Query for API data
  └─ Bearer JWT in localStorage
          │ JSON, multipart upload, and SSE
          ▼
FastAPI (backend/main.py)
  ├─ Auth and current-user dependency
  ├─ Feature registry and feature routers
  ├─ LLM gateway and embedding client
  ├─ Redis rate limits and answer cache
  └─ SQLAlchemy data access
          │
          ├─ PostgreSQL + pgvector
          ├─ Redis
          └─ Local uploads/ directory
```

### Main technologies

| Area | Technology |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript |
| Styling | Tailwind CSS 4 and shared CSS animations |
| Client data | TanStack Query |
| Charts | Recharts |
| Backend | FastAPI, Pydantic |
| Persistence | SQLAlchemy, PostgreSQL, Alembic |
| Vector search | pgvector, cosine distance |
| Cache and rate limits | Redis |
| PDF processing | pypdf |
| AI calls | OpenAI-compatible chat and embeddings APIs |
| Python checks | pytest, Ruff |
| Browser test setup | Playwright |

## Repository layout

```text
.
├── backend/
│   ├── main.py                  # FastAPI app, CORS, feature discovery
│   ├── core/
│   │   ├── auth/                # Password hashing, JWT, auth routes
│   │   ├── db/                  # Engine, sessions, shared SQLAlchemy models
│   │   ├── llm_gateway/         # Chat and embeddings providers
│   │   ├── retrieval/           # User-scoped vector search
│   │   ├── config.py
│   │   └── rate_limit.py
│   ├── features/
│   │   ├── account/
│   │   ├── chat/
│   │   ├── dashboard/
│   │   ├── library/
│   │   ├── planner/
│   │   ├── quiz/
│   │   └── _template/           # Feature scaffold; ignored by discovery
│   ├── migrations/              # Alembic environment and revisions
│   └── tests/
├── evals/                       # Retrieval, citation, quiz, and planner checks
├── frontend/
│   ├── app/
│   │   ├── (shell)/             # Authenticated application pages
│   │   └── login/
│   ├── shared/api/              # API client and generated OpenAPI types
│   └── tests/e2e/               # Playwright test location
├── uploads/                     # Runtime PDF storage; created on upload
├── .env.example                 # Local configuration template
├── alembic.ini
├── docker-compose.yml
└── requirements.txt
```

Feature directories (except names beginning with `_`) export a `feature` object from `manifest.py`. The registry in `backend/core/registry.py` discovers those manifests; `backend/main.py` includes enabled feature routers under `/api/{feature-name}` and exposes their labels at `/api/features`.

## Run it locally

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer and npm
- Docker with the Compose plugin
- An API key for an OpenAI-compatible chat/embedding provider

### 1. Install Python dependencies

Run these commands from the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

### 2. Configure environment variables

Create a local `.env` file from the template:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace the example LLM key and JWT secret. Keep `.env` private; never commit real credentials.

### 3. Start PostgreSQL and Redis

```bash
docker compose up -d
```

Compose starts PostgreSQL 16 with the pgvector image on port `5432` and Redis 7 on port `6379`. The default database name, user, and password in Compose match `.env.example`. These values are for local development only.

Wait for both containers to be ready before running migrations.

### 4. Apply database migrations

From the repository root, with the Python environment active:

```bash
alembic upgrade head
```

Migrations are under `backend/migrations/versions/`. Do not use `Base.metadata.create_all()` as a replacement for migrations.

### 5. Start the API

In a terminal at the repository root:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Useful local endpoints:

- Health check: <http://127.0.0.1:8000/>
- Swagger UI: <http://127.0.0.1:8000/docs>
- OpenAPI JSON: <http://127.0.0.1:8000/openapi.json>

### 6. Start the frontend

In a second terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open <http://localhost:3000>. Register an account, upload a text-based PDF in Library, and wait for its status to become `ready` before using Chat, Quiz, or Planner.

## Configuration

The backend loads `.env` through `python-dotenv`. The starter values are in [.env.example](./.env.example).

| Variable | Required | Purpose |
|---|---:|---|
| `DATABASE_URL` | Yes | SQLAlchemy PostgreSQL connection URL. |
| `REDIS_URL` | Yes | Redis connection for rate limits and cached chat answers. |
| `JWT_SECRET` | Yes | Signing key for 60-minute JWT access tokens. Use a long random secret. |
| `LLM_BASE_URL` | Yes | Base URL for the OpenAI-compatible provider. The backend appends `/chat/completions` or `/embeddings`. |
| `LLM_API_KEY` | Yes | Provider API key. |
| `LLM_MODEL` | Yes | Chat model name. |
| `LLM2_BASE_URL`, `LLM2_API_KEY`, `LLM2_MODEL` | No | Optional second non-streaming generation provider. |
| `LLM3_BASE_URL`, `LLM3_API_KEY`, `LLM3_MODEL` | No | Optional third non-streaming generation provider. |
| `EMBED_BASE_URL` | No | Optional separate embedding API base URL; defaults to `LLM_BASE_URL`. |
| `EMBED_API_KEY` | No | Optional separate embedding API key; defaults to `LLM_API_KEY`. |

Embeddings use the `gemini-embedding-001` model and are stored as 3072-dimensional vectors. `generate()` tries configured providers in order and retries timeouts or server errors; streaming generation currently uses only the primary `LLM_*` provider.

The frontend API base is currently hard-coded as `http://127.0.0.1:8000` in `frontend/shared/api/client.ts`. The API CORS allowlist in `backend/main.py` currently permits `http://localhost:3000`. Both settings need to be updated for a non-local environment.

## Features and data flow

### Accounts and authentication

- Registration stores a bcrypt password hash, never the clear-text password.
- Login returns a signed JWT with a 60-minute expiry.
- Protected API routes read the token from `Authorization: Bearer <token>` and load the corresponding user.
- The frontend stores the JWT in browser `localStorage`; logout clears it and returns to `/login`.

### Library: PDF upload, processing, and deletion

`POST /api/library/upload` accepts a multipart field named `file`.

1. The backend accepts files with a `.pdf` extension, verifies the `%PDF` header, and enforces a 10 MiB size limit.
2. It creates a document row and saves the file as `uploads/<document-id>.pdf`; the original filename is not used as a path.
3. A FastAPI background task extracts text with pypdf.
4. Pages with no extractable text are skipped. The current pipeline does not perform OCR on scanned/image-only pages.
5. Each page is divided into chunks of up to 300 words with a 50-word overlap. Chunk vectors are saved with the document ID, page number, and user ID.
6. The document status moves through `queued`, `parsing`, and either `ready` or `failed`.

The Library lists only the signed-in user's documents, can show text for a cited page, and can delete a PDF. Deletion removes the document's chunks and stored PDF, and clears cached answers that could cite it. Deleting while ingestion is running is handled by checking that the document still exists before saving the generated chunks.

### Chat: retrieval-augmented answers

Chat embeds the question, searches the user's chunks by cosine distance, and considers the four closest matches. Chunks farther than `0.6` cosine distance are excluded. The model is instructed to answer only from the retrieved source text, cite page numbers, and say when the notes do not contain the answer.

- `POST /api/chat/ask` returns a JSON answer and document/page citations.
- `POST /api/chat/stream` streams answer tokens as Server-Sent Events and sends citations at the end.
- The non-streaming answer is cached in Redis for 10 minutes.
- Retrieval is scoped by `user_id`, so another user's chunks are not eligible as sources.

### Quiz: practice from notes

- The user submits a topic and a difficulty (`easy`, `medium`, or `hard`).
- The service retrieves up to five relevant note chunks and asks the LLM for three multiple-choice questions.
- The response is validated as JSON with exactly four options per question and an answer that matches one option. The answers are hidden until the user responds.
- Answer checking is performed by the backend without another LLM call. Attempts are recorded and update topic mastery.
- A new mastery score is calculated as `70%` of the previous score plus `30%` of the latest result (a new topic starts at `0.5`).
- After two consecutive correct or incorrect answers, the suggested difficulty moves up or down by one level, within the `easy`–`hard` range.

### Planner: propose, review, approve

The Planner can save deadlines and propose a plan for the next seven days. The agent can inspect weak topics (mastery below `0.7`), upcoming deadlines, and relevant note snippets. It has at most six turns to return a validated schedule and is prompted to use no more than ten tasks.

Generating a proposal does **not** save it. The user can review and edit tasks in the frontend; only `POST /api/planner/approve` saves the approved tasks, grouped by date.

### Dashboard

The Dashboard reports mastery scores for practiced topics and a study streak. A streak counts consecutive days ending today or yesterday with at least one recorded quiz answer.

### Account

The Account page offers JSON data export, sign out, and a destructive account-deletion action that requires typing `DELETE`. Individual documents can also be deleted from Library.

**Current implementation caveat:** the account-deletion service references `User` and `LlmUsage` without importing those model names. Treat account deletion as unavailable until that backend issue is fixed and covered by a test. Sign out and account export are separate actions.

### Shared AI and request controls

- Chat, quiz generation, and planner proposals use the LLM gateway.
- Successful non-streaming calls record model, token counts, latency, and a cost field (currently recorded as `0`).
- Redis-backed per-user limits currently include: uploads (5/minute), chat (10/minute and 50/day), quiz generation (5/minute and 50/day), quiz answers (30/minute), and planner proposals (3/minute and 50/day).
- Rate-limited routes require Redis to be available.

## HTTP API

The full machine-readable contract is served at `/openapi.json`; browse and try endpoints at `/docs`. Feature routes are mounted at `/api/{feature-name}`. Unless listed as public below, routes require a bearer JWT.

### Public routes

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | API health check; returns `{"status":"ok"}`. |
| `GET` | `/api/features` | Enabled feature names, titles, and icons for the frontend navigation. |
| `POST` | `/api/auth/register` | Register with `{ "email": "...", "password": "..." }`. |
| `POST` | `/api/auth/login` | Login with the same body; returns `{ "access_token": "..." }`. |

### Authenticated routes

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/library/documents` | List the signed-in user's PDFs and processing statuses. |
| `POST` | `/api/library/upload` | Upload one PDF as multipart field `file`. |
| `DELETE` | `/api/library/documents/{document_id}` | Delete an owned PDF and its indexed chunks. |
| `GET` | `/api/library/page?document_id={id}&page={n}` | Read extracted text for one owned document page. |
| `POST` | `/api/chat/ask` | Ask a question; JSON body `{ "question": "..." }`. Returns answer and citations. |
| `POST` | `/api/chat/stream` | Ask a question with the same body; returns an SSE token/citation stream. |
| `POST` | `/api/quiz/generate` | Generate a quiz with `{ "topic": "...", "difficulty": "easy" }`. |
| `POST` | `/api/quiz/answer` | Submit `{ "quiz_id": 1, "question_id": 0, "user_answer": "..." }`. |
| `POST` | `/api/planner/deadlines` | Save `{ "title": "...", "due_date": "YYYY-MM-DD" }`. |
| `GET` | `/api/planner/proposal` | Build a proposed study plan without saving it. |
| `POST` | `/api/planner/approve` | Save an edited/approved `{ "tasks": [...] }` plan. |
| `GET` | `/api/dashboard/mastery` | Return topic scores and quiz-answer streak. |
| `GET` | `/api/account/export` | Export the user's stored data as JSON. |
| `DELETE` | `/api/account/me?confirm=DELETE` | Request deletion of the account and its data; see the caveat above. |

## Database model

Shared SQLAlchemy models live in `backend/core/db/models.py`; Alembic migrations are the source of truth for schema changes.

| Table | Stored data |
|---|---|
| `users` | Email, password hash, and creation time. |
| `documents` | Owner, filename, PDF status, and local storage path. |
| `chunks` | Owner/document IDs, extracted text, source page, and pgvector embedding. |
| `llm_usage` | Model, feature, token counts, latency, and cost value for AI calls. |
| `quizzes` | Owner, topic, difficulty, and generated question data. |
| `quiz_attempts` | Selected answer, correctness, topic, and quiz/question IDs. |
| `topic_mastery` | Per-user topic score. |
| `deadlines` | Per-user deadline title and date. |
| `study_plans` | Per-user approved tasks grouped by date. |

## Tests and evaluations

Run backend tests and lint from the repository root:

```bash
python -m pytest
ruff check backend
```

Backend tests cover authentication, feature discovery, chunking, LLM provider behavior, vector-search isolation, and PDF deletion behavior.

Run frontend checks from `frontend/`:

```bash
npm run lint
npm run build
npm run e2e
```

The Playwright configuration points to `frontend/tests/e2e/`; add browser specs there. `npm run gen-api` regenerates `frontend/shared/api/schema.d.ts` from a running backend's OpenAPI endpoint:

```bash
# Start the API first, then from frontend/
npm run gen-api
```

### Retrieval and quality evaluations

The `evals/` scripts use `evals/dataset.json` and the PDFs in `evals/docs/`. Several checks require a populated PostgreSQL database, Redis, a configured provider, and an evaluation user. `evals/seed.py` ingests the evaluation PDFs and prints the created user ID. Set `EVAL_USER_ID` to that ID before running the database-backed checks:

```powershell
$env:EVAL_USER_ID = "9"
python evals/hit_rate.py
python evals/citations.py
python evals/faithfulness.py
python evals/quiz_validity.py
python evals/planner_tools.py
python evals/check_thresholds.py
```

On macOS/Linux, set the variable with `export EVAL_USER_ID=9`. Use the actual ID printed by the seed step rather than assuming it is `9`.

- `hit_rate.py` checks whether a top-four retrieved chunk matches the expected PDF and page.
- `citations.py` checks whether expected source pages appear in the generated citations.
- `faithfulness.py` uses an LLM judge to assess whether answer facts are supported by retrieved text.
- `quiz_validity.py` checks whether a generated quiz parses and meets its expected shape.
- `planner_tools.py` checks the planner's tool sequence and that a proposal is not saved before approval.
- `compare_chunks.py` compares retrieval hit rate for 150- and 300-word chunks using the local evaluation PDFs.
- `check_thresholds.py` compares the recorded results against `evals/thresholds.json`.
- `write_readme.py` refreshes the generated evaluation block above.

Evaluation calls may consume provider quota. Current scores are a snapshot from `evals/results.json`, not a guarantee for every model/provider run.

## Known limitations and deployment notes

- The app is designed for local development by default. The frontend API URL and backend CORS allowlist are local addresses and must be configured for a deployed frontend/backend.
- Uploaded PDFs are written to the backend's local `uploads/` directory. They are not stored in object storage; use persistent storage and a cleanup/backup policy in a hosted environment.
- PDF ingestion uses FastAPI in-process background tasks. It is not a durable job queue; restarting the API during ingestion may interrupt the work.
- Image-only/scanned PDF pages are skipped because OCR is not implemented.
- Access tokens are stored in browser `localStorage`, expire after 60 minutes, and have no refresh-token flow.
- Streaming chat uses only the primary LLM provider, while non-streaming generation can try configured backup providers.
- CORS currently allows only `http://localhost:3000`.
- The Account deletion endpoint has the unresolved model-import issue noted above.
- No Vercel project configuration is committed in this repository. A production deployment also needs a reachable PostgreSQL/pgvector database, Redis, provider credentials, persistent PDF storage, correct CORS/API URLs, and working account deletion.
