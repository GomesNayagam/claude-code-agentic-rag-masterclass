from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from postgrest import APIError

from ..deps import get_current_user, service_client

router = APIRouter(prefix="/api/threads", tags=["threads"])


class ThreadCreate(BaseModel):
    title: str | None = None


class ThreadOut(BaseModel):
    id: str
    title: str | None
    openai_thread_id: str | None
    created_at: str
    updated_at: str


@router.post("", response_model=ThreadOut)
async def create_thread(payload: ThreadCreate, user: dict = Depends(get_current_user)):
    sb = service_client()
    try:
        resp = (
            sb.table("threads")
            .insert({"user_id": user["id"], "title": payload.title})
            .execute()
        )
    except APIError as e:
        raise HTTPException(400, str(e))
    return resp.data[0]


@router.get("", response_model=list[ThreadOut])
async def list_threads(user: dict = Depends(get_current_user)):
    sb = service_client()
    resp = (
        sb.table("threads")
        .select("*")
        .eq("user_id", user["id"])
        .order("updated_at", desc=True)
        .execute()
    )
    return resp.data


@router.get("/{thread_id}/messages")
async def list_messages(thread_id: str, user: dict = Depends(get_current_user)):
    sb = service_client()
    # Verify ownership.
    t = sb.table("threads").select("id").eq("id", thread_id).eq("user_id", user["id"]).execute()
    if not t.data:
        raise HTTPException(404, "Thread not found")
    msgs = (
        sb.table("messages")
        .select("*")
        .eq("thread_id", thread_id)
        .order("created_at")
        .execute()
    )
    return msgs.data
