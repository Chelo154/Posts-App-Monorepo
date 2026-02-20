# Post App — Backend API Guide for Frontend Development

## Overview

Post App is a Twitter/X-like social platform backend built with **FastAPI** (Python). It supports user registration, login with JWT authentication, and full post lifecycle (create, reply, quote, delete, list, detail).

**Base URL:** `http://localhost:8000`

---

## Authentication

Authentication is JWT-based. After login, the backend returns a token. Protected endpoints require a `Bearer` token in the `Authorization` header.

```
Authorization: Bearer <jwt_token>
```

The JWT payload contains `{ "email": "<user_email>" }` and is signed with HS256.

---

## API Endpoints

### 1. Auth — Registration

**`POST /auth/register`**

Registers a new user account. All fields are required and cannot be empty.

**Request Body:**

```json
{
  "email": "user@example.com",
  "password": "SecurePass123**",
  "username": "johndoe",
  "name": "John",
  "surname": "Doe",
  "country": "USA"
}
```

**Success Response — `201`:**

```json
{
  "message": "Registration completed successfully"
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `400` | Invalid email format | `{ "error": "'bad-email' is not a valid email address" }` |
| `400` | Empty password | `{ "error": "Password cannot be empty" }` |
| `400` | Empty required field (username, name, surname, country) | `{ "error": "User field 'username' cannot be empty" }` |
| `409` | Email already registered | `{ "error": "An account with email 'x@x.com' is already registered" }` |
| `409` | Username already taken | `{ "error": "A user with username 'johndoe' is already registered" }` |

**Validation Rules:**
- `email`: Must match regex `^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$`
- `password`: Cannot be empty/whitespace-only (hashed with Argon2ID)
- `username`, `name`, `surname`, `country`: Cannot be empty/whitespace-only

---

### 2. Auth — Login

**`POST /auth/login`**

Authenticates a user and returns a JWT session token.

**Request Body:**

```json
{
  "email": "user@example.com",
  "password": "SecurePass123**"
}
```

**Success Response — `200`:**

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `401` | Wrong email or password | `{ "error": "Invalid User or Password" }` |

---

### 3. Posts — Get Latest Posts

**`GET /posts?limit=20`**

Returns the most recent posts. No authentication required.

**Query Parameters:**

| Param | Type | Default | Constraints |
|-------|------|---------|-------------|
| `limit` | int | `20` | `>= 1` |

**Success Response — `200`:**

```json
{
  "posts": [
    {
      "id": "01HQXYZ...",
      "content": "Hello World",
      "author": "johndoe"
    }
  ]
}
```

> Post IDs are ULIDs (sorted by creation time, newest first).

---

### 4. Posts — Create Post

**`POST /posts`** — Requires authentication

Creates a new post.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "content": "Hello World"
}
```

**Success Response — `201`:**

```json
{
  "id": "01HQXYZ...",
  "content": "Hello World",
  "author": "johndoe"
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `401` | Missing/invalid token | `{ "error": "Authentication required" }` |
| `400` | Empty content | `{ "error": "Invalid post: content cannot be empty" }` |

---

### 5. Posts — Get Post Detail

**`GET /posts/{post_id}`**

Returns full detail of a post including its replies, quote/reply references, and like count. No authentication required.

**Success Response — `200`:**

```json
{
  "id": "01HQXYZ...",
  "content": "Hello World",
  "author": "johndoe",
  "replies_to": null,
  "quotes": null,
  "replies": [
    {
      "id": "01HQABC...",
      "content": "Great post!",
      "author": "janedoe"
    }
  ],
  "like_count": 0
}
```

**Fields:**
- `replies_to`: Post ID this post is a reply to (`string | null`)
- `quotes`: Post ID this post is quoting (`string | null`)
- `replies`: Array of posts that are direct replies to this post
- `like_count`: Number of likes (currently always `0` — not yet implemented)

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `404` | Post not found | `{ "error": "Post '01HQXYZ...' not found" }` |

---

### 6. Posts — Delete Post

**`DELETE /posts/{post_id}`** — Requires authentication

Deletes a post. Only the post author can delete their own posts.

**Headers:** `Authorization: Bearer <token>`

**Success Response — `200`:**

```json
{
  "message": "Post deleted successfully"
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `401` | Not authenticated or not the post author | `{ "error": "Authentication required" }` |
| `404` | Post not found | `{ "error": "Post '01HQXYZ...' not found" }` |

---

### 7. Posts — Reply to a Post

**`POST /posts/{post_id}/reply`** — Requires authentication

Creates a new post as a reply to an existing post.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "content": "I agree with you!"
}
```

**Success Response — `201`:**

```json
{
  "id": "01HQABC...",
  "content": "I agree with you!",
  "author": "janedoe"
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `401` | Missing/invalid token | `{ "error": "Authentication required" }` |
| `404` | Original post not found | `{ "error": "Post '01HQXYZ...' not found" }` |
| `400` | Empty content | `{ "error": "Invalid post: content cannot be empty" }` |

---

### 8. Posts — Quote a Post

**`POST /posts/{post_id}/quote`** — Requires authentication

Creates a new post that quotes an existing post.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**

```json
{
  "content": "This is so true!"
}
```

**Success Response — `201`:**

```json
{
  "id": "01HQDEF...",
  "content": "This is so true!",
  "author": "janedoe"
}
```

**Error Responses:**

| Status | Condition | Body Example |
|--------|-----------|-------------|
| `401` | Missing/invalid token | `{ "error": "Authentication required" }` |
| `404` | Quoted post not found | `{ "error": "Post '01HQXYZ...' not found" }` |
| `400` | Empty content | `{ "error": "Invalid post: content cannot be empty" }` |

---

## Domain Model Summary

### User

| Field | Type | Constraints |
|-------|------|-------------|
| `username` | string | Required, unique, non-empty |
| `name` | string | Required, non-empty |
| `surname` | string | Required, non-empty |
| `country` | string | Required, non-empty |

### Account

| Field | Type | Notes |
|-------|------|-------|
| `email` | Email | Unique, validated with regex |
| `password` | Password | Hashed with Argon2ID |
| `user` | User | The user profile linked to this account |

### Post

| Field | Type | Notes |
|-------|------|-------|
| `id` | string (ULID) | Auto-generated, sortable by time |
| `content` | string | Required, non-empty |
| `author` | User | The user who created the post |
| `replies_to` | Post \| null | If this post is a reply, the original post |
| `quotes` | Post \| null | If this post is a quote, the quoted post |

---

## Frontend Pages / Features Suggested

Based on the backend capabilities, the frontend should include:

### Pages

1. **Registration Page** — Form with: email, password, username, name, surname, country. Show validation errors inline (400) and conflict errors (409).

2. **Login Page** — Form with email and password. On success, store the JWT token (e.g. localStorage or cookie). Show error on 401.

3. **Feed / Home Page** — List of latest posts (`GET /posts?limit=N`). Each post card shows content, author username. Optionally support pagination/infinite scroll by adjusting the `limit`.

4. **Post Detail Page** — Full post view (`GET /posts/{id}`) showing content, author, like count, whether it's a reply/quote (with links to original), and a list of replies. Include a reply form for authenticated users.

5. **Create Post** — A composer/form for creating new posts (`POST /posts`). Can be a modal, a dedicated page, or inline in the feed.

6. **Quote Post** — When viewing a post, an option to "quote" it. Opens a composer pre-linked to the quoted post (`POST /posts/{id}/quote`).

### Auth State

- Store the JWT token after login.
- Send it as `Authorization: Bearer <token>` on all protected requests.
- Show/hide UI elements (create post, delete, reply, quote buttons) based on auth state.
- A user can only delete their own posts.

### Error Handling

All error responses follow the same shape:

```json
{ "error": "Human-readable error message" }
```

| HTTP Status | Meaning |
|-------------|---------|
| `400` | Validation error (bad input) |
| `401` | Not authenticated or invalid token |
| `404` | Resource not found |
| `409` | Conflict (duplicate email/username) |

### Post ID Format

Post IDs are **ULIDs** — 26-character, URL-safe strings that sort lexicographically by creation time. Example: `01HQXYZ1A2B3C4D5E6F7G8H9JK`.

### Not Yet Implemented (like_count is always 0)

The `like_count` field exists in the post detail response but is hardcoded to `0`. A "like" feature may be added later.
