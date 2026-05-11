-- 0001_threads_messages.sql
-- Module 1 schema: chat threads + messages, both RLS-scoped to auth.uid().

create extension if not exists "pgcrypto";

-- ─── threads ──────────────────────────────────────────────────────────────
create table if not exists public.threads (
  id                uuid primary key default gen_random_uuid(),
  user_id           uuid not null references auth.users(id) on delete cascade,
  openai_thread_id  text,
  title             text,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

create index if not exists threads_user_id_idx on public.threads(user_id);

alter table public.threads enable row level security;

drop policy if exists "threads_select_own" on public.threads;
create policy "threads_select_own" on public.threads
  for select using (auth.uid() = user_id);

drop policy if exists "threads_insert_own" on public.threads;
create policy "threads_insert_own" on public.threads
  for insert with check (auth.uid() = user_id);

drop policy if exists "threads_update_own" on public.threads;
create policy "threads_update_own" on public.threads
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "threads_delete_own" on public.threads;
create policy "threads_delete_own" on public.threads
  for delete using (auth.uid() = user_id);

-- ─── messages ─────────────────────────────────────────────────────────────
create table if not exists public.messages (
  id          uuid primary key default gen_random_uuid(),
  thread_id   uuid not null references public.threads(id) on delete cascade,
  role        text not null check (role in ('user', 'assistant', 'system')),
  content     text not null,
  created_at  timestamptz not null default now()
);

create index if not exists messages_thread_id_idx on public.messages(thread_id);

alter table public.messages enable row level security;

drop policy if exists "messages_select_via_thread" on public.messages;
create policy "messages_select_via_thread" on public.messages
  for select using (
    exists (
      select 1 from public.threads t
      where t.id = messages.thread_id and t.user_id = auth.uid()
    )
  );

drop policy if exists "messages_insert_via_thread" on public.messages;
create policy "messages_insert_via_thread" on public.messages
  for insert with check (
    exists (
      select 1 from public.threads t
      where t.id = messages.thread_id and t.user_id = auth.uid()
    )
  );

drop policy if exists "messages_delete_via_thread" on public.messages;
create policy "messages_delete_via_thread" on public.messages
  for delete using (
    exists (
      select 1 from public.threads t
      where t.id = messages.thread_id and t.user_id = auth.uid()
    )
  );
