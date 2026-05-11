"""OpenAI Responses API wrapper for Module 1.

Module 1 uses the Responses API with the built-in `file_search` tool wired
to a single vector store. We intentionally treat this as a black box — the
point of Module 1 is to feel its ergonomics and limits before Module 2
swaps in BYO retrieval.

Note on "threads": the Responses API itself is stateless per-call; we
maintain conversation continuity by passing `previous_response_id`. We
still keep a `threads` table in Supabase (one row per conversation) and
store the *latest* OpenAI response id on it in `openai_thread_id`.
"""
from __future__ import annotations

from typing import AsyncIterator

from langsmith import traceable
from openai import AsyncOpenAI

from .config import settings


_client = AsyncOpenAI(api_key=settings.openai_api_key)


@traceable(run_type="chain", name="create_thread")
async def create_thread(user_id: str) -> str | None:
    """Module 1: no upfront OpenAI thread creation needed for the Responses API.

    Continuity is via `previous_response_id`. We return None and let the
    first message set the id.
    """
    return None


@traceable(run_type="llm", name="responses_api_stream")
async def stream_response(
    user_message: str,
    previous_response_id: str | None = None,
    user_id: str | None = None,
    thread_id: str | None = None,
) -> AsyncIterator[dict]:
    """Stream a Responses API call with file_search.

    Yields dict events:
      - {"type": "delta", "text": str}
      - {"type": "response_id", "id": str}   (emitted once, near the end)
      - {"type": "done"}
    """
    tools = []
    if settings.openai_vector_store_id:
        tools.append(
            {
                "type": "file_search",
                "vector_store_ids": [settings.openai_vector_store_id],
            }
        )

    kwargs: dict = {
        "model": "gpt-4.1-mini",
        "input": user_message,
        "tools": tools or None,
        "metadata": {
            "user_id": user_id or "",
            "thread_id": thread_id or "",
        },
    }
    if previous_response_id:
        kwargs["previous_response_id"] = previous_response_id

    response_id: str | None = None

    async with _client.responses.stream(**{k: v for k, v in kwargs.items() if v is not None}) as stream:
        async for event in stream:
            etype = getattr(event, "type", "")
            if etype == "response.output_text.delta":
                yield {"type": "delta", "text": event.delta}
            elif etype == "response.created":
                response_id = event.response.id
            elif etype == "response.completed":
                response_id = event.response.id

    if response_id:
        yield {"type": "response_id", "id": response_id}
    yield {"type": "done"}
