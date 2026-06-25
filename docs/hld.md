# HLD — Issue Tracker

## 1. System Overview

A web-based Issue Tracker system with:

- **Frontend**: React SPA (TypeScript)
    
- **Backend**: FastAPI (REST API)
    
- **Database**: PostgreSQL (RDS)
    
- **Deployment**: AWS (ECS Fargate + ECR + ALB + S3 + CloudFront)
    
- **Auth**: JWT access tokens + JWT refresh tokens (with `jti`-based rotation, stored in HTTP-only cookies)
    

---

## 2. High-Level Architecture

```
[Static Assets]
Client (Browser)
   ↓
CloudFront (CDN)
   ↓
S3 (React SPA)

[API Calls]
Client (Browser)
   ↓
ALB (Application Load Balancer)
   ↓
ECS Fargate (FastAPI - Docker)
   ↓
PostgreSQL (RDS)
```

---

## 3. System Components

### 3.1 Frontend (React + TypeScript)

#### Responsibilities

- UI rendering
    
- Form handling
    
- API communication
    
- Local state management
    

#### Key Modules

- Auth Pages (Login/Register)
    
- Issue Pages (List, Detail, Form)
    
- Comment components
    
- Filter/Search UI
    

#### State Management

- Lightweight approach:
    
    - `fetch` / `axios`
        
    - Local component state
        
    - Optional: React Query for caching
        

---

### 3.2 Backend (FastAPI)

#### Responsibilities

- Business logic
    
- Authentication & authorization
    
- Data validation
    
- API layer
    
- Workflow enforcement (status transitions)
    

#### Modular Structure

```
app/
  ├── main.py
  ├── api/
  │    ├── v1/
  │    │    ├── auth.py
  │    │    ├── issues.py
  │    │    ├── comments.py
  ├── core/
  │    ├── config.py
  │    ├── security.py
  ├── models/
  ├── schemas/
  ├── services/
  ├── repositories/
```

---

### 3.3 Database (PostgreSQL)

#### Key Entities

- users
    
- issues
    
- comments
    

#### Responsibilities

- Persistent storage
    
- Filtering & search (ILIKE)
    
- Referential integrity
    

---

## 4. Data Flow

### 4.1 Request Flow

1. User interacts with UI
    
2. Frontend sends API request (`/api/v1/...`)
    
3. Backend:
    
    - Auth validation
        
    - Business logic execution
        
    - DB interaction
        
4. Response returned as JSON
    

---

### 4.2 Authentication Flow

#### Login

- User submits credentials
    
- Backend:
    
    - Validates user (bcrypt password verification with timing-attack mitigation)
        
    - Enforces max 5 concurrent sessions per user (oldest revoked on overflow)
        
    - Issues:
        
        - Access token (short-lived HS256 JWT containing `sub`, `type`, `iat`, `exp`)
            
        - Refresh token (HS256 JWT with unique `jti`, containing `sub`, `type`, `iat`, `exp`, `jti`)
            
- Access token returned in JSON response body
    
- Refresh token sent via **HTTP-only cookie** (Secure in production, SameSite=lax, path scoped to `/api/v1/auth`)
    
- Refresh token persisted in DB (tracked by `jti`, with `device_info` and `ip_address`)
    

#### Token Refresh

- Client calls `/auth/refresh`
    
- Backend:
    
    - Reads refresh token from HTTP-only cookie
        
    - Decodes JWT and validates `type == "refresh"`
        
    - Looks up `jti` in DB, checks not revoked and not expired
        
    - Revokes old refresh token (`is_revoked = true`)
        
    - Issues new access + refresh token pair (new `jti`)
        
    - Persists new refresh token in DB
        
    - Revocation + creation committed atomically
        
    - Sets new refresh cookie, returns new access token in JSON body
        

#### Logout

- Refresh token invalidated server-side
    
- Cookie cleared
    

---

## 5. API Design

### Base Path

```
/api/v1
```

### Modules

#### Auth

- `POST /auth/register`
    
- `POST /auth/login`
    
- `POST /auth/refresh`
    
- `POST /auth/logout`
    

#### Issues

- `GET /issues`
    
- `POST /issues`
    
- `GET /issues/{id}`
    
- `PATCH /issues/{id}`
    
- `DELETE /issues/{id}`
    

#### Comments

- `GET /issues/{id}/comments`
    
- `POST /issues/{id}/comments`
    
- `DELETE /comments/{id}`
    

---

### Query Parameters

- `status`
    
- `priority`
    
- `assignee` (UUID)
    
- `reviewer` (UUID)
    
- `q` (search title)
    
- `limit`, `offset` (pagination)
    

---

## 6. Business Logic Layer

### 6.1 Status Workflow Enforcement

- Only assignee:
    
    - Open → In Progress
        
    - In Progress → In Review
        
- Only reviewer:
    
    - In Review → Closed
        
    - In Review → In Progress
        
- Only author/reviewer:
    
    - Closed → In Progress
        

---

### 6.2 Authorization Rules

- Author-only:
    
    - Edit issue
        
    - Delete issue (only if Closed)
        
- Any user:
    
    - View issues
        
    - Comment (if not closed)
        
- Comment owner:
    
    - Delete own comment
        

---

### 6.3 Assignment Rules

- Single assignee, single reviewer
    
- Self-assignment allowed
    
- Last write wins
    

---

## 7. Search & Filtering

### Implementation

- SQL-based filtering
    
- Case-insensitive search using `ILIKE`
    

### Example Query

```sql
SELECT * FROM issues
WHERE status = ?
AND priority = ?
AND title ILIKE '%query%'
LIMIT ? OFFSET ?;
```

---

## 8. Pagination Strategy

- Offset-based pagination
    
- Parameters:
    
    - `limit`
        
    - `offset`
        

---

## 9. Deployment Architecture (AWS)

### Frontend

- Built React app → S3
    
- Served via CloudFront (CDN)
    

### Backend

- Dockerized FastAPI app
    
- Image stored in ECR (Elastic Container Registry)
    
- Deployed via ECS (Fargate)
    
- Traffic routed through ALB (Application Load Balancer)
    

### Database

- AWS RDS (PostgreSQL)
    

---

### Environment Variables

- DATABASE_URL
    
- JWT_SECRET
    
- ACCESS_TOKEN_EXPIRY
    
- REFRESH_TOKEN_EXPIRY
    

---

## 10. Security Design

- Password hashing (bcrypt)
    
- HS256 JWT access tokens (short-lived, 15 min default)
    
- HS256 JWT refresh tokens (with `jti`, rotated on every refresh)
    
- Refresh token tracked in DB with `jti`, `is_revoked`, `device_info`, `ip_address`
    
- Session limiting (max 5 concurrent sessions per user)
    
- HTTP-only cookies for refresh token (Secure in production, SameSite=lax, path scoped to `/api/v1/auth`)
    
- Timing-attack mitigation on login (dummy hash comparison for non-existent users)
    
- CORS configuration
    
- Input validation via Pydantic
    

---

## 11. Testing Architecture

### Backend Testing

- Framework: pytest
    

#### Layers

- Unit tests (services, logic)
    
- API tests (endpoints)
    
- Auth tests
    

---

### Frontend Testing

- Component tests (basic)
    
- E2E tests (Playwright/Cypress)
    

---

### CI/CD (GitHub Actions)

#### Backend Job

- Install deps
    
- Run pytest
    
- Build Docker image
    
- Push image to ECR
    

#### Frontend Job

- Install deps
    
- Build project
    

---

## 12. Observability (Minimal)

- Application logs (FastAPI)
    
- Error logging (console / basic logging)
    

---

## 13. Scalability Considerations

- Stateless backend (horizontal scaling)
    
- DB indexing:
    
    - status
        
    - assignee
        
    - reviewer
        
- CDN caching for frontend
    
- Pagination to limit load
    

---

## 14. Limitations (MVP)

- No real-time updates
    
- No notifications
    
- No file uploads
    
- Offset pagination (not optimal at scale)
    

---

## 15. Future Enhancements

- Role-based access control
    
- WebSocket updates
    
- Full-text search (ElasticSearch)
    
- Audit logs
    
- File attachments
    

---

This HLD is:

- **Directly implementable**
    
- Fully aligned with your PRD
    
- Clean separation of concerns
    
- Realistic for your 2-week plan
    
