# Hosting and Deployment

This application runs as a single containerised FastAPI service serving both the API (`/api/*`) and the exported Expo web bundle (`/`), paired with MongoDB for persistent storage.

## Production deployment (Railway)

- **Build:** `Dockerfile` runs a two-stage build (`node:22-bookworm-slim` -> `python:3.12-slim`) and starts a single `uvicorn` worker bound to `${PORT:-8000}`.
- **Health check:** `railway.json` configures `/api/health` with a 120-second timeout and `ON_FAILURE` restart policy.
- **Database seeding:** On startup, `backend/main.py` creates unique indexes on `marking_requests.request_id` and `user_answers.id` and seeds all pools from `backend/data/pools/` if the `questions` collection is empty. Existing questions are not overwritten on restart.
- **Clean upload packaging:** Run `python backend/scripts/package_deploy.py` to generate a source-only staging folder under `.deploy/` that excludes local virtual environments, `node_modules`, `.env`, caches, and runtime marking queues.

## Environment variables

| Variable | Required in hosted mode | Purpose |
| --- | --- | --- |
| `MONGO_URL` | Yes | MongoDB connection URI (`mock` selects in-memory `mongomock_motor` for local dev/tests) |
| `DB_NAME` | Yes | Target MongoDB database name |
| `SCHOOL_APP_AUTH_REQUIRED` | Optional (`false` for open demo, `true` for password gate) | Enables single-password session cookie protection |
| `SCHOOL_APP_PASSWORD_HASH` | Only when auth is `true` | `scrypt` password hash generated via `auth.hash_password(...)` |
| `SCHOOL_APP_SESSION_SECRET` | Only when auth is `true` | 32+ character HMAC signing key for `HttpOnly` session cookies |
| `SCHOOL_APP_ADMIN_TOKEN` | Only when auth is `true` | 32+ character bearer token protecting `/api/admin/marking/*` |
| `SCHOOL_APP_COOKIE_SECURE` | Recommended `true` over HTTPS | Sets the `Secure` attribute on session cookies |

Never commit credentials or pass secrets as literal shell arguments; use your platform's secret store or stdin variable piping.

## Railway Free plan notes

On Railway's Free plan ($0/month with $5/month included usage credit, 0.5 GB RAM and 1 vCPU per service, 0.5 GB volume), container services are configured to sleep when idle (`sleepApplication: true`). Note that persistent MongoDB driver heartbeats over private networking can count as outbound traffic and prevent idle sleep; monitor monthly usage and either close idle database connections or run a stateless demo (`MONGO_URL=mock`) if needed.
