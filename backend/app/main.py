"""FastAPI entrypoint. Loads env, configures LangSmith tracing, mounts routers."""
import os

from dotenv import load_dotenv

# Load .env BEFORE importing openai/langsmith so tracing env is in place.
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
load_dotenv()  # fallback to cwd

# Make sure LangSmith picks up tracing flags.
os.environ.setdefault("LANGSMITH_TRACING", os.getenv("LANGSMITH_TRACING", "true"))
if os.getenv("LANGSMITH_PROJECT"):
    os.environ["LANGSMITH_PROJECT"] = os.environ["LANGSMITH_PROJECT"]

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from .config import settings  # noqa: E402
from .routers import threads as threads_router  # noqa: E402
from .routers import chat as chat_router  # noqa: E402


app = FastAPI(title="Agentic RAG Masterclass — Module 1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
async def healthz():
    return {"ok": True}


app.include_router(threads_router.router)
app.include_router(chat_router.router)
