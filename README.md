# MindCare API 🌸

Backend for **MindCare** — a mental wellness companion mobile app. A calmer mind, a happier you.

The API powers mood check-ins, mood insights, a guarded AI chat companion, breathing exercises, wellness resources with favorites, mood-driven daily plans, daily challenges, a gratitude journal, a support directory, and an admin dashboard API.

## Tech Stack

| Layer | Choice |
|---|---|
| Framework | Python 3.10+ · FastAPI |
| Database | PostgreSQL · SQLAlchemy 2.0 · Alembic |
| Auth | JWT access + refresh tokens · bcrypt |
| AI | Google Gemini (free tier) behind a swap-ready provider abstraction |
| Safety | 3-layer guardrails: crisis input scan → persona → output moderation |
| Hardening | Rate limiting (slowapi) · security headers · request logging |

## Architecture

Layered (repository pattern) — see [`plans/ARCHITECTURE.md`](plans/ARCHITECTURE.md) for the full design:

```
routers → services → repositories → models
```

- **models/** — SQLAlchemy tables · **schemas/** — request/response validation
- **repositories/** — the only place that queries the DB
- **services/** — business logic (insights engine, plan generator, AI pipeline)
- **routers/** — HTTP endpoints under `/api/v1`

## Quick Start

```bash
# 1. Virtual environment (Python 3.10+)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env          # then edit DATABASE_URL, JWT_SECRET_KEY, GEMINI_API_KEY

# 3. Create tables
.venv/bin/alembic upgrade head

# 4. Seed curated content (exercises, articles, challenges, helplines, admin)
.venv/bin/python -m scripts.seed

# 5. Run
.venv/bin/uvicorn app.main:app --reload
# Interactive docs: http://localhost:8000/docs
```

### Environment variables (`.env`)

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | `postgresql+psycopg://user:pass@host:5432/mindcare_db` |
| `JWT_SECRET_KEY` | Long random string — `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS` | Token lifetimes |
| `LLM_PROVIDER` | `gemini` (default) — swap-ready |
| `GEMINI_API_KEY` | From Google AI Studio (free tier) — without it the chat falls back to a safe offline MockProvider |
| `GEMINI_MODEL` | Default `gemini-1.5-flash` |
| `CORS_ORIGINS` | Comma-separated frontend origins |

## API Summary (`/api/v1`)

| Domain | Endpoints |
|---|---|
| Auth | `POST /auth/register` · `POST /auth/login` · `POST /auth/refresh` · `GET /auth/me` |
| Users | `GET/PATCH /users/me` |
| Moods | `POST /moods` · `GET /moods` · `GET /moods/today` |
| Insights | `GET /insights/summary?period=week\|month\|all` |
| AI Chat | `POST /chat/messages` · `GET /chat/history` · `DELETE /chat/history` |
| Exercises | `GET /exercises` · `GET /exercises/{id}` · `POST /exercises/{id}/complete` |
| Resources | `GET /resources` · `GET /resources/{id}` · `POST/DELETE /resources/{id}/favorite` · `GET /resources/favorites` |
| Plans | `GET /plans/today` · `POST /plans/generate` · `PATCH /plans/tasks/{id}` |
| Challenges | `GET /challenges/today` · `POST /challenges/{id}/complete` · `POST/GET /challenges/journal` |
| Support | `GET /support/helplines` · `GET /support/centers?city=` |
| Admin | `GET /admin/stats` · `GET /admin/users` · `PATCH /admin/users/{id}` · resource CRUD |

## AI Safety (the most important feature)

1. **Input scan** — crisis language (self-harm/suicide signals) is detected *before* the LLM runs; the AI is bypassed entirely and an empathetic response with real Kenyan helplines (**112**, **Befrienders Kenya 1199**) is returned, and the message is flagged for review.
2. **Persona constraints** — the system prompt forbids diagnosis, medication advice, and self-harm content; recent mood check-ins personalize replies.
3. **Output moderation** — every AI draft is scanned before storage; unsafe content is replaced with a safe fallback.

Without `GEMINI_API_KEY` the chat uses a deterministic `MockProvider` — the full flow still works for development and tests.

## Admin Access

Seeded by the seed script: `admin@mindcare.app` / `AdminPass123!` — **change this immediately in any shared environment.** Admins see aggregate stats only; private journals, mood notes, and chats are never exposed.

## Testing

```bash
.venv/bin/python -m pytest tests/ -v
```

Isolated in-memory SQLite per test — the real database is never touched. Rate limiting is disabled in tests.

## Docker

```bash
docker compose up        # api on :8000, postgres on :5433
```

## Roadmap (deferred)

Live counselor chat (WebSocket) · push notifications · SSE token streaming · admin dashboard web UI · support-center geolocation sorting.
