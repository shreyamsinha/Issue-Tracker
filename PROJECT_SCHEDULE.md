# 📋 Issue Tracker — Enhanced Project Schedule

> **Project:** Issue Tracker — FastAPI + Next.js + TypeScript + Docker + AWS
> **Duration:** April 23 (Thursday) → May 5 (Tuesday) — 13 days
> **Sprints:** 2 sprints (7 days + 6 days)
> **Team:** Shreyam · Manas · Dennis · Aditya

---

## 🛠️ Tech Stack (Actual)

| Layer | Technology |
|-------|-----------|
| Backend Framework | **FastAPI** + **Pydantic v2** + **Uvicorn** |
| Frontend Framework | **Next.js 16** + **React 19** + **Tailwind CSS 4** |
| Database | **PostgreSQL 15** + **SQLAlchemy** + **Alembic** |
| Auth | **JWT** (python-jose / PyJWT) |
| Python Version | **3.13** |
| Python Tooling | **uv** (package manager) · **ruff** (linter + formatter) · **mypy** (type checker) · **bandit** (security) |
| Frontend Tooling | **pnpm** (package manager) · **ESLint** · **TypeScript** |
| Testing | **pytest** + **httpx** (backend) · **Playwright** (E2E) |
| Containerisation | **Docker** + **Docker Compose** |
| Deployment | **AWS** (ECR + ECS/Lightsail + RDS + S3/CloudFront or Amplify) |
| CI/CD | **GitHub Actions** |

---

## 👥 Team Roles

| Member | Primary Responsibility | Ownership |
|--------|----------------------|-----------|
| **Shreyam** | Infra, CI/CD governance, deployment coordination, documentation | `/` root, `.github/`, `docker-compose*.yml` |
| **Manas** | Backend — FastAPI, DB, models, API endpoints, backend Docker | `/backend` |
| **Dennis** | Frontend — Next.js, UI components, pages, frontend Docker | `/frontend` |
| **Aditya** | Testing, DevOps, Docker production builds, deployment, backend support | `/backend/tests`, Docker prod files, AWS |

---

## 🏷️ Label Reference

| Category | Labels |
|----------|--------|
| Type | `feature` · `bug` · `chore` · `ci/cd` · `test` |
| Area | `frontend` · `backend` · `fullstack` · `infra` · `database` · `deployment` |
| Sprint | `sprint::1` · `sprint::2` |
| Epic | `epic::setup` · `epic::ci-cd` · `epic::auth` · `epic::issues` · `epic::deployment` |

---

## 🗓️ Milestones

| Milestone | Issues | Duration | Due |
|-----------|--------|----------|-----|
| **Sprint 1 — Foundation + Core** | #1 – #24 | Apr 23 – Apr 29 | Wed Apr 29 |
| **Sprint 2 — Deploy + Polish** | #25 – #54 | Apr 30 – May 5 | Tue May 5 |

---

## 📅 Day-by-Day Schedule

### Sprint 1: Apr 23 (Thu) → Apr 29 (Wed)

```
┌──────────┬────────────┬───────────────────────────────────────────────────────┐
│   Date   │    Day     │  Focus                                                │
├──────────┼────────────┼───────────────────────────────────────────────────────┤
│ Apr 23   │ Thu (D1)   │  Repo setup · GitHub config · Pre-commit hooks       │
│ Apr 24   │ Fri (D2)   │  CI pipelines · Docker dev setup                     │
│ Apr 25   │ Sat (D3)   │  DB config · FastAPI bootstrap · Backend Docker      │
│ Apr 26   │ Sun (D4)   │  Auth backend · Auth tests · Frontend scaffolding    │
│ Apr 27   │ Mon (D5)   │  Auth frontend · Issues model · Issues API           │
│ Apr 28   │ Tue (D6)   │  Issues tests · Issues frontend pages                │
│ Apr 29   │ Wed (D7)   │  Issues frontend complete · Sprint 1 buffer/fixes    │
└──────────┴────────────┴───────────────────────────────────────────────────────┘
```

### Sprint 2: Apr 30 (Thu) → May 5 (Tue)

```
┌──────────┬────────────┬───────────────────────────────────────────────────────┐
│   Date   │    Day     │  Focus                                                │
├──────────┼────────────┼───────────────────────────────────────────────────────┤
│ Apr 30   │ Thu (D8)   │  Comments backend · Filters backend · CI upgrades    │
│ May 1    │ Fri (D9)   │  Comments frontend · Filters frontend · Pagination   │
│ May 2    │ Sat (D10)  │  Production Docker images · Error standardisation    │
│ May 3    │ Sun (D11)  │  AWS deployment (RDS + backend + frontend)           │
│ May 4    │ Mon (D12)  │  E2E tests · UI polish · Deploy workflows · Bugfix  │
│ May 5    │ Tue (D13)  │  Final verification · Demo recording · README · Retro│
└──────────┴────────────┴───────────────────────────────────────────────────────┘
```

---

## 🟦 SPRINT 1 — FOUNDATION + CORE (Apr 23 – Apr 29)

> **Goal:** CI running · Auth working · Issues CRUD working · Docker local dev ready · DB up

---

### Epic: Setup & Governance

#### Issue #1 — Monorepo Setup + Initial Structure
**Owner:** Shreyam · **Day:** D1 (Apr 23) · **Labels:** `chore` `infra` `epic::setup` `sprint::1`

**Description:** Bootstrap the repository with the agreed-upon folder structure.

**Tasks:**
- [ ] Create GitHub repo: `issue-tracker`
- [ ] Create top-level folder layout:
  ```
  /backend          ← FastAPI project (managed by uv)
  /frontend         ← Next.js project (managed by pnpm)
  .github/          ← Actions workflows + PR template
  .pre-commit-config.yaml
  README.md
  docker-compose.yml
  docker-compose.prod.yml
  .env.example
  pyproject.toml    ← root-level (pre-commit, workspace config)
  ```
- [ ] Add `.gitignore` covering Python, Node, Docker, env files, `.venv`, `node_modules`, `.next`
- [ ] Add base `README.md` with project title, tech stack, and "Getting Started" placeholder
- [ ] Add `.env.example` with all expected env vars documented

**Acceptance Criteria:**
- Repo is accessible and all teammates can clone
- Folder structure matches the above
- `.env.example` documents every variable the app needs

---

#### Issue #2 — GitHub Project Setup & Branch Rules
**Owner:** Shreyam · **Day:** D1 (Apr 23) · **Labels:** `chore` `infra` `epic::setup` `sprint::1`

**Description:** Configure GitHub so the team workflow is enforced by the platform.

**Tasks:**
- [ ] Create all labels listed in Label Reference above
- [ ] Create milestones: "Sprint 1 — Foundation + Core" and "Sprint 2 — Deploy + Polish"
- [ ] Set branch protection on `main`:
  - Require PR before merge
  - Require at least 1 approval
  - Require CI to pass before merge
- [ ] Add PR template (`.github/pull_request_template.md`) covering: what changed, how tested, checklist
- [ ] Add `CODEOWNERS` file:
  ```
  /backend    @Manas
  /frontend   @Dennis
  /backend/tests  @Aditya
  *           @Shreyam
  ```

**Acceptance Criteria:**
- Direct push to `main` is blocked
- Merging without CI passing is blocked
- PR template appears automatically on new PRs

---

#### Issue #3 — Pre-commit Hooks Setup
**Owner:** Shreyam + Manas · **Day:** D1 (Apr 23) · **Labels:** `chore` `ci/cd` `epic::setup` `sprint::1`

**Description:** Enforce code quality locally before anything hits CI.

**Tasks:**
- [ ] Create `.pre-commit-config.yaml` at repo root with:

  **Python hooks (backend):**
  - `ruff` — linter + formatter (replaces black, isort, flake8)
  - `ruff format` — code formatting
  - `mypy` — type checker
  - `bandit` — security linter
  - `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `check-json` (from `pre-commit-hooks`)

  **JavaScript/TypeScript hooks (frontend):**
  - `eslint` via shell hook (runs `pnpm lint`)

- [ ] Verify `pyproject.toml` has ruff + mypy config (already present)
- [ ] Document in README: `pre-commit install` step after cloning
- [ ] Run `pre-commit run --all-files` and fix all baseline issues

**Acceptance Criteria:**
- `pre-commit install` works after a fresh clone
- Committing badly formatted Python or TS is rejected locally
- All existing files pass hooks after baseline cleanup

---

### Epic: CI/CD Foundation 🔥

#### Issue #4 — Backend CI Pipeline (FastAPI + pytest)
**Owner:** Manas · **Day:** D2 (Apr 24) · **Labels:** `ci/cd` `backend` `epic::ci-cd` `sprint::1`

**Description:** GitHub Actions workflow that runs on every PR targeting `main`, validating the FastAPI backend.

**Tasks:**
- [ ] Create `.github/workflows/backend-ci.yml`
- [ ] Steps:
  - Checkout code
  - Setup Python 3.13
  - Install uv
  - `uv sync` in `/backend` (installs deps from `pyproject.toml`)
  - Run `uv run ruff check backend/` — linting
  - Run `uv run ruff format --check backend/` — format check
  - Run `uv run mypy backend/` — type checking
  - Run `uv run bandit -r backend/app/` — security scan
  - Run `uv run pytest -q --tb=short --cov=app` — tests
- [ ] Add `services:` block for PostgreSQL 15 in the workflow (when DB is needed)
- [ ] Set env vars: `DATABASE_URL`, `SECRET_KEY`, `DEBUG=True`
- [ ] Trigger: `on: pull_request: branches: [main]` + `on: push: branches: [main]`

**Acceptance Criteria:**
- CI runs on every PR to `main`
- A test failure causes the pipeline to fail and blocks merge
- A linting/formatting violation causes the pipeline to fail

---

#### Issue #5 — Frontend CI Pipeline (Next.js + TypeScript)
**Owner:** Dennis · **Day:** D2 (Apr 24) · **Labels:** `ci/cd` `frontend` `epic::ci-cd` `sprint::1`

**Description:** GitHub Actions workflow validating the Next.js frontend on every PR.

**Tasks:**
- [ ] Create `.github/workflows/frontend-ci.yml`
- [ ] Steps:
  - Checkout code
  - Setup Node.js 22
  - Setup pnpm
  - `pnpm install --frozen-lockfile` in `frontend/issue-tracker`
  - `pnpm lint` — ESLint
  - `pnpm build` — Next.js production build (catches TS errors)
  - Upload `.next/` build output as artifact (7-day retention)
- [ ] Trigger: same as backend CI

**Acceptance Criteria:**
- CI runs and build artifact is uploaded
- TypeScript errors cause the pipeline to fail (caught by `next build`)
- ESLint errors cause the pipeline to fail

---

### Epic: Docker & Local Dev

#### Issue #6 — Docker Setup for Backend (FastAPI)
**Owner:** Manas · **Day:** D2–D3 (Apr 24–25) · **Labels:** `chore` `infra` `epic::setup` `sprint::1`

**Description:** Containerise the FastAPI backend so every developer's local environment is identical.

**Tasks:**
- [ ] Create `backend/Dockerfile`:
  ```dockerfile
  FROM python:3.13-slim
  # Install uv
  COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
  WORKDIR /app
  COPY pyproject.toml uv.lock ./
  RUN uv sync --frozen
  COPY . .
  EXPOSE 8000
  CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
  ```
- [ ] Create `backend/.dockerignore`
- [ ] Create root `docker-compose.yml` with services:
  - `db` — postgres:15, named volume, env vars from `.env`
  - `backend` — builds from `backend/Dockerfile`, mounts code volume, depends_on `db`, port 8000
  - `frontend` — builds from `frontend/Dockerfile`, port 3000
- [ ] Verify: `docker compose up` starts all services and FastAPI is reachable at `localhost:8000`

**Acceptance Criteria:**
- `docker compose up --build` succeeds from a clean state
- FastAPI docs accessible at `localhost:8000/docs`
- Changing a Python file reflects without rebuild (volume mount + `--reload`)

---

#### Issue #7 — Docker Setup for Frontend (Next.js)
**Owner:** Dennis · **Day:** D2–D3 (Apr 24–25) · **Labels:** `chore` `infra` `epic::setup` `sprint::1`

**Description:** Containerise the Next.js frontend for local development.

**Tasks:**
- [ ] Create `frontend/issue-tracker/Dockerfile` (dev stage):
  ```dockerfile
  FROM node:22-alpine
  RUN corepack enable && corepack prepare pnpm@latest --activate
  WORKDIR /app
  COPY package.json pnpm-lock.yaml ./
  RUN pnpm install --frozen-lockfile
  COPY . .
  EXPOSE 3000
  CMD ["pnpm", "dev"]
  ```
- [ ] Create `frontend/issue-tracker/.dockerignore`
- [ ] Configure Next.js rewrites in `next.config.mjs` to proxy `/api` → `http://backend:8000`
- [ ] Verify: hot reload works via volume mount in compose

**Acceptance Criteria:**
- `docker compose up` starts the frontend at `localhost:3000`
- Editing a `.js/.tsx` file triggers hot reload without container restart
- API calls from frontend to `/api/...` reach the FastAPI backend

---

#### Issue #8 — PostgreSQL Service + FastAPI DB Config
**Owner:** Manas · **Day:** D3 (Apr 25) · **Labels:** `chore` `database` `infra` `epic::setup` `sprint::1`

**Description:** Wire FastAPI to the Postgres container and set up SQLAlchemy + Alembic.

**Tasks:**
- [ ] Add `sqlalchemy`, `asyncpg`, `alembic`, `python-dotenv` to `pyproject.toml` dependencies
- [ ] Create `app/db/session.py` — async SQLAlchemy engine + session factory
- [ ] Create `app/db/base.py` — declarative base
- [ ] Create `app/core/config.py` — Pydantic `Settings` class reading from env
- [ ] Initialise Alembic: `alembic init alembic` in `/backend`
- [ ] Configure `alembic.ini` + `alembic/env.py` to use `DATABASE_URL` from env
- [ ] Add `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT` to `.env.example`
- [ ] Verify: `alembic upgrade head` runs on `docker compose up`

**Acceptance Criteria:**
- First `docker compose up` runs all migrations automatically
- `docker compose down -v && docker compose up` re-runs cleanly from scratch
- `alembic upgrade head` works inside the container

---

### Epic: Authentication

#### Issue #9 — FastAPI Project Structure + Settings
**Owner:** Manas · **Day:** D3 (Apr 25) · **Labels:** `chore` `backend` `epic::setup` `sprint::1`

**Description:** Establish the FastAPI project structure with proper config before any feature work.

**Tasks:**
- [ ] Organise backend structure:
  ```
  backend/
    app/
      __init__.py
      main.py
      core/
        config.py      ← Pydantic Settings (SECRET_KEY, DATABASE_URL, etc.)
        security.py    ← JWT creation + verification
        dependencies.py ← get_current_user dependency
      db/
        session.py     ← async engine + SessionLocal
        base.py        ← SQLAlchemy Base
      models/          ← SQLAlchemy models
      schemas/         ← Pydantic request/response schemas
      api/
        v1/
          router.py    ← main API router
          endpoints/   ← auth.py, issues.py, comments.py, users.py
      exceptions.py    ← custom exception handlers
    alembic/
    tests/
  ```
- [ ] Configure CORS middleware with `localhost:3000` allowed
- [ ] Add `/health` endpoint (already exists)
- [ ] Add `/api/v1/` prefix router

**Acceptance Criteria:**
- App starts with no errors locally and in Docker
- Settings are not hardcoded — all secrets come from env
- CORS allows frontend origin

---

#### Issue #10 — Backend Auth: User Model + JWT Endpoints
**Owner:** Manas · **Day:** D4 (Apr 26) · **Labels:** `feature` `backend` `epic::auth` `sprint::1`

**Description:** Implement registration, login, and token refresh using FastAPI + JWT.

**Tasks:**
- [ ] Create `User` SQLAlchemy model in `app/models/user.py`:
  ```python
  class User(Base):
      id: Mapped[int] (PK)
      username: Mapped[str] (unique)
      email: Mapped[str] (unique)
      hashed_password: Mapped[str]
      is_active: Mapped[bool] (default=True)
      created_at: Mapped[datetime]
  ```
- [ ] Create Alembic migration and apply
- [ ] Create Pydantic schemas: `UserCreate`, `UserResponse`, `TokenResponse`, `LoginRequest`
- [ ] Create `app/core/security.py`:
  - `hash_password()` / `verify_password()` using `passlib[bcrypt]`
  - `create_access_token()` / `create_refresh_token()` using `python-jose`
  - `decode_token()`
- [ ] Create `app/api/v1/endpoints/auth.py`:
  - `POST /api/v1/auth/register` — creates user, returns 201
  - `POST /api/v1/auth/login` — returns `{access_token, refresh_token, token_type}`
  - `POST /api/v1/auth/refresh` — returns new access token
- [ ] Create `get_current_user` FastAPI dependency in `app/core/dependencies.py`
- [ ] Add `passlib[bcrypt]`, `python-jose[cryptography]` to dependencies

**Acceptance Criteria:**
- `POST /api/v1/auth/register` with valid data creates a user and returns 201
- `POST /api/v1/auth/login` returns `{access_token, refresh_token}` tokens
- `POST /api/v1/auth/refresh` returns a new access token
- Duplicate email on register returns 400 with a clear error message

---

#### Issue #11 — Backend Auth: Tests
**Owner:** Aditya · **Day:** D4 (Apr 26) · **Labels:** `test` `backend` `epic::auth` `sprint::1`

**Description:** Write pytest tests covering all auth endpoints.

**Tasks:**
- [ ] Set up `backend/tests/conftest.py` with:
  - `@pytest.fixture` for `async_client` (httpx `AsyncClient`)
  - `@pytest.fixture` for test database (SQLite or test Postgres)
  - `@pytest.fixture` for a registered test user
- [ ] Write `tests/test_auth.py`:
  - `test_register_success` — 201, user created
  - `test_register_duplicate_email` — 400
  - `test_register_missing_field` — 422
  - `test_login_success` — 200, access + refresh returned
  - `test_login_wrong_password` — 401
  - `test_refresh_success` — valid refresh returns new access
  - `test_refresh_invalid_token` — 401
- [ ] All tests run via `uv run pytest -q` in Docker and in CI

**Acceptance Criteria:**
- All 7 tests pass
- `pytest --cov=app` shows >80% coverage on auth endpoints

---

#### Issue #12 — Frontend Auth: Login + Register Pages
**Owner:** Dennis · **Day:** D5 (Apr 27) · **Labels:** `feature` `frontend` `epic::auth` `sprint::1`

**Description:** Build the Login and Register pages in Next.js with API integration.

**Tasks:**
- [ ] Install: `axios`, `zod`, `react-hook-form`, `@hookform/resolvers`
- [ ] Create `src/lib/api.ts` — Axios instance with `baseURL: /api/v1`, request interceptor adding `Authorization: Bearer <token>`
- [ ] Create `src/context/AuthContext.tsx` — provides `user`, `login()`, `logout()`, `register()`
- [ ] Create `src/app/login/page.js`:
  - Email + password fields with validation
  - Calls `POST /api/v1/auth/login`, stores tokens in localStorage
  - Redirects to issue list on success
  - Shows error message on 401
- [ ] Create `src/app/register/page.js`:
  - Username + email + password + confirm password
  - Calls `POST /api/v1/auth/register`
  - Auto-logs in after success
- [ ] Create middleware or layout guard — redirects to `/login` if no token
- [ ] Set up routes: `/login`, `/register`, `/issues` (protected)

**Acceptance Criteria:**
- Login with valid credentials redirects to issue list
- Login with invalid credentials shows a clear error
- Register with duplicate email shows a validation error
- Refreshing a protected page while logged in stays logged in
- Logging out clears tokens and redirects to `/login`

---

#### Issue #13 — Frontend: Token Refresh + Axios Interceptor
**Owner:** Dennis · **Day:** D5 (Apr 27) · **Labels:** `feature` `frontend` `epic::auth` `sprint::1`

**Description:** Silently refresh the access token so users don't get logged out mid-session.

**Tasks:**
- [ ] Add Axios response interceptor in `src/lib/api.ts`:
  - On 401 response, attempt `POST /api/v1/auth/refresh`
  - Retry original request with new access token
  - On refresh failure, call `logout()` and redirect to `/login`
- [ ] Store refresh token in localStorage alongside access
- [ ] Ensure only one refresh attempt happens at a time (queue concurrent 401s)

**Acceptance Criteria:**
- Expired access token is transparently refreshed without user seeing a 401
- If refresh token is also expired, user is redirected to login

---

### Epic: Issues Core

#### Issue #14 — Issues Backend: Model + Migrations
**Owner:** Manas · **Day:** D5 (Apr 27) · **Labels:** `feature` `backend` `epic::issues` `sprint::1`

**Description:** Define the Issue data model — the core entity of the entire app.

**Tasks:**
- [ ] Create `Issue` SQLAlchemy model in `app/models/issue.py`:
  ```python
  class Issue(Base):
      id: Mapped[int]            # PK
      title: Mapped[str]         # max_length=255
      description: Mapped[str | None]
      status: Mapped[str]        # enum: open, in_progress, closed (default: open)
      priority: Mapped[str]      # enum: low, medium, high, critical (default: medium)
      assignee_id: Mapped[int | None]  # FK → User
      created_by_id: Mapped[int]       # FK → User
      tags: Mapped[list]         # JSON column, default=[]
      created_at: Mapped[datetime]
      updated_at: Mapped[datetime]
  ```
- [ ] Create and apply Alembic migration
- [ ] Add `__repr__` method
- [ ] Create Pydantic enum types for `Status` and `Priority`

**Acceptance Criteria:**
- Migration applies cleanly on a fresh DB
- All fields are correct types with appropriate nullable settings

---

#### Issue #15 — Issues Backend: Schemas + CRUD Endpoints
**Owner:** Manas · **Day:** D5–D6 (Apr 27–28) · **Labels:** `feature` `backend` `epic::issues` `sprint::1`

**Description:** Expose full CRUD for Issues via FastAPI endpoints.

**Tasks:**
- [ ] Create Pydantic schemas in `app/schemas/issue.py`:
  - `IssueCreate` — title (required), description, status, priority, assignee_id, tags
  - `IssueUpdate` — all fields optional
  - `IssueResponse` — all fields + created_by info
  - `IssueListResponse` — paginated wrapper
- [ ] Create `app/api/v1/endpoints/issues.py`:
  ```
  GET    /api/v1/issues/          — list (with filters)
  POST   /api/v1/issues/          — create
  GET    /api/v1/issues/{id}      — retrieve
  PUT    /api/v1/issues/{id}      — full update
  PATCH  /api/v1/issues/{id}      — partial update
  DELETE /api/v1/issues/{id}      — delete
  ```
- [ ] All endpoints require authentication (`Depends(get_current_user)`)
- [ ] `created_by` set automatically from current user
- [ ] Add query params for filtering: `?status=`, `?priority=`, `?assignee_id=`
- [ ] Add query param for search: `?q=` (searches title + description)
- [ ] Add query param for ordering: `?ordering=-created_at`

**Acceptance Criteria:**
- All 6 HTTP methods work and return correct status codes
- Unauthenticated requests return 401
- `GET /api/v1/issues/?status=open` returns only open issues
- `GET /api/v1/issues/?q=bug` searches title and description

---

#### Issue #16 — Issues Backend: Tests
**Owner:** Aditya · **Day:** D6 (Apr 28) · **Labels:** `test` `backend` `epic::issues` `sprint::1`

**Description:** Full test coverage for the Issues CRUD endpoints.

**Tasks:**
- [ ] Write `tests/test_issues.py`:
  - `test_list_issues_authenticated` — 200, returns list
  - `test_list_issues_unauthenticated` — 401
  - `test_create_issue_success` — 201, all fields present
  - `test_create_issue_missing_title` — 422
  - `test_retrieve_issue` — 200
  - `test_update_issue` — 200
  - `test_partial_update_issue` — 200
  - `test_delete_issue` — 204
  - `test_filter_by_status` — returns correct subset
  - `test_filter_by_priority` — returns correct subset
  - `test_search_by_title` — returns matching issues

**Acceptance Criteria:**
- All 11 tests pass
- Tests use fixtures and avoid duplication

---

#### Issue #17 — Issues Frontend: Issue List Page
**Owner:** Dennis · **Day:** D6–D7 (Apr 28–29) · **Labels:** `feature` `frontend` `epic::issues` `sprint::1`

**Description:** Build the main Issue List page.

**Tasks:**
- [ ] Create `src/app/issues/page.js`
- [ ] Create `src/components/IssueCard.tsx` — shows title, status badge, priority badge, assignee
- [ ] Fetch `GET /api/v1/issues/` on mount using Axios
- [ ] Show loading spinner while fetching
- [ ] Show empty state if no issues
- [ ] Show error state if fetch fails
- [ ] Each card links to issue detail page

**Acceptance Criteria:**
- Page renders list of issues from API
- Loading, error, and empty states are all handled
- Clicking an issue card navigates to the detail page

---

#### Issue #18 — Issues Frontend: Create + Edit Issue
**Owner:** Dennis · **Day:** D7 (Apr 29) · **Labels:** `feature` `frontend` `epic::issues` `sprint::1`

**Description:** Build the form for creating and editing issues.

**Tasks:**
- [ ] Create `src/app/issues/new/page.js`
- [ ] Create `src/app/issues/[id]/edit/page.js` (pre-fills form)
- [ ] Create `src/components/IssueForm.tsx` (shared) with fields:
  - Title (required)
  - Description (textarea)
  - Status (select: open / in_progress / closed)
  - Priority (select: low / medium / high / critical)
  - Assignee (select — hardcoded list for MVP, API-driven later)
  - Tags (text input, comma-separated)
- [ ] Form validation with zod + react-hook-form
- [ ] On create: `POST /api/v1/issues/` → redirect to detail page
- [ ] On edit: `PUT /api/v1/issues/{id}` → redirect to detail page
- [ ] Show field-level validation errors

**Acceptance Criteria:**
- Required field errors show inline before submit
- Successful create redirects to the new issue's detail page
- Successful edit shows updated data immediately

---

### Sprint 1 — Daily Assignment Matrix

| Day | Shreyam | Manas | Dennis | Aditya |
|-----|---------|-------|--------|--------|
| **D1** Apr 23 | #1 Monorepo + #2 GitHub setup | #3 Pre-commit (collab) | — | #2 Labels/milestones (assist) |
| **D2** Apr 24 | #3 Pre-commit finalize | #4 Backend CI + #6 Docker | #5 Frontend CI + #7 Docker | #4 CI review + testing |
| **D3** Apr 25 | Review PRs | #8 PostgreSQL + #9 FastAPI structure | #7 Docker frontend finalize | #8 DB config (assist) |
| **D4** Apr 26 | Review + integration testing | #10 Auth endpoints | #12 Auth frontend (start) | #11 Auth tests |
| **D5** Apr 27 | Review + integration testing | #14 Issue model + #15 Issues API | #12 Auth frontend + #13 Interceptor | #11 Auth tests finalize |
| **D6** Apr 28 | Review + buffer | #15 Issues API finalize | #17 Issue list page | #16 Issues tests |
| **D7** Apr 29 | Sprint 1 retro + buffer | Bug fixes + review | #18 Create/Edit issue | #16 Issues tests + review |

---

## 🟩 SPRINT 2 — DEPLOY + POLISH (Apr 30 – May 5)

> **Goal:** Comments · Filters · Docker prod · AWS deployment · E2E tests · Demo-ready

---

### Epic: Issues (Comments & Filters)

#### Issue #19 — Comments Backend: Model + Endpoints
**Owner:** Manas · **Day:** D8 (Apr 30) · **Labels:** `feature` `backend` `epic::issues` `sprint::2`

**Description:** Add the Comment model and API endpoints nested under issues.

**Tasks:**
- [ ] Create `Comment` SQLAlchemy model in `app/models/comment.py`:
  ```python
  class Comment(Base):
      id: Mapped[int]
      issue_id: Mapped[int]      # FK → Issue (CASCADE)
      author_id: Mapped[int]     # FK → User
      body: Mapped[str]
      created_at: Mapped[datetime]
  ```
- [ ] Create and apply Alembic migration
- [ ] Create `CommentCreate`, `CommentResponse` Pydantic schemas
- [ ] Create `app/api/v1/endpoints/comments.py`:
  - `GET  /api/v1/issues/{issue_id}/comments/` — list comments for issue
  - `POST /api/v1/issues/{issue_id}/comments/` — create comment
- [ ] Set `author` automatically from current user

**Acceptance Criteria:**
- `POST /api/v1/issues/1/comments/` with valid body returns 201
- `GET /api/v1/issues/1/comments/` returns all comments for that issue
- Unauthenticated requests return 401

---

#### Issue #20 — Comments Backend: Tests
**Owner:** Aditya · **Day:** D8 (Apr 30) · **Labels:** `test` `backend` `epic::issues` `sprint::2`

**Description:** Tests for comment endpoints.

**Tasks:**
- [ ] Write `tests/test_comments.py`:
  - `test_list_comments` — 200, correct issue's comments
  - `test_create_comment_success` — 201
  - `test_create_comment_empty_body` — 422
  - `test_create_comment_unauthenticated` — 401
  - `test_comments_isolated_per_issue` — only returns comments for the queried issue

**Acceptance Criteria:**
- All 5 tests pass

---

#### Issue #21 — Comments Frontend: Issue Detail Page
**Owner:** Dennis · **Day:** D9 (May 1) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Build the Issue Detail page with comments thread.

**Tasks:**
- [ ] Create `src/app/issues/[id]/page.js`
- [ ] Display all issue fields (title, description, status, priority, assignee, tags, timestamps)
- [ ] Fetch `GET /api/v1/issues/{id}/comments/` and display thread
- [ ] Create `src/components/CommentList.tsx` — ordered comment list
- [ ] Create `src/components/CommentForm.tsx` — textarea + submit
- [ ] After comment submit: re-fetch comments and clear form
- [ ] Add Edit button (navigates to edit page)

**Acceptance Criteria:**
- All issue fields are visible
- Comments load beneath the issue details
- New comment appears immediately after submit without full page reload

---

#### Issue #22 — Filters + Search: Backend Enhancements
**Owner:** Manas · **Day:** D8 (Apr 30) · **Labels:** `feature` `backend` `epic::issues` `sprint::2`

**Description:** Ensure the backend supports all filter combinations the UI needs.

**Tasks:**
- [ ] Verify query params: `?status=`, `?priority=`, `?assignee_id=`
- [ ] Verify `?q=` searches title and description (case-insensitive)
- [ ] Add `?ordering=-created_at` (newest first default)
- [ ] Add `?assignee=me` shorthand (filter to current user)
- [ ] Write 3 new filter combination tests

**Acceptance Criteria:**
- `?status=open&priority=high` returns correct subset
- `?q=login` returns issues matching title or description
- `?assignee=me` returns only the current user's assigned issues

---

#### Issue #23 — Filters + Search: Frontend UI
**Owner:** Dennis · **Day:** D9 (May 1) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Add filter and search controls to the Issue List page.

**Tasks:**
- [ ] Add filter bar to issue list page with:
  - Status dropdown (All / Open / In Progress / Closed)
  - Priority dropdown (All / Low / Medium / High / Critical)
  - Assignee dropdown (All / Me)
  - Title search input (debounced 300ms)
- [ ] Sync filter state to URL search params (`?status=open&q=bug`)
- [ ] On filter change, re-fetch `GET /api/v1/issues/` with updated params
- [ ] Show "No issues match your filters" empty state
- [ ] Add "Clear filters" button

**Acceptance Criteria:**
- Changing any filter immediately updates the issue list
- Refreshing preserves applied filters (via URL params)
- "Clear filters" resets URL and shows all issues

---

### Epic: CI/CD Improvements

#### Issue #24 — CI: Enhanced Backend Checks
**Owner:** Manas · **Day:** D8 (Apr 30) · **Labels:** `ci/cd` `backend` `epic::ci-cd` `sprint::2`

**Description:** Ensure all backend quality gates are blocking in CI.

**Tasks:**
- [ ] Verify `mypy` step is blocking (fail on type errors)
- [ ] Verify `bandit` security scan is blocking
- [ ] Add `--strict` flag to mypy (already in pyproject.toml)
- [ ] Fix any remaining type errors
- [ ] Add test coverage threshold: `--cov-fail-under=80`

**Acceptance Criteria:**
- `mypy` runs in CI and fails on type errors
- `bandit` runs in CI and fails on security issues
- Coverage below 80% fails the pipeline

---

#### Issue #25 — CI: Frontend Lint + Format Checks
**Owner:** Dennis · **Day:** D8 (Apr 30) · **Labels:** `ci/cd` `frontend` `epic::ci-cd` `sprint::2`

**Description:** Enforce code style on the frontend in CI.

**Tasks:**
- [ ] Ensure `pnpm lint` is configured in `package.json` (already present)
- [ ] Add Prettier and `format:check` script to `package.json`
- [ ] Add both steps to `frontend-ci.yml`
- [ ] Fix all existing lint and format warnings

**Acceptance Criteria:**
- ESLint errors block PR merge
- Prettier violations block PR merge

---

#### Issue #26 — CI: Pre-commit Hook Validation in CI
**Owner:** Shreyam · **Day:** D8 (Apr 30) · **Labels:** `ci/cd` `infra` `epic::ci-cd` `sprint::2`

**Description:** Run pre-commit hooks in CI as a dedicated job.

**Tasks:**
- [ ] Create `.github/workflows/pre-commit-ci.yml`
- [ ] Steps:
  - Checkout
  - Setup Python 3.13
  - `pip install pre-commit`
  - `pre-commit run --all-files`
- [ ] Trigger on all PRs to `main`

**Acceptance Criteria:**
- A PR with un-formatted Python or TypeScript fails this CI job
- This job is a required check for merging

---

#### Issue #27 — CI: Dependency Caching Optimisation
**Owner:** Aditya · **Day:** D9 (May 1) · **Labels:** `ci/cd` `infra` `epic::ci-cd` `sprint::2`

**Description:** Speed up CI pipelines with proper dependency caching.

**Tasks:**
- [ ] Backend: cache `~/.cache/uv` keyed on `backend/pyproject.toml` + `uv.lock` hash
- [ ] Frontend: cache pnpm store keyed on `pnpm-lock.yaml` hash
- [ ] Verify average CI time drops below 3 minutes
- [ ] Document cache strategy in CI workflow comments

**Acceptance Criteria:**
- Second run of CI (no dependency changes) skips install step
- CI completes in under 3 minutes on warm cache

---

### Epic: Docker Production

#### Issue #28 — Production Dockerfile for Backend
**Owner:** Aditya · **Day:** D10 (May 2) · **Labels:** `chore` `infra` `epic::deployment` `sprint::2`

**Description:** Production-grade multi-stage Dockerfile for the FastAPI backend.

**Tasks:**
- [ ] Create `backend/Dockerfile.prod` with multi-stage build:
  - Stage 1 (builder): install dependencies with uv
  - Stage 2 (runner): copy only what's needed, no dev tools
- [ ] Use uvicorn with gunicorn worker: `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]`
- [ ] Do not run as root: add `USER appuser`
- [ ] Set `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1`
- [ ] Create `docker-compose.prod.yml` referencing `Dockerfile.prod`

**Acceptance Criteria:**
- `docker build -f backend/Dockerfile.prod .` succeeds
- Container starts and serves the app via uvicorn multi-worker
- Container does not run as root

---

#### Issue #29 — Production Dockerfile for Frontend (Nginx)
**Owner:** Dennis · **Day:** D10 (May 2) · **Labels:** `chore` `infra` `epic::deployment` `sprint::2`

**Description:** Production Dockerfile that builds Next.js and serves with standalone output or Nginx.

**Tasks:**
- [ ] Create `frontend/issue-tracker/Dockerfile.prod` with multi-stage build:
  - Stage 1 (builder): `node:22-alpine`, `pnpm install`, `pnpm build`
  - Stage 2 (runner): standalone Next.js output or `nginx:alpine`
- [ ] If using Nginx, create `nginx.conf`:
  - Serve static files
  - Proxy `/api/` to backend container
  - `try_files` for SPA routing
- [ ] Update `docker-compose.prod.yml` with frontend service
- [ ] Verify `docker compose -f docker-compose.prod.yml up --build`

**Acceptance Criteria:**
- Frontend is served in production mode (not dev server)
- Next.js routing works on direct URL access
- `/api/` requests are proxied to the backend

---

#### Issue #30 — Docker Compose: Full Stack Integration Test
**Owner:** Shreyam + Aditya · **Day:** D10 (May 2) · **Labels:** `test` `infra` `epic::deployment` `sprint::2`

**Description:** Verify the full production Docker Compose stack works end-to-end locally.

**Tasks:**
- [ ] Document `docker compose -f docker-compose.prod.yml up --build` steps in README
- [ ] Manually test full smoke flow: register → login → create issue → comment → filter
- [ ] Verify all containers are healthy (`docker compose ps`)
- [ ] Add health check to backend and frontend Dockerfiles
- [ ] Document prod env vars in `.env.example` with comments

**Acceptance Criteria:**
- Full smoke flow completes using the prod compose file
- All containers report healthy status
- No hardcoded secrets in any Dockerfile or compose file

---

### Epic: Deployment

#### Issue #31 — RDS PostgreSQL Setup (AWS)
**Owner:** Manas · **Day:** D11 (May 3) · **Labels:** `database` `infra` `epic::deployment` `sprint::2`

**Description:** Provision an RDS PostgreSQL 15 instance for production.

**Tasks:**
- [ ] Create RDS instance (PostgreSQL 15):
  - Instance class: `db.t3.micro` (free tier)
  - Multi-AZ: No
  - Storage: 20 GB gp2
  - Publicly accessible: No (VPC only)
- [ ] Create security group: allow inbound 5432 from backend security group only
- [ ] Create DB, user, and password; store in GitHub Secrets
- [ ] Update `DATABASE_URL` production env var
- [ ] Run `alembic upgrade head` against RDS
- [ ] Create initial admin user

**Acceptance Criteria:**
- FastAPI backend connects to RDS and migrations apply
- RDS is not publicly accessible from the internet
- Credentials are not in any committed file

---

#### Issue #32 — Backend Deployment to AWS (ECS / Lightsail)
**Owner:** Manas + Shreyam · **Day:** D11 (May 3) · **Labels:** `deployment` `infra` `epic::deployment` `sprint::2`

**Description:** Deploy the Dockerised FastAPI backend to AWS.

**Tasks:**
- [ ] Choose deployment target: ECS Fargate or Lightsail container service
- [ ] Push Docker image to Amazon ECR
- [ ] Set all environment variables:
  - `DATABASE_URL` (RDS)
  - `SECRET_KEY`
  - `ALLOWED_ORIGINS` (frontend URL)
  - `DEBUG=false`
- [ ] Verify health check: `GET /health` returning 200
- [ ] Verify API is reachable at public URL

**Acceptance Criteria:**
- `POST /api/v1/auth/login` works from the public backend URL
- Health check endpoint returns 200
- Logs are accessible via AWS console

---

#### Issue #33 — Frontend Deployment to AWS (S3 + CloudFront / Amplify)
**Owner:** Dennis + Shreyam · **Day:** D11 (May 3) · **Labels:** `deployment` `infra` `epic::deployment` `sprint::2`

**Description:** Deploy the Next.js SPA to AWS.

**Tasks:**
- **Option A — S3 + CloudFront (static export):**
  - [ ] Configure `next.config.mjs` for static export (`output: 'export'`)
  - [ ] Create S3 bucket with static hosting
  - [ ] Create CloudFront distribution
  - [ ] Configure error pages for SPA routing
- **Option B — Amplify:**
  - [ ] Connect GitHub repo to AWS Amplify
  - [ ] Configure build settings: `pnpm install && pnpm build`
  - [ ] Set `NEXT_PUBLIC_API_URL` env var
- **Both:**
  - [ ] Set `NEXT_PUBLIC_API_URL=https://<backend-url>` at build time
  - [ ] Verify SPA loads and reaches backend

**Acceptance Criteria:**
- Frontend accessible at a public HTTPS URL
- Login and issue list pages load without errors
- API calls reach the deployed backend

---

#### Issue #34 — GitHub Actions: Deploy Workflow (Backend)
**Owner:** Aditya + Shreyam · **Day:** D12 (May 4) · **Labels:** `ci/cd` `deployment` `epic::deployment` `sprint::2`

**Description:** Automate backend deployment to AWS with manual approval.

**Tasks:**
- [ ] Create `.github/workflows/deploy-backend.yml`
- [ ] Trigger: `on: workflow_dispatch` (manual)
- [ ] Steps:
  - Build Docker image
  - Push to Amazon ECR
  - Deploy to ECS/Lightsail
- [ ] Add `environment: production` with required reviewers
- [ ] Store AWS credentials in GitHub Secrets

**Acceptance Criteria:**
- Workflow appears in Actions and can be triggered manually
- Deployment requires manual approval
- After approval, backend is updated

---

#### Issue #35 — GitHub Actions: Deploy Workflow (Frontend)
**Owner:** Dennis + Shreyam · **Day:** D12 (May 4) · **Labels:** `ci/cd` `deployment` `epic::deployment` `sprint::2`

**Description:** Automate frontend deployment to S3/Amplify.

**Tasks:**
- [ ] Create `.github/workflows/deploy-frontend.yml`
- [ ] Trigger: `on: workflow_dispatch`
- [ ] Steps (S3 route):
  - `pnpm install --frozen-lockfile`
  - `pnpm build` (with `NEXT_PUBLIC_API_URL` from secret)
  - `aws s3 sync` to bucket
  - Invalidate CloudFront cache
- [ ] Add `environment: production` with approval gate

**Acceptance Criteria:**
- Requires manual approval before deployment
- CloudFront cache is invalidated after upload

---

### Epic: Testing & Polish

#### Issue #36 — E2E Tests: Playwright Setup
**Owner:** Aditya · **Day:** D12 (May 4) · **Labels:** `test` `frontend` `epic::deployment` `sprint::2`

**Description:** Set up Playwright and write the smoke E2E test.

**Tasks:**
- [ ] `pnpm add -D @playwright/test` in `frontend/issue-tracker/`
- [ ] `npx playwright install`
- [ ] Create `playwright.config.ts`:
  - `baseURL: http://localhost:3000`
  - Reporters: `html`, `list`
- [ ] Write `e2e/smoke.spec.ts` covering:
  1. Navigate to `/login`
  2. Register a new user
  3. Log in
  4. Create a new issue
  5. Navigate to issue detail
  6. Add a comment
  7. Return to list, apply status filter
  8. Verify filtered results
- [ ] Add `pnpm e2e` script to `package.json`

**Acceptance Criteria:**
- `pnpm e2e` passes against the local Docker Compose stack
- Smoke test covers the full flow

---

#### Issue #37 — E2E Tests: Run in CI
**Owner:** Shreyam · **Day:** D12 (May 4) · **Labels:** `ci/cd` `test` `epic::deployment` `sprint::2`

**Description:** Run E2E tests in CI against staging.

**Tasks:**
- [ ] Create `.github/workflows/e2e.yml`
- [ ] Trigger: after deploy workflows succeed
- [ ] Steps:
  - Setup Node 22 + pnpm
  - `pnpm install --frozen-lockfile`
  - `npx playwright install --with-deps`
  - `pnpm e2e` with `BASE_URL` set to staging URL
- [ ] Upload Playwright HTML report as artifact on failure

**Acceptance Criteria:**
- E2E workflow runs after staging deploy
- Failure uploads a report for debugging

---

#### Issue #38 — UI Polish: Loading States + Error Handling
**Owner:** Dennis · **Day:** D12 (May 4) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Consistent loading and error feedback throughout the app.

**Tasks:**
- [ ] Create `src/components/Spinner.tsx` — reusable loading indicator
- [ ] Create `src/components/ErrorMessage.tsx` — styled error display
- [ ] Apply to all pages: issue list, detail, create, edit, login
- [ ] Disable submit buttons while request in-flight
- [ ] Add toast notifications on success (e.g., `react-hot-toast`)

**Acceptance Criteria:**
- Every page shows a spinner while loading
- API errors are displayed (not swallowed)
- Submit buttons cannot be double-clicked

---

#### Issue #39 — UI Polish: Status + Priority Badges
**Owner:** Dennis · **Day:** D9 (May 1) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Colour-coded badges for scanning issues at a glance.

**Tasks:**
- [ ] Create `src/components/StatusBadge.tsx`:
  - `open` → blue · `in_progress` → amber · `closed` → green
- [ ] Create `src/components/PriorityBadge.tsx`:
  - `low` → grey · `medium` → blue · `high` → orange · `critical` → red
- [ ] Apply to IssueCard and Issue Detail page
- [ ] Use Tailwind CSS classes for styling

**Acceptance Criteria:**
- All issue cards show colour-coded status and priority
- Colours are consistent between list and detail views

---

### Epic: Backend Enhancements

#### Issue #40 — Backend: API Error Response Standardisation
**Owner:** Manas · **Day:** D8 (Apr 30) · **Labels:** `feature` `backend` `epic::issues` `sprint::2`

**Description:** Consistent structured JSON error responses.

**Tasks:**
- [ ] Create custom exception handlers in `app/exceptions.py`
- [ ] Standard error format:
  ```json
  {
    "error": "human-readable message",
    "details": { "field": ["error"] }
  }
  ```
- [ ] Register as FastAPI exception handlers in `main.py`
- [ ] Ensure 404, 401, 403, 422, 500 all return JSON
- [ ] Write tests for error response structure

**Acceptance Criteria:**
- All error responses are JSON
- Frontend can read `error` and `details` fields consistently
- 500 errors return `{"error": "Internal server error"}` not a stack trace

---

#### Issue #41 — Backend: GET /api/v1/users/ Endpoint
**Owner:** Manas · **Day:** D8 (Apr 30) · **Labels:** `feature` `backend` `epic::auth` `sprint::2`

**Description:** Users list endpoint for the Assignee dropdown.

**Tasks:**
- [ ] Create `UserResponse` schema (id, username, email — read only)
- [ ] Create `GET /api/v1/users/` — requires authentication
- [ ] Return only active users

**Acceptance Criteria:**
- `GET /api/v1/users/` returns user list when authenticated
- Returns 401 when unauthenticated

---

#### Issue #42 — Frontend: Assignee Dropdown from API
**Owner:** Dennis · **Day:** D9 (May 1) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Populate Assignee from real users API.

**Tasks:**
- [ ] Fetch `GET /api/v1/users/` in `IssueForm.tsx`
- [ ] Render as `<select>` with "Unassigned" option
- [ ] Handle loading/error states
- [ ] Submit as user ID

**Acceptance Criteria:**
- Dropdown shows real users from the database
- Selecting an assignee correctly updates the issue

---

#### Issue #43 — Backend: Pagination for Issues List
**Owner:** Manas · **Day:** D9 (May 1) · **Labels:** `feature` `backend` `epic::issues` `sprint::2`

**Description:** Add pagination to the issues list endpoint.

**Tasks:**
- [ ] Create pagination utility with query params: `?page=1&page_size=20`
- [ ] Default `page_size=20`, max `page_size=100`
- [ ] Response includes `count`, `next`, `previous`, `results`
- [ ] Apply to issues list endpoint

**Acceptance Criteria:**
- `GET /api/v1/issues/` returns paginated results
- `?page=2` returns the second page

---

#### Issue #44 — Frontend: Pagination UI
**Owner:** Dennis · **Day:** D9 (May 1) · **Labels:** `feature` `frontend` `epic::issues` `sprint::2`

**Description:** Pagination controls on Issue List page.

**Tasks:**
- [ ] Read `count`, `next`, `previous` from API response
- [ ] Show Previous / Next buttons
- [ ] Show current page and total count
- [ ] Disable at boundaries
- [ ] Sync to URL: `?page=`

**Acceptance Criteria:**
- Navigating pages changes the URL
- Refreshing preserves the page
- Buttons disabled at boundaries

---

### Epic: Security & Hardening

#### Issue #45 — Backend: CORS + Security Production Config
**Owner:** Manas + Shreyam · **Day:** D10 (May 2) · **Labels:** `chore` `backend` `infra` `epic::deployment` `sprint::2`

**Description:** Lock down FastAPI security for production.

**Tasks:**
- [ ] Set `ALLOWED_ORIGINS` from env var (not `["*"]`)
- [ ] Set `CORS` to deployed frontend URL only in production
- [ ] Ensure `SECRET_KEY` is strong and from env
- [ ] Disable OpenAPI docs in production (`docs_url=None` if `DEBUG=false`)
- [ ] Add `Strict-Transport-Security` header middleware

**Acceptance Criteria:**
- API does not accept requests from unauthorised origins
- Swagger docs not exposed in production

---

#### Issue #46 — Backend: Env Validation on Startup
**Owner:** Manas · **Day:** D10 (May 2) · **Labels:** `chore` `backend` `epic::setup` `sprint::2`

**Description:** Fail fast if required env vars are missing.

**Tasks:**
- [ ] Use Pydantic `Settings` class (already planned) with required fields
- [ ] Required: `SECRET_KEY`, `DATABASE_URL`
- [ ] Optional with safe defaults: `DEBUG=false`, `ALLOWED_ORIGINS`
- [ ] Pydantic will raise `ValidationError` at import time if missing

**Acceptance Criteria:**
- Starting without `SECRET_KEY` raises a clear error
- No env var has an insecure fallback in production

---

### Epic: Documentation & Demo

#### Issue #47 — README: Complete Setup + Deploy Guide
**Owner:** Shreyam · **Day:** D13 (May 5) · **Labels:** `chore` `epic::deployment` `sprint::2`

**Description:** Final README so anyone can clone and run.

**Tasks:**
- [ ] **Local Dev (Docker):**
  - Prerequisites: Docker, Docker Compose, Git
  - `git clone` → `cp .env.example .env` → `docker compose up`
  - Frontend at `localhost:3000`, backend at `localhost:8000`
- [ ] **Running Tests:**
  - Backend: `docker compose exec backend uv run pytest -q`
  - E2E: `pnpm e2e` in `frontend/issue-tracker/`
- [ ] **Pre-commit:** `pip install pre-commit && pre-commit install`
- [ ] **AWS Deployment:** RDS + ECS/Lightsail + S3/CloudFront steps
- [ ] **Environment Variables:** table of all vars with descriptions
- [ ] **Demo Credentials:** username + password
- [ ] **Architecture Diagram:** ASCII or linked image

**Acceptance Criteria:**
- New team member can have the app running locally in under 10 minutes
- All env vars documented
- Demo credentials present

---

#### Issue #48 — Demo Recording
**Owner:** Shreyam · **Day:** D13 (May 5) · **Labels:** `chore` `epic::deployment` `sprint::2`

**Description:** Record a demo video of the complete product.

**Tasks:**
- [ ] Record walkthrough:
  1. Register a new account
  2. Log in
  3. Create an issue with all fields
  4. Edit the issue
  5. Add a comment
  6. Filter by status and search by title
  7. Show CI pipeline passing
  8. Show deployed URLs
- [ ] Keep under 5 minutes
- [ ] Upload to shareable link (Loom / YouTube unlisted)
- [ ] Add link to README

**Acceptance Criteria:**
- Demo covers full E2E flow
- Recording accessible via README link

---

#### Issue #49 — Sprint Retrospective Notes
**Owner:** Shreyam · **Day:** D13 (May 5) · **Labels:** `chore` `epic::setup` `sprint::2`

**Description:** Document what the team learned.

**Tasks:**
- [ ] Create `RETRO.md` in repo root
- [ ] Per sprint: what went well, what was hard, what to change
- [ ] Summary of each team member's contributions
- [ ] Link to deployed URLs and demo

**Acceptance Criteria:**
- `RETRO.md` committed to `main`
- Each sprint section filled in

---

#### Issue #50 — Final Acceptance Criteria Verification
**Owner:** Whole Team · **Day:** D13 (May 5) · **Labels:** `test` `epic::deployment` `sprint::2`

**Description:** Walk through every acceptance criterion and verify.

**Tasks:**
- [ ] JWT auth works end-to-end from SPA
- [ ] Issues CRUD + Comments from UI with server validations
- [ ] Filters/search usable on list page
- [ ] CI runs tests/build on PRs
- [ ] Deploy workflow exists with manual approval
- [ ] Deployed URLs exist for SPA and API
- [ ] E2E smoke: login → create issue → comment → filter
- [ ] README includes setup, env, deploy steps, demo creds
- [ ] Pre-commit hooks configured and documented
- [ ] Docker Compose works for local dev
- [ ] Production Docker images built and deployed
- [ ] RDS connected in production

**Acceptance Criteria:**
- All checkboxes checked
- Any failing item filed as bug and fixed before demo

---

## 🐛 Bug / Chore Reserve Issues

#### Issue #51 — [BUG] CORS Errors from Deployed Frontend
**Labels:** `bug` `infra` `backend` `epic::deployment` `sprint::2`

- [ ] Identify blocked origin in browser console
- [ ] Update `ALLOWED_ORIGINS` in production config
- [ ] Re-deploy backend
- [ ] Verify requests succeed

---

#### Issue #52 — [BUG] JWT Token Expiry Causes Silent Failures
**Labels:** `bug` `frontend` `epic::auth` `sprint::2`

- [ ] Reproduce: let access token expire
- [ ] Observe network tab
- [ ] Fix Axios interceptor
- [ ] Write unit test for interceptor logic

---

#### Issue #53 — [CHORE] Seed Script for Demo Data
**Owner:** Aditya · **Labels:** `chore` `backend` `epic::deployment` `sprint::2`

- [ ] Create `backend/app/scripts/seed_demo.py` (or FastAPI CLI command)
- [ ] Creates 4 users, 12 issues with varied statuses/priorities, and comments
- [ ] Idempotent (safe to run multiple times)
- [ ] Document in README

**Acceptance Criteria:**
- Running seed script populates the DB
- Running twice does not create duplicates

---

#### Issue #54 — [CHORE] OpenAPI Spec Export + Validation
**Owner:** Manas · **Labels:** `chore` `backend` `epic::setup` `sprint::2`

- [ ] Verify `backend/scripts/export_openapi.py` exports the full spec
- [ ] Add CI step to validate `api-spec/openapi.yaml` is up to date
- [ ] Ensure spec matches all implemented endpoints

---

## 📊 Sprint 2 — Daily Assignment Matrix

| Day | Shreyam | Manas | Dennis | Aditya |
|-----|---------|-------|--------|--------|
| **D8** Apr 30 | #26 Pre-commit CI | #19 Comments API + #22 Filters + #40 Errors + #41 Users | #25 Frontend CI | #20 Comment tests + #24 Backend CI |
| **D9** May 1 | Review + integration | #43 Pagination | #21 Detail page + #23 Filters UI + #39 Badges + #42 Assignee + #44 Pagination UI | #27 CI caching |
| **D10** May 2 | #30 Integration test | #45 Security + #46 Env validation | #29 Prod Dockerfile frontend | #28 Prod Dockerfile backend + #30 |
| **D11** May 3 | #32 Backend deploy (assist) + #33 Frontend deploy | #31 RDS + #32 Backend deploy | #33 Frontend deploy (assist) | #31 RDS (assist) |
| **D12** May 4 | #37 E2E in CI | #34 Deploy workflow backend + bug fixes | #35 Deploy workflow frontend + #38 UI polish | #36 E2E Playwright setup |
| **D13** May 5 | #47 README + #48 Demo + #49 Retro + #50 Verify | Bug fixes | Bug fixes | #53 Seed script + #50 Verify |

---

## 📋 Full Issue Summary Table

| # | Title | Sprint | Day(s) | Epic | Owner |
|---|-------|--------|--------|------|-------|
| 1 | Monorepo Setup + Initial Structure | 1 | D1 | setup | Shreyam |
| 2 | GitHub Project Setup & Branch Rules | 1 | D1 | setup | Shreyam |
| 3 | Pre-commit Hooks Setup | 1 | D1–D2 | setup | Shreyam + Manas |
| 4 | Backend CI Pipeline (FastAPI + pytest) | 1 | D2 | ci-cd | Manas |
| 5 | Frontend CI Pipeline (Next.js) | 1 | D2 | ci-cd | Dennis |
| 6 | Docker Setup for Backend (FastAPI) | 1 | D2–D3 | setup | Manas |
| 7 | Docker Setup for Frontend (Next.js) | 1 | D2–D3 | setup | Dennis |
| 8 | PostgreSQL Service + FastAPI DB Config | 1 | D3 | setup | Manas |
| 9 | FastAPI Project Structure + Settings | 1 | D3 | setup | Manas |
| 10 | Backend Auth: User Model + JWT Endpoints | 1 | D4 | auth | Manas |
| 11 | Backend Auth: Tests | 1 | D4 | auth | Aditya |
| 12 | Frontend Auth: Login + Register Pages | 1 | D5 | auth | Dennis |
| 13 | Frontend: Token Refresh + Axios Interceptor | 1 | D5 | auth | Dennis |
| 14 | Issues Backend: Model + Migrations | 1 | D5 | issues | Manas |
| 15 | Issues Backend: Schemas + CRUD Endpoints | 1 | D5–D6 | issues | Manas |
| 16 | Issues Backend: Tests | 1 | D6 | issues | Aditya |
| 17 | Issues Frontend: Issue List Page | 1 | D6–D7 | issues | Dennis |
| 18 | Issues Frontend: Create + Edit Issue | 1 | D7 | issues | Dennis |
| 19 | Comments Backend: Model + Endpoints | 2 | D8 | issues | Manas |
| 20 | Comments Backend: Tests | 2 | D8 | issues | Aditya |
| 21 | Comments Frontend: Issue Detail Page | 2 | D9 | issues | Dennis |
| 22 | Filters + Search: Backend Enhancements | 2 | D8 | issues | Manas |
| 23 | Filters + Search: Frontend UI | 2 | D9 | issues | Dennis |
| 24 | CI: Enhanced Backend Checks | 2 | D8 | ci-cd | Aditya |
| 25 | CI: Frontend Lint + Format Checks | 2 | D8 | ci-cd | Dennis |
| 26 | CI: Pre-commit Validation in CI | 2 | D8 | ci-cd | Shreyam |
| 27 | CI: Dependency Caching Optimisation | 2 | D9 | ci-cd | Aditya |
| 28 | Production Dockerfile for Backend | 2 | D10 | deployment | Aditya |
| 29 | Production Dockerfile for Frontend | 2 | D10 | deployment | Dennis |
| 30 | Docker Compose: Full Stack Integration Test | 2 | D10 | deployment | Shreyam + Aditya |
| 31 | RDS PostgreSQL Setup (AWS) | 2 | D11 | deployment | Manas |
| 32 | Backend Deployment to AWS | 2 | D11 | deployment | Manas + Shreyam |
| 33 | Frontend Deployment to AWS | 2 | D11 | deployment | Dennis + Shreyam |
| 34 | GitHub Actions: Deploy Backend | 2 | D12 | deployment | Aditya + Shreyam |
| 35 | GitHub Actions: Deploy Frontend | 2 | D12 | deployment | Dennis + Shreyam |
| 36 | E2E Tests: Playwright Setup | 2 | D12 | deployment | Aditya |
| 37 | E2E Tests: Run in CI | 2 | D12 | deployment | Shreyam |
| 38 | UI Polish: Loading States + Error Handling | 2 | D12 | issues | Dennis |
| 39 | UI Polish: Status + Priority Badges | 2 | D9 | issues | Dennis |
| 40 | Backend: API Error Standardisation | 2 | D8 | issues | Manas |
| 41 | Backend: GET /api/v1/users/ Endpoint | 2 | D8 | auth | Manas |
| 42 | Frontend: Assignee Dropdown from API | 2 | D9 | issues | Dennis |
| 43 | Backend: Pagination for Issues List | 2 | D9 | issues | Manas |
| 44 | Frontend: Pagination UI | 2 | D9 | issues | Dennis |
| 45 | Backend: CORS + Security Production Config | 2 | D10 | deployment | Manas + Shreyam |
| 46 | Backend: Env Validation on Startup | 2 | D10 | setup | Manas |
| 47 | README: Complete Setup + Deploy Guide | 2 | D13 | deployment | Shreyam |
| 48 | Demo Recording | 2 | D13 | deployment | Shreyam |
| 49 | Sprint Retrospective Notes | 2 | D13 | setup | Shreyam |
| 50 | Final Acceptance Criteria Verification | 2 | D13 | deployment | Whole Team |
| 51 | [BUG] CORS Errors from Deployed Frontend | 2 | — | deployment | — |
| 52 | [BUG] JWT Token Expiry Silent Failures | 2 | — | auth | — |
| 53 | [CHORE] Seed Script for Demo Data | 2 | D13 | deployment | Aditya |
| 54 | [CHORE] OpenAPI Spec Export + Validation | 2 | — | setup | Manas |

---

## 🧠 Team Workflow

```
1. Pick issue from sprint board
2. Create branch:
     feat/issue-14-issue-model
     fix/issue-51-cors
     chore/issue-3-precommit
3. Push → open Pull Request
4. CI runs automatically (backend + frontend + pre-commit)
5. 1 approval required → merge to main
```

**Ownership:**
- **Shreyam** → repo structure, infra, CI governance, deployment coordination, documentation
- **Manas** → backend (FastAPI, SQLAlchemy, DB, Docker backend, backend CI)
- **Dennis** → frontend (Next.js, React, Tailwind, Docker frontend, frontend CI)
- **Aditya** → testing (backend + E2E), DevOps (Docker prod, CI optimisation, deploy workflows)

---

## ⚠️ Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| AWS setup takes longer than expected | Start RDS + backend deploy on D10 (1 day early buffer) |
| Frontend-backend integration issues | Daily integration testing from D4 onwards |
| CI pipeline slow (>5 min) | #27 caching optimisation on D9 |
| Team member blocked | Cross-train: Aditya can support both backend + DevOps |
| Last-day scramble | D12 is the real code-freeze; D13 is docs + demo only |

---

## 📌 Key Dates

| Date | Event |
|------|-------|
| **Apr 23** | Project kickoff |
| **Apr 27** | ⬅️ TODAY — Sprint 1 midpoint |
| **Apr 29** | Sprint 1 ends — all core features merged |
| **Apr 30** | Sprint 2 begins — deploy + polish |
| **May 3** | AWS deployment complete |
| **May 4** | Code freeze — bug fixes only |
| **May 5** | Final demo + documentation + delivery |
