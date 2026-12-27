# Architecture

One match is replayed from stored deliveries. Exactly one API server drives the replay, and every
server delivers it to its own connected fans.

## Deployments
### Render (live)
```mermaid
flowchart TB
  B[Browser] -->|HTTPS and WSS| H
  subgraph R[One Render web service]
    H[HAProxy] --> A1[FastAPI 1]
    H --> A2[FastAPI 2]
  end
  A1 & A2 --> RD[(Redis: Render Key Value)]
  A1 & A2 --> PG[(Postgres: Neon)]
  A1 & A2 --> X[Groq, Cloudinary, Brevo]
```
FastAPI also serves the built React app. There is no Kafka or worker: slow jobs run inside the API.
On startup `render_start.py` applies migrations, loads the match and creates the admin.

### Docker Compose (local)
```mermaid
flowchart TB
  B[Browser] --> H[HAProxy]
  H -->|pages| W[nginx: React app]
  H -->|/api and /ws| A[2 x FastAPI]
  A --> RD[(Redis)]
  A --> PG[(Postgres)]
  A -->|events and jobs| K[[Kafka]]
  K --> WK[Worker]
  WK --> RD
  WK --> PG
```
If Kafka does not accept a job, the API runs it itself.

## Components
| Component | Code | Job |
|---|---|---|
| Load balancer | `haproxy/` | Round robin, health check on `/api/health` |
| Replay engine | `app/engine/replay.py` | Publishes a ball every 2.5 seconds |
| Cluster | `app/realtime/cluster.py` | Leader election and shared position |
| Redis bus | `app/realtime/redis_bus.py` | Fans events out to all servers |
| WebSocket hub | `app/realtime/websocket.py`, `manager.py` | Catch-up and live delivery |
| Kafka bus, worker | `app/realtime/kafka_bus.py`, `app/worker.py` | Commentary, summaries, stats, push |

## Leader election
Each server tries to set `krikbuzz:leader` in Redis with a 10 second expiry, checking every 3 seconds.
The holder runs the engine and renews the lease. If it dies, the lease expires and the other server
takes over, resuming after the last scored over, so some balls of the current over may be replayed.
Followers copy the leader's current ball from the events, so their API answers match.

## Journey of one ball
```mermaid
sequenceDiagram
  participant E as Leader engine
  participant R as Redis
  participant S as Every API server
  participant F as Fans
  E->>R: save current ball
  E->>R: publish to krikbuzz:match:demo:balls
  R->>S: deliver event
  S->>F: send over WebSocket
  E->>E: start commentary job
```
The balls are already in Postgres, so bowling one writes nothing to the `balls` table.

## Reconnect and catch-up
A client connects to `/ws?matchId=demo&since=<last seq>`. The server holds that socket's lock, sends
the missed balls of the current replay from Postgres, then releases it for live events. Balls already
sent are skipped by `seq`. If the client sees a gap, it calls `/api/matches/demo/balls?since=`.

## Replay cycle
After both innings the engine waits 15 seconds, copies the original deliveries with a new `game_no`
and higher `seq`, and publishes `match_reset`. An admin restart does the same at any time.
`game_no` keeps predictions from different cycles apart.

## Predictions and leaderboard
A window is **open** before an over, **locked** at its first ball and **scored** at its end.
An exact range earns 10 points, a neighbouring range 3. A database row lock stops late entries.
The leaderboard excludes admins and is cached in Redis for 30 seconds.

## Chat
Login, then a Redis limit of 5 messages per 10 seconds, then a word list, then a Groq check.
Approved messages are saved and published through Redis. If the check is unavailable, the message is
not posted.

## AI
| Feature | How it works | Without Groq |
|---|---|---|
| Commentary | Groq for wickets, fours and sixes; templates otherwise. Stored and reused | Template |
| Ask the match | Common questions answered by code; others go to Groq | Code answers only |
| Innings summary | Code picks the facts; Groq words them; unknown numbers are rejected | Template |

## Data
`users`, `matches`, `innings`, `balls`, `commentaries`, `innings_summaries`, `prediction_windows`,
`predictions`, `chat_messages`, `notification_preferences`, `push_subscriptions`, and
`outbox_events` (defined, not currently used).

## Security
Passwords are hashed, API access uses expiring JWTs, admin actions check the role on the server, and
secrets come from environment variables.

## Failure behaviour
| Failure | Result |
|---|---|
| One API server stops | HAProxy skips it, clients reconnect, the other can take the lead |
| Whole Render service stops or sleeps | Site is unavailable until it starts again |
| Redis unavailable | The replay pauses |
| Kafka unavailable | The API runs the jobs itself |
| Groq unavailable | Templates for commentary and summaries; new chat messages are refused |
