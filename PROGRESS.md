# Progress

Track your progress through the masterclass. Update this file as you complete modules - Claude Code reads this to understand where you are in the project.

## Convention
- `[ ]` = Not started
- `[-]` = In progress
- `[x]` = Completed

## Modules

### Module 1: App Shell + Observability
- [x] T1. Repo scaffolding & env contract (`.env.example`, dir tree)
- [-] T2. Supabase cloud + schema + RLS (migration written; **user must create project and apply SQL**)
- [x] T3. Backend scaffold (FastAPI, config, deps, healthz) — *deps not installed*
- [x] T4. Frontend scaffold (Vite + React + TS + Tailwind, router, supabase client) — *npm install + shadcn init pending*
- [x] T5. OpenAI Responses API wrapper + bootstrap script (run `python backend/scripts/bootstrap_openai.py` after installs)
- [x] T6. Magic-link auth (Login, AuthCallback, useAuth, Protected route) — *needs Supabase redirect URL allowlist*
- [x] T7. Chat UI + SSE streaming (ThreadList, MessageList, Composer, /api/threads, /api/chat/stream)
- [x] T8. LangSmith tracing (`@traceable` on `stream_response`; env loaded before openai import)

### Outstanding manual steps before end-to-end works
1. Create Supabase cloud project; copy URL + anon + service-role keys into `.env` (and `VITE_*` mirrors).
2. Apply `supabase/migrations/0001_threads_messages.sql` via the Supabase SQL editor.
3. Allowlist `http://localhost:5173` and `http://localhost:5173/auth/callback` under Auth → URL Configuration.
4. `cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt`.
5. `python scripts/bootstrap_openai.py` → paste `OPENAI_VECTOR_STORE_ID` into `.env`. Upload sample PDFs in the OpenAI dashboard.
6. `cd frontend && npm install` (optionally `npx shadcn@latest init` if you want to swap the hand-rolled UI for shadcn components — current scaffold uses plain Tailwind so it runs without shadcn).
7. Start both servers, sign in via magic link, send a chat, verify LangSmith trace appears.
