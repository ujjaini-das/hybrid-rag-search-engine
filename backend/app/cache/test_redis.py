
from app.cache.redis_client import (
    redis_client,
    check_redis_connection
)

if check_redis_connection():

    print("Redis connected successfully!")

    redis_client.set("project", "Hybrid RAG Search Engine")

    value = redis_client.get("project")

    print("Stored value:", value)

else:

    print("Redis connection failed!")
