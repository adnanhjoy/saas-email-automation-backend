# SaaS Travel Platform

Enterprise-grade multi-tenant SaaS backend for travel booking management. Automatically reads emails, extracts travel booking data, creates travelers, groups sessions, and sends automated join invites.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│   FastAPI    │────▶│  RabbitMQ    │────▶│  5 Async Workers │
│  (API Layer) │     │  (5 Queues)  │     │                  │
└──────┬──────┘     └──────────────┘     │ email.fetch      │
       │                                  │ email.process    │
       ▼                                  │ traveler.create  │
┌─────────────┐                           │ session.create   │
│  PostgreSQL │                           │ notification.send│
│  (SQLAlchemy)│                          └─────────────────┘
└─────────────┘
       ▲
┌─────────────┐
│    Redis     │
│ (Cache/OTP/  │
│  Rate Limit) │
└─────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI (Python 3.12) |
| Database | PostgreSQL 16 + SQLAlchemy (async) |
| Migrations | Alembic |
| Auth | JWT (access + refresh tokens), bcrypt |
| Message Queue | RabbitMQ (aio-pika) |
| Cache | Redis (async) |
| Email Gmail | Gmail API (OAuth2) |
| Email IMAP | IMAP4 (SSL) |
| Email Sending | SMTP / SendGrid |
| Containerization | Docker + Docker Compose |
| Rate Limiting | Redis + In-memory |

## Ports

| Service | Port |
|---------|------|
| FastAPI | `8000` |
| PostgreSQL | `5432` |
| Redis | `6379` |
| RabbitMQ | `5672` |
| RabbitMQ Management UI | `15672` |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.12+ (for local development)

### 1. Clone & Configure

```bash
git clone <your-repo-url>
cd backend
cp .env.example .env
# Edit .env with your credentials (JWT secret, SMTP, Google OAuth, etc.)
```

### 2. Run with Docker

```bash
docker-compose up -d
```

This starts: PostgreSQL, Redis, RabbitMQ, API server + 5 async workers.

### 3. Run Migrations

```bash
docker-compose exec api alembic upgrade head
```

### 4. Verify

```bash
curl http://localhost:8000/health
# {"status":"ok","service":"SaaS Travel Platform"}

curl http://localhost:8000/docs
# Swagger UI at /docs
```

## Project Structure

```
backend/
├── api/v1/              # FastAPI route handlers
│   ├── auth.py          # Signup, login, OTP, password reset
│   ├── organization.py  # Org CRUD, member management
│   ├── subscription.py  # Plan upgrade/downgrade/cancel
│   ├── email.py         # Connect Gmail/IMAP, fetch emails
│   ├── traveler.py      # List/get travelers
│   └── session.py       # Session activation, join, status
├── core/                # Cross-cutting concerns
│   ├── config.py        # Pydantic env-based settings
│   ├── security.py      # JWT (access+refresh), bcrypt hashing
│   ├── dependencies.py  # Auth DI, RBAC enforcement
│   ├── exceptions.py    # Domain exceptions mapped to HTTP
│   └── rate_limiter.py  # Rate limiting
├── models/              # SQLAlchemy ORM models
│   ├── organization.py  # Multi-tenant organizations
│   ├── user.py          # Users with roles (owner, admin, member)
│   ├── subscription.py  # Free (5 users) / Premium (50 users)
│   ├── email_account.py # Gmail OAuth + IMAP account configs
│   ├── email.py         # Stored raw emails
│   ├── traveler.py      # Auto-extracted traveler records
│   └── session.py       # Tour sessions + join tokens
├── schemas/             # Pydantic request/response models
├── repositories/        # Data access layer (async SQLAlchemy)
├── services/            # Business logic layer
│   ├── auth.py          # Registration with auto org+sub creation
│   ├── organization.py  # Org management
│   ├── subscription.py  # Plan enforcement middleware
│   ├── email.py         # Gmail/IMAP connect, fetch, store
│   ├── email_parser.py  # Booking detection + data extraction
│   ├── traveler.py      # Traveler CRUD
│   ├── session.py       # Auto-group, activate, join
│   └── notification.py  # Email notifications
├── workers/             # RabbitMQ consumers
│   ├── email_fetch_worker.py
│   ├── email_process_worker.py
│   ├── traveler_create_worker.py
│   ├── session_create_worker.py
│   └── notification_send_worker.py
├── integrations/        # External service adapters
│   ├── gmail.py         # Google Gmail API (OAuth2)
│   ├── imap.py          # IMAP email client
│   ├── rabbitmq.py      # 5 durable queues
│   ├── redis.py         # OTP, cache, rate limiting
│   └── email_sender.py  # SMTP/SendGrid with templates
├── db/
│   ├── base.py          # Declarative base + timestamp mixin
│   ├── session.py       # AsyncSession factory
│   └── migrations/      # Alembic auto-migrations
├── main.py              # FastAPI entry point
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/signup` | Create account (auto-creates org + free sub) |
| POST | `/api/v1/auth/login` | Login (returns access + refresh tokens) |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/verify-email` | Verify email with OTP |
| POST | `/api/v1/auth/forgot-password` | Request password reset OTP |
| POST | `/api/v1/auth/reset-password` | Reset password with OTP |
| GET | `/api/v1/auth/me` | Get current user profile |

### Organizations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/organizations/{id}` | Get org details |
| PUT | `/api/v1/organizations/{id}` | Update org name |
| GET | `/api/v1/organizations/{id}/members` | List members |
| POST | `/api/v1/organizations/{id}/members` | Add member (enforces plan limit) |

### Subscriptions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/subscriptions/{org_id}` | Get current subscription |
| POST | `/api/v1/subscriptions/{org_id}/upgrade` | Upgrade to Premium |
| POST | `/api/v1/subscriptions/{org_id}/cancel` | Cancel subscription |

### Email Accounts

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/email/auth/gmail` | Get Gmail OAuth URL |
| POST | `/api/v1/email/connect/gmail` | Connect Gmail (exchange auth code) |
| POST | `/api/v1/email/connect/imap` | Connect IMAP email |
| GET | `/api/v1/email/accounts` | List connected accounts |
| DELETE | `/api/v1/email/accounts/{id}` | Disconnect account |
| POST | `/api/v1/email/accounts/{id}/fetch` | Manually trigger email fetch |
| GET | `/api/v1/email/emails` | List booking emails |

### Travelers

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/travelers` | List travelers |
| GET | `/api/v1/travelers/{id}` | Get traveler details |

### Sessions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/sessions` | List sessions |
| GET | `/api/v1/sessions/{id}` | Get session detail with travelers |
| POST | `/api/v1/sessions/{id}/activate` | Activate session (sends invites) |
| PATCH | `/api/v1/sessions/{id}/status` | Update session status |
| GET | `/api/v1/sessions/join/{token}` | Join session (no auth required) |

## Email Ingestion Pipeline

```
Email Account (Gmail/IMAP)
        │
        ▼
[RabbitMQ] email.fetch queue
        │
        ▼
Email Fetch Worker ──▶ Store raw email in DB
        │
        ▼
[RabbitMQ] email.process queue
        │
        ▼
Email Process Worker ──▶ Parse email with booking detection
        │                    │
        │                    ▼
        │              Is booking? ────▶ Skip if no
        │                    │
        │                    ▼
        │              Extract structured data
        │              (tourName, travelerName, location, travelDate, bookingId)
        │
        ▼
[RabbitMQ] traveler.create queue
        │
        ▼
Traveler Worker ──▶ Create Traveler record in DB
        │
        ▼
[RabbitMQ] session.create queue
        │
        ▼
Session Worker ──▶ Find or create Session (HOLD status)
                   Group travelers by same tour name
        │
        ▼
[When owner activates session]
        │
        ▼
[RabbitMQ] notification.send queue
        │
        ▼
Notification Worker ──▶ Send join email to all travelers
```

## Environment Variables (.env)

```ini
# App
APP_NAME="SaaS Travel Platform"
DEBUG=false

# PostgreSQL
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=saas_travel

# Redis
REDIS_URL=redis://localhost:6379/0

# RabbitMQ
RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# JWT
JWT_SECRET_KEY=change-this-to-a-very-long-random-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# OTP
OTP_EXPIRE_MINUTES=10

# SMTP (SendGrid)
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=your-sendgrid-api-key
FROM_EMAIL=noreply@yourdomain.com

# Google OAuth (Gmail)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/gmail/callback

# Plan Limits
FREE_PLAN_MAX_USERS=5
PREMIUM_PLAN_MAX_USERS=50
```

## Subscription Plans

| Feature | Free | Premium |
|---------|------|---------|
| Max Users | 5 | 50 |
| Price | $0 | $99/mo |
| Email Accounts | Unlimited | Unlimited |
| Sessions | Unlimited | Unlimited |

## Development

### Local Setup (without Docker)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Ensure PostgreSQL, Redis, RabbitMQ are running
uvicorn main:app --reload

# In separate terminals, run workers:
python -m workers.email_process_worker
python -m workers.traveler_create_worker
python -m workers.session_create_worker
python -m workers.notification_send_worker
```

### Running Migrations

```bash
# Auto-generate migration
alembic revision --autogenerate -m "init"

# Apply
alembic upgrade head
```

## License

MIT
