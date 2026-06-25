# GitLab Issues — Issue Tracker

> **Milestones:** Sprint 1 (Week 1 — Backend + Frontend Core), Sprint 2 (Week 2 — Frontend Completion + Deployment)
>
> **Labels:**
> - Module: `backend`, `frontend`, `devops`, `docs`
> - Type: `feature`, `chore`, `test`
>
> **Team:**
> - **Shreyam** — Models, DB, Migrations, DevOps
> - **Aditya** — Business logic, Services, Repositories
> - **Manas** — Schemas, Routes, API wiring
> - **Dennis** — Frontend + cross-cutting

---

## Sprint 1 — Backend + Frontend Core

---

### #1 · 🧩 Chore: Fix User model — switch PK to UUID, add timestamps

**Assignee:** @shreyam
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Update `app/models/user.py` to use UUID primary key instead of Integer. Ensure `TimestampMixin` provides timezone-aware `created_at` and `updated_at`.

**Goal**
Align the User model with the LLD database design (UUID PKs, propenow in here there are some change in the sprints. so make necesssary changes in the gitlab-issues. 


if you have any questions ask first. do not assume anything, ask everytingr timestamps) so all downstream models and migrations are consistent.

**Scope (Sprint 1)**
- Replace `Integer` PK with `UUID` (server-default generated)
- Verify `TimestampMixin` uses timezone-aware timestamps
- Confirm `email` and `username` remain unique + indexed

**Acceptance Criteria**
- [ ] `id` is `UUID` type with server-default generation
- [ ] `email` is unique, indexed, not null
- [ ] `username` is unique, indexed, not null
- [ ] `hashed_password` is not null
- [ ] `created_at` and `updated_at` use timezone-aware timestamps

**Notes / Dependencies**
- None — foundational task; Issues #2, #3, #4 depend on this

---

### #2 · 🧩 Chore: Fix Issue model — add author_id, reviewer_id, UUID PK, enums

**Assignee:** @shreyam
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Update `app/models/issue.py` to add missing FKs (`author_id`, `reviewer_id`), switch to UUID PK, and replace string columns with proper enums.

**Goal**
Complete the Issue model so it matches the LLD schema — enabling status workflow enforcement and proper user relationships.

**Scope (Sprint 1)**
- Switch PK to UUID
- Add `author_id` FK → `users.id` (not null), `reviewer_id` FK → `users.id` (nullable)
- Change `assignee_id` FK to UUID type
- Define `StatusEnum` (`open`, `in_progress`, `in_review`, `closed`) and `PriorityEnum` (`low`, `medium`, `high`)
- Add relationships for `author`, `assignee`, `reviewer`

**Acceptance Criteria**
- [ ] `StatusEnum` and `PriorityEnum` defined as Python enum + SQLAlchemy Enum column
- [ ] `author_id` FK is non-nullable
- [ ] `assignee_id` and `reviewer_id` FKs are nullable
- [ ] All three user relationships are defined
- [ ] `comments` relationship with `back_populates` is intact

**Notes / Dependencies**
- Depends on #1 (User model with UUID PK)

---

### #3 · 🧩 Chore: Fix Comment model — add user_id FK, UUID PK

**Assignee:** @shreyam
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Update `app/models/comment.py` to use UUID PK, add `issue_id` and `user_id` FKs, and define relationships.

**Goal**
Complete the Comment model to match LLD schema so comments can reference their author and parent issue.

**Scope (Sprint 1)**
- Switch PK to UUID
- Add `issue_id` FK → `issues.id` (not null), `user_id` FK → `users.id` (not null)
- Ensure `content` is TEXT not null
- Add relationships to `User` and `Issue`

**Acceptance Criteria**
- [ ] `id` is UUID
- [ ] `issue_id` and `user_id` FKs exist and are not null
- [ ] `content` is not null
- [ ] Relationships to `User` and `Issue` defined

**Notes / Dependencies**
- Depends on #1 (User model with UUID PK)

---

### #4 · 🧩 Chore: Fix RefreshToken model — align with LLD schema

**Assignee:** @shreyam
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Update `app/models/refresh_token.py` to match LLD: UUID PK, `jti` (unique, indexed) for tracking JWT refresh tokens, `device_info`, `ip_address`, `is_revoked`, proper timestamps.

**Goal**
Ensure the refresh token storage model supports the JWT refresh token + `jti`-based tracking design from the security spec.

**Scope (Sprint 1)**
- Switch PK to UUID
- Ensure `jti` is VARCHAR UNIQUE NOT NULL (indexed)
- Keep `user_id` FK, `expires_at`, `is_revoked`, `created_at`
- Add `device_info` (TEXT, nullable) and `ip_address` (VARCHAR, nullable)

**Acceptance Criteria**
- [ ] Model matches LLD `refresh_tokens` schema
- [ ] `jti` field is unique and indexed
- [ ] `is_revoked` boolean field with default `false`
- [ ] `device_info` and `ip_address` fields present

**Notes / Dependencies**
- Depends on #1 (User model with UUID PK)

---

### #5 · 🧩 Chore: Rewrite Alembic migration for complete schema

**Assignee:** @shreyam
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Delete the existing partial migration and generate a new initial migration that creates all 4 tables with correct UUIDs, FKs, enums, and indexes.

**Goal**
Have a single clean migration that provisions the entire database schema from scratch.

**Scope (Sprint 1)**
- Delete `c3a3e3e13c34_initial_tables.py`
- Auto-generate new migration from updated models
- Add indexes on `issues.status`, `issues.priority`, `issues.assignee_id`, `issues.reviewer_id`, `issues.title`

**Acceptance Criteria**
- [ ] Single clean initial migration creates all 4 tables
- [ ] All indexes from LLD are present
- [ ] `alembic upgrade head` runs without errors on a fresh DB
- [ ] `alembic downgrade base` cleanly drops everything

**Notes / Dependencies**
- Depends on #1, #2, #3, #4 (all models must be finalized first)

---

### #6 · 🧩 Chore: Scaffold backend folder structure + API dependencies

**Assignee:** @manas
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Create the full package structure and shared FastAPI dependencies for database sessions and authentication.

**Goal**
Unblock all team members by having the directory skeleton and core dependencies in place.

**Scope (Sprint 1)**
- Create `__init__.py` files: `app/api/`, `app/api/v1/`, `app/api/v1/routes/`, `app/schemas/`, `app/repositories/`, `app/services/`
- Create `app/api/v1/deps.py` with:
  - `get_db` — async generator yielding SQLAlchemy session
  - `get_current_user` — extract Bearer token, decode JWT, fetch user, return user or raise 401

**Acceptance Criteria**
- [ ] All directories exist with `__init__.py`
- [ ] Imports work without errors
- [ ] `get_db` yields a session and closes it after request
- [ ] `get_current_user` returns `User` ORM object; missing/invalid token returns 401

**Notes / Dependencies**
- `get_current_user` depends on #9 (security module for JWT decoding)

---

### #7 · 🧩 Chore: Create custom exception classes + global handler + CORS

**Assignee:** @dennis
**Labels:** `backend`, `chore`
**Milestone:** Sprint 1

**Summary**
Create `app/core/exceptions.py` with typed exceptions, register a global handler in `main.py`, and add CORS middleware.

**Goal**
Standardise error handling and enable cross-origin frontend access in a single pass.

**Scope (Sprint 1)**
- Base `AppError` with `status_code`, `code`, `message`
- `NotFoundError` → 404, `ForbiddenError` → 403, `BadRequestError` → 400, `UnauthorizedError` → 401
- Global exception handler returns `{"error": {"code": "...", "message": "..."}}`
- CORS middleware with `ALLOWED_ORIGINS` from config (add to `Settings`)

**Acceptance Criteria**
- [ ] All 4 exception classes defined with `status_code`, `code`, `message`
- [ ] All `AppError` exceptions return standardised JSON format
- [ ] CORS middleware configured with `allow_credentials=True`
- [ ] `ALLOWED_ORIGINS` reads from environment variable

**Notes / Dependencies**
- None — can start immediately

---

### #8 · 🧩 Feature: Create auth + user Pydantic schemas

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/schemas/auth.py` and `app/schemas/user.py` with all authentication and user-related schemas.

**Goal**
Define the API contract for registration, login, token responses, and the reusable user summary used across all responses.

**Scope (Sprint 1)**
- `RegisterRequest` — `username`, `email`, `password`
- `LoginRequest` — `email`, `password`
- `AuthResponse` — `access_token`
- `UserSummary` — `id` (UUID), `username` (str), ORM compatible

**Acceptance Criteria**
- [ ] All schemas defined with proper field types
- [ ] `email` validated as email format
- [ ] `password` and `username` have minimum length constraints
- [ ] `UserSummary` uses `model_config` with `from_attributes = True`

**Notes / Dependencies**
- None — can start immediately

---

### #9 · 🧩 Feature: Create security module (password hashing + JWT)

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/core/security.py` with bcrypt password hashing and HS256 JWT token generation/validation.

**Goal**
Provide the cryptographic foundation for authentication — secure password storage and stateless access tokens.

**Scope (Sprint 1)**
- `hash_password(plain)` — bcrypt hash
- `verify_password(plain, hashed)` — bcrypt verify
- `create_access_token(user_id)` — HS256 JWT with `sub`, `type: "access"`, `exp`, `iat`
- `create_refresh_token(user_id)` — HS256 JWT with `sub`, `type: "refresh"`, `exp`, `iat`, `jti`
- `decode_access_token(token)` — validate and return payload or raise
- `decode_refresh_token(token)` — validate, check `type == "refresh"`, return payload or raise
- Timing-attack mitigation (dummy hash comparison for non-existent users)

**Acceptance Criteria**
- [ ] Bcrypt hashing and verification work correctly
- [ ] Access JWT contains `sub` (user_id as string), `type: "access"`, `exp`, `iat`
- [ ] Refresh JWT contains `sub`, `type: "refresh"`, `exp`, `iat`, `jti`
- [ ] `decode_access_token` raises on expired/invalid tokens
- [ ] `decode_refresh_token` validates `type == "refresh"`
- [ ] No secrets hardcoded — all from `Settings`

**Notes / Dependencies**
- None — can start immediately

---

### #10 · 🧩 Feature: Create user repository

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/repositories/user_repo.py` with database query methods for user lookup and creation.

**Goal**
Isolate all user-related DB queries into a repository layer — no business logic, just data access.

**Scope (Sprint 1)**
- `get_by_id(db, user_id)` → `User | None`
- `get_by_email(db, email)` → `User | None`
- `get_by_username(db, username)` → `User | None`
- `create(db, user_data)` → `User`

**Acceptance Criteria**
- [ ] All four methods implemented
- [ ] Uses SQLAlchemy session passed as argument
- [ ] No business logic in this layer

**Notes / Dependencies**
- Depends on #1 (User model with UUID PK)

---

### #11 · 🧩 Feature: Create auth service

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/services/auth_service.py` with registration, login, token refresh, and logout business logic.

**Goal**
Implement the full authentication flow: credential verification, JWT token pair issuance, `jti`-based refresh rotation, session limiting, and session invalidation.

**Scope (Sprint 1)**
- `register(db, data)` — check duplicates, hash password (bcrypt), create user
- `login(db, data)` — verify credentials (with timing-attack mitigation), generate access token (HS256 JWT) + refresh token (HS256 JWT with `jti`), persist refresh token in DB with `device_info` and `ip_address`, enforce max 5 sessions per user (revoke oldest on overflow)
- `refresh(db, token)` — decode JWT, validate `jti` in DB (not revoked, not expired), revoke old token, issue new pair atomically
- `logout(db, token)` — decode JWT, revoke `jti` in DB

**Acceptance Criteria**
- [ ] Duplicate email/username returns appropriate error
- [ ] Login returns access token (HS256 JWT) + refresh token (HS256 JWT with `jti`)
- [ ] Refresh rotates the token (old `jti` revoked, new pair issued atomically)
- [ ] Session limiting: max 5 sessions, oldest revoked on overflow
- [ ] Logout revokes the refresh token by `jti`
- [ ] Invalid/expired/revoked refresh token is rejected

**Notes / Dependencies**
- Depends on #9 (security module), #10 (user repo), #4 (RefreshToken model)

---

### #12 · 🧩 Feature: Create auth routes

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/api/v1/routes/auth.py` with register, login, refresh, and logout endpoints. Wire into `main.py`.

**Goal**
Expose the authentication API with HTTP-only cookie handling for refresh tokens.

**Scope (Sprint 1)**
- `POST /register` — accepts `RegisterRequest`, returns `UserResponse`
- `POST /login` — accepts `LoginRequest`, returns `AuthResponse` (access token in body), sets refresh token as HTTP-only cookie (Secure in production, SameSite=lax, path: `/api/v1/auth`)
- `POST /refresh` — reads refresh token from cookie, returns new `AuthResponse`, sets new refresh cookie
- `POST /logout` — requires valid access token, reads refresh cookie, revokes token, clears cookie
- Wire router into `main.py` under `/api/v1/auth`

**Acceptance Criteria**
- [ ] All 4 endpoints functional
- [ ] Refresh token sent/read via HTTP-only, Secure (prod), SameSite=lax cookie with path `/api/v1/auth`
- [ ] Login sets cookie, logout clears cookie
- [ ] Router mounted in `main.py`

**Notes / Dependencies**
- Depends on #8 (auth schemas), #11 (auth service)

---

### #13 · 🧩 Feature: Create issue Pydantic schemas

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/schemas/issue.py` with create, update, and response schemas for the issues API.

**Goal**
Define the API contract for issue CRUD operations with nested user summaries and enum validation.

**Scope (Sprint 1)**
- `IssueCreate` — `title` (required), `description`, `priority`, `assignee_id` (optional UUID), `reviewer_id` (optional UUID)
- `IssueUpdate` — all fields optional: `title`, `description`, `priority`, `assignee_id`, `reviewer_id`, `status`
- `IssueResponse` — full issue with nested `UserSummary` for author/assignee/reviewer

**Acceptance Criteria**
- [ ] `IssueCreate.title` is required
- [ ] `IssueUpdate` fields are all optional
- [ ] `IssueResponse` nests `UserSummary` for author/assignee/reviewer
- [ ] Status and priority use enum validation

**Notes / Dependencies**
- Depends on #8 (`UserSummary` schema)

---

### #14 · 🧩 Feature: Create issue repository

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/repositories/issue_repo.py` with CRUD and filtered listing methods for issues.

**Goal**
Isolate all issue-related DB queries with support for filtering, search (ILIKE), and pagination.

**Scope (Sprint 1)**
- `create(db, issue_data)` → `Issue`
- `get_by_id(db, issue_id)` → `Issue | None` (eager load author, assignee, reviewer)
- `list(db, filters, limit, offset)` → `list[Issue]` — filter by status, priority, assignee_id, reviewer_id; search by title ILIKE
- `update(db, issue, update_data)` → `Issue`
- `delete(db, issue)` → None

**Acceptance Criteria**
- [ ] All CRUD methods implemented
- [ ] `list` supports all 4 filters + title search + pagination
- [ ] `get_by_id` eager-loads user relationships
- [ ] No business logic in this layer

**Notes / Dependencies**
- Depends on #2 (Issue model with UUID PK + enums)

---

### #15 · 🧩 Feature: Create issue service (business logic + status transitions)

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/services/issue_service.py` with the core business logic: field edit permissions, assignment rules, and status transition enforcement.

**Goal**
This is the heart of the application — enforce every PRD rule around who can do what and which status changes are valid.

**Scope (Sprint 1)**

**create_issue:** Set `author_id = current_user`, default `status = open`

**update_issue:**
- Field edits (title, description, priority): author only
- Assignment: author can assign anyone; any user can self-assign; assignee/reviewer can remove themselves
- Status transitions:
  - `open → in_progress`: user == assignee
  - `in_progress → in_review`: user == assignee, reviewer must exist
  - `in_review → closed`: user == reviewer
  - `in_review → in_progress`: user == reviewer
  - `closed → in_progress`: user == author OR reviewer
- Any other transition → 403
- Closed issues cannot be edited

**delete_issue:** Author only, status must be `closed`

**Acceptance Criteria**
- [ ] All 5 valid status transitions enforced
- [ ] Invalid transitions return 403
- [ ] Field edit restricted to author
- [ ] Assignment rules match PRD (author assigns anyone, self-assign allowed)
- [ ] Delete only by author when status is closed
- [ ] Closed issues reject edits

**Notes / Dependencies**
- Depends on #14 (issue repo), #9 (security module)

---

### #16 · 🧩 Feature: Create issue routes

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/api/v1/routes/issues.py` with all issue CRUD endpoints. Wire into `main.py`.

**Goal**
Expose the issues API with filtering, pagination, and authenticated mutations.

**Scope (Sprint 1)**
- `GET /issues` — query params: `status`, `priority`, `assignee`, `reviewer`, `q`, `limit`, `offset`
- `POST /issues` — requires auth, body: `IssueCreate`
- `GET /issues/{id}` — public
- `PATCH /issues/{id}` — requires auth, body: `IssueUpdate`
- `DELETE /issues/{id}` — requires auth
- Wire router into `main.py` under `/api/v1/issues`

**Acceptance Criteria**
- [ ] All 5 endpoints functional
- [ ] `GET /issues` accepts all query params, returns paginated list
- [ ] Auth required on POST/PATCH/DELETE
- [ ] Router mounted in `main.py`

**Notes / Dependencies**
- Depends on #13 (issue schemas), #15 (issue service)

---

### #17 · 🧩 Feature: Create comment Pydantic schemas

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/schemas/comment.py` with create and response schemas for the comments API.

**Goal**
Define the API contract for adding and listing comments with user attribution.

**Scope (Sprint 1)**
- `CommentCreate` — `content` (required, non-empty)
- `CommentResponse` — `id`, `issue_id`, `user` (UserSummary), `content`, `created_at`

**Acceptance Criteria**
- [ ] `CommentCreate.content` is required and non-empty
- [ ] `CommentResponse` nests `UserSummary`
- [ ] ORM mode enabled

**Notes / Dependencies**
- Depends on #8 (`UserSummary` schema)

---

### #18 · 🧩 Feature: Create comment repository + service

**Assignee:** @aditya
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/repositories/comment_repo.py` and `app/services/comment_service.py` — both the data access layer and business logic for comments.

**Goal**
Implement comment CRUD with rules: no comments on closed issues, only owner can delete.

**Scope (Sprint 1)**

**Repository (`comment_repo.py`):**
- `create(db, comment_data)` → `Comment`
- `list_by_issue(db, issue_id)` → `list[Comment]` (eager-load user)
- `get_by_id(db, comment_id)` → `Comment | None`
- `delete(db, comment)` → None

**Service (`comment_service.py`):**
- `add_comment(db, user, issue_id, data)` — reject if issue status is `closed`
- `list_comments(db, issue_id)` — return all comments for the issue
- `delete_comment(db, user, comment_id)` — only comment owner can delete

**Acceptance Criteria**
- [ ] All repo methods implemented with eager-loaded `user` relationship
- [ ] Adding comment to closed issue returns 403
- [ ] Deleting another user's comment returns 403
- [ ] List returns all comments including on closed issues (read-only)

**Notes / Dependencies**
- Depends on #3 (Comment model with UUID PK)

---

### #19 · 🧩 Feature: Create comment routes

**Assignee:** @manas
**Labels:** `backend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `app/api/v1/routes/comments.py` with list, create, and delete endpoints. Wire into `main.py`.

**Goal**
Expose the comments API with proper auth requirements.

**Scope (Sprint 1)**
- `GET /issues/{id}/comments` — list comments for issue
- `POST /issues/{id}/comments` — requires auth, body: `CommentCreate`
- `DELETE /comments/{id}` — requires auth
- Wire router into `main.py` under `/api/v1`

**Acceptance Criteria**
- [ ] All 3 endpoints functional
- [ ] Auth required on POST/DELETE
- [ ] Router mounted in `main.py`

**Notes / Dependencies**
- Depends on #17 (comment schemas), #18 (comment repo + service)

---

### #20 · 🧩 Test: Setup test conftest (test DB + fixtures)

**Assignee:** @shreyam
**Labels:** `backend`, `test`
**Milestone:** Sprint 1

**Summary**
Configure `tests/conftest.py` with test database setup, FastAPI test client, and user fixtures.

**Goal**
Provide the testing infrastructure that all unit and integration tests depend on.

**Scope (Sprint 1)**
- Test database (SQLite in-memory or separate test Postgres)
- `TestClient` fixture
- User fixtures (at least 2 users for permission testing)
- Table create/drop per session

**Acceptance Criteria**
- [ ] `pytest` runs without DB config errors
- [ ] Fixtures provide test client + authenticated users
- [ ] Tests are isolated (no cross-test state leaks)

**Notes / Dependencies**
- Depends on #5 (migration — models must be finalized)

---

### #21 · 🧩 Test: Unit tests — auth service

**Assignee:** @aditya
**Labels:** `backend`, `test`
**Milestone:** Sprint 1

**Summary**
Write unit tests covering all auth service methods: register, login, refresh, logout.

**Goal**
Verify authentication business logic independently from the API layer.

**Scope (Sprint 1)**
- Register: valid data, duplicate email, duplicate username
- Login: valid creds, wrong password, non-existent user (timing-attack safe)
- Refresh: valid token, revoked token, expired token
- Logout: token revoked by `jti`
- Session limiting: 6th login revokes oldest session

**Acceptance Criteria**
- [ ] All test cases pass
- [ ] Tests use mocked DB or test database

**Notes / Dependencies**
- Depends on #11 (auth service), #20 (test conftest)

---

### #22 · 🧩 Test: Unit tests — issue service (status transitions + permissions)

**Assignee:** @aditya
**Labels:** `backend`, `test`
**Milestone:** Sprint 1

**Summary**
Write unit tests covering all issue service business rules: status transitions, field edit permissions, assignment, and deletion.

**Goal**
This is the most complex service — ensure every PRD rule is tested before integration.

**Scope (Sprint 1)**
- All 5 valid transitions succeed
- Invalid transitions return 403
- Non-assignee/non-reviewer attempts blocked
- `in_progress → in_review` without reviewer → error
- Author vs non-author field edits
- Delete guards (author-only, closed-only)
- Closed issue rejects edits

**Acceptance Criteria**
- [ ] All transition and permission cases covered (11+ test cases)
- [ ] Tests pass

**Notes / Dependencies**
- Depends on #15 (issue service), #20 (test conftest)

---

### #23 · 🧩 Test: Unit tests — comment service

**Assignee:** @shreyam
**Labels:** `backend`, `test`
**Milestone:** Sprint 1

**Summary**
Write unit tests for comment service: add, list, and delete with permission checks.

**Goal**
Verify comment rules — closed-issue lock and owner-only deletion — work correctly.

**Scope (Sprint 1)**
- Add to open issue → success
- Add to closed issue → 403
- Delete own → success
- Delete another's → 403
- List → returns all

**Acceptance Criteria**
- [ ] All 5 test cases pass

**Notes / Dependencies**
- Depends on #18 (comment repo + service), #20 (test conftest)

---

### #24 · 🧩 Chore: Dockerization — Dockerfile + docker-compose for local dev

**Assignee:** @shreyam
**Labels:** `devops`, `chore`
**Milestone:** Sprint 1

**Summary**
Create/verify the backend Dockerfile and docker-compose setup for local development. Ensure the full local dev stack works end-to-end.

**Goal**
Confirm the foundation is solid — Docker, Postgres, migration, and health check all work locally.

**Scope (Sprint 1)**
- Backend `Dockerfile` (multi-stage if needed)
- `docker-compose.yml` with Postgres + backend services
- `docker compose up` starts everything
- `alembic upgrade head` creates all tables
- `GET /health` → 200
- Verify all 4 tables exist with correct columns

**Acceptance Criteria**
- [ ] `docker compose up` starts without errors
- [ ] Backend Dockerfile builds cleanly
- [ ] Migration creates all tables
- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] Tables verified in DB

**Notes / Dependencies**
- Depends on #5 (migration), #7 (exception handler + CORS in main.py)

---

### #25 · 🧩 Chore: Backend CI — GitLab CI pipeline

**Assignee:** @dennis
**Labels:** `devops`, `chore`
**Milestone:** Sprint 1

**Summary**
Create `.gitlab-ci.yml` with a backend CI pipeline that runs on merge requests.

**Goal**
Automate code quality checks and testing to catch issues before merging.

**Scope (Sprint 1)**
- Pipeline triggered on **merge requests only**
- **Lint** stage: run `ruff` (or `flake8`) for code linting
- **Type check** stage: run `mypy` for static type checking
- **Test** stage: run `pytest` with test database
- **Build** stage: build Docker image (verify it builds, do not push)
- Use appropriate Docker/Python base images
- Cache pip dependencies for speed

**Acceptance Criteria**
- [ ] `.gitlab-ci.yml` exists with 4 stages: lint, type-check, test, build
- [ ] Pipeline triggers only on merge requests
- [ ] Lint failures block the pipeline
- [ ] Type check failures block the pipeline
- [ ] Test failures block the pipeline
- [ ] Docker image builds successfully in CI

**Notes / Dependencies**
- Depends on #24 (Dockerfile must exist), #20 (test conftest for pytest)

---

### #26 · 🧩 Chore: Update OpenAPI spec to match implementation

**Assignee:** @dennis
**Labels:** `docs`, `chore`
**Milestone:** Sprint 1

**Summary**
Regenerate the OpenAPI spec from the running FastAPI app and update `api-spec/openapi.yaml`.

**Goal**
Keep the API spec in sync with the actual implementation for frontend development and documentation.

**Scope (Sprint 1)**
- Run `scripts/export_openapi.py`
- Compare with existing `openapi.yaml`
- Update to match

**Acceptance Criteria**
- [ ] `openapi.yaml` matches the running API
- [ ] All endpoints, request/response schemas documented

**Notes / Dependencies**
- Depends on #12, #16, #19 (all routes must be wired)

---

### #27 · 🧩 Chore: Configure Tailwind CSS and verify setup

**Assignee:** @dennis
**Labels:** `frontend`, `chore`
**Milestone:** Sprint 1

**Summary**
Verify Tailwind CSS is properly configured in the Next.js app and rendering correctly.

**Goal**
Ensure the styling foundation is working before building any UI components.

**Scope (Sprint 1)**
- Verify `postcss.config.mjs` and Tailwind config
- Confirm `globals.css` has `@tailwind` directives
- Test with a sample class on the home page

**Acceptance Criteria**
- [ ] Tailwind classes render correctly in the browser
- [ ] `globals.css` has Tailwind directives (`@tailwind base/components/utilities`)

**Notes / Dependencies**
- None — can start immediately

---

### #28 · 🧩 Feature: Create API client (fetch wrapper)

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `src/lib/api.js` — a centralised HTTP client that handles auth headers, token refresh, and error extraction.

**Goal**
All API communication goes through one place — consistent auth handling, automatic 401 recovery, and clean error propagation.

**Scope (Sprint 1)**
- Base URL from `NEXT_PUBLIC_API_URL`
- Auto-attach `Authorization: Bearer <token>` header
- On 401: silent refresh via cookie → retry original request
- On refresh failure: redirect to `/login`
- JSON parsing + error extraction

**Acceptance Criteria**
- [ ] All API calls go through this wrapper
- [ ] 401 triggers auto-refresh + retry
- [ ] Failed refresh redirects to login
- [ ] Base URL configurable via env var

**Notes / Dependencies**
- None — backend APIs must be running for testing

---

### #29 · 🧩 Feature: Create AuthContext (authentication state)

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 1

**Summary**
Create `src/context/AuthContext.js` to manage authentication state across the app.

**Goal**
Centralise auth state: token storage in memory (not localStorage for security), login/logout methods, and silent session recovery on page refresh.

**Scope (Sprint 1)**
- Store access token in memory only
- Expose `user`, `login()`, `register()`, `logout()`
- On mount: attempt silent refresh to restore session
- `AuthProvider` wrapper component

**Acceptance Criteria**
- [ ] Access token stored in memory only
- [ ] `login` calls API + stores token
- [ ] `logout` calls API + clears state
- [ ] Page refresh attempts silent token recovery via refresh endpoint

**Notes / Dependencies**
- Depends on #28 (API client)

---

### #30 · 🧩 Feature: Auth pages (Login + Register + ProtectedRoute + Layout)

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 1

**Summary**
Build the authentication UI: login page, register page, route protection component, and global layout with nav bar.

**Goal**
Complete the auth user flow so users can register, login, and navigate the app with proper session handling.

**Scope (Sprint 1)**
- `src/components/ProtectedRoute.js` — redirect to `/login` if unauthenticated, loading state
- `src/app/login/page.js` — email/password form, validation, redirect on success, link to register
- `src/app/register/page.js` — username/email/password form, validation, redirect to login on success
- `src/app/layout.js` — wrap with `AuthProvider`, nav bar (app title, dashboard link, username, logout button)

**Acceptance Criteria**
- [ ] Unauthenticated users redirected to `/login`
- [ ] Login form validates and redirects to dashboard on success
- [ ] Register form validates and redirects to login on success
- [ ] Nav bar shows username + working logout button
- [ ] `AuthProvider` wraps the entire app

**Notes / Dependencies**
- Depends on #29 (AuthContext)

---

### #31 · 🧩 Feature: Issue list page (dashboard) + useIssues hook

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 1

**Summary**
Build the main dashboard: a custom hook for fetching issues and the list/table UI with badges.

**Goal**
Give users an at-a-glance view of all issues with quick navigation to details.

**Scope (Sprint 1)**
- `src/hooks/useIssues.js` — accepts filter params, fetches `GET /issues`, returns `{ issues, loading, error, refetch }`
- `src/app/page.js` — protected dashboard with issue list (title, status badge, priority badge, assignee, created date)
- Each issue links to `/issues/[id]`
- "Create Issue" button → `/issues/new`
- Loading skeleton + empty state

**Acceptance Criteria**
- [ ] Hook fetches issues with all filter params
- [ ] Issues displayed in list/table format with colored badges
- [ ] Click navigates to issue detail
- [ ] Loading and empty states shown

**Notes / Dependencies**
- Depends on #28 (API client), #30 (ProtectedRoute)

---

### #32 · 🧩 Feature: Create issue page

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 1

**Summary**
Build the create issue form page.

**Goal**
Let users create new issues from the frontend.

**Scope (Sprint 1)**
- `src/app/issues/new/page.js` — form: title (required), description, priority dropdown, assignee/reviewer UUID fields
- Form validation (title required)
- On success: redirect to `/issues/[id]`
- Error handling with user feedback

**Acceptance Criteria**
- [ ] Title is required, form won't submit without it
- [ ] Priority selectable via dropdown
- [ ] Create redirects to `/issues/[id]` on success
- [ ] API errors shown to user

**Notes / Dependencies**
- Depends on #28 (API client), #30 (ProtectedRoute)

---

## Sprint 2 — Frontend Completion + Deployment

---

### #33 · 🧩 Feature: Filter bar + Search bar + Pagination

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 2

**Summary**
Add filtering, searching, and pagination controls to the dashboard.

**Goal**
Let users narrow down and navigate large issue lists efficiently.

**Scope (Sprint 2)**
- `src/components/FilterBar.js` — dropdowns for status + priority, UUID inputs for assignee/reviewer
- Search input with 300ms debounce for title search (`q` param)
- Pagination: Previous/Next buttons, disable at boundaries

**Acceptance Criteria**
- [ ] All 4 filters functional and immediately update the list
- [ ] Search debounces at 300ms
- [ ] Pagination Previous/Next buttons work and disable at boundaries
- [ ] Filters, search, and pagination work together

**Notes / Dependencies**
- Depends on #31 (useIssues hook + dashboard)

---

### #34 · 🧩 Feature: Issue detail page

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 2

**Summary**
Create `src/app/issues/[id]/page.js` showing full issue details with contextual status transition buttons and assignment controls.

**Goal**
Enable users to view issue details and perform role-specific actions (transitions, self-assign, edit, delete).

**Scope (Sprint 2)**
- Display all fields: title, description, status, priority, author, assignee, reviewer, timestamps
- Contextual transition buttons:
  - Assignee: "Start Progress", "Submit for Review"
  - Reviewer: "Approve & Close", "Reject"
  - Author/Reviewer: "Reopen" (on closed)
- Self-assign buttons: "Assign myself as assignee/reviewer"
- "Edit" link (author only), "Delete" button (author + closed only)

**Acceptance Criteria**
- [ ] All issue fields displayed
- [ ] Transition buttons shown only for valid actions per current user
- [ ] Self-assign buttons work
- [ ] Edit/Delete links respect permissions

**Notes / Dependencies**
- Depends on #28 (API client), #30 (ProtectedRoute)

---

### #35 · 🧩 Feature: Comments on issue detail page

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 2

**Summary**
Add a comments section to the issue detail page with add/list/delete functionality.

**Goal**
Enable collaboration on issues via comments, with proper locking on closed issues.

**Scope (Sprint 2)**
- Fetch and display comments (author, content, timestamp)
- Add comment form (textarea + submit); hidden if issue closed
- Delete button on own comments only
- "Comments are locked" message on closed issues

**Acceptance Criteria**
- [ ] Comments listed with author + time
- [ ] Add form hidden on closed issues with lock message
- [ ] Delete button only on own comments
- [ ] New comment appears immediately after submit

**Notes / Dependencies**
- Depends on #34 (issue detail page)

---

### #36 · 🧩 Feature: Edit issue page

**Assignee:** @dennis
**Labels:** `frontend`, `feature`
**Milestone:** Sprint 2

**Summary**
Build the edit issue form page.

**Goal**
Let authors edit their existing issues.

**Scope (Sprint 2)**
- `src/app/issues/[id]/edit/page.js` — pre-populated form with current values
- Author-only guard (redirect non-authors)
- Block editing if issue is closed (show "cannot edit" message)
- On success: redirect to `/issues/[id]`

**Acceptance Criteria**
- [ ] Edit form pre-populated with current values
- [ ] Non-author cannot access edit page
- [ ] Closed issue shows "cannot edit" message
- [ ] Save redirects to `/issues/[id]`

**Notes / Dependencies**
- Depends on #28 (API client), #30 (ProtectedRoute)

---

### #37 · 🧩 Chore: Delete issue + error boundary + toast + responsive polish

**Assignee:** @dennis
**Labels:** `frontend`, `chore`
**Milestone:** Sprint 2

**Summary**
Implement issue deletion, global error handling, toast notifications, and responsive design polish.

**Goal**
Complete the frontend with proper UX for destructive actions, error feedback, and mobile support.

**Scope (Sprint 2)**
- Delete: "Delete" button (author + closed only), confirmation dialog, redirect to dashboard
- Error boundary wrapping the app with fallback UI
- Toast system for API errors (403, 404, 422) and success actions
- Responsive: all pages usable on 375px viewport, nav bar adapts

**Acceptance Criteria**
- [ ] Delete button only visible to author on closed issues with confirmation dialog
- [ ] API errors show user-readable toast messages
- [ ] Error boundary catches rendering errors with fallback UI
- [ ] All pages usable on mobile (375px), no horizontal scroll

**Notes / Dependencies**
- Depends on #34, #31, #36 (pages must exist first)

---

### #38 · 🧩 Test: Integration tests — auth endpoints

**Assignee:** @manas
**Labels:** `backend`, `test`
**Milestone:** Sprint 2

**Summary**
Write integration tests hitting auth endpoints via `TestClient` to verify the full request/response cycle including cookies.

**Goal**
Confirm the auth API works end-to-end: registration, login with cookie, refresh rotation, logout.

**Scope (Sprint 2)**
- `POST /register` → 201 with valid data
- `POST /register` → 409/400 with duplicate
- `POST /login` → 200 + cookie set
- `POST /login` → 401 bad creds
- `POST /refresh` → 200 + new cookie
- `POST /logout` → 200 + cookie cleared

**Acceptance Criteria**
- [ ] All 6 test cases pass
- [ ] Tests verify response body AND cookies

**Notes / Dependencies**
- Depends on #12 (auth routes), #20 (test conftest)

---

### #39 · 🧩 Test: Integration tests — issues endpoints

**Assignee:** @manas
**Labels:** `backend`, `test`
**Milestone:** Sprint 2

**Summary**
Write integration tests for all issue endpoints: CRUD, status transitions, permissions, and pagination.

**Goal**
Confirm the issues API enforces all PRD business rules through the full HTTP stack.

**Scope (Sprint 2)**
- Create, list (with filters), get by id
- All 5 valid status transitions + 1 invalid
- Field edit by non-author → 403
- Delete (author/closed, non-author, non-closed)
- Pagination with limit/offset

**Acceptance Criteria**
- [ ] All test cases pass
- [ ] Covers CRUD + transitions + permissions + pagination

**Notes / Dependencies**
- Depends on #16 (issue routes), #20 (test conftest)

---

### #40 · 🧩 Test: Integration tests — comments endpoints

**Assignee:** @manas
**Labels:** `backend`, `test`
**Milestone:** Sprint 2

**Summary**
Write integration tests for comment endpoints: add, list, delete with permission enforcement.

**Goal**
Confirm comment API enforces closed-issue lock and owner-only deletion.

**Scope (Sprint 2)**
- Add comment → success
- Add to closed issue → 403
- List comments
- Delete by owner → success
- Delete by non-owner → 403

**Acceptance Criteria**
- [ ] All 5 test cases pass

**Notes / Dependencies**
- Depends on #19 (comment routes), #20 (test conftest)

---

### #41 · 🧩 Chore: Provision AWS RDS PostgreSQL

**Assignee:** @shreyam
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Create a PostgreSQL RDS instance for production and configure its security group.

**Goal**
Set up the production database that the deployed backend will connect to.

**Scope (Sprint 2)**
- Create RDS instance (`db.t3.micro`, free tier)
- Security group: inbound 5432 from ECS SG only
- Note connection string
- Test connectivity

**Acceptance Criteria**
- [ ] RDS instance running
- [ ] Security group restricts access to backend only
- [ ] Connection string verified working

**Notes / Dependencies**
- None — can start at Sprint 2 start

---

### #42 · 🧩 Chore: Create ECR repository + push backend Docker image

**Assignee:** @shreyam
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Create an ECR repository and push the production-ready backend Docker image.

**Goal**
Get the backend image into AWS container registry so ECS can pull it.

**Scope (Sprint 2)**
- Create ECR repository
- Build production Docker image
- Authenticate, tag, and push to ECR

**Acceptance Criteria**
- [ ] ECR repository created
- [ ] Image pushed and visible in ECR console
- [ ] Image tag documented

**Notes / Dependencies**
- Depends on #24 (Docker build verified locally)

---

### #43 · 🧩 Chore: Create ECS cluster + task definition + service

**Assignee:** @shreyam
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Set up ECS Fargate to run the backend container with proper configuration.

**Goal**
Deploy the backend API to a managed, scalable container service.

**Scope (Sprint 2)**
- Create ECS cluster (Fargate)
- Task definition: ECR image, env vars (`DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`, `ALLOWED_ORIGINS`), port 8000, 256 CPU / 512 memory
- Create service with desired count = 1

**Acceptance Criteria**
- [ ] ECS cluster created
- [ ] Task definition configured with all env vars
- [ ] Service running with 1 healthy task

**Notes / Dependencies**
- Depends on #41 (RDS), #42 (ECR image)

---

### #44 · 🧩 Chore: Create ALB + target group for backend

**Assignee:** @manas
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Create an Application Load Balancer to route internet traffic to the ECS backend service.

**Goal**
Expose the backend API to the internet via a stable DNS endpoint with health checking.

**Scope (Sprint 2)**
- Create internet-facing ALB
- Target group → ECS service (port 8000, health check: `GET /health`)
- HTTP listener on port 80
- Verify `GET /health` via ALB DNS

**Acceptance Criteria**
- [ ] ALB created and accessible
- [ ] Health check passing on target group
- [ ] `http://<ALB-DNS>/health` returns 200

**Notes / Dependencies**
- Depends on #43 (ECS service)

---

### #45 · 🧩 Chore: Run Alembic migrations against RDS

**Assignee:** @manas
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Run database migrations against the production RDS instance to create all tables.

**Goal**
Prepare the production database schema for the live application.

**Scope (Sprint 2)**
- Run `alembic upgrade head` against RDS (via ECS task or bastion)
- Verify all 4 tables created

**Acceptance Criteria**
- [ ] Migration completes without errors
- [ ] All tables verified in production DB

**Notes / Dependencies**
- Depends on #41 (RDS), #43 (ECS — for network access)

---

### #46 · 🧩 Chore: Build frontend + deploy to S3

**Assignee:** @aditya
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Build the Next.js frontend with the production API URL and deploy static assets to S3.

**Goal**
Host the frontend on S3 for serving via CloudFront CDN.

**Scope (Sprint 2)**
- Set `NEXT_PUBLIC_API_URL` to ALB DNS
- `pnpm build` with static export
- Create S3 bucket, upload build output
- Enable static website hosting

**Acceptance Criteria**
- [ ] Frontend builds without errors
- [ ] S3 bucket hosts the static files
- [ ] S3 website endpoint serves the app

**Notes / Dependencies**
- Depends on #44 (ALB — need the DNS URL for API base)

---

### #47 · 🧩 Chore: Create CloudFront distribution for frontend

**Assignee:** @aditya
**Labels:** `devops`, `chore`
**Milestone:** Sprint 2

**Summary**
Create a CloudFront CDN distribution pointing to the S3 frontend bucket with SPA routing support.

**Goal**
Serve the frontend globally via CDN with proper SPA routing (client-side routes work on direct access).

**Scope (Sprint 2)**
- CloudFront distribution with S3 origin
- Default root object: `index.html`
- Custom error page: 404 → `index.html` with 200 (SPA routing)
- Note CloudFront domain URL

**Acceptance Criteria**
- [ ] CloudFront distribution deployed
- [ ] SPA routing works (direct URL access to `/issues/123` loads app)
- [ ] CloudFront URL serves the frontend

**Notes / Dependencies**
- Depends on #46 (S3 deployment)

---

### #48 · 🧩 Test: Production smoke test (full E2E flow)

**Assignee:** @aditya
**Labels:** `devops`, `test`
**Milestone:** Sprint 2

**Summary**
Run a complete end-to-end test on the deployed production system to verify everything works together.

**Goal**
Final validation that the entire stack — frontend, backend, database — works in production.

**Scope (Sprint 2)**
1. Register a new user
2. Login
3. Create an issue
4. Assign self as assignee
5. Move to In Progress
6. Assign a reviewer
7. Move to In Review
8. Login as reviewer → Close issue
9. Verify comment form is locked
10. Logout

**Acceptance Criteria**
- [ ] All 10 steps complete without errors
- [ ] Production deployment is functional end-to-end

**Notes / Dependencies**
- Depends on #45 (migrations on RDS), #47 (CloudFront)

---

### #49 · 🧩 Chore: Update README with deployed URLs + env var reference

**Assignee:** @aditya
**Labels:** `docs`, `chore`
**Milestone:** Sprint 2

**Summary**
Update `issue-tracker/README.md` with production URLs, environment variable reference, and local development instructions.

**Goal**
Ensure any team member (or future contributor) can understand the deployment and run the project locally.

**Scope (Sprint 2)**
- Production URLs (CloudFront frontend, ALB backend)
- Environment variables reference table
- Local development setup instructions
- How to run tests

**Acceptance Criteria**
- [ ] README contains all deployed URLs
- [ ] Env var table is complete
- [ ] Local dev setup instructions work

**Notes / Dependencies**
- Depends on #48 (production smoke test — URLs confirmed)
