# PRD — Issue Tracker

## 1. Overview

* Purpose: Minimal issue tracking system for managing development tasks
* Users: Developers / small teams
* Platform: Web (SPA)

---

## 2. Goals

* Enable users to create and manage issues
* Support collaboration via comments and review workflow
* Provide a simple but structured issue lifecycle
* Deploy a production-ready MVP

---

## 3. Non-Goals

* Notifications
* Advanced analytics
* Role-based access control (RBAC)

---

## 4. User Stories

* User can register and login
* User can create issues
* User can view all issues
* User can edit/delete their own issues
* User can assign themselves or others as assignee/reviewer
* User can comment on issues
* User can move issues through lifecycle (based on responsibility)
* User can filter and search issues

---

## 5. Core Concepts

### Issue Roles

* **Author**: Creator of the issue
* **Assignee**: User responsible for implementation
* **Reviewer**: User responsible for reviewing and closing the issue

> A single user can have multiple roles (author, assignee, reviewer).

---

## 6. Features

### 🔐 Authentication

* Self-registration (username, email, password)
* Login with JWT (access + refresh)
* Access token: short-lived HS256 JWT, returned in JSON response body
* Refresh token: HS256 JWT with unique `jti`, delivered via HTTP-only cookie
* Refresh token rotation: old token revoked, new token pair issued on every refresh
* Session limiting: max 5 concurrent sessions per user (oldest revoked on overflow)
* Password hashing: bcrypt
* Logout invalidates refresh token server-side and clears cookie

---

### 🐞 Issues

#### Fields

* id
* title (required)
* description
* author
* assignee (optional)
* reviewer (optional)
* status
* priority
* created_at
* updated_at

---

### 📌 Status Model

#### Statuses

* Open
* In Progress
* In Review
* Closed

#### Rules

* Status is **independent of assignee**
* Status is **explicitly updated by users (not derived automatically)**

---

### 🔄 Status Transitions

* Open → In Progress (by assignee)
* In Progress → In Review (by assignee)
* In Review → Closed (by reviewer)
* In Review → In Progress (by reviewer, if rejected)
* Closed → In Progress (by author or reviewer)

---

### 👥 Assignment Rules

* Only one assignee and one reviewer per issue
* Author can assign/remove assignee and reviewer
* Any user can assign themselves as assignee or reviewer
* Assignee can remove themselves
* Reviewer can remove themselves
* Assignment follows **last-write-wins**

---

### 📌 Permissions Summary

| Action                                   | Allowed Users                      |
| ---------------------------------------- | ---------------------------------- |
| Create issue                             | Any user                           |
| View issue                               | Any user                           |
| Edit issue details                       | Author only                        |
| Delete issue                             | Author only (only if Closed)       |
| Assign assignee/reviewer                 | Author or self-assignment          |
| Change status to In Progress / In Review | Assignee only                      |
| Close / Reject issue                     | Reviewer only                      |
| Reopen issue                             | Author or Reviewer                 |
| Add comment                              | Any user (except on closed issues) |
| Delete own comment                       | Comment author only                |

---

### 💬 Comments

* Add comment to any non-closed issue
* List comments per issue
* Delete own comments only
* Comments are **locked after issue is closed**
* Existing comments remain visible

---

### 🔍 Filters & Search

* Filter by:

  * status
  * priority
  * assignee (UUID)
  * reviewer (UUID)
* Search by:

  * title

---

### 🖥️ UI Pages

* Login / Register
* Issue List (Dashboard with filters/search)
* Issue Detail (with comments)
* Create / Edit Issue

---

## 7. Validation Rules

* Title is required
* Status must be a valid enum
* Only assignee can move issue to:

  * In Progress
  * In Review
* Only reviewer can:

  * Close issue
  * Reject (move back to In Progress)
* Issue must be **Closed before deletion**
* Reviewer must be assigned before moving to "In Review"

---

## 8. Edge Cases

* Unauthorized actions return **403**
* Invalid filters:

  * Either ignored or return 400 (implementation choice)
* Concurrent updates:

  * Last write wins
* Missing assignee/reviewer:

  * Allowed except for review stage
* Changing reviewer:

  * Does not affect current status
* Assignee removed while status is "In Progress":

  * Any user can self-assign as assignee to unblock
* Reviewer removed while status is "In Review":

  * Any user can self-assign as reviewer to unblock
* Closed issues:

  * Cannot be edited or commented on
* User deletion:

  * Not supported in MVP

---

## 9. Acceptance Criteria

* User can register and login successfully
* Issues CRUD works with proper ownership restrictions
* Status transitions follow defined rules
* Comments work and are locked after closure
* Filters and search function correctly
* Unauthorized actions are blocked at API level (403)
* End-to-end flow works:

  * Create → Assign → In Progress → In Review → Close

---

## 10. Success Metrics

* 95% of API responses < 300ms
* No critical errors in core flows
* All acceptance criteria scenarios pass
* E2E flow completes without failure
