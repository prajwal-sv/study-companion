import httpx
import hashlib
import json
from backend.core.redis_client import get_redis
from backend.core.config import get_setting

# The free Google model that turns text into numbers
EMBED_MODEL = "gemini-embedding-001"


# Read an embeddings setting; if it is missing, use the chat setting instead
def embed_setting(name, fallback):
    try:
        value = get_setting(name)
    except Exception:
        value = None
    return value or get_setting(fallback)

# Embed one text, using Redis so the same text is only sent to Gemini once a day
def embed_one_cached(text):
    key = "embed:" + hashlib.sha256(text.encode()).hexdigest()
    r = get_redis()

    # Try the saved copy first
    saved = r.get(key)
    if saved:
        return json.loads(saved)

    # Not saved yet: ask Gemini, then keep the result for 24 hours
    vector = embed_texts([text])[0]
    r.set(key, json.dumps(vector), ex=24 * 3600)
    return vector
# Turn a list of texts into a list of vectors (embeddings use their own URL and key)
def embed_texts(texts):
    url = embed_setting("EMBED_BASE_URL", "LLM_BASE_URL") + "/embeddings"
    headers = {"Authorization": "Bearer " + embed_setting("EMBED_API_KEY", "LLM_API_KEY")}

    vectors = []
    # Send at most 50 texts per request to stay inside the free limits
    for start in range(0, len(texts), 50):
        batch = texts[start:start + 50]
        body = {"model": EMBED_MODEL, "input": batch}
        response = httpx.post(url, json=body, headers=headers, timeout=60)
        response.raise_for_status()
        vectors += [item["embedding"] for item in response.json()["data"]]
    return vectors