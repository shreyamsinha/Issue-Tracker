# LLD — Issue Tracker

---

## 1. Project Structure

```md
backend/
├── app/
│   ├── main.py
│   ├── api/v1/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── issues.py
│   │   │   ├── comments.py
│   │   ├── deps.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── exceptions.py
│   ├── db/
│   │   ├── session.py
│   │   ├── base.py
│   ├── models/
│   │   ├── user.py
│   │   ├── issue.py
│   │   ├── comment.py
│   │   ├── refresh_token.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── auth.py
│   │   ├── issue.py
│   │   ├── comment.py
│   ├── repositories/
│   │   ├── user_repo.py
│   │   ├── issue_repo.py
│   │   ├── comment_repo.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── issue_service.py
│   │   ├── comment_service.py
│   ├── utils/
│   ├── tests/
├── alembic/
```

---

## 2. Database Design

### 2.1 Users Table

```md
users (
  id UUID PK,
  username VARCHAR UNIQUE NOT NULL,
  email VARCHAR UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMP (UTC),
  updated_at TIMESTAMP (UTC)
)
```

---

### 2.2 Issues Table

```md
issues (
  id UUID PK,
  title VARCHAR NOT NULL,
  description TEXT,
  status ENUM (open, in_progress, in_review, closed),
  priority ENUM (low, medium, high),

  author_id UUID FK → users(id),
  assignee_id UUID FK → users(id) NULL,
  reviewer_id UUID FK → users(id) NULL,

  created_at TIMESTAMP,
  updated_at TIMESTAMP
)
```

---

### 2.3 Comments Table

```md
comments (
  id UUID PK,
  issue_id UUID FK → issues(id),
  user_id UUID FK → users(id),
  content TEXT NOT NULL,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
)
```

---

### 2.4 Refresh Tokens

```md
refresh_tokens (
  id UUID PK,
  jti VARCHAR UNIQUE NOT NULL,
  user_id UUID FK → users(id),
  device_info TEXT NULL,
  ip_address VARCHAR NULL,
  is_revoked BOOLEAN DEFAULT FALSE,
  expires_at TIMESTAMP,
  created_at TIMESTAMP
)
```

---

### Indexing

```md
INDEX ON issues(status)
INDEX ON issues(priority)
INDEX ON issues(assignee_id)
INDEX ON issues(reviewer_id)
INDEX ON issues(title)
```

---

## 3. Enums

```md
StatusEnum = ["open", "in_progress", "in_review", "closed"]
PriorityEnum = ["low", "medium", "high"]
```

---

## 4. API Schemas (Pydantic)

### 4.0 User Summary

```md
UserSummary:
- id
- username
```

---

### 4.1 Auth

```md
RegisterRequest:
- username
- email
- password

LoginRequest:
- email
- password

AuthResponse:
- access_token
```

---

### 4.2 Issue

```md
IssueCreate:
- title
- description
- priority
- assignee_id (optional)
- reviewer_id (optional)

IssueUpdate:
- title (optional)
- description (optional)
- priority (optional)
- assignee_id (optional)
- reviewer_id (optional)
- status (optional)

IssueResponse:
- id
- title
- description
- status
- priority
- author (UserSummary)
- assignee (UserSummary, nullable)
- reviewer (UserSummary, nullable)
- created_at
- updated_at
```

---

### 4.3 Comment

```md
CommentCreate:
- content

CommentResponse:
- id
- issue_id
- user (UserSummary)
- content
- created_at
```

---

## 5. API Contracts

### Auth

```md
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
```

---

### Issues

```md
GET /api/v1/issues?status=&priority=&assignee={uuid}&reviewer={uuid}&q=&limit=&offset=
POST /api/v1/issues
GET /api/v1/issues/{id}
PATCH /api/v1/issues/{id}
DELETE /api/v1/issues/{id}
```

---

### Comments

```md
GET /api/v1/issues/{id}/comments
POST /api/v1/issues/{id}/comments
DELETE /api/v1/comments/{id}
```

---

## 6. Service Layer Logic

### 6.1 Auth Service

- Hash password (bcrypt)
    
- Verify password (with timing-attack mitigation via dummy hash for non-existent users)
    
- Generate HS256 JWT access token (short-lived, contains `sub`, `type: "access"`, `iat`, `exp`)
    
- Generate HS256 JWT refresh token (contains `sub`, `type: "refresh"`, `iat`, `exp`, `jti`)
    
- Persist refresh token in DB (tracked by `jti`, with `device_info` and `ip_address`)
    
- Rotate refresh tokens (revoke old `jti`, issue new pair atomically)
    
- Enforce max 5 concurrent sessions per user (revoke oldest on overflow)
    
- Deliver refresh token via HTTP-only cookie (Secure in production, SameSite=lax, path: `/api/v1/auth`)
    
- Return access token in JSON response body
    

---

### 6.2 Issue Service

#### Create Issue

- Set `author_id = current_user`
    
- Default status = `open`
    

---

#### Update Issue (Core Logic)

**Edit Fields**

- Only author can edit title/description/priority
    

**Assignment**

- Author can assign anyone
    
- User can assign themselves (regardless of current issue status)
    
- Self-assignment as assignee or reviewer is permitted at any status to unblock a stuck issue
    

---

#### Status Transitions

```md
IF status change requested:

- open → in_progress:
    allowed only if user == assignee

- in_progress → in_review:
    allowed only if user == assignee
    reviewer must exist

- in_review → closed:
    allowed only if user == reviewer

- in_review → in_progress:
    allowed only if user == reviewer

- closed → in_progress:
    allowed only if user == author OR reviewer
```

---

#### Delete Issue

- Only author
    
- Only if status == closed
    

---

### 6.3 Comment Service

#### Add Comment

- Reject if issue.status == closed
    

#### Delete Comment

- Only comment owner
    

---

## 7. Repository Layer

Responsibilities:

- DB queries only (no business logic)
    

### Examples

```md
IssueRepository:
- get_by_id()
- list(filters, pagination)
- create()
- update()
- delete()

CommentRepository:
- create()
- list_by_issue()
- delete()
```

---

## 8. Security Layer

### Password

- Bcrypt hashing
    
- Timing-attack mitigation (dummy hash comparison for non-existent users)
    

### JWT

- Algorithm: HS256
    
- Access token:
    
    - Short-lived (15 min default)
        
    - Contains `sub` (user_id), `type: "access"`, `iat`, `exp`
        
    - Delivered in JSON response body
        
    - Validated via `Authorization: Bearer <token>` header
        

### Refresh Token

- HS256 JWT (not opaque)
    
- Contains `sub` (user_id), `type: "refresh"`, `iat`, `exp`, `jti`
    
- Tracked in DB by `jti` with `is_revoked` flag
    
- Stored with `device_info` and `ip_address`
    
- Rotated on every refresh (old revoked, new issued atomically)
    
- Delivered via HTTP-only cookie (Secure in production, SameSite=lax, path: `/api/v1/auth`)
    

### Session Management

- Max 5 concurrent sessions per user
    
- Oldest sessions revoked on overflow
    

---

## 9. Middleware / Dependencies

- `get_current_user`
    
    - Extract Bearer token
        
    - Validate JWT
        
- DB session dependency
    
- Error handler middleware
    

---

## 10. Error Handling

### Standard Format

```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "You are not allowed to perform this action"
  }
}
```

---

### Common Errors

- 400: validation
    
- 401: auth failure
    
- 403: permission denied
    
- 404: not found
    

---

## 11. Pagination

```md
Query params:
- limit (default 10)
- offset (default 0)
```

---

## 12. Search

```md
WHERE title ILIKE '%query%'
```

---

## 13. Testing Strategy

### Backend

- Unit:
    
    - Services (status logic, permissions)
        
- Integration:
    
    - API endpoints
        
- Auth tests:
    
    - login
        
    - refresh rotation
        

---

## 14. Critical Flows

### Issue Lifecycle

```md
Create → Assign → In Progress → In Review → Closed
```

---

### Comment Flow

```md
Add → View → Delete (own only)
```

---

## 15. Deployment Notes

- Run Alembic migrations on deploy
    
- Env config for DB + JWT
    
- Docker image pushed to ECR (Elastic Container Registry)
    
- Deployed as ECS Fargate task
    
- Traffic routed through ALB (Application Load Balancer)
    

---

## 16. Constraints

- No soft delete
    
- No file uploads
    
- No real-time updates
    

---

## ✅ Final Outcome

This LLD gives you:

- Exact DB schema
    
- API contracts
    
- Business rules
    
- Code structure
    
- Security + auth design
    

You can now:

- Start coding **module by module**
    
- Or directly scaffold backend with confidence
    
