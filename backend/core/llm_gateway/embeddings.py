import httpx

from backend.core.config import get_setting

# The free Google model that turns text into numbers
EMBED_MODEL = "gemini-embedding-001"

def embed_texts(texts):
    url = get_setting("LLM_BASE_URL") + "/embeddings"
    headers = {"Authorization": "Bearer " + get_setting("LLM_API_KEY")}

    vectors = []
    # Send at most 50 texts per request to stay inside the free limits
    for start in range(0, len(texts), 50):
        batch = texts[start:start + 50]
        body = {"model": EMBED_MODEL, "input": batch}
        response = httpx.post(url, json=body, headers=headers, timeout=60)
        response.raise_for_status()
        vectors += [item["embedding"] for item in response.json()["data"]]
    return vectors