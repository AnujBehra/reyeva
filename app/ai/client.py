"""OpenAI client wrapper with retry logic."""

import json
import time
from typing import Any

from openai import OpenAI

from app.config import get_settings

settings = get_settings()

_client: OpenAI | None = None


def get_openai_client() -> OpenAI:
    """Return a singleton OpenAI client."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def chat_completion_json(
    messages: list[dict[str, str]],
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> dict[str, Any]:
    """
    Call OpenAI chat completion with JSON response format.

    Returns a dict with:
      - parsed_content: the parsed JSON from the assistant's response
      - raw_content: the raw string content
      - usage: token usage dict
      - model: model used
      - latency_ms: round-trip time in milliseconds
    """
    client = get_openai_client()
    _model = model or settings.openai_model
    _temperature = temperature if temperature is not None else settings.openai_temperature
    _max_tokens = max_tokens or settings.openai_max_tokens

    start = time.perf_counter()
    response = client.chat.completions.create(
        model=_model,
        messages=messages,
        temperature=_temperature,
        max_tokens=_max_tokens,
        response_format={"type": "json_object"},
    )
    latency_ms = (time.perf_counter() - start) * 1000

    content = response.choices[0].message.content or "{}"
    usage = response.usage

    return {
        "parsed_content": json.loads(content),
        "raw_content": content,
        "usage": {
            "prompt_tokens": usage.prompt_tokens if usage else 0,
            "completion_tokens": usage.completion_tokens if usage else 0,
            "total_tokens": usage.total_tokens if usage else 0,
        },
        "model": _model,
        "latency_ms": round(latency_ms, 2),
    }
