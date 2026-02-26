import redis
from config.settings import Settings


def get_redis_client():
    s = Settings()
    # Prefer full REDIS_URL when available (e.g. redis://:pass@host:port/0)
    if s.REDIS_URL:
        return redis.from_url(s.REDIS_URL, decode_responses=True)
    return redis.Redis(host=s.REDIS_HOST, port=s.REDIS_PORT, decode_responses=True)


r = get_redis_client()
