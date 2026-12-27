"""Lets several API servers share one replay: only the leader runs the engine."""
import asyncio
import json
import logging
import uuid

from app.engine.replay import replay_engine

logger = logging.getLogger(__name__)

LEADER = "krikbuzz:leader"
STATE = "krikbuzz:state"
RESTARTS = "krikbuzz:restarts"
LEASE = 10
RENEW = "if redis.call('get',KEYS[1])==ARGV[1] then return redis.call('expire',KEYS[1],ARGV[2]) else return 0 end"
RELEASE = "if redis.call('get',KEYS[1])==ARGV[1] then return redis.call('del',KEYS[1]) else return 0 end"


class Cluster:
    def __init__(self, redis, publish):
        self.redis = redis
        self.publish = publish
        self.id = uuid.uuid4().hex
        self.leading = False
        self.tasks = []

    async def start(self):
        saved = await self.redis.get(STATE)
        if saved:
            self.apply(json.loads(saved))
        self.tasks = [asyncio.create_task(self._elect()), asyncio.create_task(self._restarts())]

    def apply(self, event):
        """Followers mirror the leader's position so their API answers match."""
        if event.get("type") == "ball":
            replay_engine.current_seq, replay_engine.current_ball = event["seq"], event
        elif event.get("type") == "match_reset":
            replay_engine.current_seq, replay_engine.current_ball = 0, None

    def on_event(self, event):
        if not self.leading:
            self.apply(event)

    async def remember(self, event):
        if event.get("type") == "ball":
            await self.redis.set(STATE, json.dumps(event))
        elif event.get("type") == "match_reset":
            await self.redis.delete(STATE)

    async def _elect(self):
        while True:
            try:
                if self.leading:
                    if not await self.redis.eval(RENEW, 1, LEADER, self.id, LEASE):
                        self.leading = False
                        await replay_engine.stop()
                elif await self.redis.set(LEADER, self.id, nx=True, ex=LEASE):
                    self.leading = True
                    logger.info("This server now runs the replay")
                    replay_engine.start(self.publish)
            except Exception:
                logger.exception("Leader election failed")
                # Without Redis we cannot know we still lead, so stop
                self.leading = False
                await replay_engine.stop()
            await asyncio.sleep(3)

    async def _restarts(self):
        while True:
            try:
                reply = await self.redis.lpop(RESTARTS) if self.leading else None
                if reply:
                    try:
                        game_no = await replay_engine.restart(self.publish)
                    except ValueError:
                        game_no = 0
                    await self.redis.rpush(reply, game_no)
                    await self.redis.expire(reply, 30)
            except Exception:
                logger.exception("Restart request failed")
            await asyncio.sleep(0.5)

    async def request_restart(self):
        """Works on any server. Returns the new game number, or None on timeout."""
        reply = f"krikbuzz:restart:{uuid.uuid4().hex}"
        await self.redis.rpush(RESTARTS, reply)
        for _ in range(60):
            game_no = await self.redis.lpop(reply)
            if game_no is not None:
                return int(game_no)
            await asyncio.sleep(0.25)
        await self.redis.lrem(RESTARTS, 0, reply)
        return None

    async def stop(self):
        for task in self.tasks:
            task.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
        if self.leading:
            await replay_engine.stop()
            # Hand over straight away instead of waiting for the lease to expire
            await self.redis.eval(RELEASE, 1, LEADER, self.id)
