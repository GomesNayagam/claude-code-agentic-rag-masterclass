import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sse_starlette.sse import EventSourceResponse

from ..deps import get_current_user, service_client
from ..openai_client import stream_response

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/stream")
async def chat_stream(
    thread_id: str = Query(...),
    message: str = Query(...),
    user: dict = Depends(get_current_user),
):
    sb = service_client()
    t = (
        sb.table("threads")
        .select("id, openai_thread_id")
        .eq("id", thread_id)
        .eq("user_id", user["id"])
        .execute()
    )
    if not t.data:
        raise HTTPException(404, "Thread not found")
    thread = t.data[0]
    previous_response_id = thread.get("openai_thread_id")

    # Persist the user message immediately.
    sb.table("messages").insert(
        {"thread_id": thread_id, "role": "user", "content": message}
    ).execute()

    async def event_iter():
        full_text = ""
        new_response_id: str | None = None
        try:
            async for evt in stream_response(
                user_message=message,
                previous_response_id=previous_response_id,
                user_id=user["id"],
                thread_id=thread_id,
            ):
                if evt["type"] == "delta":
                    full_text += evt["text"]
                    yield {"event": "delta", "data": json.dumps({"text": evt["text"]})}
                elif evt["type"] == "response_id":
                    new_response_id = evt["id"]
                elif evt["type"] == "done":
                    # Persist assistant message + update thread pointer.
                    sb.table("messages").insert(
                        {"thread_id": thread_id, "role": "assistant", "content": full_text}
                    ).execute()
                    update = {"updated_at": "now()"} if False else {}
                    patch: dict = {}
                    if new_response_id:
                        patch["openai_thread_id"] = new_response_id
                    if patch:
                        sb.table("threads").update(patch).eq("id", thread_id).execute()
                    yield {"event": "done", "data": json.dumps({})}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_iter())
