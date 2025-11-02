# search_cli.py
import os
import re
import json
from dotenv import load_dotenv
from models import Author, Quote
from typing import List
load_dotenv()

USE_REDIS = os.getenv("USE_REDIS", "false").lower() in ("1", "true", "yes")

# Optional redis
redis_client = None
if USE_REDIS:
    import redis
    rhost = os.getenv("REDIS_HOST", "localhost")
    rport = int(os.getenv("REDIS_PORT", "6379"))
    rdb = int(os.getenv("REDIS_DB", "0"))
    redis_client = redis.Redis(host=rhost, port=rport, db=rdb, decode_responses=True)


def cache_get(key):
    if not USE_REDIS or redis_client is None:
        return None
    return redis_client.get(key)


def cache_set(key, value, ex=300):
    if not USE_REDIS or redis_client is None:
        return
    redis_client.set(key, value, ex=ex)


def print_quotes(quotes):
    # quotes: iterable of Quote documents
    for q in quotes:
        author = q.author.fullname if q.author else "Unknown"
        tags = ", ".join(q.tags or [])
        print("—" * 40)
        print(f"Author: {author}")
        print(f"Tags: {tags}")
        print(f"Quote: {q.quote}")
        print("—" * 40)


def find_by_name(name_query: str):
    """Підтримує точний або скорочений пошук: name:Steve Martin або name:st"""
    key = f"name:{name_query}"
    cached = cache_get(key)
    if cached:
        return json.loads(cached)

    # Будуємо regex для partial match (case-insensitive)
    regex = re.compile(re.escape(name_query), re.IGNORECASE)
    # Пошук по fullname (можна також використовувати startswith або $regex)
    authors = Author.objects(fullname__regex=regex.pattern)  # mongodb regex

    # Альтернативно — використай contains (case-insensitive)
    # authors = Author.objects(fullname__icontains=name_query)

    result = []
    for a in authors:
        quotes = Quote.objects(author=a)
        for q in quotes:
            result.append({
                "author": a.fullname,
                "tags": q.tags,
                "quote": q.quote
            })
    cache_set(key, json.dumps(result))
    return result


def find_by_tag_single(tag: str):
    """tag:life -> всі цитати з цим тегом (partial allowed)"""
    key = f"tag:{tag}"
    cached = cache_get(key)
    if cached:
        return json.loads(cached)

    # Use regex to allow partial match
    regex = re.compile(re.escape(tag), re.IGNORECASE)
    quotes = Quote.objects(tags__regex=regex.pattern)
    result = [{"author": q.author.fullname if q.author else None, "tags": q.tags, "quote": q.quote} for q in quotes]
    cache_set(key, json.dumps(result))
    return result


def find_by_tags_list(tags_csv: str):
    """tags:life,live -> OR logic between tags"""
    tags = [t.strip() for t in tags_csv.split(",") if t.strip()]
    key = "tags:" + ",".join(tags)
    cached = cache_get(key)
    if cached:
        return json.loads(cached)

    # Query any of the tags
    qset = Quote.objects(tags__in=tags)
    result = [{"author": q.author.fullname if q.author else None, "tags": q.tags, "quote": q.quote} for q in qset]
    cache_set(key, json.dumps(result))
    return result


def repl():
    print("Enter commands:")
    print("  name:Steve Martin       - find quotes by exact author name or partial")
    print("  tag:life                - find quotes that have tag (partial allowed)")
    print("  tags:life,live          - find quotes that contain any of tags")
    print("  exit                    - quit")
    while True:
        try:
            user = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye")
            break
        if not user:
            continue
        if user.lower() == "exit":
            break

        if ":" not in user:
            print("Invalid format. Use command:value")
            continue
        cmd, val = user.split(":", 1)
        cmd = cmd.strip().lower()
        val = val.strip()
        if cmd == "name":
            res = find_by_name(val)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif cmd == "tag":
            res = find_by_tag_single(val)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif cmd == "tags":
            res = find_by_tags_list(val)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print("Unknown command")

if __name__ == "__main__":
    repl()
