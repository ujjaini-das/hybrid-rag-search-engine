
import os
import redis

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=0,
    decode_responses=True
)


def check_redis_connection():

    try:
        return redis_client.ping()

    except redis.RedisError:
        return False
