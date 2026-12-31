# Room Booking Backend

FastAPI backend for room booking, managed with [uv](https://docs.astral.sh/uv/). All routes live under `/api/v1`.

## Setup

```bash
uv sync
cp .env.example .env
```

Fill in `.env`:

- `DATABASE_URL` — PostgreSQL connection string.
- `GOOGLE_CLIENT_ID` — the Google OAuth Web client ID used by the `/room-booking` frontend.
- `GOOGLE_WORKSPACE_DOMAIN` — optional; restricts sign-in to that Workspace domain (matching the frontend's `hd` setting).
- `JWT_SECRET` — secret used to sign access tokens.

The `users` table is created automatically on startup if it does not exist.

## Run

```bash
uv run python app.py
```

The API will be available at `http://localhost:5001/api/v1/`.
Interactive API docs are available at `http://localhost:5001/docs`.

## Routes

- `GET /api/v1/` — Basic status message.
- `GET /api/v1/health` — Health check that runs `SELECT 1` against PostgreSQL; returns `200` with `{"status": "ok", "database": "ok", "database_latency_ms": ...}` or `503` if the database is unreachable.
- `POST /api/v1/auth/google` — Validates a Google ID token with Google's public keys (signature, issuer, audience, expiry, verified email), then:
  - if no user exists with that Google `sub` (or email), creates a row in the PostgreSQL `users` table;
  - if the user exists, logs them in (updating profile fields and `last_login_at`);
  - returns a JWT access token plus the user record and `is_new_user`.
- `GET /api/v1/auth/me` — Returns the authenticated user from `Authorization: Bearer <access_token>`.

### Example

```bash
curl -X POST http://localhost:5001/api/v1/auth/google \
  -H "Content-Type: application/json" \
  -d '{"credential": "<google-id-token>"}'
```

Response:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 86400,
  "is_new_user": true,
  "user": {
    "id": "...",
    "google_sub": "...",
    "email": "user@example.com",
    "name": "Example User",
    "picture": "https://...",
    "created_at": "...",
    "last_login_at": "..."
  }
}
```
