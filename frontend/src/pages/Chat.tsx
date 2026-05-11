import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import {
  createThread,
  listThreads,
  listMessages,
  streamChat,
  type Thread,
  type Message,
} from "../lib/api";
import ThreadList from "../components/chat/ThreadList";
import MessageList, { type ChatMessage } from "../components/chat/MessageList";
import Composer from "../components/chat/Composer";

export default function Chat() {
  const { user, signOut } = useAuth();
  const [threads, setThreads] = useState<Thread[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [streaming, setStreaming] = useState<string | undefined>(undefined);
  const [busy, setBusy] = useState(false);

  async function refreshThreads() {
    const t = await listThreads();
    setThreads(t);
    return t;
  }

  useEffect(() => {
    refreshThreads().catch(console.error);
  }, []);

  useEffect(() => {
    if (!activeId) {
      setMessages([]);
      return;
    }
    listMessages(activeId).then((m: Message[]) =>
      setMessages(m.map((x) => ({ id: x.id, role: x.role, content: x.content })))
    );
  }, [activeId]);

  async function handleNew() {
    const t = await createThread();
    setThreads((prev) => [t, ...prev]);
    setActiveId(t.id);
    setMessages([]);
  }

  async function handleSend(text: string) {
    let threadId = activeId;
    if (!threadId) {
      const t = await createThread(text.slice(0, 60));
      setThreads((prev) => [t, ...prev]);
      threadId = t.id;
      setActiveId(t.id);
    }
    setMessages((m) => [...m, { id: `tmp-${Date.now()}`, role: "user", content: text }]);
    setStreaming("");
    setBusy(true);

    let acc = "";
    await streamChat(
      threadId!,
      text,
      (delta) => {
        acc += delta;
        setStreaming(acc);
      },
      () => {
        setMessages((m) => [...m, { id: `tmp-a-${Date.now()}`, role: "assistant", content: acc }]);
        setStreaming(undefined);
        setBusy(false);
        refreshThreads().catch(console.error);
      },
      (err) => {
        setStreaming(undefined);
        setBusy(false);
        setMessages((m) => [
          ...m,
          { id: `err-${Date.now()}`, role: "system", content: `Error: ${err}` },
        ]);
      }
    );
  }

  return (
    <div className="flex h-full">
      <ThreadList threads={threads} activeId={activeId} onSelect={setActiveId} onNew={handleNew} />
      <main className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-neutral-200 bg-white px-4 py-2 text-sm">
          <span className="text-neutral-600">{user?.email}</span>
          <button onClick={signOut} className="text-neutral-600 hover:text-neutral-900">
            Sign out
          </button>
        </header>
        <MessageList messages={messages} streaming={streaming} />
        <Composer onSend={handleSend} disabled={busy} />
      </main>
    </div>
  );
}
