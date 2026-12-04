import json
import logging
import time

import httpx

from backend.core.config import get_setting
from backend.core.db.database import SessionLocal
from backend.core.db.models import LlmUsage

# Show log messages in the terminal
logging.basicConfig(level=logging.INFO)

def save_usage(feature, model, tokens_in, tokens_out, latency_ms):
    db = SessionLocal()
    row = LlmUsage(feature=feature, model=model, tokens_in=tokens_in,
                   tokens_out=tokens_out, cost=0, latency_ms=latency_ms)
    db.add(row)
    db.commit()
    db.close()


def generate(prompt , feature="test"):
    model = get_setting("LLM_MODEL")
    url = get_setting("LLM_BASE_URL") + "/chat/completions"
    headers = {"Authorization": "Bearer " + get_setting("LLM_API_KEY")}
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}

        # Try up to 3 times; a timeout or an error status both count as a failed try
    response = None
    for attempt in range(3):
        start = time.time()
        response = None
        try:
            response = httpx.post(url, headers=headers, json=body, timeout=120)
        except httpx.TimeoutException:
            logging.warning("Try %s timed out", attempt + 1)
            continue
        if response.status_code == 200:
            break
        logging.warning("Try %s failed: status %s", attempt + 1, response.status_code)

    # All 3 tries failed: stop with a clear message
    if response is None:
        raise RuntimeError("LLM call timed out 3 times")
    if response.status_code != 200:
        raise RuntimeError(f"LLM call failed: {response.status_code} {response.text}")

    data = response.json()
    usage = data.get("usage" ,{})
    tokens_in = usage.get("promot_token",0)
    tokens_out = usage.get("completion_token",0)
    latency_ms = int((time.time()-start)*1000)

    save_usage(feature, model, tokens_in, tokens_out, latency_ms)
    
    logging.info("LLM ok: %s tokens in, %s out, %s ms", tokens_in, tokens_out, latency_ms)

    return data["choices"][0]["message"]["content"]



# Like generate(), but yields the answer piece by piece as the AI writes it
def generate_stream(prompt, feature="test"):
    model = get_setting("LLM_MODEL")
    url = get_setting("LLM_BASE_URL") + "/chat/completions"
    headers = {"Authorization": "Bearer " + get_setting("LLM_API_KEY")}
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": True}

    start = time.time()
    with httpx.stream("POST", url, headers=headers, json=body, timeout=60) as response:
        if response.status_code != 200:
            response.read()
            raise RuntimeError(f"LLM call failed: {response.status_code} {response.text}")

        # Each line looks like: data: {...json...}  and the last one is: data: [DONE]
        for line in response.iter_lines():
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            choices = json.loads(data)["choices"]
            if choices and choices[0]["delta"].get("content"):
                yield choices[0]["delta"]["content"]

    # Token counts are not available while streaming, so we save 0 for now
    save_usage(feature, model, 0, 0, int((time.time() - start) * 1000))