# Krikbuzz Live

A real-time cricket match centre. It replays an India vs Australia T20 match ball by ball, and fans
follow the score, predict each over, chat and ask questions about the game.

**Live:** https://krikbuzz-live-o41i.onrender.com
(free hosting: the first visit after 15 idle minutes takes about a minute)

## Features
- Live scorecard and commentary over WebSocket, with catch-up after a dropped connection
- Over predictions (0-5, 6-10, 11+ runs) and a leaderboard with profile pictures
- Fan chat with rate limiting and moderation
- "Ask the match" questions, with voice input where the browser supports it
- Innings summaries and in-app alerts
- Email/password and Google sign-in, password reset by email
- Admin can restart the match; admins are not ranked

## Tech stack
| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, React Router, service worker |
| Backend | FastAPI, SQLAlchemy, Alembic |
| Data | PostgreSQL, Redis |
| Messaging | Kafka (Docker Compose only) |
| AI | Groq |
| Images and email | Cloudinary, Brevo or SMTP |
| Load balancing | HAProxy |

## Run locally
You need Docker.

```bash
cp .env.example .env      # fill in JWT_SECRET_KEY, GROQ_API_KEY and the Cloudinary values
docker compose up --build -d
docker compose exec backend python -m alembic upgrade head
docker compose exec backend python scripts/import_cricsheet_match.py
docker compose exec backend python scripts/create_demo_match.py
docker compose restart backend backend2
```

| Address | What |
|---|---|
| http://localhost:8080 | The app |
| http://localhost:8000/docs | API reference |
| http://localhost:8404 | HAProxy status page |

To create an admin: `docker compose exec backend python scripts/create_admin.py`

For frontend development, keep Compose running, then `cd frontend && npm install && npm run dev`.

To see failover: `docker compose stop backend2`. The app keeps working.

## Environment variables
| Variable | Needed | Purpose |
|---|---|---|
| `DATABASE_URL` | Yes | Postgres connection |
| `REDIS_URL` | Yes when hosted | Redis connection |
| `JWT_SECRET_KEY` | Yes | Signs login tokens |
| `GROQ_API_KEY` | Yes | Moderation, commentary, answers, summaries |
| `CLOUDINARY_CLOUD_NAME`, `_API_KEY`, `_API_SECRET` | Yes | Profile pictures |
| `ADMIN_EMAIL` | For admin | Admin account |
| `ADMIN_PASSWORD` | Render only | Creates the admin at startup (12+ characters) |
| `GOOGLE_CLIENT_ID`, `VITE_GOOGLE_CLIENT_ID` | Optional | Google sign-in (same value) |
| `BREVO_API_KEY`, `SMTP_USER` | Optional | Password reset email over HTTPS |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_PASSWORD` | Optional | Password reset over SMTP |
| `CRICKET_API_KEY` | Optional | Upcoming and current matches |
| `VAPID_*` | Optional | Server side of Web Push |

With Docker Compose, `VITE_GOOGLE_CLIENT_ID` goes in `frontend/.env`.
Never commit `.env` files.

## Deploy
The live app is one free Render web service in Oregon, running HAProxy and two API servers, with
Render Key Value for Redis and Neon for Postgres. Every push to `main` can redeploy it.
See [DEPLOY.md](DEPLOY.md) for setup, and [ARCHITECTURE.md](ARCHITECTURE.md) for how it works.

## Project layout
```
backend/app/    api, engine (replay), realtime, services, models
backend/        migrations, scripts, data
frontend/src/   features, components, api
haproxy/        load balancer configs (Compose and Render)
```
