import json
import logging
import time

import httpx

from backend.core.config import get_setting
from backend.core.db.database import SessionLocal
from backend.core.db.models import LlmUsage

# Show log messages in the terminal
logging.basicConfig(level=logging.INFO)


# Save one row in llm_usage for every successful AI call
def save_usage(feature, model, tokens_in, tokens_out, latency_ms):
    db = SessionLocal()
    row = LlmUsage(feature=feature, model=model, tokens_in=tokens_in,
                   tokens_out=tokens_out, cost=0, latency_ms=latency_ms)
    db.add(row)
    db.commit()
    db.close()


# Read one provider (url, key, model) from .env; None if one setting is missing
def read_provider(prefix):
    try:
        provider = {
            "url": get_setting(prefix + "_BASE_URL"),
            "key": get_setting(prefix + "_API_KEY"),
            "model": get_setting(prefix + "_MODEL"),
        }
    except Exception:
        return None
    return provider if all(provider.values()) else None


# The providers that are set up in .env, in the order they are tried
def get_providers():
    found = [read_provider(prefix) for prefix in ["LLM", "LLM2", "LLM3"]]
    return [p for p in found if p]


# Ask one provider; returns (reply or None, status code or None for a timeout)
def try_provider(provider, prompt):
    headers = {"Authorization": "Bearer " + provider["key"]}
    body = {"model": provider["model"], "messages": [{"role": "user", "content": prompt}]}
    try:
        response = httpx.post(provider["url"] + "/chat/completions",
                              headers=headers, json=body, timeout=60)
    except httpx.TimeoutException:
        logging.warning("%s timed out", provider["model"])
        return None, None
    if response.status_code != 200:
        logging.warning("%s failed: status %s %s", provider["model"],
                        response.status_code, response.text[:300])
        return None, response.status_code
    return response.json(), 200


# Try each model in order; retry once only when the server is busy (5xx or timeout)
def generate(prompt, feature="test"):
    for provider in get_providers():
        for attempt in range(2):
            start = time.time()
            data, status = try_provider(provider, prompt)
            if data is not None:
                usage = data.get("usage", {})
                                # Groq calls these prompt_tokens and completion_tokens
                tokens_in = usage.get("prompt_tokens", 0)
                tokens_out = usage.get("completion_tokens", 0)
                latency_ms = int((time.time() - start) * 1000)
                save_usage(feature, provider["model"], tokens_in, tokens_out, latency_ms)
                logging.info("LLM ok (%s): %s ms", provider["model"], latency_ms)
                return data["choices"][0]["message"]["content"]
            # 429 (quota) and 4xx (our mistake): retrying is pointless, next model
            if status is not None and status < 500:
                break
            time.sleep(3)
    raise RuntimeError("All models failed (see the warnings above)")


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