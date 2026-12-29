# Krikbuzz Live

A real-time cricket match centre. It replays an India vs Australia T20 match ball by ball, and fans
follow the score, predict each over, chat and ask questions about the game.

**Live:** https://krikbuzz-live-o41i.onrender.com
(free hosting: the first visit after 15 idle minutes takes about a minute)

## Features
## 1. Live Match Centre

-   Real-time cricket scoreboard.
-   Live innings score, runs, and wickets.
-   Current over and ball information.
-   Striker, non-striker, and bowler information.
-   Ball-by-ball delivery updates.
-   Runs, wickets, and extras tracking.
-   Current Run Rate (CRR) and Required Run Rate (RRR).
-   Legal-delivery and over tracking.
-   Live match-state updates.
-   Match-reset notifications when a replay cycle restarts.

## 2. Real-Time Ball-by-Ball Updates

-   WebSocket-based live match updates.
-   Continuous delivery broadcasting.
-   Unique, increasing sequence numbers for deliveries.
-   Reconnection support using the last received sequence number.
-   Recovery of missed deliveries after reconnecting.
-   Ordered delivery history.
-   Redis-based real-time message broadcasting.
-   Background commentary processing that does not block ball
    publishing.
-   Configurable replay cadence, currently targeted at one delivery
    every 2.5 seconds.

**WebSocket endpoint**

``` http
/ws?matchId=demo&since=0
```

## 3. AI-Powered Ball-by-Ball Commentary

-   Automatic commentary generation for deliveries.
-   Commentary informed by delivery context.
-   Local templates for routine deliveries.
-   AI-generated commentary for significant events, including:
    -   Fours
    -   Sixes
    -   Wickets
    -   No-balls
    -   Other extras
-   Asynchronous commentary generation.
-   Template fallback when AI commentary generation fails.
-   Commentary linked to its original delivery using `source_seq`.
-   Persistent commentary storage.

The replay engine is designed so commentary generation does not delay
the delivery broadcast.

## 4. Over Predictions

-   Fans can predict the runs scored in an upcoming over.
-   Three prediction buckets:
    -   `0-5`
    -   `6-10`
    -   `11+`
-   Predictions are associated with an innings and over.
-   Prediction windows are prepared before the relevant over.
-   Prediction windows lock when the over starts.
-   Predictions are evaluated after the over is completed.
-   Users can view their submitted predictions.
-   Prediction records are stored persistently.

## 5. Leaderboard and Scoring

-   Points awarded based on prediction results.
-   Automatic prediction evaluation.
-   Accumulated user scores.
-   Ranked leaderboard.
-   Display of user names and scores.
-   Persistent prediction and scoring records.

## 6. Live Fan Chat

-   Authenticated users can send match-related messages.
-   Messages are associated with a match.
-   Persistent chat-message storage.
-   Real-time chat infrastructure.
-   Rate limiting to help prevent spam.
-   AI-powered abusive-content moderation.
-   Inappropriate messages are rejected.

## 7. AI Ask Match

Fans can ask natural-language questions about the ongoing match.

**Example questions** - What is the current score? - How many sixes have
been hit? - How many fours have been hit? - How many wickets have
fallen? - What is the current run rate?

**How it works** 1. The user submits a question. 2. The system
identifies the question category. 3. Supported questions are mapped to
predefined database queries. 4. Python retrieves the relevant match
statistics. 5. The system produces a natural-language answer grounded in
the retrieved data. 6. Unsupported questions receive a helpful refusal
or guidance toward supported questions.

Match statistics are retrieved from the database rather than invented by
the language model.

## 8. Authentication and User Management

-   User registration and login.
-   JWT-based authentication.
-   Secure password hashing.
-   Bearer-token authentication.
-   Fan and Admin roles.
-   Public registration for fan accounts.
-   Protected API endpoints.
-   Server-side role and permission checks.

## 9. Admin Features

-   Admin-only access to protected operations.
-   Role-based access control.
-   Protected match-simulation endpoint.
-   Server-side enforcement of administrative permissions.

## 10. Continuous Demo Match Simulator

-   Replays historical cricket delivery data.
-   Uses the India vs Australia 2024 T20 World Cup match as demo data.
-   Publishes deliveries at the configured replay interval.
-   Maintains cricket scoring rules.
-   Handles wides and other illegal deliveries correctly.
-   Tracks innings and over progression.
-   Generates commentary alongside the replay.
-   Automatically starts another replay cycle after completion.
-   Notifies connected clients when a replay resets.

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
See [ARCHITECTURE.md](ARCHITECTURE.md) for how it works.

## Project layout
```
backend/app/    api, engine (replay), realtime, services, models
backend/        migrations, scripts, data
frontend/src/   features, components, api
haproxy/        load balancer configs (Compose and Render)
```
