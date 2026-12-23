
import redis
import json

# Connect to Redis server
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)

# Cache duration: 5 minutes
CACHE_TTL = 300


def get_cached_reviews(media_id):
    """Get reviews from Redis cache."""

    cache_key = f"media_reviews:{media_id}"

    try:
        cached_data = redis_client.get(cache_key)

        if cached_data is None:
            return None

        return json.loads(cached_data)

    except (redis.RedisError, json.JSONDecodeError):
        return None


def set_cached_reviews(media_id, reviews):
    """Store reviews in Redis cache."""

    cache_key = f"media_reviews:{media_id}"

    try:
        redis_client.setex(
            cache_key,
            CACHE_TTL,
            json.dumps(reviews)
        )
    except redis.RedisError:
        pass


def invalidate_cached_reviews(media_id):
    """Delete old cached reviews after a new review is added."""

    cache_key = f"media_reviews:{media_id}"

    try:
        redis_client.delete(cache_key)
    except redis.RedisError:
        pass


def check_redis_connection():
    """Check whether Redis server is available."""

    try:
        return redis_client.ping()
    except redis.RedisError:
        return False
