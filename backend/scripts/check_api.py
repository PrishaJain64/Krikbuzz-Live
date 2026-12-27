"""Checks the required API against a running server.

docker compose exec backend python scripts/check_api.py http://haproxy:8000
"""
import asyncio
import json
import sys
import time
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
failed = []


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(BASE + path, json.dumps(body).encode() if body else None,
                                     headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or "{}")


def check(name, ok, detail=""):
    print("PASS" if ok else "FAIL", name, "" if ok else detail)
    if not ok:
        failed.append(name)


status, data = call("GET", "/api/health")
check("health", status == 200 and data == {"status": "ok"}, data)

account = {"email": f"check{int(time.time())}@example.com", "password": "password123", "name": "Checker"}
status, data = call("POST", "/api/auth/signup", account)
check("signup", status == 201 and "token" in data and data["user"]["role"] == "fan", data)
status, data = call("POST", "/api/auth/login", {k: account[k] for k in ("email", "password")})
check("login", status == 200 and "token" in data and "user" in data, data)
token = data.get("token")

status, data = call("GET", "/api/matches")
check("matches", status == 200 and any(m["id"] == "demo" for m in data["matches"]), data)

status, data = call("GET", "/api/matches/demo/balls?since=0")
seqs = [b["seq"] for b in data.get("balls", [])]
check("balls", status == 200 and seqs == sorted(set(seqs)), data)
if seqs:
    status, data = call("GET", f"/api/matches/demo/balls?since={seqs[0]}")
    check("balls since", all(b["seq"] > seqs[0] for b in data["balls"]), data)


async def socket_check():
    import websockets
    url = BASE.replace("http", "ws", 1) + "/ws?matchId=demo&since=0"
    found = []
    async with websockets.connect(url) as ws:
        while len(found) < 2:
            message = json.loads(await asyncio.wait_for(ws.recv(), 40))
            if message["type"] == "ball":
                found.append(message["seq"])
    return all(isinstance(s, int) for s in found) and found[1] > found[0]


try:
    check("websocket", asyncio.run(socket_check()))
except Exception as error:
    check("websocket", False, repr(error))

# The next over that can still be predicted
for attempt in range(20):
    status, data = call("GET", "/api/matches/demo/predictions/me", token=token)
    window = data.get("window") or data.get("next_window")
    if window:
        break
    time.sleep(3)
if window:
    body = {"innings": window["innings"], "over": window.get("over", window.get("over_index")), "bucket": "6-10"}
    status, data = call("POST", "/api/matches/demo/predictions", body, token)
    check("prediction", status == 201 and "prediction" in data, data)
    status, data = call("POST", "/api/matches/demo/predictions", {**body, "bucket": "99"}, token)
    check("bad bucket rejected", status == 422, status)
else:
    check("prediction", False, f"no open window: {data}")

status, data = call("GET", "/api/matches/demo/leaderboard", token=token)
check("leaderboard", status == 200 and bool(data.get("leaderboard")), data)
status, data = call("POST", "/api/matches/demo/chat", {"text": "What a match"}, token)
check("chat", status == 201 and data.get("text") == "What a match", data)
status, data = call("POST", "/api/matches/demo/ask", {"question": "What is the current run rate?"}, token)
check("ask", status == 200 and isinstance(data.get("answer"), str), data)
status, data = call("POST", "/api/matches/demo/simulate", token=token)
check("simulate is admin only", status == 403, status)

print(f"\n{len(failed)} failed" if failed else "\nAll checks passed")
sys.exit(1 if failed else 0)
