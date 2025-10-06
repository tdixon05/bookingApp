# Serene Spa Booking & Reminders

Full-stack MVP for appointment scheduling, admin management, and automated reminders for Serene Spa.

## Stack
- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **Frontend:** Next.js (App Router) + Tailwind CSS
- **Notifications:** SendGrid API + background scheduler
- **Auth:** JWT for admin dashboard, magic links (tokens) for customer cancel/reschedule
- **Ops:** Docker Compose, Makefile utilities, GitHub Actions (placeholder)

## Getting Started

### 1. Environment
Copy the example environment file and update secrets before running any services.

```bash
cp .env.example .env
# fill: DATABASE_URL, JWT_SECRET, SENDGRID_API_KEY, EMAIL_FROM
```

### 2. Run with Docker Compose

```bash
make up        # start db, api, web
make logs      # view logs
make down      # stop services
```

Access points:
- API: http://localhost:8000/docs
- Web booking page: http://localhost:3000/
- Admin dashboard: http://localhost:3000/admin

### 3. Seed baseline data
Creates services, staff, availability rules, and default admin credentials (email `admin@serenespa.com`, password `change_me`). Change the password immediately after first login.

```bash
make seed
```

### 4. Tooling
- `make lint`: Ruff + mypy + Next lint
- `make fmt`: Auto-format backend (ruff --fix + black) and frontend (Prettier)
- `make test`: Run backend pytest suite

## Project Layout
```
backend/         FastAPI application
frontend/        Next.js application
notes.txt        Original product brief (do not delete)
docs/schema.sql  Reference DDL for PostgreSQL
```

## Notifications
Emails are sent through SendGrid via API key configured in `.env`. Reminders are queued when a booking is created and processed by an APScheduler job every minute. Production deployments should run an external worker or ensure the API process remains online to process the queue.

## Security & Compliance
- Never commit `.env` or real credentials.
- Rotate `JWT_SECRET`, SendGrid key, and admin password routinely.
- Public endpoints rate-limited to 5 req/min/IP (in-memory). Use Redis or external limiter for production.
- HTTPS and managed secrets required for production launch.

## Next Steps
- Wire up CI (GitHub Actions) for lint/type/test workflows.
- Harden rate limiting with Redis.
- Expand admin management (service/staff CRUD UI, availability calendar).
- Add magic link email templates for cancel/reschedule flows.
