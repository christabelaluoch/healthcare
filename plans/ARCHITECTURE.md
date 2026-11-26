# MindCare Backend — Architecture Plan

> Mental health & wellness companion app — backend design document
> Status: **Draft for review** · Workspace: `healthcare-backend`

---

## 1. Product Overview (from design mockups)

MindCare is a mobile mental wellness app. The backend must power these screens:

| Screen | Backend Responsibility |
|---|---|
| Onboarding / Sign In | User registration, login, JWT tokens |
| Home Dashboard | Today's mood status, greeting, daily challenge |
| Mood Check-In | Create mood entries with optional note |
| MindCare AI Chat | LLM chatbot with crisis guardrails, quick actions |
| Mood Insights | Analytics: trends, distributions, rule-based insights |
| Breathing Exercise | Exercise patterns library, session tracking |
| Wellness Resources | Article content, favorites |
| Personalized Plan | Mood-driven daily task plan with completion tracking |
| Support & Help | Helplines, counselor info, support center directory |
| Profile / Settings | User profile management |

**Mood set (unified from all screens):** `great, happy, calm, okay, meh, anxious, sad, stressed, overwhelmed` — each mapped to a valence score (5 → 1) for trend analytics.

**Target audience:** general public — self-help wellness, non-clinical (not therapy). Kenya-first content for helplines and support centers.

**Account roles:** `user` (app members) and `admin` (platform management via Admin API). Counselor accounts deferred to a future phase.

---

## 2. Key Decisions (agreed with product owner)

| Decision | Choice |
|---|---|
| Language / Framework | **Python 3.11 + FastAPI** |
| Database | **PostgreSQL + SQLAlchemy 2.0 + Alembic migrations** |
| Auth | **JWT (access + refresh tokens), bcrypt password hashing** |
| AI Engine | **Google Gemini API (free tier)** — *no model training*, behavior shaped via system prompts |
| AI Architecture | **Provider-abstraction layer** — swap Gemini → OpenAI/Claude via env var |
| Safety | **Crisis keyword detection + system-prompt constraints + output moderation** (all in our code, free) |
| Chat transport | **REST request/response now**; design keeps AI logic isolated so SSE streaming can be added later without rework |
| Audience & roles | **General public**; roles `user` + `admin` (Admin API); admin analytics are aggregate-only |

---

## 3. Tech Stack & Dependencies

### Runtime dependencies

| Package | Purpose |
|---|---|
| `fastapi` | Web framework |
| `uvicorn[standard]` | ASGI server |
| `sqlalchemy>=2.0` | ORM |
| `alembic` | Database migrations |
| `psycopg[binary]` | PostgreSQL driver |
| `pydantic>=2` + `pydantic-settings` | Validation & settings from `.env` |
| `passlib[bcrypt]` | Password hashing |
| `PyJWT` | JWT creation/verification |
| `python-multipart` | OAuth2 login form support |
| `email-validator` | Email field validation |
| `google-generativeai` | Gemini SDK |
| `slowapi` | Rate limiting |

### Dev dependencies

`pytest`, `httpx` (TestClient), `ruff` (lint), `pytest-cov`

### Infrastructure

- **Docker Compose**: `api` service + `postgres:16` service
- `.env` configuration: `DATABASE_URL`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `LLM_PROVIDER=gemini`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`, `CORS_ORIGINS`

---

## 4. System Architecture

```mermaid
flowchart LR
    subgraph Client
        A[MindCare Mobile App]
    end
    subgraph Backend
        B[FastAPI REST API v1]
        C[Auth Layer - JWT]
        D[Domain Services]
        E[AI Subsystem]
        G[Guardrails Engine]
    end
    subgraph External
        F[(PostgreSQL)]
        H[Gemini API - free tier]
    end
    A -->|HTTPS JSON| B
    B --> C
    C --> D
    D --> F
    D --> E
    E --> G
    G -->|safe requests only| H
    G -->|crisis detected: bypass LLM| D
```

**Layering rule:** `routers → services → repositories → models`. Routers handle HTTP only; repositories are the only place that queries the database; AI providers are only reachable through the guardrails engine.

---

## 5. Project Structure

```
healthcare-backend/
├── app/
│   ├── main.py                  # App factory, CORS, router registration
│   ├── core/
│   │   ├── config.py            # pydantic-settings, .env
│   │   ├── security.py          # bcrypt hashing, JWT encode/decode
│   │   └── deps.py              # get_db, get_current_user dependencies
│   ├── db/
│   │   ├── base.py              # Declarative base
│   │   └── session.py           # Engine + SessionLocal
│   ├── models/                  # SQLAlchemy models — become DB tables (one file per domain)
│   ├── schemas/                 # Pydantic request/response validation (one file per domain)
│   ├── repositories/            # Data-access layer — the only place that queries the DB
│   ├── services/                # Business logic (one file per domain)
│   │   └── ai/
│   │       ├── provider.py      # LLMProvider interface + factory
│   │       ├── gemini_provider.py
│   │       ├── prompts.py       # MindCare persona + mood context builder
│   │       └── guardrails.py    # Crisis detection + output moderation
│   ├── routers/                 # HTTP endpoints (auth.py, moods.py, chat.py ...)
│   └── utils/                   # Pagination, enums, helpers
├── alembic/                     # Migrations
├── scripts/seed.py              # Seed exercises, resources, helplines, centers
├── tests/                       # pytest suite
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## 6. Data Model

```mermaid
erDiagram
    USERS ||--o{ MOOD_ENTRIES : logs
    USERS ||--o{ CHAT_CONVERSATIONS : owns
    CHAT_CONVERSATIONS ||--o{ CHAT_MESSAGES : contains
    USERS ||--o{ BREATHING_SESSIONS : completes
    BREATHING_EXERCISES ||--o{ BREATHING_SESSIONS : used_in
    USERS ||--o{ FAVORITES : saves
    RESOURCES ||--o{ FAVORITES : favorited_in
    USERS ||--o{ WELLNESS_PLANS : receives
    WELLNESS_PLANS ||--o{ PLAN_TASKS : includes
    USERS ||--o{ JOURNAL_ENTRIES : writes
    USERS ||--o{ CHALLENGE_COMPLETIONS : finishes
    DAILY_CHALLENGES ||--o{ CHALLENGE_COMPLETIONS : completed_as
    HELPLINES ||..|| SUPPORT_CONTENT : seeded
    SUPPORT_CENTERS ||..|| SUPPORT_CONTENT : seeded
```

| Table | Key Columns |
|---|---|
| `users` | id, email (unique), hashed_password, first_name, last_name, avatar_url, role (`user`/`admin`), is_active, created_at |
| `mood_entries` | id, user_id FK, mood (enum), note, valence_score, created_at |
| `chat_conversations` | id, user_id FK, created_at |
| `chat_messages` | id, conversation_id FK, role (user/assistant), content, is_crisis_flag, created_at |
| `breathing_exercises` | id, name, description, pattern JSONB `[{phase, seconds}]`, icon |
| `breathing_sessions` | id, user_id FK, exercise_id FK, duration_seconds, completed_at |
| `resources` | id, title, category, summary, content, icon, read_minutes |
| `favorites` | id, user_id FK, resource_id FK, unique(user_id, resource_id) |
| `wellness_plans` | id, user_id FK, plan_date, source_mood, progress_pct, status |
| `plan_tasks` | id, plan_id FK, title, description, task_type, is_completed, completed_at |
| `daily_challenges` | id, title, description, icon, challenge_date |
| `challenge_completions` | id, user_id FK, challenge_id FK, completed_at |
| `journal_entries` | id, user_id FK, challenge_id FK nullable, content, created_at |
| `helplines` | id, name, phone, description, hours (seeded) |
| `support_centers` | id, name, address, phone, lat, lng, services (seeded) |

Insights are **computed on read** — no summary tables needed at MVP scale.

---

## 7. API Surface (v1)

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | OAuth2 password flow → access + refresh token |
| POST | `/api/v1/auth/refresh` | Rotate access token |
| GET | `/api/v1/auth/me` | Current user |

### Users
| Method | Endpoint | Description |
|---|---|---|
| GET/PATCH | `/api/v1/users/me` | Profile read/update |

### Moods & Insights
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/moods` | Save mood check-in (+optional note) |
| GET | `/api/v1/moods?limit&offset` | Paginated history |
| GET | `/api/v1/moods/today` | Latest entry today |
| GET | `/api/v1/insights/summary?period=week\|month\|all` | Trend points, distribution, streak, generated insights |

### AI Chat
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/chat/messages` | Send message → guarded AI reply + quick-action suggestions |
| GET | `/api/v1/chat/history` | Conversation history |
| DELETE | `/api/v1/chat/history` | Clear conversation |

### Wellness Content
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/exercises` / `/{id}` | Breathing exercise library |
| POST | `/api/v1/exercises/{id}/complete` | Log a completed session |
| GET | `/api/v1/resources` / `/{id}` | Wellness articles |
| POST/DELETE | `/api/v1/resources/{id}/favorite` | Toggle favorite |
| GET | `/api/v1/resources/favorites` | User favorites |

### Plans, Challenges & Journal
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/plans/today` | Today's plan + tasks + progress |
| POST | `/api/v1/plans/generate` | Generate plan from latest mood |
| PATCH | `/api/v1/plans/tasks/{task_id}` | Toggle task completion |
| GET | `/api/v1/challenges/today` | Daily challenge |
| POST | `/api/v1/challenges/{id}/complete` | Mark complete |
| POST | `/api/v1/journal` | Save gratitude journal entry |
| GET | `/api/v1/journal` | Journal history |

### Support
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/support/helplines` | Crisis lines (112, etc.) |
| GET | `/api/v1/support/centers` | Support center directory |

### Admin (role-guarded — aggregate analytics only, never private user content)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/admin/stats` | Platform totals: users, active users, mood distribution, chat volume, crisis-flag count |
| GET | `/api/v1/admin/users?limit&offset` | User list with basic profile info |
| PATCH | `/api/v1/admin/users/{id}` | Activate/deactivate a user |
| POST/PATCH/DELETE | `/api/v1/admin/resources...` | Content CRUD: resources, exercises, challenges, helplines, centers |

---

## 8. AI Subsystem Design

### Chat request flow

```mermaid
sequenceDiagram
    participant App as Mobile App
    participant API as FastAPI chat router
    participant Grd as Guardrails Engine
    participant LLM as Gemini Provider
    participant DB as PostgreSQL

    App->>API: POST /chat/messages
    API->>Grd: scan user input
    alt crisis signals detected
        Grd-->>API: canned crisis response + helpline resources
    else safe input
        API->>LLM: persona + mood context + recent history + message
        LLM-->>API: draft reply
        API->>Grd: moderate output
    end
    API->>DB: persist both messages with crisis flag
    API-->>App: reply + quick actions
```

### Guardrails (three layers, all in our code)

1. **Input scan (pre-LLM)** — regex/keyword crisis patterns (self-harm, suicide). On match: **bypass the LLM entirely**, return an empathetic crisis response with real helpline data, flag the message `is_crisis_flag=true`.
2. **System prompt constraints** — MindCare persona: supportive, non-judgmental, never diagnoses, never recommends medication, encourages professional help, keeps replies short and warm. Context injection: user's last 7 days of mood check-ins personalize responses.
3. **Output moderation (post-LLM)** — scan replies for harmful content; on flag, replace with a safe fallback message.

### Provider abstraction

```python
class LLMProvider(ABC):
    def generate(self, system_prompt: str, messages: list[dict]) -> str: ...

# factory reads settings.LLM_PROVIDER: "gemini" | "openai" | "anthropic"
```

Swapping providers later = one env var change. Free-tier rate-limit handling: exponential backoff + friendly retry message.

---

## 9. Insights Engine (rule-based, no ML)

Computed per request from `mood_entries`:

- **Trend points**: average daily valence for chart (like the mockup's line graph)
- **Distribution**: count per mood for the period
- **Streak**: consecutive days with ≥1 check-in
- **Generated insights**, e.g.:
  - *"You feel most calm in the mornings"* — group valence by time-of-day bucket
  - *"Stress increases on busy days"* — compare weekday vs weekend stress counts
  - *"You've been feeling positive this week!"* — weekly average threshold

---

## 10. Security & Non-Functionals

- **Passwords**: bcrypt (never stored plain)
- **JWT**: short-lived access token (30 min) + refresh token (30 days); `user_id` in claims; all domain routes require `get_current_user`
- **Rate limiting**: `slowapi` — strictest on `/auth/login` (brute force) and `/chat/messages` (LLM cost)
- **CORS**: allowlist from env (frontend origin)
- **Validation**: Pydantic schemas on every request; mood restricted to enum
- **Error handling**: consistent JSON error envelope; no stack traces leaked
- **Privacy by design**: mood notes and journal entries are user-scoped queries only; conversations deletable by the user
- **Role-based access**: `require_admin` dependency guards `/api/v1/admin/*`; first admin created via seed script (no open admin signup); admin stats are aggregate-only — private journals, mood notes and chats are never exposed to admins

---

## 11. Implementation Phases

| Phase | Scope |
|---|---|
| **1. Scaffold** | FastAPI app factory, settings, Docker Compose, PostgreSQL, Alembic, `/health` |
| **2. Auth & Users** | Register/login/refresh/me, bcrypt + JWT, user model |
| **3. Mood Tracking** | Mood entries CRUD + history |
| **4. Insights** | Summary endpoint + rule-based insights |
| **5. Breathing Exercises** | Library models + seed + session logging |
| **6. Resources & Favorites** | Articles seed + favorite toggle |
| **7. AI Chat** | Provider abstraction, guardrails, crisis flow, history |
| **8. Plans & Challenges** | Plan generator, tasks, daily challenge, journal |
| **9. Support Directory** | Helplines + centers seeded |
| **10. Admin API** | Role column, require_admin guard, platform stats, content CRUD, user management |
| **11. Hardening** | Rate limiting, CORS, logging, tests, seed script, README |

---

## 12. Deferred (future phases — out of MVP scope)

- Live counselor chat (real-time WebSocket messaging, counselor accounts)
- Push notifications (streak reminders, plan nudges)
- SSE token streaming for AI replies
- Support-center geolocation sorting
- Admin dashboard web UI (ships later against the Phase 10 Admin API)
