import { supabase } from "./supabase";

const BASE = (import.meta.env.VITE_API_BASE_URL as string) || "http://localhost:8000";

async function authHeaders(): Promise<Record<string, string>> {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = {
    "Content-Type": "application/json",
    ...(await authHeaders()),
    ...(init.headers || {}),
  };
  const res = await fetch(`${BASE}${path}`, { ...init, headers });
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json() as Promise<T>;
}

export type Thread = {
  id: string;
  title: string | null;
  openai_thread_id: string | null;
  created_at: string;
  updated_at: string;
};

export type Message = {
  id: string;
  thread_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  created_at: string;
};

export const listThreads = () => apiFetch<Thread[]>("/api/threads");
export const createThread = (title?: string) =>
  apiFetch<Thread>("/api/threads", { method: "POST", body: JSON.stringify({ title: title ?? null }) });
export const listMessages = (threadId: string) =>
  apiFetch<Message[]>(`/api/threads/${threadId}/messages`);

export async function streamChat(
  threadId: string,
  message: string,
  onDelta: (text: string) => void,
  onDone: () => void,
  onError: (err: string) => void
) {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  const url = new URL(`${BASE}/api/chat/stream`);
  url.searchParams.set("thread_id", threadId);
  url.searchParams.set("message", message);

  // EventSource doesn't support custom headers; pass token as query for dev.
  // Alternative: fetch + ReadableStream + manual SSE parse so we can send Authorization.
  const res = await fetch(url.toString(), {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok || !res.body) {
    onError(`${res.status} ${await res.text()}`);
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    const events = buf.split("\n\n");
    buf = events.pop() ?? "";
    for (const chunk of events) {
      const lines = chunk.split("\n");
      let event = "message";
      let data = "";
      for (const line of lines) {
        if (line.startsWith("event:")) event = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (!data) continue;
      try {
        const parsed = JSON.parse(data);
        if (event === "delta") onDelta(parsed.text);
        else if (event === "done") onDone();
        else if (event === "error") onError(parsed.error || "unknown");
      } catch {
        /* skip */
      }
    }
  }
}
