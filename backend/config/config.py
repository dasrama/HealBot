import redis
from config.settings import settings


def get_redis_client():
    # Prefer full REDIS_URL when available (e.g. redis://:pass@host:port/0)
    if settings.REDIS_URL:
        return redis.from_url(settings.REDIS_URL, decode_responses=True)
    return redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, decode_responses=True)


r = get_redis_client()
