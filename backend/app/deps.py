from fastapi import Header, HTTPException, status
from supabase import create_client, Client

from .config import settings


def _anon_client() -> Client:
    return create_client(settings.supabase_url, settings.supabase_anon_key)


def service_client() -> Client:
    return create_client(settings.supabase_url, settings.supabase_service_role_key)


async def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")

    token = authorization.split(" ", 1)[1].strip()
    client = _anon_client()
    try:
        resp = client.auth.get_user(token)
    except Exception as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Invalid token: {e}")

    user = getattr(resp, "user", None)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")

    return {"id": user.id, "email": user.email, "access_token": token}
