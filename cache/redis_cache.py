
# import redis
# import json

# # Connect to Redis server
# redis_client = redis.Redis(
#     host="localhost",
#     port=6379,
#     db=0,
#     decode_responses=True,
#     socket_connect_timeout=2,
#     socket_timeout=2
# )

# # Cache duration: 5 minutes
# CACHE_TTL = 300


# def get_cached_reviews(media_id):
#     """Get reviews from Redis cache."""

#     cache_key = f"media_reviews:{media_id}"

#     try:
#         cached_data = redis_client.get(cache_key)

#         if cached_data is None:
#             return None

#         return json.loads(cached_data)

#     except (redis.RedisError, json.JSONDecodeError):
#         return None


# def set_cached_reviews(media_id, reviews):
#     """Store reviews in Redis cache."""

#     cache_key = f"media_reviews:{media_id}"

#     try:
#         redis_client.setex(
#             cache_key,
#             CACHE_TTL,
#             json.dumps(reviews)
#         )
#     except redis.RedisError:
#         pass


# def invalidate_cached_reviews(media_id):
#     """Delete old cached reviews after a new review is added."""

#     cache_key = f"media_reviews:{media_id}"

#     try:
#         redis_client.delete(cache_key)
#     except redis.RedisError:
#         pass


# def check_redis_connection():
#     """Check whether Redis server is available."""

#     try:
#         return redis_client.ping()
#     except redis.RedisError:
#         return False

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


def get_cached_data(cache_key):
    """Get any data from Redis cache."""

    try:
        cached_data = redis_client.get(cache_key)

        if cached_data is None:
            return None

        return json.loads(cached_data)

    except (redis.RedisError, json.JSONDecodeError):
        return None


def set_cached_data(cache_key, data):
    """Store any data in Redis cache."""

    try:
        redis_client.setex(
            cache_key,
            CACHE_TTL,
            json.dumps(data)
        )

    except (redis.RedisError, TypeError):
        pass


def invalidate_cache(cache_key):
    """Delete a specific cache."""

    try:
        redis_client.delete(cache_key)

    except redis.RedisError:
        pass


def invalidate_cache_by_prefix(prefix):
    """Delete caches matching a prefix."""

    try:
        keys = redis_client.scan_iter(match=f"{prefix}*")

        for key in keys:
            redis_client.delete(key)

    except redis.RedisError:
        pass


# Existing review cache functions
# These keep your old review_service imports working.

def get_cached_reviews(media_id):
    return get_cached_data(f"media_reviews:{media_id}")


def set_cached_reviews(media_id, reviews):
    set_cached_data(f"media_reviews:{media_id}", reviews)


def invalidate_cached_reviews(media_id):
    invalidate_cache(f"media_reviews:{media_id}")


def check_redis_connection():
    """Check whether Redis server is available."""

    try:
        return redis_client.ping()

    except redis.RedisError:
        return False
