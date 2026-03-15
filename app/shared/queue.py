from typing import Optional

import redis

from app.shared.config import settings

_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def enqueue_payment(payment_id: str) -> None:
    client = get_redis_client()
    client.rpush(settings.redis_queue_name, payment_id)


def dequeue_payment(timeout_seconds: int = 5) -> Optional[str]:
    client = get_redis_client()
    item = client.blpop(settings.redis_queue_name, timeout=timeout_seconds)
    if not item:
        return None
    _, payment_id = item
    return payment_id
