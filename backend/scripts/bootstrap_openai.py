"""One-time bootstrap: create the OpenAI vector store used by file_search.

Run once from the project root:
    cd backend && source venv/bin/activate
    python scripts/bootstrap_openai.py

Copy the printed id into .env as OPENAI_VECTOR_STORE_ID, then upload one or
two PDFs to the store via the OpenAI dashboard for the Module 1 demo.
"""
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI


def main() -> int:
    load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY not set in .env", file=sys.stderr)
        return 1

    client = OpenAI(api_key=api_key)
    store = client.vector_stores.create(name="agentic-rag-masterclass-module-1")
    print(f"Vector store id: {store.id}")
    print("→ Paste into .env as OPENAI_VECTOR_STORE_ID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
